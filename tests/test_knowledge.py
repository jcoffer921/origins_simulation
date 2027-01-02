"""The well-informed neighbour: what may be read, and every way it might leak."""
import json
from unittest import mock

from origin.engine.clock import DAY
from origin.knowledge import developer, player
from origin.store.db import create_save
from origin.store.digest import world_digest
from origin.store.people import add_household, add_region, insert_person
from origin.store.events import character_history, record_event
from tests.helpers import Inside, StoreCase, build_world, same_numbers

NOW = 1000 * DAY


# How each kind records whom it is about, when that is not simply its "subject".
ROLE = {"birth": "born", "death": "died", "partnership": "partner", "partnership_end": "partner",
        "restoration": "restored", "migration": "migrant", "adoption": "adopted",
        "carer_change": "adopted"}


class Knowledge(StoreCase):
    def setUp(self):
        super().setUp()
        self.store = self.track(create_save(self.directory / "w.save", seed=2, cap=20,
                                            scheduling="event"))
        self.ids, _, _ = build_world(self.store, 3, birth_time=-30 * 365 * DAY)
        for number, npc_id in enumerate(self.ids):
            self.store.conn.execute("INSERT INTO person_name VALUES (?, ?, ?, 'Yarrow')",
                                    (npc_id, -30 * 365 * DAY, ["Ansa", "Brisa", "Calla"][number]))
        self.store.sim_time = NOW
        self.store.conn.execute("UPDATE process SET next_due = next_due + ?", (NOW,))
        self.a, self.b, self.c = self.ids

    def event(self, kind, day, who=None, payload=None, cause=None):
        return record_event(self.store, sim_time=day * DAY, kind=kind, payload=payload or {},
                            participants=[(who or self.a, ROLE.get(kind, "subject"))],
                            cause_event_id=cause)

    def publish(self, event_id, day):
        self.store.conn.execute("INSERT INTO disclosure VALUES (?, 'event', ?, NULL)",
                                (event_id, day * DAY))

    def view(self, at=NOW):
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        return Inside(player.PlayerView(conn, as_of=at))

    def kinds(self, view, npc_id=None):
        return [item["kind"] for item in view.timeline(npc_id or self.a)]

    def everything(self, view):
        """Every response the player view can give, as one string."""
        return json.dumps([view.overview(), view.people(), view.recent(),
                           view.since_last_advance(self.ids),
                           [view.profile(i) for i in self.ids],
                           [view.timeline(i) for i in self.ids]])

    def test_private_and_unlisted_events_change_no_response(self):
        before = self.everything(self.view())
        for kind in ("friendship", "quarrel", "conception", "job_application", "job_rejection",
                     "trait_change", "level_change", "milestone", "placeholder_chance",
                     "something_new"):
            self.event(kind, 10, payload={"secret": "zzz"})
        self.assertEqual(self.everything(self.view()), before)

    def test_a_private_cause_reads_as_unknown(self):
        offer = self.event("job_offer", 5)
        self.event("job_loss", 10, cause=offer)
        self.event("job_loss", 20, who=self.b)
        hidden = self.view().timeline(self.a)[-1]
        nothing = self.view().timeline(self.b)[-1]
        self.assertEqual(hidden["reason"], "Reason unknown")
        self.assertEqual(hidden["reason"], nothing["reason"])
        self.assertIsNone(hidden["cause"])

    def test_a_public_cause_is_linked_without_exposing_ids(self):
        closure = self.event("job_loss", 5, who=self.b)
        self.event("move", 10, cause=closure)
        item = self.view().timeline(self.a)[-1]
        self.assertEqual(item["cause"], self.view().timeline(self.b)[-1]["key"])
        self.assertNotIn("event_id", json.dumps(item))
        self.assertNotIsInstance(item["key"], int)

    def test_partnership_never_gives_a_reason_and_adoption_only_a_death(self):
        move = self.event("move", 2, who=self.b)
        self.event("partnership", 3, cause=move)
        self.event("adoption", 4, cause=move)
        died = self.event("death", 5, who=self.c)
        death = self.view().timeline(self.c)[-1]
        self.event("carer_change", 6, cause=died)
        items = {i["kind"]: i for i in self.view().timeline(self.a)}
        self.assertIsNone(items["partnership"]["reason"])
        self.assertEqual(items["adoption"]["reason"], "Reason unknown")
        self.assertEqual(items["carer_change"]["cause"], death["key"])

    def test_illness_appears_from_the_day_it_stops_work_and_hides_its_onset(self):
        illness = self.event("illness", 100, payload={"name": "lung fever", "onset": 100 * DAY})
        self.publish(illness, 300)
        self.assertNotIn("illness", self.kinds(self.view(200 * DAY)))
        item = self.view().timeline(self.a)[-1]
        self.assertEqual((item["kind"], item["date"], item["detail"]),
                         ("illness", "2026-10-28", "lung fever"))
        self.assertNotIn("2026-04-11", json.dumps(self.view().timeline(self.a)))

    def test_death_shows_a_broad_cause_and_names_only_a_public_illness(self):
        illness = self.event("illness", 100, payload={"name": "lung fever"})
        self.event("death", 200, payload={"cause": "illness", "reversible": True}, cause=illness)
        item = self.view().timeline(self.a)[-1]
        self.assertEqual(item["reason"], "Cause: illness")
        self.assertNotIn("lung fever", self.everything(self.view()))
        self.assertNotIn("reversible", self.everything(self.view()))
        self.publish(illness, 150)
        self.assertEqual(self.view().timeline(self.a)[-1]["reason"],
                         "Cause: illness (lung fever)")

    def test_an_unrecognised_death_cause_is_unknown(self):
        self.event("death", 200, payload={"cause": "poisoned by a rival"})
        self.assertEqual(self.view().timeline(self.a)[-1]["reason"], "Cause: unknown")

    def test_an_earlier_date_shows_nothing_later(self):
        self.event("hiring", 500)
        early = self.view(100 * DAY)
        self.assertNotIn("hiring", self.kinds(early))
        self.assertEqual(early.profile(self.a)["household"], "Not recorded for past dates")

    def test_a_birth_shows_parents_and_not_the_pregnancy(self):
        record_event(self.store, sim_time=10 * DAY, kind="birth", payload={"pregnancy": 9},
                     participants=[(self.a, "born"), (self.b, "gestating"),
                                   (self.c, "other_parent")])
        self.store.conn.execute("INSERT INTO family_edge VALUES (?, ?, 'biological', ?)",
                                (self.b, self.a, 10 * DAY))
        self.store.conn.execute("INSERT INTO family_edge VALUES (?, ?, 'adoptive', ?)",
                                (self.c, self.a, 20 * DAY))
        item = self.view().timeline(self.a)[-1]
        self.assertEqual([p["role"] for p in item["people"]], ["child", "parent", "parent"])
        text = self.everything(self.view())
        for word in ("pregnancy", "gestating", "other_parent"):
            self.assertNotIn(word, text)
        relations = {(r["id"], r["relation"]) for r in self.view().profile(self.a)["relatives"]}
        self.assertEqual(relations, {(self.b, "biological parent"), (self.c, "adoptive parent")})

    def test_profiles_hold_only_public_fields(self):
        profile = self.view().profile(self.a)
        self.assertEqual(set(profile), {"id", "name", "age", "alive", "settlement", "household",
                                        "relatives", "school", "job", "look", "gender", "together"})
        self.assertEqual(profile["job"], "Not yet modelled")

    def test_someone_not_yet_born_is_the_same_as_nobody(self):
        early = self.view(-40 * 365 * DAY)
        self.assertIsNone(early.profile(self.a))
        self.assertIsNone(early.profile(999))
        self.assertEqual(early.people()["people"], [])

    def test_search_uses_names_and_paginates(self):
        found = self.view().people(query="bri")
        self.assertEqual([p["id"] for p in found["people"]], [self.b])
        first = self.view().people(limit=2)
        rest = self.view().people(after=first["next"], limit=2)
        self.assertEqual([p["id"] for p in first["people"] + rest["people"]], self.ids)
        self.assertIsNone(rest["next"])

    def test_reading_either_view_changes_nothing(self):
        before = world_digest(self.store)
        self.everything(self.view())
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        developer.profile(conn, self.a)
        developer.overview(conn)
        self.assertEqual(world_digest(self.store), before)
        with self.assertRaises(Exception):
            conn.execute("UPDATE world SET sim_time = 0")

    def test_developer_sees_what_the_player_cannot(self):
        self.event("placeholder_chance", 10)
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        profile = developer.profile(conn, self.a)
        self.assertIn("placeholder_chance", [e["kind"] for e in profile["events"]])
        self.assertEqual(len(profile["timers"]), 2)
        self.assertEqual(len(profile["traits"]), 3)

    def test_placeholders_are_never_character_history(self):
        self.event("placeholder_initiative", 10)
        self.event("level_change", 11)
        self.event("hiring", 12)
        self.assertEqual([row[2] for row in character_history(self.store.conn, self.a)],
                         ["birth", "hiring"])

    def test_people_can_be_filtered_by_age_group(self):
        self.store.conn.execute("UPDATE npc SET birth_time = ? WHERE id = ?",
                                (-8 * 366 * DAY, self.b))
        children = self.view().people(ages="child")
        self.assertEqual([p["id"] for p in children["people"]], [self.b])
        adults = self.view().people(ages="adult")
        self.assertEqual([p["id"] for p in adults["people"]], [self.a, self.c])

    def test_developer_overview_reports_size_and_failed_checks(self):
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        found = developer.overview(conn)
        self.assertGreater(found["save_bytes"], 0)
        self.assertEqual(found["failed_checks"], [])
        self.store.conn.execute("UPDATE world SET living = living + 1")
        later = player.open_read(self.store.path)
        self.addCleanup(later.close)
        self.assertIn("living count differs from the living people",
                      developer.overview(later)["failed_checks"])

    def test_hidden_events_never_change_a_public_identifier(self):
        """Two worlds with the same public history; one also has private events."""
        def keys(name, private):
            store = self.track(create_save(self.directory / name, seed=2, cap=20,
                                           scheduling="event"))
            same_numbers(store)
            (a, b, c), _, _ = build_world(store, 3, birth_time=-30 * 365 * DAY)
            store.sim_time = NOW
            for kind, day in (("job_loss", 5), ("move", 10), ("job_loss", 5)):
                for number in range(private):
                    record_event(store, sim_time=day * DAY, kind="conception", payload={},
                                 participants=[(a, "subject")])
                record_event(store, sim_time=day * DAY, kind=kind, payload={},
                             participants=[(a, "subject")])
            conn = player.open_read(store.path)
            self.addCleanup(conn.close)
            view = player.PlayerView(conn)
            return [(item["kind"], item["key"]) for item in view.timeline(a)]

        plain, busy = keys("plain.save", 0), keys("busy.save", 3)
        self.assertEqual(plain, busy)
        self.assertEqual(len({key for _, key in plain}), len(plain))  # twins stay distinct

    def test_a_cause_made_public_later_than_its_effect_is_not_used(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        self.event("job_loss", 100, cause=illness)
        self.publish(illness, 300)
        change = next(i for i in self.view().timeline(self.a) if i["kind"] == "job_loss")
        self.assertEqual((change["reason"], change["cause"]), ("Reason unknown", None))

    def test_an_illness_published_after_the_death_is_not_named(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        self.event("death", 100, payload={"cause": "illness"}, cause=illness)
        self.publish(illness, 300)
        death = next(i for i in self.view().timeline(self.a) if i["kind"] == "death")
        self.assertEqual((death["reason"], death["cause"]), ("Cause: illness", None))

    def test_developer_overview_counts_timer_firings_from_the_counters(self):
        self.store.conn.execute("UPDATE process SET occurrence = 4 WHERE kind = 'chance'")
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        self.assertEqual(developer.overview(conn)["timers"], [
            {"kind": "chance", "fired": 9, "running": 3},
            {"kind": "initiative", "fired": 0, "running": 3}])

    def link_public(self, effect, cause, day):
        self.store.conn.execute("INSERT INTO disclosure VALUES (?, ?, ?, NULL)",
                                (effect, f"cause:{cause}", day * DAY))

    def item(self, kind, day):
        return next(i for i in self.view(day * DAY).timeline(self.a) if i["kind"] == kind)

    def test_a_private_cause_appears_once_it_and_the_connection_are_public(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("job_loss", 100, cause=illness)
        self.publish(illness, 300)
        self.link_public(change, illness, 300)
        for day in (100, 299):
            self.assertEqual((self.item("job_loss", day)["reason"],
                              self.item("job_loss", day)["cause"]), ("Reason unknown", None))
            self.assertNotIn("lung fever", self.everything(self.view(day * DAY)))
        for day in (300, 900):
            self.assertEqual(self.item("job_loss", day)["cause"],
                             self.item("illness", day)["key"])
            self.assertIsNone(self.item("job_loss", day)["reason"])

    def test_the_connection_waits_for_its_own_publication(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("job_loss", 100, cause=illness)
        self.publish(illness, 300)
        self.link_public(change, illness, 400)
        self.assertEqual(self.item("job_loss", 399)["reason"], "Reason unknown")
        self.assertEqual(self.item("job_loss", 400)["cause"], self.item("illness", 400)["key"])

    def test_a_public_connection_never_reveals_a_private_cause(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("job_loss", 100, cause=illness)
        self.link_public(change, illness, 100)
        before = self.everything(self.view())
        self.assertEqual(self.item("job_loss", 900)["reason"], "Reason unknown")
        self.assertNotIn("lung fever", before)

    def test_publishing_an_older_private_event_changes_no_existing_key(self):
        """The older twin is recorded first, private, and published after the newer one,
        with the same public date, so the two look identical on the page."""
        older = self.event("illness", 40, payload={"name": "lung fever"})
        newer = self.event("illness", 60, payload={"name": "lung fever"})
        self.event("hiring", 310)
        self.publish(newer, 300)
        before = {i["key"]: i["kind"] for i in self.view().timeline(self.a)}
        self.publish(older, 300)
        after = {i["key"]: i["kind"] for i in self.view().timeline(self.a)}
        self.assertEqual(len(after), len(before) + 1)
        self.assertEqual({key: after.get(key) for key in before}, before)

    def test_publishing_leaves_the_link_to_an_existing_twin_alone(self):
        older = self.event("illness", 40, payload={"name": "lung fever"})
        newer = self.event("illness", 60, payload={"name": "lung fever"})
        self.publish(newer, 300)
        self.event("hiring", 310, cause=newer)
        before = self.item("hiring", 900)["cause"]
        self.publish(older, 300)
        self.assertEqual(self.item("hiring", 900)["cause"], before)

    def test_returning_to_an_earlier_date_conceals_what_was_disclosed_since(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("hiring", 100, cause=illness)
        early = self.everything(self.view(200 * DAY))
        self.publish(illness, 300)
        self.link_public(change, illness, 300)
        self.event("death", 400, payload={"cause": "illness"}, cause=illness)
        self.store.conn.execute("UPDATE npc SET death_time = ? WHERE id = ?", (400 * DAY, self.a))
        self.store.conn.execute("INSERT INTO person_name VALUES (?, ?, 'Zora', 'Newname')",
                                (self.a, 350 * DAY))
        self.assertIn("lung fever", self.everything(self.view(900 * DAY)))
        self.assertEqual(self.everything(self.view(200 * DAY)), early)

    def test_a_past_date_does_not_show_where_someone_moved_later(self):
        early = self.everything(self.view(200 * DAY))
        self.assertNotIn("Test region", early)
        self.assertIn("Test region", self.everything(self.view()))
        self.store.conn.execute("INSERT INTO region (name) VALUES ('Elsewhere')")
        self.store.conn.execute("UPDATE npc SET region_id = last_insert_rowid() WHERE id = ?",
                                (self.a,))
        self.assertEqual(self.everything(self.view(200 * DAY)), early)
        self.assertEqual(self.view(200 * DAY).people(settlement="Elsewhere")["people"], [])

    # What the overview says has happened

    def advanced(self, *runs):
        """Runs of (from day, target day, cancelled), as the command service records them."""
        for number, (start, target, cancelled) in enumerate(runs):
            result = {"from": start * DAY, "target": target * DAY}
            self.store.conn.execute("INSERT INTO command_record VALUES (?, 'x', ?)", (
                f"run{number}", json.dumps(result | ({"cancelled": 1} if cancelled else {}))))

    def changed(self, npc_id=None, at=NOW):
        found = self.view(at).since_last_advance([npc_id or self.a])
        return found and [(item["kind"], item["date"]) for item in found[npc_id or self.a]]

    def test_changes_are_those_after_the_last_advance_began(self):
        self.event("job_loss", 899)
        self.event("job_loss", 900)  # the moment the last run began: the one before did this
        self.event("hiring", 901)
        self.event("hiring", 950, who=self.b)
        self.advanced((800, 900, False), (900, 1000, False))
        self.assertEqual(self.changed(), [("hiring", "2028-06-20")])
        self.assertEqual(self.changed(self.c), [])

    def test_a_resumed_run_counts_from_where_it_was_first_begun(self):
        self.event("hiring", 850)
        self.advanced((800, 1000, False), (900, 1000, False))
        self.assertEqual([kind for kind, _ in self.changed()], ["hiring"])

    def test_a_cancelled_run_still_counts_for_the_time_it_covered(self):
        self.event("hiring", 850)
        self.advanced((800, 3000, True))
        self.store.conn.execute("INSERT INTO command_record VALUES ('cancel', 'x', '{}')")
        self.assertEqual([kind for kind, _ in self.changed()], ["hiring"])

    def test_nothing_is_claimed_before_the_first_advance_or_on_a_past_date(self):
        self.assertIsNone(self.changed())
        self.assertIsNone(self.view().last_advance())
        self.advanced((900, 1000, False))
        self.assertEqual(self.view().last_advance(), {"from": "2028-06-19", "to": "2028-09-27"})
        self.assertIsNone(self.changed(at=950 * DAY))
        self.assertIsNone(self.view(950 * DAY).last_advance())

    def test_private_events_never_show_as_changes_or_as_recent(self):
        self.advanced((900, 1000, False))
        self.event("hiring", 910)
        before = self.everything(self.view())
        for day in (905, 910, 999):
            for kind in ("job_application", "refusal", "level_change", "something_new"):
                self.event(kind, day, payload={"secret": "zzz"})
        illness = self.event("illness", 999, payload={"name": "lung fever"})
        self.publish(illness, 1001)
        self.assertEqual(self.everything(self.view()), before)

    def test_an_illness_counts_from_the_day_it_became_public(self):
        illness = self.event("illness", 100, payload={"name": "lung fever"})
        self.publish(illness, 950)
        self.advanced((900, 1000, False))
        self.assertEqual(self.changed(), [("illness", "2028-08-08")])
        self.assertEqual([(i["kind"], i["date"]) for i in self.view().recent()],
                         [("illness", "2028-08-08")])

    def test_recent_events_are_the_newest_public_ones_since_the_world_began(self):
        self.event("job_loss", -50)
        self.event("hiring", 100)
        for day in range(700, 760, 10):
            self.event("level_change", day)
            self.event("job_loss", day, who=self.b)
        self.event("hiring", 760, who=self.c)
        found = self.view().recent(limit=3)
        self.assertEqual([(i["kind"], i["people"][0]["id"]) for i in found],
                         [("hiring", self.c), ("job_loss", self.b), ("job_loss", self.b)])
        self.assertEqual(found, self.view().recent()[:3])
        self.assertEqual(self.view().recent()[-1]["date"], "2026-04-11")
        self.assertEqual(len(self.view().recent()), 8)
        self.assertEqual(self.view(705 * DAY).recent()[0]["date"], "2027-12-02")
        self.assertEqual(len(self.view(705 * DAY).recent()), 2)

    def test_a_page_reads_the_people_of_all_its_events_at_once(self):
        """They have no index by event, so at 100,000 people each reading takes a while."""
        self.advanced((900, 1000, False))
        for day in range(901, 930):
            loss = self.event("job_loss", day, who=self.b)
            self.event("hiring", day, cause=loss)
        for ask, most in ((lambda v: v.recent(), 1), (lambda v: v.timeline(self.a), 1),
                          (lambda v: v.since_last_advance(self.ids), 1)):
            view, asked = self.view(), []
            view.conn.set_trace_callback(asked.append)
            self.assertTrue(ask(view))
            scans = [sql for sql in asked if "FROM event_participant WHERE event_id" in sql]
            self.assertLessEqual(len(scans), most, scans)

    def test_the_order_of_a_day_never_follows_the_order_of_creation(self):
        def shown(name, order):
            store = self.track(create_save(self.directory / name, seed=2, cap=20,
                                           scheduling="event"))
            same_numbers(store)
            ids, _, _ = build_world(store, 3, birth_time=-30 * 365 * DAY)
            store.sim_time = NOW
            for number in order:
                record_event(store, sim_time=990 * DAY, kind="job_loss", payload={},
                             participants=[(ids[number], "subject")])
            conn = player.open_read(store.path)
            self.addCleanup(conn.close)
            return player.PlayerView(conn).recent(limit=2)

        self.assertEqual(shown("one.save", (0, 1, 2)), shown("two.save", (2, 0, 1)))

    def test_only_surprising_events_say_that_the_reason_is_unknown(self):
        for number, kind in enumerate(player.RULES):
            if kind not in {"death", "illness", "injury"} | player.OF_A_WORKPLACE:
                self.event(kind, 10 + number)
        said = {i["kind"] for i in self.view().timeline(self.a) if i["reason"]}
        self.assertEqual(said, {"job_loss", "left_job", "school_leave", "training_leave",
                                "move", "migration", "adoption", "carer_change"})

    def test_an_unsurprising_event_still_links_to_a_public_cause_and_hides_a_private_one(self):
        public = self.event("job_loss", 5, who=self.b)
        self.event("hiring", 10, cause=public)
        private = self.event("job_offer", 12)
        self.event("hiring", 20, cause=private)
        self.event("hiring", 30)
        linked, hidden, nothing = self.view().timeline(self.a)[-3:]
        self.assertEqual(linked["cause"], self.view().timeline(self.b)[-1]["key"])
        self.assertEqual((hidden["reason"], hidden["cause"]), (nothing["reason"], None))

    # The privacy audit, fixes 2 to 5

    def test_an_address_holds_the_date_and_never_the_time_of_day(self):
        def keys(name, hours):
            store = self.track(create_save(self.directory / name, seed=2, cap=20,
                                           scheduling="event"))
            same_numbers(store)
            (a, *_), _, _ = build_world(store, 3, birth_time=-30 * 365 * DAY)
            for who, at in (("job_loss", 0), ("hiring", 1), ("hiring", 2)):
                record_event(store, sim_time=10 * DAY + hours * 3600 + at, kind=who, payload={},
                             participants=[(a, "subject")])
            store.sim_time = NOW
            conn = player.open_read(store.path)
            self.addCleanup(conn.close)
            view = player.PlayerView(conn)
            return [i["key"] for i in view.timeline(a)], [i["key"] for i in view.recent()]

        early, late = keys("early.save", 1), keys("late.save", 20)
        self.assertEqual(early, late)
        self.assertEqual(len(set(early[0])), 4)  # the two hirings of one day stay apart

    def test_a_role_that_the_page_does_not_know_is_left_out_everywhere(self):
        before = self.view().timeline(self.c)
        record_event(self.store, sim_time=10 * DAY, kind="partnership", payload={},
                     participants=[(self.a, "partner"), (self.b, "partner"), (self.c, "confidant")])
        record_event(self.store, sim_time=11 * DAY, kind="hiring", payload={},
                     participants=[(self.a, "subject"), (self.c, "staff")])
        view = self.view()
        self.assertEqual(view.timeline(self.c), before)
        for item in (view.timeline(self.a)[1], view.recent()[-1]):
            self.assertEqual([(p["id"], p["role"]) for p in item["people"]],
                             [(self.a, "partner"), (self.b, "partner")])
        self.assertNotIn("involved", self.everything(view))

    def test_every_kind_of_public_event_says_which_roles_it_may_name(self):
        self.assertEqual(set(player.ROLES), set(player.RULES) | set(player.SMALL_MOMENTS))
        self.assertEqual(set(player.RULES) & set(player.SMALL_MOMENTS), set())

    def small(self):
        return (mock.patch.dict(player.SMALL_MOMENTS, {"argument": None}),
                mock.patch.dict(player.ROLES, {"argument": {"subject": "subject"}}))

    def test_a_small_moment_is_on_the_persons_own_page_and_never_in_the_news(self):
        self.event("hiring", 905)
        news = self.view().recent()
        self.event("argument", 910)
        self.advanced((900, 1000, False))
        one, two = self.small()
        with one, two:
            self.assertEqual(self.view().recent(), news)
            self.assertIn("argument", self.kinds(self.view()))
            self.assertIn("argument", [kind for kind, _ in self.changed()])
        self.assertNotIn("argument", self.kinds(self.view()))

    def test_a_small_moment_is_never_given_as_the_cause(self):
        self.event("school_leave", 20, cause=self.event("argument", 10))
        self.event("school_leave", 30, who=self.b)
        one, two = self.small()
        with one, two:
            view = self.view()
            led, nothing = view.timeline(self.a)[-1], view.timeline(self.b)[-1]
        self.assertEqual((led["reason"], led["cause"]), ("Reason unknown", None))
        self.assertEqual((led["reason"], led["cause"]), (nothing["reason"], nothing["cause"]))

    def test_family_shows_ages_and_only_public_fields(self):
        self.store.conn.execute("INSERT INTO family_edge VALUES (?, ?, 'partner', 0)",
                                (self.a, self.b))
        self.store.conn.execute("UPDATE npc SET death_time = ? WHERE id = ?", (NOW, self.b))
        relative = self.view().profile(self.a)["relatives"][0]
        self.assertEqual(set(relative), {"id", "name", "relation", "age", "alive", "school", "job",
                                         "look"})
        self.assertEqual((relative["age"], relative["alive"], relative["job"]), (32, False, None))
        earlier = self.view(500 * DAY).profile(self.a)["relatives"][0]
        self.assertEqual((earlier["age"], earlier["alive"]), (31, True))

    def test_family_is_listed_partner_parents_children_then_others_oldest_first(self):
        region, home = self.store.conn.execute(
            "SELECT region_id, household_id FROM npc WHERE id = ?", (self.a,)).fetchone()

        def person(born: int) -> int:
            return insert_person(self.store, birth_time=born, sex="f", region_id=region,
                                 household_id=home, traits=(1, 2, 3))

        def linked(one: int, two: int, kind: str) -> None:
            self.store.conn.execute("INSERT INTO family_edge VALUES (?, ?, ?, 0)", (one, two, kind))

        year = 365 * DAY
        ward, small, twin, twin_too, big = (person(born) for born in (
            -9 * year, -2 * year, -4 * year + 7200, -4 * year + 60, -6 * year))
        younger, guardian, older = person(-50 * year), person(-70 * year), person(-60 * year)
        for child, kind in ((small, "biological"), (twin, "biological"), (twin_too, "biological"),
                            (big, "adoptive"), (ward, "guardian")):
            linked(self.a, child, kind)
        for parent, kind in ((younger, "adoptive"), (guardian, "guardian"), (older, "biological")):
            linked(parent, self.a, kind)
        linked(self.b, self.a, "partner")
        # Twins have no names yet, so they go by their public numbers: the hour is never shown.
        view = self.view()
        twins = sorted((twin, twin_too), key=lambda i: f"Person {view.numbers.person(i)}")
        self.assertEqual([r["id"] for r in view.profile(self.a)["relatives"]],
                         [self.b, older, younger, big, *twins, small, guardian, ward])

    def test_events_carry_the_age_they_happened_at(self):
        self.event("hiring", 500)
        self.assertEqual([i["age"] for i in self.view().timeline(self.a)],
                         [29, 31])  # the fixture records births on the first day

    def test_a_world_without_births_says_none_are_recorded(self):
        found = self.view().overview()
        self.assertEqual((found["births"], found["deaths"]), (None, None))
        self.event("birth", 10)
        self.assertEqual(self.view().overview()["births"], 1)
        self.assertFalse(found["working_lives"])


class Siblings(StoreCase):
    """Brothers and sisters are worked out from the parents that both people's pages show."""

    def setUp(self):
        super().setUp()
        self.store = self.track(create_save(self.directory / "w.save", seed=2, cap=40,
                                            scheduling="event"))
        (self.mother, self.father, self.other), self.region, self.home = build_world(
            self.store, 3, birth_time=-50 * 365 * DAY)
        self.store.conn.execute("UPDATE npc SET birth_time = birth_time + id * 86400")
        self.store.sim_time = NOW

    def child(self, years: float, *parents, home=None, region=None) -> int:
        born = NOW - int((years + 0.5) * 365 * DAY)
        npc_id = insert_person(self.store, birth_time=born, sex="f", traits=(1, 2, 3),
                               region_id=region or self.region, household_id=home or self.home)
        for parent in parents:
            self.link(parent, npc_id, "biological", born)
        return npc_id

    def link(self, parent, child, kind, since):
        self.store.conn.execute("INSERT INTO family_edge VALUES (?, ?, ?, ?)",
                                (parent, child, kind, since))

    def view(self, at=NOW, hidden=()):
        """`hidden` are links from a parent to a child that the player cannot see. Nothing in the
        prototype hides one yet, so the test hides them where every page reads its links."""
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        view = player.PlayerView(conn, as_of=at)
        real = view._links
        view._links = lambda npc_id: [link for link in real(npc_id) if
                                      ((link[0], npc_id) if link[2] else (npc_id, link[0])) not in hidden]
        return Inside(view)

    def family(self, npc_id, relation=None, **options):
        found = self.view(**options).profile(npc_id)["relatives"]
        return [r["id"] for r in found if r["relation"] == (relation or r["relation"])]

    def test_an_only_child_has_none(self):
        only = self.child(9, self.mother, self.father)
        self.child(8, self.other)
        self.assertEqual(self.family(only), [self.mother, self.father])

    def test_they_come_after_parents_and_before_children_oldest_first(self):
        young, me, old = (self.child(age, self.mother, self.father) for age in (20, 30, 40))
        mine = self.child(5, me)
        self.assertEqual(self.family(me), [self.mother, self.father, old, young, mine])
        self.assertEqual(self.family(young, "sibling"), [old, me])

    def test_two_shared_parents_list_someone_once_and_one_is_enough(self):
        me, full = self.child(9, self.mother, self.father), self.child(7, self.mother, self.father)
        shared = self.child(5, self.mother, self.other)
        relatives = self.view().profile(me)["relatives"]
        self.assertEqual([(r["id"], r["relation"]) for r in relatives[2:]],
                         [(full, "sibling"), (shared, "sibling")])

    def test_an_adopted_child_is_a_sibling_from_the_day_of_the_adoption(self):
        me, joined = self.child(20, self.mother), self.child(15, self.other)
        self.link(self.mother, joined, "adoptive", 400 * DAY)
        for one, two in ((me, joined), (joined, me)):
            self.assertEqual(self.family(one, "sibling"), [two])
            self.assertEqual(self.family(one, "sibling", at=399 * DAY), [])

    def test_a_guardian_does_not_make_siblings(self):
        me, ward = self.child(9, self.mother), self.child(8, self.other)
        self.link(self.mother, ward, "guardian", 0)
        self.assertEqual(self.family(me, "sibling"), [])

    def test_an_earlier_date_shows_nobody_born_later(self):
        me, baby = self.child(9, self.mother), self.child(1, self.mother)
        self.assertEqual(self.family(me, "sibling"), [baby])
        self.assertEqual(self.family(me, "sibling", at=NOW - 600 * DAY), [])

    def test_a_sibling_in_another_town_has_the_same_details_as_other_family(self):
        town = add_region(self.store, "Another town")
        me = self.child(30, self.mother)
        away = self.child(28, self.mother, region=town, home=add_household(self.store, town))
        parent, sibling = self.view().profile(me)["relatives"]
        self.assertEqual(sibling["id"], away)
        self.assertEqual(set(sibling), set(parent))
        self.assertEqual((sibling["age"], sibling["alive"]), (28, True))

    def test_a_parent_the_player_cannot_see_leaves_no_trace(self):
        """Everything reads as if that link did not exist, except faces: they follow biological
        parents, and whether that is a clue or a leak is OPEN (N-014)."""
        def read(view):
            found = [view.profile(i) for i in everyone]
            for person in found:
                for one in (person, *person["relatives"]):
                    del one["look"]
            return found

        me = self.child(30, self.mother, self.father)
        half, full = self.child(28, self.other), self.child(26, self.mother, self.father)
        everyone = (self.mother, self.father, self.other, me, half, full)
        plain = read(self.view())
        self.link(self.father, half, "biological", 0)
        self.assertEqual(self.family(me, "sibling"), [half, full])
        hidden = self.view(hidden={(self.father, half)})
        self.assertEqual(read(hidden), plain)
