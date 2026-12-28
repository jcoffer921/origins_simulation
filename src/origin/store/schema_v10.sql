-- Schema 10 (M3 part 1): small moments between people. The numbers in act, answer, tie and role are
-- explained in store/encounters.py. Nothing here is among the events that news, search and counts
-- read. A world without a row in social_life was made before social life, and goes on without it.
-- `example`: its moments were written by hand to show a page, and nobody chose them.
CREATE TABLE social_life (id INTEGER PRIMARY KEY CHECK (id = 1), rules INTEGER NOT NULL,
  example INTEGER NOT NULL DEFAULT 0);
-- The lines this world was made with. Later edits to lines.toml never reach it.
CREATE TABLE moment_line (number INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE,
  line TEXT NOT NULL);
-- One act between two people. It has a place and a line if others could see it, and neither if not.
-- `follows` is the earlier one that it answers, such as the quarrel an apology is for.
CREATE TABLE encounter (id INTEGER PRIMARY KEY, at INTEGER NOT NULL, act INTEGER NOT NULL,
  answer INTEGER NOT NULL, tie INTEGER NOT NULL, place INTEGER, inside INTEGER, line INTEGER,
  follows INTEGER, mishap INTEGER NOT NULL DEFAULT 0,
  CHECK ((place IS NULL) = (line IS NULL) AND (place IS NULL) = (inside IS NULL)));
-- What it was for each of them: their own reasons, and how their own feelings changed. Nobody's
-- choice may read another's row. `before` is this person's previous encounter.
CREATE TABLE encounter_side (encounter_id INTEGER NOT NULL, role INTEGER NOT NULL,
  npc_id INTEGER NOT NULL, why INTEGER NOT NULL, trust INTEGER NOT NULL, affection INTEGER NOT NULL,
  resentment INTEGER NOT NULL, before INTEGER, PRIMARY KEY (encounter_id, role)) WITHOUT ROWID;
CREATE TABLE last_encounter (npc_id INTEGER PRIMARY KEY, encounter_id INTEGER NOT NULL);
-- What one person feels now about one other. `open` is the quarrel that is not settled for them.
CREATE TABLE feeling (from_id INTEGER NOT NULL, to_id INTEGER NOT NULL, trust INTEGER NOT NULL,
  affection INTEGER NOT NULL, resentment INTEGER NOT NULL, times INTEGER NOT NULL, open INTEGER,
  PRIMARY KEY (from_id, to_id)) WITHOUT ROWID;
-- Two people who will meet again soon after a quarrel.
CREATE TABLE meeting_due (at INTEGER NOT NULL, npc_id INTEGER NOT NULL, other_id INTEGER NOT NULL,
  encounter_id INTEGER NOT NULL, PRIMARY KEY (at, npc_id, other_id)) WITHOUT ROWID;
CREATE TRIGGER encounter_no_update BEFORE UPDATE ON encounter
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER encounter_no_delete BEFORE DELETE ON encounter
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER encounter_side_no_update BEFORE UPDATE ON encounter_side
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER encounter_side_no_delete BEFORE DELETE ON encounter_side
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER moment_line_no_update BEFORE UPDATE ON moment_line
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER moment_line_no_delete BEFORE DELETE ON moment_line
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END
