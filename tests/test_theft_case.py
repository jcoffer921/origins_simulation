"""The handwritten theft case (tools/theft_case.py). SPOILS IT: play first.

It is one example, kept outside the game. These tests hold what Jay asked of it, and that no page
gives anything away."""
import http.client
import importlib.util
import json
import pathlib
import re
import shutil
import tempfile
import threading
import unittest
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("theft_case", ROOT / "tools" / "theft_case.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

CASE = tool.read()
NOTES = {note["id"]: note for note in CASE["question"] + CASE["put"]}
# Enough to know who it was: the tin was there late, four people were busy together, he says he had
# gone by a bus that never came, and he turned up half an hour later.
PROOF = ("s1", "s4", "a1", "a2", "d1", "s3", "m1", "k1", "k2", "m2", "m3")


class TheText(unittest.TestCase):
    def test_what_was_asked_for(self):
        self.assertTrue(6 <= len(CASE["people"]) <= 8)
        self.assertGreater(len(NOTES), 2 * CASE["questions"])
        for who in CASE["people"]:
            self.assertGreaterEqual(sum(n["who"] == who for n in CASE["question"]), 3 - (who == "thomas"))
            self.assertIn(who, {*CASE["end"]["after"], CASE["thief"]})

    def test_the_words_are_american(self):
        text = (ROOT / "tools" / "theft_case.toml").read_text(encoding="utf-8").lower()
        for word in ("till", "cupboard", "passage", "notice board", "washroom", "telephone", "shop", "round", "sorted",
                     "wages", "any more"):
            self.assertNotRegex(text, rf"\b{word}\b")

    def test_every_answer_gives_a_lead(self):
        for note in NOTES.values():
            self.assertTrue(note["leads"], note["id"])
            for lead in note["leads"]:
                self.assertRegex(lead, r"^(a person|people|a place|a time|an object): ")

    def test_every_answer_matters_later(self):
        """It opens a question or a person, answers something put to someone, or is a clue."""
        used = {i for n in NOTES.values() for i in (*n.get("needs", ()), *n.get("notes", ()))}
        used |= {i for clue in CASE["end"]["clue"] for i in clue["heard"]}
        self.assertLessEqual(used, set(NOTES))
        idle = {i for i, n in NOTES.items() if i not in used and not n.get("opens")}
        self.assertLessEqual(idle, {"t2", "a5", "put-kyle-2", "put-kyle-3"})  # these fill in a person

    def test_everything_can_be_reached(self):
        heard = []
        while new := [i for i in tool.open_to(CASE, heard) if i not in heard]:
            heard += new
        self.assertEqual(set(heard), set(NOTES))

    def test_it_can_be_solved_within_the_limit(self):
        heard = []
        for i in PROOF:
            self.assertIn(i, tool.open_to(CASE, heard), i)
            heard.append(i)
        self.assertLess(len(PROOF), CASE["questions"])
        self.assertGreater(len(NOTES), CASE["questions"])

    def test_no_line_says_who_did_it_or_that_someone_lies(self):
        for note in NOTES.values():
            for text in (note["short"], note.get("ask", ""), *note["leads"]):
                self.assertNotRegex(text.lower(), r"\bl(ie|ied|ies|iar|ying)\b|thief|stole|says he|says she")

    def test_the_names_are_filled_in(self):
        names = {who: who.title() for who in CASE["people"]}
        filled = tool.fill(CASE, names | {"named": "N", "after": "A"})
        self.assertIsNone(re.search(r"\{\w", json.dumps(filled, ensure_ascii=False)))


class Playing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.made = pathlib.Path(folder.name) / "made"
        tool.make(cls.made)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name) / "play"
        shutil.copytree(self.made, self.folder)
        self.serve()

    def serve(self):
        self.server = tool.server(self.folder, port=0)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, form=None):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=60)
        self.addCleanup(conn.close)
        host = f"127.0.0.1:{self.server.server_address[1]}"
        conn.request(method, path, urllib.parse.urlencode(form) if form is not None else None,
                     {"Host": host, "Origin": f"http://{host}"})
        response = conn.getresponse()
        return response.status, response.read().decode()

    def get(self, rest=""):
        status, body = self.request("GET", f"/w/EXAMPLE/case{rest}")
        self.assertEqual(status, 200, rest)
        return body

    def post(self, what, **fields):
        token = re.search(r'name="token" value="([^"]+)"', self.get("/name")
                          if not self.state()["named"] else self.request("GET", "/new")[1])[1]
        return self.request("POST", f"/w/EXAMPLE/case/{what}", {"token": token} | fields)[0]

    def state(self):
        return json.loads((self.folder / "EXAMPLE.case.json").read_text("utf-8"))

    def ask(self, *ids):
        for i in ids:
            note = NOTES[i]
            self.assertEqual(self.post("ask", who=note["who"], question=i), 303, i)

    def test_only_the_conversation_has_a_large_round_portrait(self):
        self.assertNotIn('class="cameo"', self.get())
        for who in CASE["start"]:
            page = self.get("/p/" + who)
            self.assertEqual(page.count('class="cameo"'), 1)
            self.assertIn('href="/conversation.css"', page)

    def test_the_start(self):
        body = self.get()
        self.assertIn("EXAMPLE", body)
        self.assertIn("15 questions left", body)
        self.assertEqual(set(re.findall(r'href="/w/EXAMPLE/case/p/(\w+)"', body)), set(CASE["start"]))
        for who in set(CASE["people"]) - set(CASE["start"]):
            self.assertEqual(self.request("GET", f"/w/EXAMPLE/case/p/{who}"),
                             self.request("GET", "/w/EXAMPLE/case/p/nobody"))
        self.assertIn("/w/EXAMPLE/case", self.request("GET", "/w/EXAMPLE")[1])
        self.assertEqual(self.request("GET", "/w/OTHER/case")[0], 404)

    def test_an_answer_is_kept_in_their_words_and_opens_what_it_points_to(self):
        self.ask("s1", "s4")
        body = self.get()
        self.assertIn("$640. Eleven weeks of it.", body)
        self.assertIn("13 questions left", body)
        self.assertEqual(len(set(re.findall(r'href="/w/EXAMPLE/case/p/(\w+)"', body))), 7)
        self.assertIn("Where is the key to the cabinet kept?", self.get("/p/sam"))

    def test_asking_twice_costs_one(self):
        self.ask("s1", "s1")
        self.assertEqual(self.state()["heard"], ["s1"])

    def test_what_is_not_open_is_not_there_and_costs_nothing(self):
        for who, question in (("sam", "s2"), ("kyle", "k1"), ("sam", "a1"), ("sam", "none")):
            self.assertEqual(self.post("ask", who=who, question=question), 404)
        self.assertEqual(self.post("put", who="angela", note="d3"), 404)
        self.assertEqual(self.state()["heard"], [])

    def test_putting_something_to_someone(self):
        self.ask("s4", "t1", "d2")
        self.assertEqual(self.post("put", who="thomas", note="s4"), 303)
        self.assertIn("I am afraid I cannot help you with that.", self.get("/p/thomas"))
        self.assertEqual(self.post("put", who="thomas", note="d2"), 303)
        self.assertIn("Then I had better correct myself.", self.get("/p/thomas"))
        self.assertIn("You passed on what Diego said: nobody else was in the stockroom", self.get())
        self.assertIn("10 questions left", self.get())
        self.assertEqual(self.post("put", who="thomas", note="t1"), 404)  # his own words

    def test_the_limit(self):
        while len(self.state()["heard"]) < CASE["questions"]:
            heard = self.state()["heard"]
            self.ask(next(i for i in tool.open_to(CASE, heard)
                          if i not in heard and not i.startswith("put")))
        self.assertIn("No questions left", self.get())
        left = next(i for i in tool.open_to(CASE, self.state()["heard"])
                    if i not in self.state()["heard"] and not i.startswith("put"))
        self.assertEqual(self.post("ask", who=NOTES[left]["who"], question=left), 400)
        self.assertEqual(self.post("name", who="sam"), 303)

    def test_no_page_gives_it_away_before_someone_is_named(self):
        self.ask("s1", "s4", "g3")
        secret = [NOTES[i]["answer"][:30].split("{")[0] for i in NOTES if i not in ("s1", "s4", "g3")]
        ends = ["garage gave him", "It was not", "washroom"]
        pages = [self.get(), self.get("/name")] + [self.get(f"/p/{who}") for who in CASE["people"]]
        for body in pages + [self.request("GET", "/w/EXAMPLE/case/end")[1]]:
            for text in [s for s in secret if len(s) > 8] + ends:
                self.assertNotIn(tool.pages.e(text), body)
        self.assertEqual(self.request("GET", "/w/EXAMPLE/case/end")[0], 404)

    def test_naming_happens_once_and_both_endings_show_what_happened(self):
        for named, words in ((CASE["thief"], "I was going to put it back"), ("thomas", "It was not Thomas")):
            with self.subTest(named=named):
                (self.folder / "EXAMPLE.case.json").write_bytes(
                    (self.made / "EXAMPLE.case.json").read_bytes())
                self.ask("s4", "m1", "k1")
                self.assertEqual(self.post("name", who=named), 303)
                body = self.get("/end")
                self.assertIn(words, tool.html.unescape(body))
                self.assertIn("What really happened", body)
                self.assertIn("You heard this", body)
                self.assertIn("You did not ask about this", body)
                self.assertEqual(self.post("name", who="sam"), 400)
                self.assertEqual(self.post("ask", who="sam", question="s1"), 400)
                self.assertEqual(self.state()["named"], named)

    def test_it_goes_on_after_a_restart(self):
        self.ask("s1")
        self.serve()
        self.assertIn("14 questions left", self.get())
        with self.assertRaises(SystemExit):
            tool.make(self.folder)

    def test_a_damaged_file_is_never_written_over(self):
        file = self.folder / "EXAMPLE.case.json"
        for text in ("{", "[]", '{"heard": ["nonsense"], "named": null}', '{"heard": [], "named": "x"}'):
            file.write_text(text, "utf-8")
            self.assertEqual(self.request("GET", "/w/EXAMPLE/case")[0], 400)
            self.assertEqual(file.read_text("utf-8"), text)

    def test_the_people_are_who_the_text_says(self):
        for who in ("sam", "kyle"):
            self.ask(*(["s4"] if who == "sam" else []))
            number = re.search(r'href="/w/EXAMPLE/p/(\d+)"', self.get(f"/p/{who}"))[1]
            status, body = self.request("GET", f"/w/EXAMPLE/p/{number}")
            self.assertEqual(status, 200)
            self.assertIn("Fairmont Trading 3", body)
            self.assertIn("theft", body.lower())  # the note that this world is an example


if __name__ == "__main__":
    unittest.main()
