"""A real server over a copy of one new world, for tests that read its pages."""
import http.client
import pathlib
import re
import shutil
import sqlite3
import tempfile
import threading
import urllib.parse

from origin.engine.commands import Saves
from origin.knowledge.numbers import Numbers
from origin.web.server import make_server
from tests.helpers import StoreCase


class WebCase(StoreCase):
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

    def public(self, npc_id, name="home", folder=None):
        """The number by which pages know this person."""
        conn = sqlite3.connect((folder or self.directory) / f"{name}.save")
        save_id, = conn.execute("SELECT save_id FROM save_identity").fetchone()
        conn.close()
        return Numbers(save_id).person(npc_id)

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
