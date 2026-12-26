-- Schema 5 (M2B first step): smaller records that hold exactly the same facts.
-- Each distinct text is stored once. `knowledge` keeps its name and columns as a view.
CREATE TABLE term (id INTEGER PRIMARY KEY, text TEXT NOT NULL UNIQUE);
INSERT INTO term (text) SELECT fact FROM knowledge UNION SELECT value FROM knowledge
  UNION SELECT source FROM knowledge ORDER BY 1;
CREATE TABLE known (observer_id INTEGER NOT NULL, subject_id INTEGER NOT NULL,
  id INTEGER NOT NULL, fact INTEGER NOT NULL REFERENCES term(id),
  value INTEGER NOT NULL REFERENCES term(id), source INTEGER NOT NULL REFERENCES term(id),
  confidence REAL NOT NULL, observed_at INTEGER NOT NULL,
  PRIMARY KEY (observer_id, subject_id, id)) WITHOUT ROWID;
INSERT INTO known SELECT k.observer_id, k.subject_id, k.id, f.id, v.id, s.id, k.confidence,
    k.observed_at FROM knowledge k JOIN term f ON f.text = k.fact
  JOIN term v ON v.text = k.value JOIN term s ON s.text = k.source
  ORDER BY k.observer_id, k.subject_id, k.id;
DROP TABLE knowledge;
CREATE VIEW knowledge AS SELECT k.id, k.observer_id, k.subject_id, f.text AS fact,
    v.text AS value, s.text AS source, k.confidence, k.observed_at
  FROM known k JOIN term f ON f.id = k.fact JOIN term v ON v.id = k.value
  JOIN term s ON s.id = k.source;
CREATE TRIGGER term_no_update BEFORE UPDATE ON term
  BEGIN SELECT RAISE(ABORT, 'terms are append-only'); END;
CREATE TRIGGER term_no_delete BEFORE DELETE ON term
  BEGIN SELECT RAISE(ABORT, 'terms are append-only'); END;
-- Most events have no cause, and nothing looks for those by cause.
DROP INDEX event_cause;
CREATE INDEX event_cause ON event(cause_event_id) WHERE cause_event_id IS NOT NULL
