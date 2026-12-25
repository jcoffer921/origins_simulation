-- Schema 3 (M1 corrective pass).
-- Which save file this is. Every created, copied or upgraded file gets its own. Each
-- commit counts itself here, which puts this row into the log: a log therefore always
-- says which save it belongs to.
CREATE TABLE save_identity (id INTEGER PRIMARY KEY CHECK (id = 1), save_id TEXT NOT NULL,
  commits INTEGER NOT NULL DEFAULT 0);
INSERT INTO save_identity (id, save_id) VALUES (1, lower(hex(randomblob(16))));
-- The order in which facts were published, so a later publication never renumbers an
-- earlier one. Facts published before this table existed keep their old order.
CREATE TABLE disclosure_order (seq INTEGER PRIMARY KEY AUTOINCREMENT,
  event_id INTEGER NOT NULL, fact TEXT NOT NULL, UNIQUE (event_id, fact));
INSERT INTO disclosure_order (event_id, fact)
  SELECT event_id, fact FROM disclosure ORDER BY event_id, fact;
CREATE TRIGGER disclosure_is_ordered AFTER INSERT ON disclosure
  BEGIN INSERT INTO disclosure_order (event_id, fact) VALUES (NEW.event_id, NEW.fact); END;
CREATE TRIGGER disclosure_order_no_update BEFORE UPDATE ON disclosure_order
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER disclosure_order_no_delete BEFORE DELETE ON disclosure_order
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END
