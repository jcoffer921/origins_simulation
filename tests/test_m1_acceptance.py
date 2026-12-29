"""M1 as a whole: the browser and the headless runner give one world."""
import http.client
import re
import socket
import threading
import urllib.parse
from unittest import mock

from origin.engine.commands import Saves
from origin.engine.population import check_invariants
from origin.knowledge import player
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.web.server import make_server
from tests.helpers import StoreCase

YEARS = 3


class Acceptance(StoreCase):
    def state(self, saves, name):
        store = open_save(saves.path(name))
        try:
            self.assertEqual(check_invariants(store), [])
            return world_digest(store)
        finally:
            store.close()

    def test_browser_and_headless_runs_match_and_a_person_is_found_again(self):
        saves = Saves(self.directory)
        saves.new_world("headless", seed=21)
        saves.new_world("browser", seed=21)

        def no_network(*_, **__):
            raise AssertionError("the headless run used the network")

        with mock.patch.object(socket, "socket", no_network):
            saves.advance("headless", "all", 0, months=12 * YEARS)

        server = make_server(self.directory, port=0, developer=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        host = f"127.0.0.1:{server.server_address[1]}"

        def request(method, path, form=None):
            conn = http.client.HTTPConnection(*server.server_address, timeout=300)
            headers = {"Host": host}
            body = None
            if form:
                body = urllib.parse.urlencode(form)
                headers |= {"Origin": f"http://{host}",
                            "Content-Type": "application/x-www-form-urlencoded"}
            conn.request(method, path, body, headers)
            response = conn.getresponse()
            result = response.status, response.read().decode()
            conn.close()
            return result

        def number(name):
            conn = player.open_read(saves.path(name))
            self.addCleanup(conn.close)
            return player.PlayerView(conn).numbers.person(5)

        person = f"/w/browser/p/{number('browser')}"
        name = re.search("<h1>(.*?)</h1>", request("GET", person)[1])[1]
        for _ in range(YEARS):
            page = request("GET", "/w/browser")[1]
            block = re.search(r'action="/w/browser/advance">(.*?)</form>', page, re.S)[1]
            fields = dict(re.findall(r'type="hidden" name="(\w+)" value="([^"]*)"', block))
            self.assertEqual(request("POST", "/w/browser/advance",
                                     fields | {"months": "12"})[0], 303)
            # Looking around between steps must change nothing.
            for path in (person, "/w/browser/people?q=a", person.replace("/p/", "/dev/p/")):
                self.assertEqual(request("GET", path)[0], 200)
        saves.copy("browser", "kept")

        self.assertEqual(self.state(saves, "browser"), self.state(saves, "headless"))
        self.assertEqual(self.state(saves, "kept"), self.state(saves, "headless"))
        again = request("GET", f"/w/kept/p/{number('kept')}")[1]
        self.assertIn(f"<h1>{name}</h1>", again)
        self.assertEqual(saves.status("kept")["date"], "2029-01-01")
