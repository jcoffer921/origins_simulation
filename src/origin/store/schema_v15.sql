-- Schema 15 (step K1 of the kinds of case): what the older tables had no room for. Like them, this is the truth and never
-- evidence anybody has. A world whose settings have no work.theft.lies has no row here and never will.
-- Who lies about one quarter of the hour of a theft: the thief, and at most one innocent person. `claimed` is where they say they
-- were. `hides`, `source` and `with_id` say what an innocent person hides (engine/theft.py), and are empty for the thief. If
-- somebody holds another statement against them, `admits` says whether they give in. They then say that they were outside, with
-- `said_with` if that is not empty, and name `excuse`. All of that is true for an innocent person and false for the thief.
CREATE TABLE theft_story (theft_id INTEGER NOT NULL REFERENCES theft(id), npc_id INTEGER NOT NULL REFERENCES npc(id),
  quarter INTEGER NOT NULL, claimed INTEGER NOT NULL, hides INTEGER, source INTEGER, with_id INTEGER REFERENCES npc(id),
  admits INTEGER NOT NULL, excuse INTEGER NOT NULL, said_with INTEGER REFERENCES npc(id), PRIMARY KEY (theft_id, npc_id)) WITHOUT ROWID;
-- Somebody innocent whom `witness_id` saw putting something of their own away in that hour.
CREATE TABLE theft_stored (theft_id INTEGER PRIMARY KEY REFERENCES theft(id), npc_id INTEGER NOT NULL REFERENCES npc(id),
  witness_id INTEGER NOT NULL REFERENCES npc(id), quarter INTEGER NOT NULL, part INTEGER NOT NULL);
-- The hour in which the thing came back. Its place was last seen empty at `gone_at`, and the thing was found there at `back_at`.
CREATE TABLE theft_return (theft_id INTEGER PRIMARY KEY REFERENCES theft(id), day INTEGER NOT NULL, hour INTEGER NOT NULL,
  quarter INTEGER NOT NULL, gone_at INTEGER NOT NULL, back_at INTEGER NOT NULL);
-- Everybody on duty then. `talks`: whether they tell where they were, leave it out, or say nothing at all.
CREATE TABLE theft_return_there (theft_id INTEGER NOT NULL REFERENCES theft(id), npc_id INTEGER NOT NULL REFERENCES npc(id),
  first INTEGER NOT NULL, second INTEGER NOT NULL, third INTEGER NOT NULL, fourth INTEGER NOT NULL, talks INTEGER NOT NULL,
  PRIMARY KEY (theft_id, npc_id)) WITHOUT ROWID;
-- Who got a post that was advertised: their application has no row once the round is over.
CREATE INDEX vacancy_holder ON vacancy(holder_id) WHERE holder_id IS NOT NULL
