-- Schema 8 (M2B step A, part 2): workplaces that grow, shrink, close and open.
-- `since` is when the post was last taken or fell empty. A post with `cut_at` ends then: a date
-- still ahead means that its holder has notice. `cut_why` is explained in store/work.py.
ALTER TABLE post ADD COLUMN since INTEGER NOT NULL DEFAULT 0;
ALTER TABLE post ADD COLUMN cut_why INTEGER;
ALTER TABLE post ADD COLUMN cut_event INTEGER REFERENCES event(id);
-- How many people of each age group each reach had when the world was made.
CREATE TABLE people_served (reach INTEGER NOT NULL REFERENCES region(id),
  age_group INTEGER NOT NULL, number INTEGER NOT NULL,
  PRIMARY KEY (reach, age_group)) WITHOUT ROWID;
-- What a workplace serves, in thousandths of a post at the ages of that day. It changes only when
-- a workplace that has closed passes its own on.
CREATE TABLE workplace_need (workplace_id INTEGER NOT NULL REFERENCES workplace(id),
  occupation INTEGER NOT NULL, share INTEGER NOT NULL CHECK (share >= 0),
  PRIMARY KEY (workplace_id, occupation)) WITHOUT ROWID;
-- Each workplace's own level, which drifts slowly around 1, and how many reviews it has had.
CREATE TABLE workplace_level (workplace_id INTEGER PRIMARY KEY REFERENCES workplace(id),
  reviews INTEGER NOT NULL, level REAL NOT NULL)
