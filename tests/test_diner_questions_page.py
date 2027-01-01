"""The questions of step K2 in a real browser (tools/diner_questions.py): asking, holding a statement, the notebook and the recap."""
import json
import pathlib
import tempfile
import unittest

from origin.knowledge.player import open_read
from tests import test_diner_cases as first
from tests.test_diner_questions import everything, lived
import contextlib
import diner_follow as follow  # tests.test_diner_questions has put tools/ on the path
import diner_questions as tool
import diner_told as told


def setUpModule():
    """Three cases from worlds of their own: one in which two people change their story, one in which the thing came back, one with a buyer."""
    temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    unittest.addModuleCleanup(temp.cleanup)
    found, seed = {}, 701
    while len(found) < 3:
        path = pathlib.Path(temp.name) / f"{seed}.save"
        lived((path, seed))
        with contextlib.closing(open_read(path)) as conn:
            for number in told.playable(conn):
                case = follow.Followed(conn, number).ready()
                session = follow.Questions(case)
                everything(session)
                changed = sum(row["changed"] is not None for row in session.view()["notebook"])
                most = max(len(one["follow"]) for one in session.view()["questions"].values())
                kind = "changed" if changed and most > 1 else "returned" if case.back and case.others else "sold" if case.buyer and case.view._name(case.buyer) else None
                if kind and kind not in found:
                    found[kind] = case
        seed += 1
    Page.cases = [found["changed"], found["returned"], found["sold"]]


class Page(first.InTheBrowser):
    cases = []

    @classmethod
    def setUpClass(cls):
        cases = cls.cases
        super().setUpClass()  # opens the browser, and makes cases for the older page
        cls.cases = cases

    def setUp(self):
        which, first.tool = first.tool, tool
        self.addCleanup(setattr, first, "tool", which)
        super().setUp()

    def text(self, panel: str) -> str:
        return self.page.js(f"document.getElementById({json.dumps(panel)}).innerText")

    def buttons(self, inside: str) -> list[str]:
        return self.page.js(f"[...document.querySelectorAll({json.dumps(inside + ' button')})].map(one => one.textContent)")

    def rows(self, table: int = 0) -> list[list[str]]:
        return self.page.js(f"[...document.querySelectorAll('#book table')[{table}].querySelectorAll('tbody tr')].map(row => [...row.cells].map(one => one.textContent))")

    def post(self, path, **given) -> dict:
        status, got = self.ask(path, {"token": self.token()} | given)
        self.assertEqual(status, 200, got)
        return json.loads(got)

    def again(self):
        self.page.goto(f"http://127.0.0.1:{self.port}/")
        self.until("window.trial && trial.ready")

    def go_to(self, number: int):
        for _ in range(number - 1):
            self.post("/name", who=1)
            self.post("/next")
        self.again()

    def choose(self, person: dict):
        self.page.js(f"trial.place({person['x'] - 40}, {person['y']})")
        self.click(person["x"], person["y"] - 60)
        self.until("!document.getElementById('talk').hidden")

    def test_the_rules_are_told_before_it_begins(self):
        text = self.text("intro")
        self.assertIn(follow.RULE, text)
        self.assertIn("Missing:", text)
        self.assertIn(follow.RULE, self.text("case"))
        self.button("Start")
        self.until("document.getElementById('intro').hidden")
        self.post("/ask", who=1, question="hour")
        self.again()
        self.assertTrue(self.page.js("document.getElementById('intro').hidden"))  # only at the beginning

    def test_a_returned_thing_is_on_the_card_and_has_a_table_of_its_own(self):
        self.go_to(2)
        case = self.cases[1]
        for fact in case.start()["back"]["facts"]:
            self.assertIn(fact, self.text("intro"))
            self.assertIn(fact, self.text("case"))
        self.press("Escape")
        person = case.people[0]
        self.choose(person)
        self.button("Were you here when it came back?", "document.getElementById('talk')")
        self.until("!!document.querySelector('#talk blockquote')")
        self.press("KeyN")
        row = case.again(case.whose[person["id"]])
        want = [f"{one['room']}, " + (f"with {', '.join(one['with'])}" if one["with"] else "no coworkers") for one in row["cells"]] if row["cells"] else [row["why"]]
        self.assertEqual(self.rows(), [[person["name"], *want]])
        self.button(f"Ask {case.extra[0]['name']}", "document.getElementById('book')")  # somebody who worked only then
        self.until("!document.getElementById('talk').hidden")
        self.assertEqual(self.buttons("#talk .ask"), ["Were you here when it came back?"])

    def test_holding_a_statement_against_somebody(self):
        """First the time, then whose statement. Nothing tells the ones that fit from the others."""
        self.press("Escape")
        case = self.cases[0]
        liar = next(npc_id for npc_id, story in case.case.stories.items() if story.admits and any(
            case.clash(str(case.number[npc_id]), str(case.number[one]), story.quarter) for one in case.heard if one != npc_id))
        number, quarter = case.number[liar], case.case.stories[liar].quarter
        talking = [one for one in case.people if case.whose[one["id"]] in case.heard]
        against = next(one for one in talking if one["id"] != number and case.clash(str(number), str(one["id"]), quarter))
        person = next(one for one in case.people if one["id"] == number)
        self.choose(person)
        self.assertEqual([one for one in self.buttons("#talk .ask") if "Hold" in one], [])  # they have said nothing yet
        self.button("Where were you that hour?", "document.getElementById('talk')")
        self.until("!!document.querySelector('#talk blockquote')")
        for one in talking:
            self.post("/ask", who=one["id"], question="hour")
        self.again()
        self.choose(person)
        self.button("Hold somebody", "document.getElementById('talk')")
        times = self.buttons("#talk .ask")
        self.assertEqual([one.split(": ")[0] for one in times], case.start()["times"])
        self.button(times[quarter], "document.getElementById('talk')")
        offered = self.buttons("#talk .ask")
        self.assertEqual([one.split(": ")[0] for one in offered], [case.short[case.whose[one["id"]]] for one in talking if one["id"] != number])
        self.assertEqual(len(set(self.page.js("[...document.querySelectorAll('#talk .ask button')].map(one => one.className + getComputedStyle(one).color)"))), 1)
        self.button(f"{case.short[case.whose[against['id']]]}: ", "document.getElementById('talk')")
        self.until("!!document.querySelector('#talk blockquote')")
        answer = case.held(str(number), str(against["id"]), quarter)
        for part in (answer["asked"], answer["said"][0], "In your notebook now", "Why didn't you say so?"):
            self.assertIn(part, self.text("talk"))
        self.press("KeyN")
        rows = self.rows()
        at = next(n for n, row in enumerate(rows) if row[0] == person["name"])
        before, now = rows[at], rows[at + 1]
        self.assertTrue(now[0].endswith(", now"))
        self.assertEqual([one == "As before" for one in now[1:]], [n != quarter for n in range(4)])
        self.assertNotEqual(before[1 + quarter], now[1 + quarter])
        self.press("Escape")
        self.choose(person)
        self.button("Hold somebody", "document.getElementById('talk')")
        self.assertEqual(len(self.buttons("#talk .ask")), 5)  # the changed one can be held against somebody too

    def test_at_most_three_follow_ups_and_the_older_ones_behind_them(self):
        self.press("Escape")
        person = self.cases[0].people[0]
        self.page.js("""trial.state.questions[%d].follow = ["e", "d", "c", "b", "a"].map(key => ({ key, text: `Question ${key}`, asked: key === "a" })); 0""" % person["id"])
        self.choose(person)
        shown = self.page.js("[...document.querySelectorAll('#talk .ask button')].filter(one => one.textContent.startsWith('Question')).map(one => [one.textContent, one.checkVisibility()])")
        self.assertEqual(shown, [["Question e", True], ["Question d", True], ["Question c", True], ["Question b", False], ["Question a (asked)", False]])
        self.page.js("document.querySelector('#talk summary').click(); 0")
        self.until("[...document.querySelectorAll('#talk details button')].every(one => one.checkVisibility())")
        self.assertNotRegex(self.text("talk"), r"\d+ (questions|left|of)")

    def test_the_browser_gets_nothing_early_and_errors_say_nothing(self):
        case, page = self.cases[2], "".join(self.ask(path)[1].decode() for path in ("/", "/case.js", "/case", "/room"))
        token = self.token()
        self.assertNotIn(case.full[case.buyer], page)
        for path in ("/follow.toml", "/lines.toml", "/../diner_follow.py"):
            self.assertEqual(self.ask(path)[0], 404)
        self.go_to(3)
        buyer = case.number[case.buyer]
        for given in ({"who": buyer, "question": "from"}, {"who": 1, "question": "sold"}, {"who": 1, "question": "why"}, {"who": 1, "question": "put:2"}, {"who": 1, "question": "x"}, {"who": "x", "question": "hour"}, {"who": 1}):
            self.assertEqual(self.ask("/ask", {"token": token} | given), self.ask("/ask", {"token": token, "who": 98, "question": "hour"}), given)
        for given in ({"mine": "1", "theirs": "2", "time": 0}, {"mine": "1+", "theirs": "2", "time": 1}, {"mine": "1", "theirs": "1", "time": 0}, {"mine": "1", "theirs": "2", "time": 9}, {}):
            self.assertEqual(self.ask("/hold", {"token": token} | given), self.ask("/ask", {"token": token, "who": 98, "question": "hour"}), given)
        self.assertEqual(self.ask("/hold", {"mine": "1", "theirs": "2", "time": 0})[0], 403)
        for one in case.people:
            got = self.post("/ask", who=one["id"], question="hour")
            self.assertEqual(set(got["answer"]), {"id", "name", "asked", "said"})  # not whether anything changed
        self.assertIn(case.full[case.buyer], json.dumps(got["state"]))

    def test_a_case_with_a_buyer_to_the_recap(self):
        self.go_to(3)
        self.press("Escape")
        case = self.cases[2]
        witness = next(one for one in case.people if case.leads_to(one["id"]))
        self.choose(witness)
        self.button("Where were you that hour?", "document.getElementById('talk')")
        self.until("!!document.querySelector('#talk blockquote')")
        self.press("KeyN")
        self.button(f"Ask {case.full[case.buyer]}", "document.getElementById('book')")
        self.button("Who did you get it from?", "document.getElementById('talk')")
        self.until("!!document.querySelector('#talk blockquote')")
        self.assertIn(case.short[case.thief], self.text("talk"))
        self.press("Escape")
        thief = next(one for one in case.people if one["id"] == case.number[case.thief])
        self.choose(thief)
        self.assertIn(case.question(case.thief, "sold"), self.text("talk"))
        self.press("Escape")
        self.button("Name someone")
        self.button(thief["name"], "document.getElementById('name')")
        self.button(f"Name {thief['name']}", "document.querySelector('#name footer')")
        self.until("!document.getElementById('recap').hidden")
        text = self.text("recap")
        for what, fact in case.recap(thief["id"])["facts"]:
            self.assertIn(what, text)
            self.assertIn(fact, text)
        self.press("Escape")
        self.choose(thief)
        self.assertEqual(self.buttons("#talk .ask"), [])

    def test_everything_fits_on_a_small_screen(self):
        self.go_to(2)
        case = self.cases[1]
        for one in case.people:
            self.post("/ask", who=one["id"], question="hour")
            self.post("/ask", who=one["id"], question="back")
        self.size(1366, 768)
        self.again()
        for panel, act in (("book", lambda: self.press("KeyN")), ("talk", lambda: (self.press("Escape"), self.choose(case.people[0])))):
            act()
            box = self.page.js(f"(() => {{ const r = document.getElementById('{panel}').getBoundingClientRect(); return [r.left, r.top, innerWidth - r.right, innerHeight - r.bottom]; }})()")
            self.assertGreaterEqual(min(box), 0, panel)


# What the older page is tested for with its own cases
for name in [name for name in dir(first.InTheBrowser) if name.startswith("test_") and name not in vars(Page)]:
    setattr(Page, name, None)
del name


if __name__ == "__main__":
    unittest.main()
