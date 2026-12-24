# Phase 1, Stage 0: Persistence and Scale Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A seeded, saveable SQLite core that holds individual people under a hard population cap, processes them through an indexed event queue, and reports measured limits at 10,000, 100,000 and 1,000,000 individuals.

**Architecture:** Current state lives in tables beside an append-only event log. The Engine is the only writer. One queue drives discrete events and batched routine reviews in a fixed order, so results do not depend on how time is advanced.

**Tech Stack:** Python 3.14 (`py -3.14`), SQLite 3.50+, `unittest`, standard library only.

**Spec:** `docs/superpowers/specs/2026-12-24-phase1-technical-design.md`. Rules: `docs/worldbuilding.md` (W-006), `docs/lineage.md` (LG-001).

**Not in Stage 0:** abilities, eligibility, agents, world geography, NPC behaviour, clones, Singularity emergence, temporal ability limits, UI.

## Global Constraints

- Runtime work needs the owner's separate authorization. Do not start Task 1 without it.
- Python standard library only, for Stage 0.
- Work on a topic branch. Run each "Commit" step only if the owner authorized commits when work started; otherwise skip it.
- Every invented number lives in `config/prototype-values.json` under `"status": "PROTOTYPE"`. Confirmed numbers are code constants with the rule ID.
- Starting population, maximum population and supernatural distribution stay open. Every size is a parameter.
- Restoration holds: reversible death up to 24 hours (86,400 s), catastrophe up to 7 days (604,800 s), irreversible none (W-006).
- `living + pregnancy_reserved + restoration_reserved <= cap`, always.
- Exactly three traits per person (N-009). IDs are never reused.
- Time is an integer count of seconds since 2026-01-01T00:00:00Z. Negative values are earlier births.
- No wall-clock time, `random` module, Python `hash()` or set iteration order may affect world state.
- Test command for every task: `py -3.14 -m unittest discover -s tests -t . -v`.

## Review Focus

1. The process dies in the middle of an advance: the save reopens with no half-applied page and passes invariants (Task 5).
2. Twins conceived with one free slot: the whole conception is refused (Task 4).
3. The gestating parent dies: the pregnancy's slots are never silently released or delivered (Task 4).
4. Opening a file that is not a save, or from a newer version: clear refusal, file unchanged (Task 2).
5. Advancing to a time earlier than now: `ValueError`, nothing changes (Task 5).

## Files

```
config/prototype-values.json
src/origin/__init__.py
src/origin/config.py              load prototype values
src/origin/engine/clock.py        time units
src/origin/engine/rng.py          keyed draws
src/origin/engine/results.py      command result, idempotency
src/origin/engine/population.py   cap, restoration policy, invariants
src/origin/engine/lifecycle.py    conceive, deliver, die, restore, migrate
src/origin/engine/scheduler.py    queue and advance
src/origin/engine/routine.py      batched routine reviews (PROTOTYPE workload)
src/origin/engine/levels.py       processing levels, demand scale
src/origin/store/schema.sql
src/origin/store/db.py            open, create, transactions, migrations, save copy
src/origin/store/digest.py        state fingerprint
src/origin/store/events.py        append-only events
src/origin/store/people.py        people, households, family edges
src/origin/store/lineage.py       ancestor and descendant queries
src/origin/store/journal.py       seven-day recent-change journal
src/origin/world/synthetic.py     benchmark population (not Stage 1 world generation)
src/origin/bench/{__init__,__main__,measure,workloads,report}.py
tests/{__init__,helpers}.py + tests/test_*.py
docs/benchmarks/stage0-report.md
```

`tests/__init__.py` puts `src` on `sys.path`. `engine` owns every change to people after creation; `store` holds SQL with no game rules; `world` and `bench` sit on top.

## Schema (version 1)

`src/origin/store/schema.sql`:

```sql
CREATE TABLE world (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  seed INTEGER NOT NULL,
  sim_time INTEGER NOT NULL DEFAULT 0,
  cap INTEGER NOT NULL CHECK (cap > 0),
  birth_margin INTEGER NOT NULL DEFAULT 0,      -- stored, unused until defined
  demand_scale INTEGER NOT NULL DEFAULT 1 CHECK (demand_scale >= 1),
  living INTEGER NOT NULL DEFAULT 0 CHECK (living >= 0),
  pregnancy_reserved INTEGER NOT NULL DEFAULT 0 CHECK (pregnancy_reserved >= 0),
  restoration_reserved INTEGER NOT NULL DEFAULT 0 CHECK (restoration_reserved >= 0),
  CHECK (living + pregnancy_reserved + restoration_reserved <= cap)
);
CREATE TABLE region (id INTEGER PRIMARY KEY AUTOINCREMENT,
  parent_id INTEGER REFERENCES region(id), name TEXT NOT NULL);
CREATE TABLE household (id INTEGER PRIMARY KEY AUTOINCREMENT,
  region_id INTEGER NOT NULL REFERENCES region(id));
CREATE TABLE npc (id INTEGER PRIMARY KEY AUTOINCREMENT,
  birth_time INTEGER NOT NULL, death_time INTEGER,
  sex TEXT NOT NULL, region_id INTEGER NOT NULL REFERENCES region(id),
  household_id INTEGER NOT NULL REFERENCES household(id),
  level TEXT NOT NULL DEFAULT 'background'
    CHECK (level IN ('background','active','high_impact')),
  level_since INTEGER NOT NULL DEFAULT 0);
CREATE INDEX npc_region_alive ON npc(region_id) WHERE death_time IS NULL;
CREATE TABLE trait (npc_id INTEGER NOT NULL REFERENCES npc(id),
  slot INTEGER NOT NULL CHECK (slot BETWEEN 1 AND 3), trait_id INTEGER NOT NULL,
  PRIMARY KEY (npc_id, slot), UNIQUE (npc_id, trait_id)) WITHOUT ROWID;
CREATE TABLE psychology (npc_id INTEGER PRIMARY KEY REFERENCES npc(id),
  empathy REAL, ambition REAL, integrity REAL, aggression REAL, sociability REAL,
  curiosity REAL, risk_tolerance REAL, self_discipline REAL, resilience REAL,
  adaptability REAL);
CREATE TABLE needs (npc_id INTEGER PRIMARY KEY REFERENCES npc(id),
  physical REAL, safety REAL, social REAL, psychological REAL,
  developmental REAL, supernatural REAL, updated_at INTEGER NOT NULL);
CREATE TABLE family_edge (
  from_id INTEGER NOT NULL REFERENCES npc(id),   -- parent, guardian or partner
  to_id INTEGER NOT NULL REFERENCES npc(id),
  kind TEXT NOT NULL CHECK (kind IN ('biological','adoptive','guardian','partner')),
  since INTEGER NOT NULL,
  PRIMARY KEY (from_id, to_id, kind)) WITHOUT ROWID;
CREATE INDEX family_edge_child ON family_edge(to_id, kind);
CREATE TABLE relationship (from_id INTEGER NOT NULL, to_id INTEGER NOT NULL,
  affection REAL, trust REAL, respect REAL, resentment REAL, familiarity REAL,
  PRIMARY KEY (from_id, to_id)) WITHOUT ROWID;
CREATE TABLE knowledge (id INTEGER PRIMARY KEY, observer_id INTEGER NOT NULL,
  subject_id INTEGER NOT NULL, fact TEXT NOT NULL, value TEXT NOT NULL,
  source TEXT NOT NULL, confidence REAL NOT NULL, observed_at INTEGER NOT NULL);
CREATE INDEX knowledge_observer ON knowledge(observer_id, subject_id);
CREATE TABLE event (id INTEGER PRIMARY KEY AUTOINCREMENT, sim_time INTEGER NOT NULL,
  kind TEXT NOT NULL, payload TEXT NOT NULL,
  cause_event_id INTEGER REFERENCES event(id));
CREATE INDEX event_cause ON event(cause_event_id);
CREATE TABLE event_participant (event_id INTEGER NOT NULL REFERENCES event(id),
  npc_id INTEGER NOT NULL REFERENCES npc(id), role TEXT NOT NULL,
  PRIMARY KEY (npc_id, event_id, role)) WITHOUT ROWID;
CREATE TABLE catastrophe (event_id INTEGER PRIMARY KEY REFERENCES event(id),
  marked_at INTEGER NOT NULL);
CREATE TABLE pregnancy (id INTEGER PRIMARY KEY AUTOINCREMENT,
  gestating_id INTEGER NOT NULL REFERENCES npc(id),
  other_id INTEGER NOT NULL REFERENCES npc(id),
  expected INTEGER NOT NULL CHECK (expected >= 1), due_time INTEGER NOT NULL,
  status TEXT NOT NULL CHECK (status IN
    ('active','parent_dead','delivered','needs_canon_review')));
CREATE INDEX pregnancy_gestating ON pregnancy(gestating_id);
CREATE TABLE restoration_hold (npc_id INTEGER PRIMARY KEY REFERENCES npc(id),
  death_event_id INTEGER NOT NULL REFERENCES event(id),
  death_time INTEGER NOT NULL, expires_at INTEGER NOT NULL);
CREATE TABLE queue (id INTEGER PRIMARY KEY AUTOINCREMENT, due_time INTEGER NOT NULL,
  priority INTEGER NOT NULL, subject_id INTEGER NOT NULL, kind TEXT NOT NULL,
  payload TEXT);
CREATE INDEX queue_order ON queue(due_time, priority, subject_id, id);
CREATE INDEX queue_subject ON queue(kind, subject_id);
CREATE TABLE applied_command (command_key TEXT PRIMARY KEY, result TEXT NOT NULL);
CREATE TABLE recent_change (id INTEGER PRIMARY KEY AUTOINCREMENT,
  sim_time INTEGER NOT NULL, table_name TEXT NOT NULL, row_id INTEGER NOT NULL,
  before TEXT NOT NULL);
CREATE INDEX recent_change_time ON recent_change(sim_time);
-- plus BEFORE UPDATE and BEFORE DELETE triggers on event and event_participant
-- that RAISE(ABORT, 'history is append-only')
```

## Persistence strategy

- The live database file is the save. `PRAGMA journal_mode=WAL; synchronous=NORMAL; foreign_keys=ON`.
- `application_id = 0x4F52474E`, `user_version = 1`. Migrations are an ordered list of SQL scripts in `db.py`; a newer version is refused.
- Every command is one transaction, nested with savepoints. An advance commits once per queue page.
- A save copy uses `Connection.backup` into a temporary file, then `os.replace`.
- Events are never changed. Restoration adds a new event.

---

### Task 1: Configuration, time, seeded draws

**Files:** Create `config/prototype-values.json`, `src/origin/{__init__,config}.py`, `src/origin/engine/{__init__,clock,rng}.py`, `tests/{__init__,test_basics}.py`

**Interfaces — Produces:**
- `clock.MINUTE=60, HOUR=3600, DAY=86_400, YEAR=31_557_600`
- `rng.draw(seed: int, subject_id: int, purpose: str, occurrence: int) -> float` in [0, 1)
- `rng.draw_int(seed, subject_id, purpose, occurrence, upper: int) -> int` in [0, upper)
- `config.Config(review_interval_seconds: dict[str, int], quiet_decay_seconds: int, page_size: int, journal_enabled: bool, journal_retention_seconds: int, p_milestone: float, p_escalate: float)`, frozen; `config.load_config(path: Path | None = None) -> Config`

PROTOTYPE values: intervals background 2,592,000, active 604,800, high_impact 86,400; quiet decay 7,776,000; page size 5,000; journal on, retention 604,800; `p_milestone` 0.01; `p_escalate` 0.002.

- [ ] **Step 1: Write the failing tests**

```python
def test_draw_is_pinned(self):
    self.assertEqual(draw(42, 7, "trait", 0), 0.6716854883736022)

def test_draw_varies_by_every_key(self):
    base = draw(42, 7, "trait", 0)
    for other in (draw(43,7,"trait",0), draw(42,8,"trait",0), draw(42,7,"need",0), draw(42,7,"trait",1)):
        self.assertNotEqual(base, other)

def test_prototype_config_is_labelled(self):
    self.assertEqual(json.loads(CONFIG_PATH.read_text())["status"], "PROTOTYPE")
    self.assertEqual(load_config().review_interval_seconds["background"], 2_592_000)

def test_no_nondeterministic_imports(self):
    # parse every file under src/origin/{engine,store,world} with ast
    self.assertEqual(files_importing({"random", "secrets", "time"}), [])
```

- [ ] **Step 2:** Run the test command. Expected: import errors.
- [ ] **Step 3:** Implement. `draw` is `blake2b(f"{seed}:{subject_id}:{purpose}:{occurrence}".encode(), digest_size=8)`, read big-endian, `(n >> 11) / 2**53`.
- [ ] **Step 4:** Run the test command. Expected: all pass.
- [ ] **Step 5:** Commit `add config, clock and seeded draws`.

### Task 2: Save files, events, state digest

**Files:** Create `src/origin/store/{__init__,schema.sql,db,digest,events}.py` (schema as above), `tests/{helpers,test_store}.py`

**Interfaces — Produces:**
- `db.create_save(path: Path, *, seed: int, cap: int, birth_margin: int = 0) -> Store`
- `db.open_save(path: Path) -> Store`; raises `db.SaveError`
- `Store.conn`, `Store.seed: int`, `Store.sim_time: int` (settable), `Store.path`, `Store.close()`, `Store.transaction()` (context manager; savepoint when nested)
- `db.save_copy(store: Store, dest: Path) -> None`
- `events.record_event(store, *, sim_time: int, kind: str, payload: dict, participants: list[tuple[int, str]] = (), cause_event_id: int | None = None) -> int`
- `digest.world_digest(store) -> str`: SHA-256 over every table except `applied_command` and `recent_change`, rows ordered by primary key
- `helpers.temp_store(cap=100, seed=1) -> Store`

- [ ] **Step 1: Write the failing tests**

```python
def test_reopen_keeps_state(self):          # create, add event, close, open_save
    self.assertEqual(world_digest(reopened), before)

def test_history_is_append_only(self):
    for sql in ("UPDATE event SET kind='x'", "DELETE FROM event"):
        with self.assertRaisesRegex(sqlite3.DatabaseError, "append-only"): store.conn.execute(sql)

def test_nested_transaction_rolls_back_inner_only(self): ...
    # outer adds event A, inner adds B and raises (caught): only A remains

def test_refuses_foreign_file(self):        # text file, and an unrelated sqlite db
    with self.assertRaises(SaveError): open_save(path)
    self.assertEqual(path.read_bytes(), original)

def test_refuses_newer_version(self):       # PRAGMA user_version = 99
    with self.assertRaisesRegex(SaveError, "newer"): open_save(path)

def test_save_copy_replaces_atomically(self):
    # copy over an existing save; the copy's digest equals the source's; no .tmp file remains
```

- [ ] **Step 2:** Run. Expected: fail on import.
- [ ] **Step 3:** Implement. Open with `isolation_level=None`, use `BEGIN IMMEDIATE`, check `application_id` through a read-only URI connection before any write.
- [ ] **Step 4:** Run. Expected: pass.
- [ ] **Step 5:** Commit `add save files, append-only events and digest`.

### Task 3: People, family graph, journal

**Files:** Create `src/origin/store/{people,lineage,journal}.py`, `tests/test_people.py`

**Interfaces — Consumes:** `Store`. **Produces:**
- `people.add_region(store, name: str, parent_id: int | None = None) -> int`
- `people.add_household(store, region_id: int) -> int`
- `people.insert_person(store, *, birth_time: int, sex: str, region_id: int, household_id: int, traits: tuple[int, int, int]) -> int` (row only; no cap accounting)
- `people.add_family_edge(store, from_id: int, to_id: int, kind: str, since: int) -> None`; raises `people.LineageError`
- `lineage.ancestors(store, npc_id: int, *, max_depth: int = 10) -> list[tuple[int, int]]` as (id, shortest depth), biological only, ordered by depth then id
- `lineage.descendants(...)`, same shape
- `journal.record(store, table: str, row_id: int, before: dict) -> None`; `journal.prune(store, now: int, retention: int) -> int`

- [ ] **Step 1: Write the failing tests**

```python
def test_three_distinct_traits_required(self):
    with self.assertRaises(ValueError): insert_person(store, ..., traits=(1, 1, 2))

def test_rejects_self_parent_and_cycles(self):        # TECH-03
    # a->b->c biological; edges a->a and c->a raise LineageError, edge count unchanged

def test_parent_must_be_born_first(self): ...         # raises LineageError
def test_shared_ancestor_counted_once(self):          # LIN-08: cousins' child
    self.assertEqual(len(ids), len(set(ids)))
def test_adoptive_edge_not_in_biological_ancestry(self): ...   # NPC-11
def test_ids_are_never_reused(self): ...   # delete the newest unreferenced region; the next id is higher
def test_journal_prune_keeps_seven_days(self):
    # entries at now-604_801 and now-604_800: prune removes only the first
```

- [ ] **Step 2:** Run. Expected: fail.
- [ ] **Step 3:** Implement. Cycle check and lineage queries use recursive CTEs over `family_edge`.
- [ ] **Step 4:** Run. Expected: pass.
- [ ] **Step 5:** Commit `add people, family graph and journal`.

### Task 4: Population cap and lifecycle

**Files:** Create `src/origin/engine/{results,population,lifecycle,scheduler}.py`, `tests/test_population.py`. `scheduler.py` holds only `schedule` and `cancel` here.

**Interfaces — Produces:**
- `results.Result(status: str, reason: str = "", rule_ids: tuple[str, ...] = (), event_ids: tuple[int, ...] = (), entity_ids: tuple[int, ...] = ())`; status `accepted | rejected | deferred | needs_canon_review`
- `results.once(store, command_key: str, action: Callable[[], Result]) -> Result`: one transaction; a repeated key returns the stored result and changes nothing
- `scheduler.schedule(store, *, due_time: int, priority: int, kind: str, subject_id: int, payload: dict | None = None) -> int` (`ValueError` if `due_time <= store.sim_time`); `scheduler.cancel(store, kind: str, subject_id: int) -> None`
- `scheduler.DEMOGRAPHIC=10, ESCALATION=20, ROUTINE=50, EXPIRY=90`
- `population.RestorationPolicy(reversible_seconds=86_400, catastrophe_seconds=604_800)`; `.window(*, reversible: bool, catastrophe: bool) -> int`
- `population.counts(store) -> Counts(living, pregnancy_reserved, restoration_reserved, cap)`
- `population.check_invariants(store) -> list[str]` (empty means sound)
- `population.expire_hold(store, npc_id: int) -> None`
- In `lifecycle`, all returning `Result` and taking `command_key: str` keyword:
  - `create_person(store, *, birth_time, sex, region_id, household_id, traits)`
  - `conceive(store, *, gestating_id, other_id, expected: int, due_time)`
  - `deliver(store, *, pregnancy_id, children: list[NewChild])`; `NewChild(sex: str, traits: tuple[int,int,int])`; children join the gestating parent's household
  - `record_death(store, *, npc_id, reversible: bool, cause_event_id: int | None = None, policy=RestorationPolicy())`
  - `mark_catastrophe(store, *, event_id, policy=RestorationPolicy())`
  - `restore_death(store, *, npc_id)`
  - `migrate(store, *, npc_id, region_id)`

Queue kinds: `routine` (subject person, `ROUTINE`), `delivery` (subject pregnancy, `DEMOGRAPHIC`, added by `conceive`, removed by `deliver`), `hold_expiry` (subject person, `EXPIRY`), `death` (subject person, `DEMOGRAPHIC`, payload `{"reversible": bool}`). A queued delivery draws each child's sex and traits from `(seed, pregnancy_id, purpose, child index)`.

Behaviour:
- Creation, conception, death, delivery and restoration move the `world` counters in **one** `UPDATE`, so the `CHECK` holds at every step.
- Every living person has exactly one `routine` queue row; creation and restoration add it, death removes it.
- A hold is valid while `now <= expires_at`. Its expiry is queued at `expires_at + 1` with priority `EXPIRY`, so the last second of the window can still be used.
- `mark_catastrophe` extends only holds that still exist, for reversible deaths caused by that event, to `death_time + 604_800`. A death recorded after marking gets seven days at once. It never depends on any NPC's knowledge.
- An irreversible death gets no hold.
- Gestating parent dies: status becomes `parent_dead`, slots stay reserved. Restored: back to `active`; an overdue delivery is rescheduled to `now + 1`. Hold ends or never existed: `needs_canon_review`, slots stay reserved. **Stage 0 does not decide what happens next; ask the owner.**

- [ ] **Step 1: Write the failing tests** (names cite acceptance rows; `DAY` from `clock`)

```python
def test_birth_needs_capacity(self):                    # CR-T22
    # cap 1, one living: create_person -> rejected, rule_ids ("W-006",), counts unchanged
def test_twins_with_one_free_slot_refused_whole(self):  # A127, A133
    # cap 3, two living, expected=2 -> rejected; pregnancy_reserved == 0
def test_delivery_uses_reservation_at_full_cap(self):   # living goes 2->3 at cap 3
def test_reversible_death_holds_slot_24h(self):         # CR-T30
    # expire not before DAY; restore at now==death+DAY accepted; at death+DAY+1 rejected
def test_natural_death_holds_nothing(self):             # CR-T30
def test_held_slot_blocks_birth(self):                  # A125
def test_catastrophe_marked_in_time_extends_to_7_days(self):
def test_late_catastrophe_mark_does_not_reclaim(self):  # mark after release: counts unchanged
def test_mass_restore_at_cap(self):                     # A126: 50 die, all restored, never over cap
def test_restore_keeps_death_in_history(self):          # death and restore events both exist
def test_dead_parent_pregnancy_never_released(self):    # status needs_canon_review, reserved == 2
def test_restored_parent_resumes_pregnancy(self):
def test_migration_keeps_living_count(self):
def test_command_key_is_idempotent(self):               # TECH-02: same key twice, one person
def test_invariants_detect_tampering(self):             # UPDATE world SET living=living-1 -> non-empty
```

`check_invariants` compares counters with recounted rows; checks one `routine` row per living and none per dead; three traits each; a queued expiry per hold; reserved pregnancy total equal to `SUM(expected)` over non-delivered rows; no child born before a biological parent.

- [ ] **Step 2:** Run. Expected: fail.
- [ ] **Step 3:** Implement. Rule rejections return a `Result` and never raise. In tests, expire holds by calling `expire_hold` with `store.sim_time` set.
- [ ] **Step 4:** Run. Expected: pass.
- [ ] **Step 5:** Commit `add population cap, holds and lifecycle`.

### Task 5: Advance, batched reviews, processing levels

**Files:** Modify `src/origin/engine/scheduler.py`; create `src/origin/engine/{routine,levels}.py`, `tests/test_advance.py`

**Interfaces — Consumes:** Tasks 1 to 4. **Produces:**
- `scheduler.advance(store, config: Config, to_time: int, *, should_stop: Callable[[], bool] = lambda: False) -> AdvanceResult(reached: int, processed: int, stopped: bool)`
- `routine.review_batch(store, config, items: list[QueueItem]) -> None`
- `levels.escalate(store, config, npc_id: int, level: str, reason: str) -> None`: sets level and `level_since`, records an event, replaces the queued review with one at `now + interval`
- `levels.set_demand_scale(store, *, command_key: str, scale: int) -> Result`: multiplies the background interval from each person's next review; records an event

Ordering algorithm (required, so that page size and stepping never change results):
1. Read up to `page_size` rows with `due_time <= to_time`, ordered by `(due_time, priority, subject_id, id)`, into a heap. The page end is the last key if the page is full, else unlimited up to `to_time`. A page also ends after `page_size` processed items; the rest stay queued.
2. Pop in order. Set `sim_time` to the item's time, handle it, delete its row.
3. An item scheduled during handling whose key is before the page end also goes onto the heap.
4. Consecutive `routine` items go to `review_batch` together. A batch never spans another kind, and ends before any item due at or after (first item's due time + the shortest configured interval). Events and queue rows are inserted in item order, so IDs never depend on batch boundaries.
5. Commit per page and prune the journal. Check `should_stop` between pages. If not stopped, set `sim_time = to_time`.

PROTOTYPE review: each need becomes `(old + draw)/2`, journaled; with `p_milestone` record a `milestone` event; with `p_escalate` escalate to `active`; a non-background person quiet for `quiet_decay_seconds` drops one level; queue the next review at `due + interval[level]` (background also times `demand_scale`). Every draw uses `(seed, npc_id, purpose, due_time)`.

- [ ] **Step 1: Write the failing tests** (`build_world(n, seed)` in `helpers` creates people through `create_person`)

```python
def test_step_equals_skip(self):             # A32, 200 people, 2 years
    # one advance vs 100 uneven advances vs page_size=7: identical world_digest
def test_same_seed_same_world(self):         # CR-T25; different seed differs
def test_cancel_then_resume_matches(self):   # should_stop after 3 pages, reopen, finish
def test_crash_mid_page_loses_only_that_page(self):
    # handler patched to raise on the 2nd page; reopen; check_invariants == []; resume equals clean run
def test_backwards_advance_refused(self):    # ValueError, digest unchanged
def test_death_before_review_at_same_time(self):   # priority order; no review for the dead
def test_escalated_person_reviewed_sooner(self):   # CR-T23, NPC-21: no location input involved
def test_level_decays_after_quiet(self):
def test_demand_scale_is_recorded_and_replayable(self):
def test_every_living_person_keeps_one_review(self):   # after 2 years, invariants empty
```

- [ ] **Step 2:** Run. Expected: fail.
- [ ] **Step 3:** Implement. `review_batch` loads with one `SELECT ... IN` per table and writes with `executemany`; event IDs must be assigned in item order.
- [ ] **Step 4:** Run. Expected: pass.
- [ ] **Step 5:** Commit `add ordered advance, batched reviews and levels`.

### Task 6: Synthetic population

**Files:** Create `src/origin/world/{__init__,synthetic}.py`, `tests/test_synthetic.py`

**Interfaces — Produces:** `synthetic.generate(store, *, living: int, dead: int = 0, progress: Callable[[int], None] | None = None) -> Summary(living, dead, rows: dict[str, int])`

Workload shape (assumption, stated in the report): 20 regions; households of 1 to 5; biological parent edges across up to 6 generations, dead people forming the older ones; 3 traits from 72 IDs; psychology and needs rows; 5 directed relationships, 10 knowledge rows and 10 events per person. Review times spread evenly across the interval. Bulk `executemany`, commit every 10,000 people.

- [ ] **Step 1: Write the failing tests**

```python
def test_counts_and_invariants(self):    # living=500, dead=500
    self.assertEqual(counts(store).living, 500); self.assertEqual(check_invariants(store), [])
    self.assertEqual(summary.rows["knowledge"], 10_000)
def test_reproducible(self):             # same seed, equal digests
def test_refuses_population_over_cap(self):   # ValueError, nothing written
```

- [ ] **Step 2:** Run. Expected: fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: pass.
- [ ] **Step 5:** Commit `add synthetic benchmark population`.

### Task 7: Benchmark harness

**Files:** Create `src/origin/bench/{__init__,__main__,measure,workloads,report}.py`, `tests/test_bench.py`; add `bench-results/` to `.gitignore`

**Interfaces — Produces:**
- `measure.peak_memory_bytes() -> int` (`ctypes`, `GetProcessMemoryInfo` peak working set)
- `measure.database_bytes(path) -> int` (file plus WAL after `wal_checkpoint(TRUNCATE)`)
- `workloads.WORKLOADS: dict[str, Callable[[Store, Config], dict[str, float]]]`
- `py -3.14 -m origin.bench --size N --workload NAME --out DIR` (with `$env:PYTHONPATH='src'`), one JSON file per run; `py -3.14 -m origin.bench report --in DIR` prints Markdown tables

| Workload | What it does | Metrics |
|---|---|---|
| `generate` | build N living plus N/2 dead | seconds, bytes per person, peak memory, rows |
| `routine` | advance 1 simulated year at prototype cadence | items/s, seconds per year |
| `routine_quarterly` | same with background interval 90 days | same, to show sensitivity |
| `surge` | 10% die at once in one marked catastrophe, all restored; 10% escalated to high_impact for 30 days; conceptions up to free cap | deaths/s, restores/s, events/s, seconds per simulated day |
| `storage` | save copy, reopen, check invariants | each in seconds, copy size |
| `queries` | 1,000 sampled people: ancestors, descendants, profile, event history | p50 and p95 ms |
| `journal` | 90 days with the journal off, then on | time and size difference |
| `skip` | advance 10 years, only at 10,000 and 100,000 | seconds per year, database growth |

Method: the generated save has `cap = round(1.1 * (N))`, leaving room for conceptions; each run is a fresh process on a fresh copy of that save; 3 runs at 10,000 and 100,000, at least 1 at 1,000,000; report median and worst. At 1,000,000, `routine` may run 30 days and be extrapolated, labelled as extrapolated. Record CPU model, logical cores, RAM, disk type, Python and SQLite versions; never host name, user name or file paths. Require 20 GB free disk before 1,000,000. `--profile` saves the top 25 functions by cumulative time.

- [ ] **Step 1: Write the failing tests**

```python
def test_every_workload_runs_small(self):    # size 200, each metric present and >= 0
def test_invariants_hold_after_each(self):
def test_report_has_no_identifying_text(self):
    for secret in (getpass.getuser(), platform.node(), str(Path.home())):
        self.assertNotIn(secret.lower(), report_text.lower())
```

- [ ] **Step 2:** Run. Expected: fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run. Expected: pass.
- [ ] **Step 5:** Commit `add benchmark harness`.

### Task 8: Measure, report, review

**Files:** Create `docs/benchmarks/stage0-report.md`; modify `docs/superpowers/specs/2026-12-24-phase1-technical-design.md` (results and decision)

- [ ] **Step 1: Correctness gate.** Run the full test command. Expected: all pass. Do not benchmark otherwise.
- [ ] **Step 2:** Run all workloads at 10,000, then 100,000. Check Gate A below.
- [ ] **Step 3:** Run 1,000,000. Profile `routine` and `surge` at 100,000.
- [ ] **Step 4:** Write the report: environment, workload assumptions, tables, profiles, bottlenecks ranked by cost, what was extrapolated, and what is **not** in the sizes (abilities, agent logs, real behaviour, so real saves will be larger and slower).
- [ ] **Step 5:** Present Gate B to the owner and record the decision.
- [ ] **Step 6:** Commit `add stage 0 benchmark report`.

## Performance review gates

The numbers are PROPOSED review triggers, not requirements. Crossing one means "profile it and discuss", not "Python failed". The owner may change them before Task 8.

| Measure at 100,000 living unless noted | Trigger |
|---|---|
| Routine: one simulated year | over 60 s |
| Surge: events per second | under 5,000 |
| Surge: one simulated day | over 30 s |
| Save copy; reopen | over 10 s each |
| Lineage and profile queries, p95 | over 200 ms |
| Peak memory at 1,000,000 | over 2 GB |
| Database size at 1,000,000 | over 10 GB |

- **Gate A (after 10,000 and 100,000):** if a straight-line estimate says any 1,000,000 workload would take over 4 hours, stop, profile, then fix or reduce it before continuing.
- **Gate B (end of stage):** for each crossed trigger, name the bottleneck from the profile and one remedy, in this order of preference: indexing or batching; less frequent or lazier processing; an optional package; another language for one component; another language overall. The owner decides whether to proceed to Stage 1, fix first or change language.

## Acceptance coverage

| Rows | Task |
|---|---|
| TECH-03, LIN-08, NPC-11 | 3 |
| CR-T22, CR-T30, A125 to A127, A133 (cap part), TECH-02 | 4 |
| A32, CR-T23, CR-T25, NPC-21 | 5 |

Partly covered, completed later: CR-T21 (no near-cap regulation yet), CR-T24 (no behaviour or institutions), TECH-01 (version refusal; migration when a second schema exists), A128, A134, A135 (Stage 2).
