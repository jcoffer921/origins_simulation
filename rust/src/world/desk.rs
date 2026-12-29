//! People, posts and notices held in memory during an advance (desk.py).
use super::choice::Turn;
use super::*;

impl World {
    pub(super) fn put(&mut self, table: usize, key: [i64; 3], row: Vec<Value>) {
        self.pending[table].insert(key, Some(row));
    }

    pub(super) fn prepare(&mut self, py: Python, items: &[Reverse<Item>]) -> PyResult<()> {
        let mut wanted = vec![];
        for Reverse(item) in items {
            let npc = item.key.2;
            match &item.what {
                What::Queued { kind, .. }
                    if matches!(&**kind, "seek" | "reply" | "job_end" | "retire" | "promotion") =>
                {
                    wanted.push(npc)
                }
                What::Timer { initiative: true, occurrence, mean } => {
                    if let Some(stands) = self.stands(npc) {
                        let roll = self.draw(npc, "work", occurrence);
                        if self.may_act(stands, *mean, item.key.0, roll) != Turn::Nothing {
                            wanted.push(npc)
                        }
                    }
                }
                _ => {}
            }
        }
        self.load(py, wanted)
    }

    pub(super) fn load(&mut self, py: Python, mut wanted: Vec<i64>) -> PyResult<()> {
        wanted.retain(|npc| !self.people.contains_key(npc));
        if wanted.is_empty() {
            return Ok(());
        }
        wanted.sort_unstable();
        wanted.dedup();
        for npc in &wanted {
            self.people.insert(*npc, None);
        }
        for row in self.ask(py, "load", (wanted,))?.try_iter()? {
            let (who, mind, beliefs, aptitude, skills, aspirations, job, searching): Loaded =
                row?.extract()?;
            self.people.insert(
                who.0,
                Some(Person {
                    home: who.1,
                    reach: who.2,
                    born: who.3,
                    state: who.4,
                    since: who.5,
                    last_post: who.6,
                    accepted: who.7,
                    ambition: mind.0,
                    adaptability: mind.1,
                    means: mind.2,
                    beliefs,
                    aptitude,
                    aspirations,
                    searching,
                    skills: skills.into_iter().map(|s| (s.0, [s.1, s.2, s.3])).collect(),
                    job: job.map(|j| Job {
                        started: j.0,
                        workplace: j.1,
                        post: j.2,
                        occupation: j.3,
                        grade: j.4,
                        experienced: j.5,
                        senior: j.6,
                        place: j.7,
                    }),
                }),
            );
        }
        Ok(())
    }

    /// Whether there is such a grown, living person. Loads them if need be.
    pub(super) fn known(&mut self, py: Python, npc: i64) -> PyResult<bool> {
        self.load(py, vec![npc])?;
        Ok(self.people[&npc].is_some())
    }
    pub(super) fn person(&self, npc: i64) -> &Person {
        self.people[&npc].as_ref().unwrap()
    }
    pub(super) fn change(&mut self, npc: i64) -> &mut Person {
        self.people.get_mut(&npc).unwrap().as_mut().unwrap()
    }

    pub(super) fn stands(&self, npc: i64) -> Option<(i64, i64, i64, Option<i64>)> {
        match self.people.get(&npc) {
            Some(Some(p)) => Some((p.state, p.since, p.born, p.accepted)),
            _ => self.standing.get(&npc).copied(),
        }
    }

    pub(super) fn keep(&mut self, id: i64, vacancy: Vacancy) {
        self.by_post.insert(vacancy.post, id);
        if vacancy.state == OPEN {
            let kinds = self.notices.entry((vacancy.reach, vacancy.occupation)).or_default();
            match kinds.iter_mut().find(|k| k.0 == vacancy.grade && k.1 == vacancy.place) {
                Some(kind) => kind.2.push(id),
                None => kinds.push((vacancy.grade, vacancy.place, vec![id])),
            }
            *self.known.entry(vacancy.reach).or_insert(0) += 1;
        }
        self.vacancies.insert(id, vacancy);
    }

    /// It is no longer among the open notices, if it was.
    pub(super) fn take_down(&mut self, id: i64) {
        let Some(v) = self.vacancies.get(&id) else { return };
        let (reach, occupation, grade, place) = (v.reach, v.occupation, v.grade, v.place);
        if let Some(kinds) = self.notices.get_mut(&(reach, occupation)) {
            if let Some(kind) = kinds.iter_mut().find(|k| k.0 == grade && k.1 == place) {
                if let Some(at) = kind.2.iter().position(|other| *other == id) {
                    kind.2.swap_remove(at);
                    *self.known.get_mut(&reach).unwrap() -= 1;
                }
            }
            kinds.retain(|kind| !kind.2.is_empty());
        }
    }

    /// Writes the vacancy down, and takes it off the notices once it is no longer open.
    pub(super) fn save(&mut self, id: i64) {
        let v = &self.vacancies[&id];
        let row = row![
            id, v.post, v.opening, v.opened, v.closes, v.state, v.ended, v.holder, v.starts,
            v.cause
        ];
        let (state, post) = (v.state, v.post);
        self.unwritten.entry(v.workplace).or_default()[1].insert(id);
        self.put(VACANCY, [id, 0, 0], row);
        if state != OPEN {
            self.take_down(id)
        }
        if state >= FILLED {
            self.vacancies.remove(&id);
            self.by_post.remove(&post);
        }
    }

    pub(super) fn save_person(&mut self, npc: i64) {
        let p = self.person(npc);
        let row = row![npc, p.state, p.since, p.last_post, p.accepted];
        self.put(WORKER, [npc, 0, 0], row);
    }

    pub(super) fn save_application(&mut self, vacancy: i64, npc: i64) {
        let a = &self.applications[&(vacancy, npc)];
        let row = row![
            vacancy, npc, a.applied, &a.source, &a.reasons, a.state, a.place, a.offered,
            a.reply_by, a.refused
        ];
        self.put(APPLICATION, [vacancy, npc, 0], row);
    }
    pub(super) fn application(&mut self, vacancy: i64, npc: i64) -> &mut Application {
        self.applications.get_mut(&(vacancy, npc)).unwrap()
    }

    pub(super) fn post(&mut self, py: Python, id: i64) -> PyResult<&mut Post> {
        if !self.posts.contains_key(&id) {
            type Row = (
                (i64, i64, i64, Option<i64>, i64),
                (Option<i64>, i64, Option<i64>, Option<i64>),
                (i64, i64),
            );
            let (r, end, at): Row = self.ask(py, "post", (id,))?.extract()?;
            self.posts.insert(
                id,
                Post {
                    workplace: r.0,
                    occupation: r.1,
                    grade: r.2,
                    holder: r.3,
                    openings: r.4,
                    cut_at: end.0,
                    since: end.1,
                    cut_why: end.2,
                    cut_event: end.3,
                    place: at.0,
                    reach: at.1,
                },
            );
        }
        Ok(self.posts.get_mut(&id).unwrap())
    }
    pub(super) fn save_post(&mut self, id: i64) {
        let p = &self.posts[&id];
        let row = row![
            id,
            p.workplace,
            p.occupation,
            p.grade,
            p.holder,
            p.openings,
            p.cut_at,
            p.since,
            p.cut_why,
            p.cut_event
        ];
        self.unwritten.entry(p.workplace).or_default()[0].insert(id);
        self.put(POST, [id, 0, 0], row);
    }
}
