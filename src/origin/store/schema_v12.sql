-- Schema 12 (J1): hours of work, saved with each post. A world whose settings have no
-- work.schedules was made before, has no row here and goes on without.
-- `pattern` names an entry of the world's own settings. `call_week` is the week of the cycle in which
-- whoever holds the post is on call. Later hours for a post would be a new row with a later from_at.
CREATE TABLE post_shift (post_id INTEGER NOT NULL REFERENCES post(id), from_at INTEGER NOT NULL,
  pattern TEXT NOT NULL, turn INTEGER NOT NULL, call_week INTEGER,
  PRIMARY KEY (post_id, from_at)) WITHOUT ROWID;
-- What a workplace must keep staffed. `kind` names an entry of the settings, `rank` its place in line
-- for the people who are there.
CREATE TABLE service (workplace_id INTEGER NOT NULL REFERENCES workplace(id), rank INTEGER NOT NULL,
  kind TEXT NOT NULL, from_at INTEGER NOT NULL, PRIMARY KEY (workplace_id, rank)) WITHOUT ROWID;
CREATE TABLE workplace_size (workplace_id INTEGER PRIMARY KEY REFERENCES workplace(id), size TEXT NOT NULL);
-- Why a post got its hours, or was the one to go: the hours a week of cover it brought or took.
-- `what`: 1 opened, 2 cut. For developers only.
CREATE TABLE staffing_choice (post_id INTEGER NOT NULL REFERENCES post(id), at INTEGER NOT NULL,
  what INTEGER NOT NULL, hours REAL NOT NULL, PRIMARY KEY (post_id, at, what)) WITHOUT ROWID;
CREATE TRIGGER post_shift_no_update BEFORE UPDATE ON post_shift
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER post_shift_no_delete BEFORE DELETE ON post_shift
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END
