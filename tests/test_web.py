import http.client
import io
import pathlib
import re
import shutil
import socket
import tempfile
import threading
import urllib.parse
from unittest import mock

from origin.engine.commands import Saves
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.web import __main__ as launcher
from origin.web.server import make_server
from tests.helpers import StoreCase


class Web(StoreCase):
    @classmethod
    def setUpClass(cls):
        cls.template = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.template.cleanup)
        Saves(cls.template.name).new_world("home", seed=3)

    def setUp(self):
        super().setUp()
        shutil.copyfile(pathlib.Path(self.template.name) / "home.save",
                        self.directory / "home.save")
        self.saves = Saves(self.directory)

    def serve(self, developer=False):
        server = make_server(self.directory, port=0, developer=developer)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.server = server
        self.host = f"127.0.0.1:{server.server_address[1]}"
        return server

    def request(self, method, path, form=None, host=None, origin="same"):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=60)
        self.addCleanup(conn.close)
        headers = {"Host": host or self.host}
        body = None
        if form is not None:
            body = urllib.parse.urlencode(form)
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            if origin:
                headers["Origin"] = f"http://{self.host}" if origin == "same" else origin
        conn.request(method, path, body, headers)
        response = conn.getresponse()
        return response.status, response.read().decode(), dict(response.getheaders())

    def get(self, path):
        status, body, _ = self.request("GET", path)
        return status, body

    def form(self, page, action):
        """The hidden fields of the form on `page` that posts to `action`."""
        body = self.get(page)[1]
        block = re.search(rf'<form method="post" action="{action}">(.*?)</form>', body, re.S)[1]
        return dict(re.findall(r'type="hidden" name="(\w+)" value="([^"]*)"', block))

    def digest(self):
        store = open_save(self.directory / "home.save")
        try:
            return world_digest(store)
        finally:
            store.close()

    def test_listens_on_loopback_only(self):
        self.assertEqual(self.serve().server_address[0], "127.0.0.1")

    def test_reading_changes_nothing(self):
        self.serve(developer=True)
        before = self.digest()
        for path in ("/", "/w/home", "/w/home/people?q=a&settlement=Harbour",
                     "/w/home/p/5", "/w/home/p/5?as_of=2000-01-01", "/w/home/dev",
                     "/w/home/dev/p/5", "/style.css"):
            self.assertEqual(self.get(path)[0], 200, path)
        self.assertEqual(self.digest(), before)

    def test_pages_say_prototype_and_hide_private_fields(self):
        self.serve()
        page = self.get("/w/home/p/5")[1]
        self.assertIn("PROTOTYPE", page)
        self.assertIn("Not yet modelled", page)
        for private in ("trait", "needs", "empathy", "placeholder", "level"):
            self.assertNotIn(private, page.lower())

    def test_developer_pages_exist_only_when_asked_for(self):
        self.serve()
        self.assertEqual(self.get("/w/home/dev")[0], 404)
        self.assertEqual(self.get("/w/home/dev/p/5")[0], 404)
        self.assertNotIn("/dev", self.get("/w/home/p/5")[1])

    def test_developer_pages_carry_a_banner(self):
        self.serve(developer=True)
        self.assertIn("DEVELOPER VIEW", self.get("/w/home/dev/p/5")[1])

    def test_advance_and_resubmit(self):
        self.serve()
        fields = self.form("/w/home", "/w/home/advance") | {"months": "1"}
        for _ in range(2):
            status, _, headers = self.request("POST", "/w/home/advance", fields)
            self.assertEqual((status, headers["Location"]), (303, "/w/home"))
        self.assertIn("2026-02-01", self.get("/w/home")[1])

    def test_forged_requests_are_refused(self):
        self.serve()
        fields = self.form("/w/home", "/w/home/advance") | {"months": "1"}
        before = self.digest()
        attempts = [dict(form=fields | {"token": "x"}), dict(form={"months": "1"}),
                    dict(form=fields, origin="http://evil.example"),
                    dict(form=fields, origin=None), dict(form=fields, host="evil.example")]
        for attempt in attempts:
            self.assertEqual(self.request("POST", "/w/home/advance", **attempt)[0], 403)
        self.assertEqual(self.request("GET", "/w/home", host="evil.example")[0], 403)
        self.assertEqual(self.digest(), before)

    def test_text_is_escaped(self):
        store = open_save(self.directory / "home.save")
        store.conn.execute("UPDATE person_name SET given = '<script>x' WHERE npc_id = 5")
        store.close()
        self.serve()
        for path in ("/w/home/p/5", "/w/home/people"):
            self.assertNotIn("<script>x", self.get(path)[1])
        self.assertNotIn('"><b>', self.get("/w/home/people?q=%22%3E%3Cb%3E")[1])

    def test_missing_things_and_bad_input_reveal_nothing(self):
        self.serve()
        missing = self.get("/w/home/p/99999")
        unborn = self.get("/w/home/p/5?as_of=1800-01-01")
        self.assertEqual(missing, unborn)
        self.assertEqual(missing[0], 404)
        for path in ("/w/nothing", "/w/..%2F..%2Fx", "/w/home/p/abc", "/nope"):
            status, body = self.get(path)
            self.assertEqual(status, 404, path)
            self.assertNotIn(str(self.directory), body)
        self.assertEqual(self.get("/w/home/p/5?as_of=notadate")[0], 400)

    def test_an_unexpected_failure_shows_no_details(self):
        self.serve()
        with mock.patch("origin.knowledge.player.PlayerView.overview",
                        side_effect=RuntimeError(str(self.directory))):
            status, body = self.get("/w/home")
        self.assertEqual(status, 500)
        self.assertNotIn(str(self.directory), body)

    def test_save_copy_needs_confirmation_and_bookmarks_work(self):
        self.serve()
        fields = self.form("/w/home", "/w/home/copy") | {"dest": "second"}
        self.assertEqual(self.request("POST", "/w/home/copy", fields)[0], 303)
        status, body, _ = self.request("POST", "/w/home/copy", fields)
        self.assertEqual(status, 400)
        self.assertIn("confirm", body)
        self.assertEqual(self.request("POST", "/w/home/copy", fields | {"overwrite": "yes"})[0],
                         303)
        mark = self.form("/w/home/p/5", "/w/home/bookmark")
        self.assertEqual(self.request("POST", "/w/home/bookmark", mark)[0], 303)
        self.assertEqual(self.saves.bookmarks("home"), [5])
        self.assertIn('href="/w/home/p/5"', self.get("/w/home")[1])

    def test_an_idle_connection_does_not_stall_others(self):
        self.serve()
        idle = socket.create_connection(self.server.server_address)
        self.addCleanup(idle.close)
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=4)
        self.addCleanup(conn.close)
        conn.request("GET", "/", headers={"Host": self.host})
        self.assertEqual(conn.getresponse().status, 200)

    def test_a_second_server_cannot_take_the_same_port(self):
        first = self.serve(developer=True)
        with self.assertRaises(OSError):
            make_server(self.directory, port=first.server_address[1]).server_close()

    def test_an_unexpected_failure_is_traced_without_private_text(self):
        self.serve()
        with mock.patch("origin.knowledge.player.PlayerView.overview",
                        side_effect=RuntimeError("Ansa Yarrow")), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as errors:
            self.assertEqual(self.get("/w/home")[0], 500)
        self.assertIn("RuntimeError", errors.getvalue())
        self.assertIn("server.py", errors.getvalue())
        self.assertNotIn("Ansa Yarrow", errors.getvalue())

    def test_the_launcher_explains_a_port_that_is_taken(self):
        port = str(self.serve().server_address[1])
        with mock.patch("sys.argv", ["origin.web", "--saves", str(self.directory),
                                     "--port", port]), \
                mock.patch("sys.stderr", new_callable=io.StringIO) as errors, \
                mock.patch("http.server.ThreadingHTTPServer.serve_forever",
                           side_effect=AssertionError("the port was shared")), \
                self.assertRaises(SystemExit) as stop:
            launcher.main()
        self.assertEqual(stop.exception.code, 1)
        self.assertIn("not available", errors.getvalue())
