-- Schema 4 (M2A).
-- A timer lives here only, no longer in the queue as well. `place` is its place in the
-- order in which work was queued, drawn from the same numbers as queue IDs. `mean` is the
-- average wait in force. No event-driven world is ever migrated, so the table is empty.
DROP TABLE process;
CREATE TABLE process (npc_id INTEGER NOT NULL REFERENCES npc(id), kind TEXT NOT NULL,
  occurrence INTEGER NOT NULL, mean INTEGER NOT NULL CHECK (mean > 0), place INTEGER NOT NULL,
  next_due INTEGER, remaining INTEGER,
  PRIMARY KEY (npc_id, kind),
  CHECK ((next_due IS NULL) != (remaining IS NULL))) WITHOUT ROWID;
CREATE INDEX process_due ON process(next_due, npc_id, place) WHERE next_due IS NOT NULL;
-- Every commit leaves a random mark and names the one before it, so a log can be checked
-- against the save beside it (log_check.py).
ALTER TABLE save_identity ADD COLUMN previous TEXT;
ALTER TABLE save_identity ADD COLUMN mark TEXT;
UPDATE save_identity SET previous = lower(hex(randomblob(16))),
  mark = lower(hex(randomblob(16)))
