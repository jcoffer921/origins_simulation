CREATE TABLE world (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  seed INTEGER NOT NULL,
  sim_time INTEGER NOT NULL DEFAULT 0,
  cap INTEGER NOT NULL CHECK (cap > 0),
  birth_margin INTEGER NOT NULL DEFAULT 0,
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
  from_id INTEGER NOT NULL REFERENCES npc(id),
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
CREATE TRIGGER event_no_update BEFORE UPDATE ON event
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER event_no_delete BEFORE DELETE ON event
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER participant_no_update BEFORE UPDATE ON event_participant
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER participant_no_delete BEFORE DELETE ON event_participant
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
