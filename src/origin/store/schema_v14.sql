-- Schema 14 (J2a.2a): thefts at work. A world whose settings have no work.theft has no row here and never will.
-- What is saved is the truth, and never evidence anybody has. Numbers in reason, thing, kind, what, talks and role, and the parts of
-- a place (kept, claimed, first to fourth, part), are explained in engine/theft.py. `hour`, `seen_at` and `missed_at` are quarter
-- hours since midnight of `day`; `taken` is one of the four quarters from `hour` on. `source` is the event, encounter or
-- vacancy behind the reason. `owner_id` is empty if the thing belongs to the place. `noticed` is the day it came out.
CREATE TABLE theft (id INTEGER PRIMARY KEY, day INTEGER NOT NULL, workplace_id INTEGER NOT NULL REFERENCES workplace(id),
  hour INTEGER NOT NULL, taken INTEGER NOT NULL, thief_id INTEGER NOT NULL REFERENCES npc(id), reason INTEGER NOT NULL,
  source INTEGER NOT NULL, thing INTEGER NOT NULL, kind INTEGER NOT NULL, mark INTEGER NOT NULL, owner_id INTEGER REFERENCES npc(id),
  kept INTEGER NOT NULL, seen_at INTEGER NOT NULL, seen_by INTEGER NOT NULL, missed_at INTEGER NOT NULL,
  missed_by INTEGER NOT NULL, noticed INTEGER, UNIQUE (day, workplace_id));
CREATE INDEX theft_thief ON theft(thief_id);
-- Everybody who counts in that hour, and where they were in each quarter of it. `role` says why they were there: for now they
-- are all staff on duty, and nothing may assume that they always will be. `claimed` is the thief's one lie.
CREATE TABLE theft_there (theft_id INTEGER NOT NULL REFERENCES theft(id), npc_id INTEGER NOT NULL REFERENCES npc(id),
  first INTEGER NOT NULL, second INTEGER NOT NULL, third INTEGER NOT NULL, fourth INTEGER NOT NULL, claimed INTEGER,
  talks INTEGER NOT NULL, role INTEGER NOT NULL, PRIMARY KEY (theft_id, npc_id)) WITHOUT ROWID;
-- What became of the thing. `witness_id` saw it hidden, or saw it later with whoever bought it.
CREATE TABLE theft_fate (theft_id INTEGER NOT NULL REFERENCES theft(id), number INTEGER NOT NULL, day INTEGER NOT NULL,
  what INTEGER NOT NULL, part INTEGER, buyer_id INTEGER REFERENCES npc(id), witness_id INTEGER REFERENCES npc(id),
  PRIMARY KEY (theft_id, number)) WITHOUT ROWID;
-- Free moments of a day that is not over yet, and what is still to come of a theft.
CREATE TABLE theft_thought (at INTEGER NOT NULL, npc_id INTEGER NOT NULL, which INTEGER NOT NULL,
  PRIMARY KEY (at, npc_id)) WITHOUT ROWID;
CREATE TABLE theft_due (day INTEGER NOT NULL, what INTEGER NOT NULL, theft_id INTEGER NOT NULL REFERENCES theft(id),
  PRIMARY KEY (day, what, theft_id)) WITHOUT ROWID;
-- Who worked somewhere. Only jobs held during the simulation name a post.
CREATE INDEX job_workplace ON job(workplace_id) WHERE post_id IS NOT NULL
