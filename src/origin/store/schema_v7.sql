-- Schema 7 (M2B step A, part 1): places in training.
-- How many a course takes each year, fixed when the world is made. `reach` is the region within
-- which people travel to it.
CREATE TABLE course (reach INTEGER NOT NULL REFERENCES region(id), occupation INTEGER NOT NULL,
  places INTEGER NOT NULL CHECK (places > 0), PRIMARY KEY (reach, occupation)) WITHOUT ROWID;
-- Whoever means to train in the intake of a year. `occupation` is empty until they have a place,
-- and the row goes when they begin.
CREATE TABLE applicant (npc_id INTEGER PRIMARY KEY REFERENCES npc(id),
  reach INTEGER NOT NULL REFERENCES region(id), intake INTEGER NOT NULL, occupation INTEGER,
  reasons TEXT);
CREATE TABLE training_refusal (npc_id INTEGER NOT NULL REFERENCES npc(id),
  refused_at INTEGER NOT NULL, occupation INTEGER NOT NULL,
  PRIMARY KEY (npc_id, refused_at, occupation)) WITHOUT ROWID;
CREATE TRIGGER training_refusal_no_update BEFORE UPDATE ON training_refusal
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER training_refusal_no_delete BEFORE DELETE ON training_refusal
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END
