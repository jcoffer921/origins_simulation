-- Schema 2 (M1). New tables only, so a schema-1 digest stays comparable.
CREATE TABLE world_policy (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  scheduling TEXT NOT NULL CHECK (scheduling IN ('quarterly','event')),
  calendar TEXT NOT NULL,
  rules_version INTEGER NOT NULL,
  preset TEXT,
  preset_version INTEGER,
  settings TEXT NOT NULL,
  settings_assumed INTEGER NOT NULL CHECK (settings_assumed IN (0, 1)));
CREATE TABLE world_revision (id INTEGER PRIMARY KEY CHECK (id = 1),
  revision INTEGER NOT NULL);
INSERT INTO world_revision VALUES (1, 0);
CREATE TABLE command_record (operation_id TEXT PRIMARY KEY, payload_hash TEXT NOT NULL,
  result TEXT NOT NULL);
CREATE TABLE person_name (npc_id INTEGER NOT NULL REFERENCES npc(id),
  since INTEGER NOT NULL, given TEXT NOT NULL, family TEXT NOT NULL,
  PRIMARY KEY (npc_id, since)) WITHOUT ROWID;
CREATE TABLE process (npc_id INTEGER NOT NULL REFERENCES npc(id), kind TEXT NOT NULL,
  generation INTEGER NOT NULL, occurrence INTEGER NOT NULL,
  next_due INTEGER, remaining INTEGER,
  PRIMARY KEY (npc_id, kind),
  CHECK ((next_due IS NULL) != (remaining IS NULL))) WITHOUT ROWID;
CREATE TABLE event_meta (event_id INTEGER PRIMARY KEY REFERENCES event(id),
  rule_version INTEGER NOT NULL,
  origin TEXT NOT NULL CHECK (origin IN ('initialization','simulation')));
CREATE TABLE event_link (event_id INTEGER NOT NULL REFERENCES event(id),
  cause_event_id INTEGER NOT NULL REFERENCES event(id), role TEXT NOT NULL,
  PRIMARY KEY (event_id, cause_event_id), CHECK (cause_event_id < event_id)) WITHOUT ROWID;
CREATE TABLE disclosure (event_id INTEGER NOT NULL REFERENCES event(id),
  fact TEXT NOT NULL, public_from INTEGER NOT NULL, value TEXT,
  PRIMARY KEY (event_id, fact)) WITHOUT ROWID;
CREATE TRIGGER event_link_no_update BEFORE UPDATE ON event_link
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER event_link_no_delete BEFORE DELETE ON event_link
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER disclosure_no_update BEFORE UPDATE ON disclosure
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER disclosure_no_delete BEFORE DELETE ON disclosure
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END
