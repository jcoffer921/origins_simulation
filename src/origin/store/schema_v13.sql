-- Schema 13 (J2a): what each workplace is and the property it uses. A world whose settings have no
-- work.places was made before, has no row here and goes on without.
-- `kind` names an entry of the world's own settings. A property stays when the place that used it closes, and
-- the next one there is a workplace of its own. `ownership` is a label only: nobody owns anything yet.
CREATE TABLE property (id INTEGER PRIMARY KEY, region_id INTEGER NOT NULL REFERENCES region(id));
CREATE TABLE workplace_kind (workplace_id INTEGER PRIMARY KEY REFERENCES workplace(id), kind TEXT NOT NULL,
  property_id INTEGER NOT NULL REFERENCES property(id), ownership TEXT NOT NULL);
