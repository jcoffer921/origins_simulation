-- Schema 6 (M2B first step): school, work and hiring.
-- Times are seconds, as everywhere. Codes are explained in store/work.py.
CREATE TABLE workplace (id INTEGER PRIMARY KEY, region_id INTEGER NOT NULL REFERENCES region(id),
  sector TEXT NOT NULL, name TEXT NOT NULL, closing_at INTEGER);
-- `grade` is what the post asks for. Whoever holds it may since have risen.
CREATE TABLE post (id INTEGER PRIMARY KEY, workplace_id INTEGER NOT NULL REFERENCES workplace(id),
  occupation INTEGER NOT NULL, grade INTEGER NOT NULL CHECK (grade BETWEEN 0 AND 2),
  holder_id INTEGER REFERENCES npc(id), openings INTEGER NOT NULL, cut_at INTEGER);
CREATE INDEX post_workplace ON post(workplace_id);
-- One short row for each job, generated or simulated. Only a present job, or one held during
-- the simulation, names its post.
CREATE TABLE job (npc_id INTEGER NOT NULL REFERENCES npc(id), started INTEGER NOT NULL,
  workplace_id INTEGER NOT NULL REFERENCES workplace(id), post_id INTEGER REFERENCES post(id),
  occupation INTEGER NOT NULL, grade INTEGER NOT NULL, experienced_at INTEGER, senior_at INTEGER,
  ended INTEGER, why INTEGER, PRIMARY KEY (npc_id, started),
  CHECK ((ended IS NULL) = (why IS NULL)), CHECK (ended IS NULL OR ended > started)) WITHOUT ROWID;
CREATE UNIQUE INDEX job_present ON job(npc_id) WHERE ended IS NULL;
-- `occupation` is 0 for school. `completed` is empty while it lasts.
CREATE TABLE education (npc_id INTEGER NOT NULL REFERENCES npc(id), started INTEGER NOT NULL,
  occupation INTEGER NOT NULL, ended INTEGER, completed INTEGER,
  PRIMARY KEY (npc_id, started), CHECK ((ended IS NULL) = (completed IS NULL))) WITHOUT ROWID;
CREATE TABLE retirement (npc_id INTEGER NOT NULL REFERENCES npc(id), retired_at INTEGER NOT NULL,
  PRIMARY KEY (npc_id, retired_at)) WITHOUT ROWID;
-- Dated periods of looking for work. An older search may be missing: that means "not recorded".
CREATE TABLE search (npc_id INTEGER NOT NULL REFERENCES npc(id), started INTEGER NOT NULL,
  ended INTEGER, result INTEGER, PRIMARY KEY (npc_id, started),
  CHECK ((ended IS NULL) = (result IS NULL))) WITHOUT ROWID;
-- Where each grown person stands today. Everyone still at school or in training has no row.
CREATE TABLE worker (npc_id INTEGER PRIMARY KEY REFERENCES npc(id), state INTEGER NOT NULL,
  since INTEGER NOT NULL, last_post INTEGER REFERENCES post(id),
  accepted INTEGER REFERENCES vacancy(id));
-- What someone earned: by training, and by work in jobs that have ended.
CREATE TABLE proficiency (npc_id INTEGER NOT NULL REFERENCES npc(id), occupation INTEGER NOT NULL,
  taught INTEGER NOT NULL, worked INTEGER NOT NULL, qualified INTEGER NOT NULL,
  PRIMARY KEY (npc_id, occupation)) WITHOUT ROWID;
CREATE TABLE household_means (household_id INTEGER PRIMARY KEY REFERENCES household(id),
  level INTEGER NOT NULL CHECK (level BETWEEN 1 AND 5), since INTEGER NOT NULL,
  cause TEXT NOT NULL);
-- Five topics (N-013), each with a position and a conviction from 0 to 100.
CREATE TABLE belief (npc_id INTEGER PRIMARY KEY REFERENCES npc(id),
  work INTEGER NOT NULL, work_conviction INTEGER NOT NULL,
  learning INTEGER NOT NULL, learning_conviction INTEGER NOT NULL,
  risk INTEGER NOT NULL, risk_conviction INTEGER NOT NULL,
  place INTEGER NOT NULL, place_conviction INTEGER NOT NULL,
  helping INTEGER NOT NULL, helping_conviction INTEGER NOT NULL);
CREATE TABLE aspiration (npc_id INTEGER NOT NULL REFERENCES npc(id), number INTEGER NOT NULL,
  entry INTEGER NOT NULL, target INTEGER NOT NULL, status TEXT NOT NULL,
  importance INTEGER NOT NULL CHECK (importance BETWEEN 0 AND 100),
  commitment INTEGER NOT NULL CHECK (commitment BETWEEN 0 AND 100),
  formed_at INTEGER NOT NULL, origin TEXT NOT NULL,
  PRIMARY KEY (npc_id, number)) WITHOUT ROWID;
-- One row for each time a post is advertised. `opening` counts them for that post.
CREATE TABLE vacancy (id INTEGER PRIMARY KEY, post_id INTEGER NOT NULL REFERENCES post(id),
  opening INTEGER NOT NULL, opened_at INTEGER NOT NULL, closes_at INTEGER NOT NULL,
  state INTEGER NOT NULL, ended_at INTEGER, holder_id INTEGER REFERENCES npc(id),
  starts_at INTEGER, cause_event_id INTEGER REFERENCES event(id), UNIQUE (post_id, opening));
CREATE INDEX vacancy_active ON vacancy(id) WHERE state < 3;
-- Kept until the round ends, then summarized in `refusal`.
CREATE TABLE application (vacancy_id INTEGER NOT NULL REFERENCES vacancy(id),
  npc_id INTEGER NOT NULL REFERENCES npc(id), applied_at INTEGER NOT NULL,
  source TEXT NOT NULL, reasons TEXT NOT NULL, state INTEGER NOT NULL, place INTEGER,
  offered_at INTEGER, reply_by INTEGER, refused_at INTEGER,
  PRIMARY KEY (vacancy_id, npc_id)) WITHOUT ROWID;
CREATE INDEX application_person ON application(npc_id);
-- Applications that did not end in a job: when they were sent and how and when they ended.
CREATE TABLE refusal (npc_id INTEGER NOT NULL REFERENCES npc(id),
  vacancy_id INTEGER NOT NULL REFERENCES vacancy(id), applied_at INTEGER NOT NULL,
  refused_at INTEGER, ended_at INTEGER NOT NULL, outcome INTEGER NOT NULL,
  PRIMARY KEY (npc_id, vacancy_id)) WITHOUT ROWID;
-- At most one significant refusal for each job search and concern. Concern 0 is preparation;
-- any other is the number of an aspiration.
CREATE TABLE refusal_mark (npc_id INTEGER NOT NULL REFERENCES npc(id), search INTEGER NOT NULL,
  concern INTEGER NOT NULL, event_id INTEGER NOT NULL REFERENCES event(id),
  PRIMARY KEY (npc_id, search, concern)) WITHOUT ROWID;
-- Household members an event touched. Never participants, and never public.
CREATE TABLE exposure (event_id INTEGER NOT NULL REFERENCES event(id),
  npc_id INTEGER NOT NULL REFERENCES npc(id), PRIMARY KEY (event_id, npc_id)) WITHOUT ROWID;
CREATE INDEX npc_household ON npc(household_id);
CREATE TRIGGER refusal_no_update BEFORE UPDATE ON refusal
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER refusal_no_delete BEFORE DELETE ON refusal
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER exposure_no_update BEFORE UPDATE ON exposure
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END;
CREATE TRIGGER exposure_no_delete BEFORE DELETE ON exposure
  BEGIN SELECT RAISE(ABORT, 'history is append-only'); END
