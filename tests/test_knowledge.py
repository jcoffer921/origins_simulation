"""The well-informed neighbour: what may be read, and every way it might leak."""
import json

from origin.engine.clock import DAY
from origin.knowledge import developer, player
from origin.store.db import create_save
from origin.store.digest import world_digest
from origin.store.events import character_history, record_event
from tests.helpers import StoreCase, build_world

NOW = 1000 * DAY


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
                            participants=[(who or self.a, "subject")], cause_event_id=cause)

    def publish(self, event_id, day):
        self.store.conn.execute("INSERT INTO disclosure VALUES (?, 'event', ?, NULL)",
                                (event_id, day * DAY))

    def view(self, at=NOW):
        conn = player.open_read(self.store.path)
        self.addCleanup(conn.close)
        return player.PlayerView(conn, as_of=at)

    def kinds(self, view, npc_id=None):
        return [item["kind"] for item in view.timeline(npc_id or self.a)]

    def everything(self, view):
        """Every response the player view can give, as one string."""
        return json.dumps([view.overview(), view.people(),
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
        self.event("job_change", 10, cause=offer)
        self.event("job_change", 20, who=self.b)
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
                                        "relatives", "school", "job"})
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
        self.event("job_change", 100, cause=illness)
        self.publish(illness, 300)
        change = next(i for i in self.view().timeline(self.a) if i["kind"] == "job_change")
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
        change = self.event("job_change", 100, cause=illness)
        self.publish(illness, 300)
        self.link_public(change, illness, 300)
        for day in (100, 299):
            self.assertEqual((self.item("job_change", day)["reason"],
                              self.item("job_change", day)["cause"]), ("Reason unknown", None))
            self.assertNotIn("lung fever", self.everything(self.view(day * DAY)))
        for day in (300, 900):
            self.assertEqual(self.item("job_change", day)["cause"],
                             self.item("illness", day)["key"])
            self.assertIsNone(self.item("job_change", day)["reason"])

    def test_the_connection_waits_for_its_own_publication(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("job_change", 100, cause=illness)
        self.publish(illness, 300)
        self.link_public(change, illness, 400)
        self.assertEqual(self.item("job_change", 399)["reason"], "Reason unknown")
        self.assertEqual(self.item("job_change", 400)["cause"], self.item("illness", 400)["key"])

    def test_a_public_connection_never_reveals_a_private_cause(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("job_change", 100, cause=illness)
        self.link_public(change, illness, 100)
        before = self.everything(self.view())
        self.assertEqual(self.item("job_change", 900)["reason"], "Reason unknown")
        self.assertNotIn("lung fever", before)

    def test_publishing_an_older_private_event_changes_no_existing_key(self):
        """The older twin is recorded first, private, and published after the newer one,
        with the same public date, so the two look identical on the page."""
        older = self.event("illness", 40, payload={"name": "lung fever"})
        newer = self.event("illness", 60, payload={"name": "lung fever"})
        self.event("job_change", 310)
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
        self.event("job_change", 310, cause=newer)
        before = self.item("job_change", 900)["cause"]
        self.publish(older, 300)
        self.assertEqual(self.item("job_change", 900)["cause"], before)

    def test_returning_to_an_earlier_date_conceals_what_was_disclosed_since(self):
        illness = self.event("illness", 50, payload={"name": "lung fever"})
        change = self.event("job_change", 100, cause=illness)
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
