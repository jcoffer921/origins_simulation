-- Schema 16 (step 3 of the friends plan): engine/friends.py. Friendship is each person's own view and is saved nowhere, and a
-- group is whoever keeps coming to the same regular meeting. A world whose settings have no social.friends has no row here.
-- Invitations, first meetings and asking why are rows of `encounter` without a place or a line, with both sides' own reasons.
-- Two people who spent time together of their own accord. `known` is how well they know each other, and `highest_one` the most
-- affection that the first ever had for the other. All as they stood at `settled`: what time did since is worked out from it.
CREATE TABLE bond (one_id INTEGER NOT NULL, two_id INTEGER NOT NULL, known INTEGER NOT NULL, most_known INTEGER NOT NULL,
  highest_one INTEGER NOT NULL, highest_two INTEGER NOT NULL, settled INTEGER NOT NULL, PRIMARY KEY (one_id, two_id),
  CHECK (one_id < two_id)) WITHOUT ROWID;
-- A meeting that goes on by itself once agreed: saved once when it begins and once when it ends. No place: at somebody's home,
-- which no player learns. `every`: once in so many weeks. `encounter_id`: what it came of, empty for one from before the world.
CREATE TABLE regular (id INTEGER PRIMARY KEY, place INTEGER, weekday INTEGER NOT NULL, every INTEGER NOT NULL,
  since INTEGER NOT NULL, until INTEGER, encounter_id INTEGER);
-- Who comes to it, and since when. `why` is why somebody stopped, and is empty for whoever was left over when it ended.
-- `quarrel` is the argument after which they stopped. `asked` is when somebody asked them why.
CREATE TABLE regular_member (regular_id INTEGER NOT NULL REFERENCES regular(id), npc_id INTEGER NOT NULL REFERENCES npc(id),
  joined INTEGER NOT NULL, left_at INTEGER, why INTEGER, quarrel INTEGER, asked INTEGER,
  PRIMARY KEY (regular_id, npc_id, joined)) WITHOUT ROWID;
CREATE INDEX regular_member_person ON regular_member(npc_id);
-- Where the two of an accepted invitation met. No place: at somebody's home.
CREATE TABLE meeting (encounter_id INTEGER PRIMARY KEY, place INTEGER);
CREATE TABLE gathering (id INTEGER PRIMARY KEY, host_id INTEGER NOT NULL REFERENCES npc(id), place INTEGER, made INTEGER NOT NULL,
  held_at INTEGER NOT NULL, came INTEGER NOT NULL);
CREATE INDEX gathering_host ON gathering(host_id);
-- Every day it was ever to be on, and when the host chose that.
CREATE TABLE gathering_day (gathering_id INTEGER NOT NULL REFERENCES gathering(id), number INTEGER NOT NULL, at INTEGER NOT NULL,
  day INTEGER NOT NULL, PRIMARY KEY (gathering_id, number)) WITHOUT ROWID;
-- Who was asked, which of its days they were told last, what they answered (0 nothing, 1 they come, 2 they don't), whether they
-- came, and how the affection of the two for each other changed by it.
CREATE TABLE gathering_guest (gathering_id INTEGER NOT NULL REFERENCES gathering(id), npc_id INTEGER NOT NULL REFERENCES npc(id),
  told INTEGER NOT NULL, answer INTEGER NOT NULL, came INTEGER NOT NULL, fond INTEGER NOT NULL, host_fond INTEGER NOT NULL,
  PRIMARY KEY (gathering_id, npc_id)) WITHOUT ROWID;
-- What is agreed and not over yet. `what` is explained in engine/friends.py.
CREATE TABLE friend_due (at INTEGER NOT NULL, npc_id INTEGER NOT NULL, other_id INTEGER NOT NULL, number INTEGER NOT NULL,
  what INTEGER NOT NULL, PRIMARY KEY (at, npc_id, other_id, number, what)) WITHOUT ROWID
