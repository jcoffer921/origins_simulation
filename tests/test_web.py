import http.client
import io
import json
import re
import shutil
import socket
import threading
import time
import urllib.parse
from unittest import mock

from origin.config import default_config
from origin.engine.clock import DAY
from origin.engine.scheduler import advance
from origin.store.db import open_save
from origin.store.digest import world_digest
from origin.store.events import record_event
from origin.web import __main__ as launcher
from origin.web import pages
from origin.web.server import make_server
from tests.web_case import WebCase


class Web(WebCase):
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
        for path in ("/", "/menu", "/worlds", "/new", "/settings", "/w/home", "/w/home/people?q=a&settlement=Fairmont",
                     f"/w/home/p/{self.public(5)}", f"/w/home/p/{self.public(5)}?as_of=2000-01-01", "/w/home/dev",
                     "/w/home/notices", "/w/home/notices?settlement=Fairmont&as_of=2025-12-20",
                     f"/w/home/dev/p/{self.public(5)}", "/style.css"):
            self.assertEqual(self.get(path)[0], 200, path)
        self.assertEqual(self.digest(), before)

    def test_the_town_filter_offers_the_towns_of_that_world(self):
        """A world made before a town was renamed keeps its names, and can be filtered by them."""
        store = open_save(self.directory / "home.save")
        store.conn.execute("UPDATE region SET name = 'Harbour' WHERE name = 'Fairmont'")
        store.close()
        self.serve()
        for page in ("/w/home/people", "/w/home/notices"):
            offered = re.findall(r'<option value="([A-Z][^"]*)"', self.get(page)[1])
            self.assertEqual([name for name in offered if name in (
                "Millbrook", "Harbour", "Fairmont", "Fernhollow", "Oakridge")],
                ["Millbrook", "Oakridge", "Harbour"], page)
        self.assertIn("/w/home/p/", self.get("/w/home/people?settlement=Harbour")[1])

    def test_pages_say_prototype_and_hide_private_fields(self):
        self.serve()
        page = self.get(f"/w/home/p/{self.public(5)}")[1]
        self.assertIn("PROTOTYPE", page)
        self.assertRegex(page, "Graduated high school|Dropped out of high school")
        self.assertNotIn("no job", page.lower())
        page = page.lower().replace("portrait", "")
        for private in ("trait", "needs", "empathy", "placeholder", "level"):
            self.assertNotIn(private, page.lower())

    def test_vacancy_notices_are_public_and_say_only_their_deadline(self):
        self.serve()
        page = self.get("/w/home/notices")[1]
        self.assertIn("Apply by", page)
        self.assertIn("Past notices", page)
        self.assertNotRegex(page, r"<td>(open|closed)</td>")
        self.assertIn("band ", page)
        for private in ("applic", "offer", "reserved", "refus"):
            self.assertNotIn(private, page.lower())
        self.assertIn("/w/home/notices", self.get("/w/home")[1])

    def test_developer_pages_exist_only_when_asked_for(self):
        self.serve()
        self.assertEqual(self.get("/w/home/dev")[0], 404)
        self.assertEqual(self.get(f"/w/home/dev/p/{self.public(5)}")[0], 404)
        self.assertNotIn("/dev", self.get(f"/w/home/p/{self.public(5)}")[1])

    def test_developer_pages_carry_a_banner(self):
        self.serve(developer=True)
        self.assertIn("DEVELOPER VIEW", self.get(f"/w/home/dev/p/{self.public(5)}")[1])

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
        for path in (f"/w/home/p/{self.public(5)}", "/w/home/people"):
            self.assertNotIn("<script>x", self.get(path)[1])
        self.assertNotIn('"><b>', self.get("/w/home/people?q=%22%3E%3Cb%3E")[1])

    def test_missing_things_and_bad_input_reveal_nothing(self):
        self.serve()
        missing = self.get("/w/home/p/99999")
        unborn = self.get(f"/w/home/p/{self.public(5)}?as_of=1800-01-01")
        self.assertEqual(missing, unborn)
        self.assertEqual(missing[0], 404)
        for path in ("/w/nothing", "/w/..%2F..%2Fx", "/w/home/p/abc", "/nope"):
            status, body = self.get(path)
            self.assertEqual(status, 404, path)
            self.assertNotIn(str(self.directory), body)
        self.assertEqual(self.get(f"/w/home/p/{self.public(5)}?as_of=notadate")[0], 400)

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
        mark = self.form(f"/w/home/p/{self.public(5)}", "/w/home/bookmark")
        self.assertEqual(self.request("POST", "/w/home/bookmark", mark)[0], 303)
        self.assertEqual(self.saves.bookmarks("home"), [5])
        self.assertIn(f'href="/w/home/p/{self.public(5)}"', self.get("/w/home")[1])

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

    def test_an_impossible_bookmark_is_refused_and_breaks_no_page(self):
        self.serve()
        mark = self.form(f"/w/home/p/{self.public(5)}", "/w/home/bookmark")
        for person in ("99999", "0", str(10**30)):
            status, _, _ = self.request("POST", "/w/home/bookmark", mark | {"person": person})
            self.assertEqual(status, 400, person)
        self.assertEqual(self.get("/w/home")[0], 200)

    def test_an_already_saved_impossible_bookmark_breaks_no_page(self):
        self.saves.set_bookmark("home", 5, True)
        prefs = self.directory / "home.prefs.json"
        data = json.loads(prefs.read_text("utf-8"))
        prefs.write_text(json.dumps(data | {"bookmarks": [5, 77_777, 10**30]}), "utf-8")
        self.serve()
        status, page = self.get("/w/home")
        self.assertEqual(status, 200)
        self.assertIn(f'href="/w/home/p/{self.public(5)}"', page)

    def test_an_unsupported_save_explains_itself_on_every_page(self):
        store = open_save(self.directory / "home.save")
        store.conn.execute("UPDATE world_policy SET rules_version = 999")
        store.close()
        self.serve()
        for path in ("/w/home", "/w/home/people", f"/w/home/p/{self.public(5)}"):
            status, page = self.get(path)
            self.assertEqual(status, 400, path)
            self.assertIn("rules version 999", page)
        self.assertEqual(self.get("/")[0], 200)

    def interrupted(self, target):
        store = open_save(self.directory / "home.save")
        store.conn.execute("INSERT INTO command_record VALUES ('lost', 'x', ?)",
                           (json.dumps({"target": target * DAY}),))
        store.close()

    def test_an_interrupted_run_offers_resume_and_cancel_but_no_advance(self):
        self.interrupted(36_524)
        self.serve()
        page = self.get("/w/home")[1]
        self.assertIn("2126-01-01", page)
        self.assertNotIn("Advance one month", page)
        fields = self.form("/w/home", "/w/home/cancel")
        self.assertEqual(self.request("POST", "/w/home/cancel", fields)[0], 303)
        page = self.get("/w/home")[1]
        self.assertIn("Advance one month", page)
        self.assertIn("2026-01-01", page)

    def test_resume_from_the_page_reaches_the_original_target(self):
        self.interrupted(31)
        self.serve()
        fields = self.form("/w/home", "/w/home/resume")
        self.assertEqual(self.request("POST", "/w/home/resume", fields)[0], 303)
        page = self.get("/w/home")[1]
        self.assertIn("Date <strong>2026-02-01", page)
        self.assertIn("Advance one month", page)

    def test_a_past_date_stays_chosen_while_moving_around(self):
        self.serve()
        for path in (f"/w/home/p/{self.public(5)}", "/w/home", "/w/home/people"):
            page = self.get(path + "?as_of=2025-06-01")[1]
            links = re.findall(r'href="(/w/home[^"#]*)"', page)
            self.assertTrue(links)
            present = [link for link in links if "as_of=2025-06-01" not in link]
            self.assertLessEqual(len(set(present)), 1, path)  # only the way back to today
            self.assertIn("2025-06-01", page)
        self.assertIn('name="as_of" value="2025-06-01"',
                      self.get("/w/home/people?as_of=2025-06-01")[1])

    def test_a_date_includes_everything_public_that_day(self):
        store = open_save(self.directory / "home.save")
        store.sim_time = 100 * DAY
        record_event(store, sim_time=40 * DAY + 3600, kind="hiring", payload={},
                     participants=[(5, "subject")])
        store.close()
        self.serve()
        self.assertNotIn("2026-02-10</time>", self.get(f"/w/home/p/{self.public(5)}?as_of=2026-02-09")[1])
        self.assertIn("2026-02-10</time>", self.get(f"/w/home/p/{self.public(5)}?as_of=2026-02-10")[1])

    def unfinished_post(self, host):
        """A form post whose body has been promised and not sent."""
        sock = socket.create_connection(self.server.server_address, timeout=10)
        self.addCleanup(sock.close)
        sock.sendall(f"POST /w/home/advance HTTP/1.1\r\nHost: {host}\r\n"
                     "Content-Length: 5\r\n\r\n".encode())
        return sock

    def test_a_refusal_waits_for_the_body_so_it_is_not_lost(self):
        """Closing on an unread body makes Windows drop the reply with the connection."""
        self.serve()
        sock = self.unfinished_post("evil.example")
        sock.settimeout(0.5)
        with self.assertRaises(TimeoutError):
            sock.recv(100)
        sock.settimeout(10)
        sock.sendall(b"a=b&c")
        self.assertIn(b" 403 ", sock.recv(100))

    def test_a_stalled_form_does_not_hold_up_others(self):
        self.serve()
        self.addCleanup(self.unfinished_post(self.host).close)
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=4)
        self.addCleanup(conn.close)
        conn.request("GET", "/", headers={"Host": self.host})
        self.assertEqual(conn.getresponse().status, 200)

    def prepared(self, *events, start=0):
        """The world a year on, with these (person, kind, day) events in it."""
        store = open_save(self.directory / "home.save")
        store.sim_time = 365 * DAY
        for person, kind, day in events:
            record_event(store, sim_time=day * DAY, kind=kind, payload={},
                         participants=[(person, "subject")])
        store.conn.execute("INSERT INTO command_record VALUES ('run', 'x', ?)",
                           (json.dumps({"from": start * DAY, "target": 365 * DAY}),))
        store.close()

    def test_the_overview_says_what_changed_for_each_bookmark(self):
        self.prepared((5, "job_loss", 40), (6, "refusal", 41), (6, "hiring", 10), start=30)
        for person in (5, 6):
            self.saves.set_bookmark("home", person, True)
        self.serve()
        page = self.get("/w/home")[1]
        rows = re.findall(r"<tr>(.*?)</tr>", re.search(
            r"<caption>Bookmarks</caption>(.*?)</table>", page, re.S)[1], re.S)[1:]
        lost, = (row for row in rows if f"/p/{self.public(5)}\"" in row)
        other, = (row for row in rows if f"/p/{self.public(6)}\"" in row)
        self.assertIn("Lost a job", lost)
        self.assertIn("2026-02-10", lost)
        self.assertIn("Nothing public changed", other)
        self.assertIn("2026-01-31 to 2027-01-01", page)
        self.assertNotIn("refus", page.lower())

    def test_before_any_advance_no_change_is_claimed(self):
        self.saves.set_bookmark("home", 5, True)
        self.serve()
        page = self.get("/w/home")[1]
        self.assertNotIn("Nothing public changed", page)
        self.assertIn("Nothing public has happened since the world began", page)

    def test_the_overview_lists_recent_events_in_the_region(self):
        self.prepared((7, "job_loss", 300), (8, "refusal", 301))
        self.serve()
        page = self.get("/w/home")[1]
        recent = page[page.index("Recent public events"):]
        self.assertIn("Lost a job", recent)
        self.assertIn(f'href="/w/home/p/{self.public(7)}"', recent)
        self.assertNotIn(f'href="/w/home/p/{self.public(8)}"', recent)

    def test_a_step_down_reads_the_same_on_a_page_a_bookmark_and_in_the_news(self):
        store = open_save(self.directory / "home.save")
        person, started, place, work = store.conn.execute(
            "SELECT npc_id, started, workplace_id, occupation FROM job WHERE ended IS NULL"
            " AND grade = 2 ORDER BY 1 LIMIT 1").fetchone()
        other, name = store.conn.execute(
            "SELECT id, name FROM workplace WHERE id != ? ORDER BY id LIMIT 1", (place,)).fetchone()
        when = 40 * DAY
        store.conn.execute("UPDATE job SET ended = ?, why = 1 WHERE npc_id = ? AND started = ?",
                           (when, person, started))
        store.conn.execute("INSERT INTO job VALUES (?, ?, ?, NULL, ?, 1, NULL, NULL, NULL, NULL)",
                           (person, when, other, work))
        store.close()
        self.prepared((person, "left_job", 40), (person, "hiring", 40), start=30)
        self.saves.set_bookmark("home", person, True)
        self.serve()
        words = f"Stepped down to an experienced post at {name}"
        overview, page = self.get("/w/home")[1], self.get(f"/w/home/p/{self.public(person)}")[1]
        self.assertEqual(overview.count(words), 2)  # beside the bookmark, and in recent events
        self.assertIn(words, page)
        self.assertIn("Left job", overview)

    def test_a_profile_says_female_or_male_and_no_other_page_does(self):
        store = open_save(self.directory / "home.save")
        people = [store.conn.execute("SELECT id FROM npc WHERE sex = ? ORDER BY id LIMIT 1",
                                     (sex,)).fetchone()[0] for sex in "fm"]
        store.close()
        self.serve()
        for person, word in zip(people, ("Female", "Male")):
            page = self.get(f"/w/home/p/{self.public(person)}")[1]
            self.assertRegex(page, "<dt>Age</dt><dd>[^<]*</dd></div>"
                                   f"<div><dt>Gender</dt><dd>{word}</dd></div>")
        for path in ("/w/home", "/w/home/people"):
            status, page = self.get(path)
            self.assertEqual(status, 200)
            self.assertNotRegex(page, "Gender|Female|Male")

    def test_a_new_post_at_the_same_workplace_is_one_line_with_no_reason(self):
        store = open_save(self.directory / "home.save")
        person, started, place, name = store.conn.execute(
            "SELECT j.npc_id, j.started, j.workplace_id, w.name FROM job j JOIN workplace w"
            " ON w.id = j.workplace_id WHERE j.ended IS NULL AND j.occupation = 34"
            " AND j.grade = 0 AND NOT EXISTS (SELECT 1 FROM job o WHERE o.npc_id = j.npc_id"
            " AND o.workplace_id = j.workplace_id AND o.ended IS NOT NULL) ORDER BY 1 LIMIT 1").fetchone()
        when = 40 * DAY
        store.conn.execute("UPDATE job SET ended = ?, why = 1 WHERE npc_id = ? AND started = ?",
                           (when, person, started))
        store.conn.execute("INSERT INTO job VALUES (?, ?, ?, NULL, 34, 2, NULL, NULL, NULL, NULL)",
                           (person, when, place))
        store.close()
        self.prepared((person, "left_job", 40), (person, "hiring", 40), start=30)
        self.saves.set_bookmark("home", person, True)
        self.serve()
        words = f"Moved to a senior post at {name}"
        overview, page = self.get("/w/home")[1], self.get(f"/w/home/p/{self.public(person)}")[1]
        self.assertEqual(overview.count(words), 2)  # beside the bookmark, and in recent events
        self.assertNotIn("Reason unknown", overview)
        self.assertEqual(page.count(words), 2)  # the latest event, and the life
        self.assertNotIn("Left job: " + name, page.split("Adulthood")[0])

    def test_births_and_deaths_say_not_built_yet(self):
        self.serve()
        page = self.get("/w/home")[1]
        self.assertIn("births since the start: Not built yet", page)
        self.assertIn("deaths: Not built yet", page)

    def test_a_person_page_opens_with_a_summary_then_the_newest_stage_of_life(self):
        store = open_save(self.directory / "home.save")
        person, = store.conn.execute("SELECT npc_id FROM job WHERE ended IS NULL AND started <"
                                     " -9000000 ORDER BY npc_id LIMIT 1").fetchone()
        store.close()
        self.serve()
        page = self.get(f"/w/home/p/{self.public(person)}")[1]
        order = [page.index(mark) for mark in ('class="summary"', "<caption>Family</caption>",
                                               "Life so far", "Childhood")]
        self.assertEqual(order, sorted(order))
        dates = re.findall(r"<time>([\d-]+)</time>", page[page.index("Life so far"):])
        self.assertGreater(len(dates), 2)
        self.assertEqual(dates, sorted(dates, reverse=True))
        self.assertIn("Born", page)
        self.assertIn("Started high school", page)
        self.assertRegex(page, "Graduated high school|Dropped out of high school")

    def test_school_and_study_read_in_plain_words(self):
        from origin.web.pages import happened
        for kind, detail, words in (
                ("high_school_start", None, "Started high school"),
                ("school_finish", None, "Graduated high school"),
                ("school_leave", None, "Dropped out of high school"),
                ("training_start", "college: nursing", "Started college: nursing"),
                ("training_finish", "college: nursing", "Graduated from college: nursing"),
                ("training_finish", "trade school: baking", "Finished trade school: baking"),
                ("training_start", "a training program: farming",
                 "Started a training program: farming"),
                ("training_leave", "college: law", "Dropped out of college: law")):
            self.assertEqual(happened("w", {"kind": kind, "detail": detail, "people": []}),
                             f"<strong>{words}</strong>")

    def test_a_child_grows_up_on_their_page(self):
        path = self.directory / "home.save"
        store = open_save(path)
        child, = store.conn.execute(
            "SELECT id FROM npc WHERE death_time IS NULL AND birth_time BETWEEN ? AND ? LIMIT 1",
            (-5 * 365 * DAY, -4 * 365 * DAY)).fetchone()
        parent, = store.conn.execute("SELECT from_id FROM family_edge WHERE to_id = ? AND"
                                     " kind != 'partner' LIMIT 1", (child,)).fetchone()
        store.close()
        self.serve()
        self.assertIn("Not yet at school", self.get(f"/w/home/p/{self.public(parent)}")[1])
        store = open_save(path)
        advance(store, default_config(), 3 * 365 * DAY)
        store.close()
        page = self.get(f"/w/home/p/{self.public(child)}")[1]
        self.assertIn("Started school", page)
        self.assertIn("At school", page)
        self.assertNotIn("not built yet", page)

    def test_the_overview_says_what_is_built_now(self):
        self.serve()
        page = self.get("/w/home")[1]
        for words in ("Children go to school", "stop working and retire", "births, deaths",
                      "Workplaces add posts, cut them, close and open"):
            self.assertIn(words, page)

    def test_a_world_from_the_first_step_is_refused_with_a_reason_and_left_alone(self):
        path = self.directory / "home.save"
        store = open_save(path)
        store.conn.execute("UPDATE world_policy SET rules_version = 3")
        store.close()
        before = path.read_bytes()
        self.serve()
        self.assertIn("Made before school and retiring were built", self.get("/worlds")[1])
        status, page = self.get("/w/home")
        self.assertEqual(status, 400)
        for words in ("made before school, training", "new test world", "was not changed"):
            self.assertIn(words, page)
        self.assertEqual(path.read_bytes(), before)

    def test_a_world_from_part_one_is_refused_with_a_reason_and_left_alone(self):
        path = self.directory / "home.save"
        store = open_save(path)
        store.conn.execute("UPDATE world_policy SET rules_version = 4")
        store.close()
        before = path.read_bytes()
        self.serve()
        self.assertIn("Made before jobs were lost and created", self.get("/worlds")[1])
        status, page = self.get("/w/home")
        self.assertEqual(status, 400)
        for words in ("before workplaces could grow", "new test world", "was not changed"):
            self.assertIn(words, page)
        self.assertEqual(path.read_bytes(), before)

    def test_a_world_from_part_two_is_refused_with_a_reason_and_left_alone(self):
        path = self.directory / "home.save"
        store = open_save(path)
        store.conn.execute("UPDATE world_policy SET rules_version = 6")
        store.close()
        before = path.read_bytes()
        self.serve()
        self.assertIn("Made before high school and promotions were built", self.get("/worlds")[1])
        status, page = self.get("/w/home")
        self.assertEqual(status, 400)
        for words in ("before high school and promotions", "new test world", "was not changed"):
            self.assertIn(words, page)
        self.assertEqual(path.read_bytes(), before)

    def test_a_world_with_dropouts_in_college_is_refused_with_a_reason_and_left_alone(self):
        path = self.directory / "home.save"
        store = open_save(path)
        store.conn.execute("UPDATE world_policy SET rules_version = 7")
        store.close()
        before = path.read_bytes()
        self.serve()
        self.assertIn("Made when college was open to", self.get("/worlds")[1])
        status, page = self.get("/w/home")
        self.assertEqual(status, 400)
        for words in ("could go to college", "new test world", "was not changed"):
            self.assertIn(words, page)
        self.assertEqual(path.read_bytes(), before)

    def test_a_birth_names_the_child_once_on_the_page_of_a_parent(self):
        store = open_save(self.directory / "home.save")
        parent, = store.conn.execute("SELECT npc_id FROM event_participant WHERE role = 'parent'"
                                     " LIMIT 1").fetchone()
        store.close()
        self.serve()
        page = self.get(f"/w/home/p/{self.public(parent)}")[1]
        self.assertIn("Child born", page)
        self.assertNotIn("(child ", page)

    def test_viewing_and_bookmarking_never_change_the_world(self):
        self.prepared((5, "job_loss", 40))
        before = self.digest()
        self.serve()
        mark = self.form(f"/w/home/p/{self.public(5)}", "/w/home/bookmark")
        self.assertEqual(self.request("POST", "/w/home/bookmark", mark)[0], 303)
        for path in ("/", "/w/home", "/w/home?as_of=2026-02-01", f"/w/home/p/{self.public(5)}"):
            self.assertEqual(self.get(path)[0], 200)
        self.assertEqual(self.digest(), before)

    def test_a_world_from_before_working_lives_says_so_and_suggests_a_new_one(self):
        store = open_save(self.directory / "home.save")
        store.conn.execute("UPDATE world_policy SET rules_version = 2")
        for table in ("vacancy", "job", "worker", "post", "workplace"):
            store.conn.execute("PRAGMA foreign_keys = OFF")
            store.conn.execute(f"DELETE FROM {table}")
        store.close()
        before = (self.directory / "home.save").read_bytes()
        self.serve()
        for path in ("/w/home", f"/w/home/p/{self.public(5)}"):
            status, page = self.get(path)
            self.assertEqual(status, 400)
            self.assertIn("before working lives existed", page)
            self.assertIn("new test world", page)
        self.assertIn("before working lives existed", self.get("/worlds")[1])
        self.assertEqual((self.directory / "home.save").read_bytes(), before)

    def test_the_list_of_worlds_adds_no_note_to_a_current_one(self):
        self.serve()
        self.assertNotIn("before working lives existed", self.get("/worlds")[1])
        self.assertNotIn("before working lives existed", self.get("/w/home")[1])

    # Portraits

    def test_portraits_are_on_person_pages_family_lists_bookmarks_and_search(self):
        store = open_save(self.directory / "home.save")
        child, = store.conn.execute("SELECT to_id FROM family_edge LIMIT 1").fetchone()
        store.close()
        self.saves.set_bookmark("home", child, True)
        self.serve()
        face = r'<img class="face" src="data:image/png;base64,[^"]+" alt="{}" width="{}" height="{}">'
        listed = face.format("", 64, 64)
        page = self.get(f"/w/home/p/{self.public(child)}")[1]
        name = re.search("<h1>(.*?)</h1>", page)[1]
        self.assertRegex(page, face.format(f"Portrait of {name}", 128, 128))
        family = re.search("<caption>Family.*?</table>", page, re.S)[0]
        self.assertEqual(len(re.findall(listed, family)), family.count("<tr>") - 1)
        self.assertGreater(family.count("<tr>"), 1)
        for path, caption in (("/w/home", "Bookmarks"), ("/w/home/people?q=a", "Results")):
            table = re.search(f"<caption>{caption}.*?</table>", self.get(path)[1], re.S)[0]
            self.assertEqual(len(re.findall(listed, table)), table.count("<tr>") - 1, path)

    def test_a_portrait_shows_the_age_of_the_date_viewed(self):
        store = open_save(self.directory / "home.save")
        person, = store.conn.execute("SELECT id FROM npc WHERE birth_time < ? LIMIT 1",
                                     (-60 * 365 * DAY,)).fetchone()
        store.close()
        self.serve()
        now, young = (re.search('src="(data:[^"]+)" alt="Portrait', self.get(
            f"/w/home/p/{self.public(person)}{past}")[1])[1] for past in ("", "?as_of=1980-01-01"))
        self.assertNotEqual(now, young)

    def test_accents_and_apostrophes_are_shown_and_need_not_be_typed(self):
        store = open_save(self.directory / "home.save")
        store.conn.execute("UPDATE person_name SET given = 'Renée', family = 'Colón' WHERE npc_id = 5")
        store.conn.execute("UPDATE person_name SET family = 'O''Brien' WHERE npc_id = 6")
        given, = store.conn.execute("SELECT given FROM person_name WHERE npc_id = 6").fetchone()
        store.close()
        self.saves.set_bookmark("home", 5, True)
        self.saves.set_bookmark("home", 6, True)
        self.serve(developer=True)
        for typed in ("Renee", "Renée", "Colon", "colón", "renee  colon", "RENÉE COLÓN"):
            page = self.get("/w/home/people?" + urllib.parse.urlencode({"q": typed}))[1]
            self.assertIn(">Renée Colón</a>", page, typed)
        for typed in ("OBrien", "O'Brien", "o’brien", f"{given} obrien"):
            page = self.get("/w/home/people?" + urllib.parse.urlencode({"q": typed}))[1]
            self.assertIn(f">{given} O&#x27;Brien</a>", page, typed)
        for path in ("/w/home", f"/w/home/p/{self.public(5)}"):
            self.assertIn("Renée Colón", self.get(path)[1])
        self.assertIn("<h1>Renée Colón</h1>", self.get(f"/w/home/p/{self.public(5)}")[1])
        self.assertNotIn("\\u00", self.get(f"/w/home/dev/p/{self.public(5)}")[1])

    # Title, menu and settings

    def test_the_title_leads_to_the_menu(self):
        self.serve()
        page = self.get("/")[1]
        self.assertRegex(page, r"<h1[^>]*>.*First Century.*Before Origin.*</h1>")
        self.assertIn("PROTOTYPE", page)
        self.assertRegex(page, r'<a [^>]*href="/menu"[^>]* autofocus>')
        menu = self.get("/menu")[1]
        for label in ("Continue", "New World", "Load World", "Settings", "Quit"):
            self.assertRegex(menu, rf"<(a|button)[^>]*>{label}</(a|button)>")
        self.assertEqual(menu.count(" autofocus"), 1)

    def test_continue_opens_the_world_last_looked_at(self):
        shutil.copyfile(self.directory / "home.save", self.directory / "other.save")
        self.serve()
        for name in ("home", "other", "home"):
            self.get(f"/w/{name}")
            self.assertIn(f'href="/w/{name}" autofocus>Continue<', self.get("/menu")[1])

    def test_continue_passes_over_a_world_that_cannot_be_opened(self):
        self.serve()
        (self.directory / "broken.save").write_bytes(b"not a world")
        self.assertIn('href="/w/home" autofocus>Continue<', self.get("/menu")[1])
        (self.directory / "home.save").unlink()
        menu = self.get("/menu")[1]
        self.assertRegex(menu, r'<span[^>]*aria-disabled="true"[^>]*>Continue</span>')
        self.assertIn('href="/new" autofocus>', menu)

    def test_settings_are_kept_and_shown_on_every_page(self):
        self.serve()
        fields = self.form("/settings", "/settings") | {"theme": "dark", "text": "large"}
        self.assertEqual(self.request("POST", "/settings", fields)[0], 303)
        for path in ("/", "/menu", "/settings", "/w/home", "/w/nowhere"):
            self.assertIn('<html lang="en" data-theme="dark" data-text="large">',
                          self.get(path)[1], path)
        self.assertRegex(self.get("/settings")[1], r'value="dark" checked')
        self.assertEqual(self.request("POST", "/settings", fields | {"theme": '"><b>'})[0], 400)
        self.assertEqual(self.request("POST", "/settings", fields | {"token": ""})[0], 403)

    def test_a_broken_settings_file_stops_nothing(self):
        self.serve()
        for text in ("{", "[]", '{"theme": ["x"], "text": 5, "last": {}}', '{"last": "../x"}'):
            (self.directory / "settings.json").write_text(text, "utf-8")
            for path in ("/", "/menu", "/settings", "/w/home"):
                self.assertEqual(self.get(path)[0], 200, text)

    def test_quit_stops_the_program_after_answering(self):
        server = make_server(self.directory, port=0)
        self.server, self.host = server, f"127.0.0.1:{server.server_address[1]}"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.assertEqual(self.request("GET", "/quit")[0], 404)
        self.assertEqual(self.request("POST", "/quit", {"token": "wrong"})[0], 403)
        self.assertTrue(thread.is_alive())
        status, body, _ = self.request("POST", "/quit", self.form("/menu", "/quit"))
        self.assertEqual(status, 200)
        self.assertIn("You can close this window", body)
        time.sleep(0.3)  # the browser now asks for what the goodbye page looks like
        self.assertEqual(self.get("/style.css")[0], 200)
        thread.join(10)
        self.assertFalse(thread.is_alive())

    # Town scenes

    def test_a_towns_scene_heads_the_pages_about_that_town(self):
        self.serve()
        overview = self.get("/w/home")[1]
        shown = {"Millbrook": "millbrook", "Fairmont": "oakridge", "Oakridge": "fairmont"}
        for town, picture in shown.items():
            scene = f"/art/{picture}-day.webp"
            self.assertIn(scene, overview)
            self.assertIn(scene, self.get(f"/w/home/people?settlement={town}")[1])
            self.assertIn(scene, self.get(f"/w/home/notices?settlement={town}")[1])
        self.assertNotIn("/art/", self.get("/w/home/people")[1])
        page = self.get(f"/w/home/p/{self.public(5)}")[1]
        town = re.search("<dt>Settlement</dt><dd>(.*?)</dd>", page)[1]
        self.assertIn(f"/art/{shown[town]}-day.webp", page)

    def test_an_older_world_keeps_the_pictures_it_was_made_with(self):
        """Also one that has the towns the new way round and was made before the pictures changed."""
        for preset in (14, 15, None):
            self.assertEqual(pages.scenes(preset)["Oakridge"], ("oakridge-day", "oakridge-night"))
            self.assertEqual(pages.scenes(preset)["Fairmont"], ("fairmont-day", "fairmont-night"))
        store = open_save(self.directory / "home.save")
        with store.transaction():
            store.conn.execute("UPDATE world_policy SET preset_version = 15")
        store.close()
        self.serve()
        for town, other in (("Fairmont", "oakridge"), ("Oakridge", "fairmont")):
            for page in (f"/w/home/people?settlement={town}", f"/w/home/notices?settlement={town}"):
                body = self.get(page)[1]
                self.assertIn(f"/art/{town.lower()}-day.webp", body)
                self.assertNotIn(f"/art/{other}-day.webp", body)
        overview = self.get("/w/home")[1]
        self.assertLess(overview.index("oakridge-day.webp"), overview.index("<span>Oakridge"))
        self.assertLess(overview.index("fairmont-day.webp"), overview.index("<span>Fairmont"))
        self.assertLess(overview.index("oakridge-day.webp"), overview.index("fairmont-day.webp"))

    def test_no_scene_claims_where_someone_lived_or_an_unknown_town(self):
        self.serve()
        for path in (f"/w/home/p/{self.public(5)}?as_of=2020-01-01", "/w/home/people?settlement=Harbour",
                     "/w/home?as_of=2020-01-01"):
            self.assertNotIn("/art/", self.get(path)[1], path)

    def test_only_the_games_own_pictures_are_served(self):
        self.serve()
        for name in ("title", "millbrook-day", "fairmont-day", "fairmont-night", "oakridge-day",
                     "oakridge-night"):
            conn = http.client.HTTPConnection(*self.server.server_address, timeout=60)
            self.addCleanup(conn.close)
            conn.request("GET", f"/art/{name}.webp", headers={"Host": self.host})
            reply = conn.getresponse()
            self.assertEqual((reply.status, reply.getheader("Content-Type"), reply.read()[8:12]),
                             (200, "image/webp", b"WEBP"), name)
        for path in ("/art/../server.py", "/art/..%2fserver.py", "/art/parts.txt", "/art/"):
            self.assertEqual(self.get(path)[0], 404, path)

    def test_nothing_from_elsewhere_and_no_script_may_load(self):
        self.serve()
        policy = self.request("GET", "/")[2]["Content-Security-Policy"]
        self.assertEqual(policy, "default-src 'none'; style-src 'self'; img-src 'self' data:; "
                                 "form-action 'self'")
