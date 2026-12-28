//! From learning of a vacancy to being hired or refused (hiring.py).
use super::choice::{strongest, tilt, Turn};
use super::*;

impl World {
    /// Whether work used this moment.
    pub(super) fn initiative(
        &mut self,
        py: Python,
        npc: i64,
        occurrence: i64,
        average: i64,
    ) -> PyResult<bool> {
        let Some(stands) = self.stands(npc) else { return Ok(false) };
        if !self.old_enough(py, stands.2)? {
            return Ok(false);
        }
        self.count("considered", 1);
        let roll = self.draw(npc, "work", occurrence);
        let turn = self.may_act(stands, average, self.now, roll);
        if turn == Turn::Nothing || !self.known(py, npc)? {
            return Ok(false);
        }
        let p = self.person(npc);
        if turn == Turn::Leave {
            let why = self.leaving(p);
            let chance =
                self.leaves(stands, average, self.now) * tilt(&why, self.rules.leave_usual);
            if roll >= 1.0 - chance {
                self.go(py, npc, LEFT, None, None, Some(strongest(why)))?;
                return Ok(true);
            }
            return Ok(false);
        }
        let chance = self.likely(stands, average, self.now);
        if roll >= 0.95f64.min(chance * p.circumstances()) {
            return Ok(false);
        }
        if p.accepted.is_some() {
            self.look(py, npc)?;
            self.think_again(py, npc, occurrence)?
        } else if p.state == WORKING {
            self.look(py, npc)?
        } else if p.state == LOOKING {
            self.stop_looking(py, npc)?
        } else {
            self.count("searches_on_initiative", 1);
            self.start_looking(py, npc)?
        }
        Ok(true)
    }

    pub(super) fn start_looking(&mut self, py: Python, npc: i64) -> PyResult<()> {
        let now = self.now;
        if self.person(npc).state == RETIRED {
            self.cancel(py, "retire", npc)?;
            self.next_birthday(py, npc)?;
        }
        let p = self.change(npc);
        (p.state, p.searching) = (LOOKING, Some(now));
        self.put(SEARCH, [npc, now, 0], row![npc, now, None, None]);
        self.save_person(npc);
        self.count("searches_started", 1);
        self.later(now + self.rules.look_days * DAY, SEEKING, "seek", npc)?;
        self.look(py, npc)
    }

    pub(super) fn end_search(&mut self, py: Python, npc: i64, result: i64) -> PyResult<()> {
        let now = self.now;
        if let Some(began) = self.change(npc).searching.take() {
            self.put(SEARCH, [npc, began, 0], row![npc, began, now, result]);
            self.count("search_seconds", now - began);
            self.count("searches_ended", 1);
            self.cancel(py, "seek", npc)?;
        }
        Ok(())
    }

    pub(super) fn stop_looking(&mut self, py: Python, npc: i64) -> PyResult<()> {
        self.end_search(py, npc, GAVE_UP)?;
        self.count("gave_up", 1);
        let since = self.person(npc).since;
        let retired: bool = self.ask(py, "retired_since", (npc, since))?.extract()?;
        self.change(npc).state = if retired { RETIRED } else { OUT };
        self.save_person(npc);
        Ok(())
    }

    pub(super) fn seek(&mut self, py: Python, npc: i64) -> PyResult<()> {
        if !self.known(py, npc)? {
            return Ok(());
        }
        let p = self.person(npc);
        if p.state != LOOKING || p.accepted.is_some() {
            return Ok(());
        }
        self.later(self.now + self.rules.look_days * DAY, SEEKING, "seek", npc)?;
        self.look(py, npc)
    }

    pub(super) fn look(&mut self, py: Python, npc: i64) -> PyResult<()> {
        let p = self.person(npc);
        if !self.old_enough(py, p.born)? {
            return Ok(());
        }
        let employed = p.state == WORKING;
        let (four, known) = self.best(npc);
        self.count(if employed { "employed_looks" } else { "seeker_looks" }, 1);
        self.count("known", known);
        self.count("weighed", four.len() as i64);
        if four.is_empty() {
            return Ok(());
        }
        let bar = self.bar(npc);
        for vacancy in four {
            if self.worth_of(npc, vacancy) + self.feeling(npc, vacancy) < bar {
                continue;
            }
            let application = Application {
                applied: self.now,
                source: self.source.clone(),
                reasons: self.reasons(npc, vacancy),
                state: SENT,
                place: None,
                offered: None,
                reply_by: None,
                refused: None,
            };
            self.applications.insert((vacancy, npc), application);
            self.sent.entry(npc).or_default().push(vacancy);
            let applicants = &mut self.vacancies.get_mut(&vacancy).unwrap().applicants;
            let at = applicants.partition_point(|other| *other <= npc);
            applicants.insert(at, npc);
            self.save_application(vacancy, npc);
            self.count(if employed { "employed_applications" } else { "seeker_applications" }, 1);
        }
        let open = self.sent.get(&npc).map_or(0, |ids| {
            ids.iter()
                .filter(|id| matches!(self.applications[&(**id, npc)].state, SENT | OFFERED))
                .count()
        }) as i64;
        let most = self.tally.entry("most_open").or_insert(0);
        *most = open.max(*most);
        Ok(())
    }

    pub(super) fn open(&mut self, py: Python, id: i64, cause: Option<i64>) -> PyResult<()> {
        let now = self.now;
        let busy = self.by_post.contains_key(&id);
        let post = self.post(py, id)?;
        if post.holder.is_some() || post.cut_at.is_some() || busy {
            return Ok(());
        }
        post.openings += 1;
        let (opening, occupation, grade, place, reach) =
            (post.openings, post.occupation, post.grade, post.place, post.reach);
        let workplace = post.workplace;
        self.save_post(id);
        self.last_vacancy += 1;
        let (vacancy, closes) = (self.last_vacancy, now + self.rules.open_days * DAY);
        self.keep(
            vacancy,
            Vacancy {
                post: id,
                opening,
                opened: now,
                closes,
                state: OPEN,
                ended: None,
                holder: None,
                starts: None,
                cause,
                occupation,
                grade,
                place,
                reach,
                workplace,
                key: format!("{id}:{opening}"),
                applicants: vec![],
            },
        );
        self.save(vacancy);
        self.count("opened", 1);
        self.later(closes, CLOSING, "vacancy_close", vacancy)
    }

    pub(super) fn close(&mut self, py: Python, id: i64) -> PyResult<()> {
        let Some(v) = self.vacancies.get(&id) else { return Ok(()) };
        if v.state != OPEN {
            return Ok(());
        }
        let (applicants, occupation, grade, key) =
            (v.applicants.clone(), v.occupation, v.grade, v.key.clone());
        self.load(py, applicants.clone())?;
        let mut ranked: Vec<(i64, f64, f64, i64)> = vec![];
        let mut sent = 0;
        for npc in &applicants {
            if self.applications[&(id, *npc)].state != SENT {
                continue;
            }
            sent += 1;
            if self.people[npc].is_none() || !self.meets(py, *npc, occupation, grade)? {
                continue;
            }
            let p = self.person(*npc);
            let points = floor_div(
                60 * p.proficiency(occupation, self.now)
                    + 200 * p.years(occupation, self.now).min(10)
                    + 20 * p.aptitude[occupation as usize] as i64,
                100,
            );
            ranked.push((
                -points,
                self.draw(*npc, "rank", &key),
                self.draw(*npc, "rank again", &key),
                *npc,
            ));
        }
        ranked.sort_by(|a, b| a.partial_cmp(b).unwrap());
        for (place, row) in ranked.iter().enumerate() {
            self.application(id, row.3).place = Some(place as i64 + 1)
        }
        for npc in &applicants {
            self.save_application(id, *npc)
        }
        self.count("closed", 1);
        self.count("applicants", sent);
        self.vacancies.get_mut(&id).unwrap().state = CHOOSING;
        self.save(id);
        self.offer_next(py, id)
    }

    pub(super) fn pass_on(&mut self, py: Python, id: i64) -> PyResult<()> {
        let Some(v) = self.vacancies.get(&id) else { return Ok(()) };
        if v.state != CHOOSING
            || v.applicants.iter().any(|npc| self.applications[&(id, *npc)].state == OFFERED)
        {
            return Ok(());
        }
        self.offer_next(py, id)
    }

    pub(super) fn offer_next(&mut self, py: Python, id: i64) -> PyResult<()> {
        let v = &self.vacancies[&id];
        let (occupation, grade) = (v.occupation, v.grade);
        let mut ranked: Vec<(i64, i64)> = v
            .applicants
            .iter()
            .filter_map(|npc| {
                let a = &self.applications[&(id, *npc)];
                if a.state == SENT {
                    a.place.map(|place| (place, *npc))
                } else {
                    None
                }
            })
            .collect();
        ranked.sort_unstable();
        for (_, npc) in ranked {
            if !self.known(py, npc)? || !self.meets(py, npc, occupation, grade)? {
                self.application(id, npc).state = LAPSED;
                self.save_application(id, npc);
                continue;
            }
            let now = self.now;
            let mut reply_by = now + self.rules.reply_days * DAY;
            if let Some(accepted) = self.person(npc).accepted {
                reply_by =
                    reply_by.min((now + 1).max(self.vacancies[&accepted].starts.unwrap() - DAY));
            }
            let a = self.application(id, npc);
            (a.state, a.offered, a.reply_by) = (OFFERED, Some(now), Some(reply_by));
            self.save_application(id, npc);
            self.count("offers", 1);
            return self.later(reply_by, ANSWER, "reply", npc);
        }
        let v = self.vacancies.get_mut(&id).unwrap();
        (v.state, v.ended) = (UNFILLED, Some(self.now));
        let (closes, post) = (v.closes, v.post);
        self.count("unfilled", 1);
        self.summarize(py, id)?;
        let marks = floor_div(self.now - closes, MARK) + 1;
        self.later(closes + marks * MARK, NOTICE, "post_open", post)
    }

    pub(super) fn summarize(&mut self, py: Python, id: i64) -> PyResult<()> {
        let v = &self.vacancies[&id];
        let (applicants, holder, state) = (v.applicants.clone(), v.holder, v.state);
        self.load(py, applicants.clone())?;
        for npc in applicants {
            if Some(npc) != holder || state != FILLED {
                let a = &self.applications[&(id, npc)];
                if a.state == SENT && a.refused.is_none() {
                    self.refuse(py, id, npc)?
                }
                let a = &self.applications[&(id, npc)];
                let row = row![npc, id, a.applied, a.refused, self.now, a.state];
                self.put(REFUSAL, [npc, id, 0], row);
            }
            self.pending[APPLICATION].insert([id, npc, 0], None);
            self.applications.remove(&(id, npc));
            if let Some(ids) = self.sent.get_mut(&npc) {
                ids.retain(|other| *other != id)
            }
        }
        self.vacancies.get_mut(&id).unwrap().applicants.clear();
        self.save(id);
        Ok(())
    }

    pub(super) fn refuse(&mut self, py: Python, id: i64, npc: i64) -> PyResult<()> {
        self.application(id, npc).refused = Some(self.now);
        self.save_application(id, npc);
        self.count("refusals", 1);
        if !self.known(py, npc)? {
            return Ok(());
        }
        let (p, v) = (self.person(npc), &self.vacancies[&id]);
        let mut concerns = vec![];
        if self.rules.training[v.occupation as usize] >= self.rules.long_training
            && p.skill(v.occupation).is_some_and(|s| s[2] != 0)
        {
            concerns.push(0)
        }
        concerns.extend(
            p.aspirations
                .iter()
                .filter(|a| {
                    a.3 >= self.rules.important && self.step(a.1, a.2, v.occupation, v.grade) > 0
                })
                .map(|a| a.0),
        );
        if concerns.is_empty() {
            return Ok(());
        }
        let search =
            p.searching.unwrap_or_else(|| p.job.as_ref().map_or(p.since, |job| job.started));
        if !self.marks.contains_key(&(npc, search)) {
            let found: Vec<i64> = self.ask(py, "marked", (npc, search))?.extract()?;
            self.marks.insert((npc, search), found.into_iter().collect());
        }
        let marked = self.marks.get_mut(&(npc, search)).unwrap();
        let fresh: Vec<i64> =
            concerns.into_iter().filter(|concern| !marked.contains(concern)).collect();
        if fresh.is_empty() {
            return Ok(());
        }
        marked.extend(&fresh);
        let reasons = self.applications[&(id, npc)].reasons.clone();
        let event = self.event(
            "refusal",
            npc,
            format!(r#"{{"concerns": {fresh:?}, "reasons": "{reasons}", "vacancy": {id}}}"#),
            None,
        );
        self.count("significant_refusals", 1);
        for concern in fresh {
            self.put(REFUSAL_MARK, [npc, search, concern], row![npc, search, concern, event])
        }
        Ok(())
    }

    pub(super) fn reply(&mut self, py: Python, npc: i64) -> PyResult<()> {
        let mut held: Vec<i64> = self.sent.get(&npc).map_or(vec![], |ids| {
            ids.iter()
                .copied()
                .filter(|id| self.applications[&(*id, npc)].state == OFFERED)
                .collect()
        });
        held.sort_unstable();
        if !self.known(py, npc)? {
            // whoever held these offers can no longer answer
            for id in held {
                self.end_offer(id, npc, LAPSED)?
            }
            return Ok(());
        }
        let first = held.iter().map(|id| self.applications[&(*id, npc)].reply_by.unwrap()).min();
        if first.is_none_or(|first| first > self.now) {
            return Ok(());
        }
        let current = self.person(npc).accepted;
        let mut stay = self.bar(npc) - self.rules.offer_ease;
        if let Some(current) = current {
            stay = stay.max(self.on_answering(npc, current))
        }
        let best = held.iter().map(|id| (self.on_answering(npc, *id), -id)).max().unwrap();
        let chosen = if best.0 >= stay && self.old_enough(py, self.person(npc).born)? {
            Some(-best.1)
        } else {
            None
        };
        for id in held {
            if Some(id) != chosen {
                self.count("declined", 1);
                self.end_offer(id, npc, DECLINED)?;
            }
        }
        if let Some(chosen) = chosen {
            if let Some(current) = current {
                self.withdraw(npc, current, "another offer")?
            }
            self.accept(py, npc, chosen)?;
        }
        Ok(())
    }

    pub(super) fn end_offer(&mut self, id: i64, npc: i64, how: i64) -> PyResult<()> {
        self.application(id, npc).state = how;
        self.save_application(id, npc);
        self.later(self.now + DAY, CLOSING, "offer_next", id)
    }

    pub(super) fn accept(&mut self, py: Python, npc: i64, id: i64) -> PyResult<()> {
        self.application(id, npc).state = ACCEPTED;
        self.save_application(id, npc);
        let starts = self.now + self.rules.start_days * DAY;
        let v = self.vacancies.get_mut(&id).unwrap();
        (v.state, v.holder, v.starts) = (RESERVED, Some(npc), Some(starts));
        let applicants = v.applicants.clone();
        self.save(id);
        self.change(npc).accepted = Some(id);
        self.save_person(npc);
        self.count("accepted", 1);
        self.cancel(py, "seek", npc)?;
        self.later(starts, STARTING, "job_start", id)?;
        self.load(py, applicants.clone())?;
        for other in applicants {
            let a = &self.applications[&(id, other)];
            if a.state == SENT && a.refused.is_none() {
                self.refuse(py, id, other)?
            }
        }
        Ok(())
    }

    pub(super) fn think_again(&mut self, _py: Python, npc: i64, occurrence: i64) -> PyResult<()> {
        let id = self.person(npc).accepted.unwrap();
        if self.vacancies[&id].starts.unwrap() - self.now <= DAY {
            return Ok(());
        }
        let doubt = (self.draw(npc, "doubt", occurrence) * 41.0) as i64 - 20;
        if self.on_answering(npc, id) + doubt < self.bar(npc) {
            self.withdraw(npc, id, "thought again")?;
            if self.person(npc).state == LOOKING {
                self.later(self.now + self.rules.look_days * DAY, SEEKING, "seek", npc)?;
            }
        }
        Ok(())
    }

    pub(super) fn withdraw(&mut self, npc: i64, id: i64, why: &str) -> PyResult<()> {
        let reasons = self.reasons(npc, id);
        self.event(
            "job_withdrawal",
            npc,
            format!(r#"{{"reasons": "{reasons}", "vacancy": {id}, "why": "{why}"}}"#),
            None,
        );
        self.count("withdrawn", 1);
        self.change(npc).accepted = None;
        self.save_person(npc);
        self.release(id, npc, WITHDREW)
    }

    pub(super) fn release(&mut self, id: i64, npc: i64, how: i64) -> PyResult<()> {
        let v = self.vacancies.get_mut(&id).unwrap();
        (v.state, v.holder, v.starts) = (CHOOSING, None, None);
        self.save(id);
        self.end_offer(id, npc, how)
    }

    pub(super) fn start(&mut self, py: Python, id: i64) -> PyResult<()> {
        let now = self.now;
        let Some(v) = self.vacancies.get(&id) else { return Ok(()) };
        if v.state != RESERVED || v.starts != Some(now) {
            return Ok(());
        }
        let (npc, post_id, place) = (v.holder.unwrap(), v.post, v.place);
        if !self.known(py, npc)? {
            return self.release(id, npc, LAPSED);
        }
        if !self.old_enough(py, self.person(npc).born)? {
            self.change(npc).accepted = None;
            self.save_person(npc);
            if self.person(npc).state == LOOKING {
                self.later(now + self.rules.look_days * DAY, SEEKING, "seek", npc)?
            }
            return self.release(id, npc, LAPSED);
        }
        let left = self.person(npc).job.as_ref().map(|job| job.workplace);
        if left.is_some() {
            self.leave(py, npc, MOVED, None, None)?;
        }
        self.end_search(py, npc, HIRED)?;
        let post = self.post(py, post_id)?;
        (post.holder, post.since) = (Some(npc), now);
        let job = Job {
            started: now,
            workplace: post.workplace,
            post: post_id,
            occupation: post.occupation,
            grade: post.grade,
            experienced: None,
            senior: None,
            place,
        };
        self.save_post(post_id);
        self.save_job(npc, &job, None, None);
        let workplace = job.workplace;
        let p = self.change(npc);
        (p.job, p.state, p.since, p.accepted) = (Some(job), WORKING, now, None);
        self.save_person(npc);
        self.next_offer(npc)?;
        if self.rules.drop_lower && self.post(py, post_id)?.cut_at.is_none() {
            self.drop_lower(npc)?
        }
        let rivals = self.vacancies[&id]
            .applicants
            .iter()
            .filter(|other| self.applications[&(id, **other)].place.is_some())
            .count() as i64
            - 1;
        let mine = &self.applications[&(id, npc)];
        let payload = format!(
            r#"{{"applied": {}, "other_qualified_applicants": {rivals}, "reasons": "{}", "source": "{}", "vacancy": {id}}}"#,
            mine.applied, mine.reasons, mine.source
        );
        self.event("hiring", npc, payload, None);
        self.count(if left.is_some() { "hired_employed" } else { "hired_seeker" }, 1);
        if left.is_some_and(|left| left != workplace) {
            self.count("changed_employer", 1)
        }
        let v = self.vacancies.get_mut(&id).unwrap();
        (v.state, v.ended) = (FILLED, Some(now));
        self.summarize(py, id)
    }

    /// `_drop_lower` in hiring.py.
    fn drop_lower(&mut self, npc: i64) -> PyResult<()> {
        let job = self.person(npc).job.as_ref().unwrap();
        let (occupation, grade) = (job.occupation, job.grade);
        let mut ids = self.sent.get(&npc).cloned().unwrap_or_default();
        ids.sort_unstable();
        for id in ids {
            let v = &self.vacancies[&id];
            let state = self.applications[&(id, npc)].state;
            if (state != SENT && state != OFFERED) || v.occupation != occupation || v.grade >= grade {
                continue;
            }
            self.application(id, npc).place = None;
            if state == OFFERED {
                self.end_offer(id, npc, CHANGED)?
            } else {
                self.application(id, npc).state = CHANGED;
                self.save_application(id, npc)
            }
            self.count("dropped", 1)
        }
        Ok(())
    }

    fn next_offer(&mut self, npc: i64) -> PyResult<()> {
        let p = self.person(npc);
        let job = p.job.as_ref().unwrap();
        if job.held_grade() != 0 {
            return Ok(());
        }
        let worked = p.skill(job.occupation).map_or(0, |s| s[1]) + self.now - job.started;
        let years = (floor_div(worked, YEAR) + 1).max(self.rules.grade_years[1]);
        self.later(self.now + years * YEAR - worked, CIRCUMSTANCE, "promotion", npc)
    }

    /// `promotion` in hiring.py. job_rules.py decides: here is only what follows.
    pub(super) fn promotion(&mut self, py: Python, npc: i64) -> PyResult<()> {
        if !self.known(py, npc)? {
            return Ok(());
        }
        let Some(mut job) = self.person(npc).job.clone() else { return Ok(()) };
        if job.held_grade() != 0 {
            return Ok(());
        }
        let years = self.person(npc).years(job.occupation, self.now);
        let mut answer: Option<(bool, String)> = None;
        if self.post(py, job.post)?.cut_at.is_none() && self.person(npc).accepted.is_none() {
            let p = self.person(npc);
            let asked =
                (npc, job.occupation, years, p.means, p.beliefs.to_vec(), p.aspirations.clone());
            answer = self.ask(py, "promotion", asked)?.extract()?;
        }
        if let Some((accepts, reasons)) = answer {
            if accepts {
                job.experienced = Some(self.now);
                self.save_job(npc, &job, None, None);
                self.change(npc).job = Some(job);
                let payload = format!(r#"{{"grade": "experienced", "reasons": "{reasons}"}}"#);
                self.event("grade", npc, payload, None);
                self.count("promoted", 1);
                return Ok(());
            }
            let payload = format!(r#"{{"reasons": "{reasons}", "years": {years}}}"#);
            self.event("promotion_declined", npc, payload, None);
            self.count("promotions_declined", 1)
        }
        self.next_offer(npc)
    }

    fn touched(&mut self, py: Python, event: i64, npc: i64) -> PyResult<()> {
        let home: Vec<i64> = self.ask(py, "household_of", (npc,))?.extract()?;
        for other in home {
            self.put(EXPOSURE, [event, other, 0], row![event, other])
        }
        Ok(())
    }

    pub(super) fn save_job(&mut self, npc: i64, j: &Job, ended: Option<i64>, why: Option<i64>) {
        self.put(
            JOB,
            [npc, j.started, 0],
            row![
                npc,
                j.started,
                j.workplace,
                j.post,
                j.occupation,
                j.grade,
                j.experienced,
                j.senior,
                ended,
                why
            ],
        );
    }

    pub(super) fn leave(
        &mut self,
        py: Python,
        npc: i64,
        why: i64,
        note: Option<&str>,
        reasons: Option<&str>,
    ) -> PyResult<i64> {
        let now = self.now;
        let p = self.change(npc);
        let job = p.job.take().unwrap();
        let initial = job.held_grade() == 0;
        (p.last_post, p.since) = (Some(job.post), now);
        let at = p.skills.iter().position(|s| s.0 == job.occupation).unwrap_or_else(|| {
            p.skills.push((job.occupation, [0, 0, 0]));
            p.skills.len() - 1
        });
        p.skills[at].1[1] += now - job.started;
        let skill = p.skills[at].1;
        if initial {
            self.cancel(py, "promotion", npc)?
        }
        self.save_job(npc, &job, Some(now), Some(why));
        self.put(
            PROFICIENCY,
            [npc, job.occupation, 0],
            row![npc, job.occupation, skill[0], skill[1], skill[2]],
        );
        let (kind, name) = match why {
            MOVED => ("left_job", "moved"),
            LOST => ("job_loss", "lost"),
            LEFT => ("left_job", "left"),
            _ => ("retirement", "retired"),
        };
        let load = note.map_or(String::new(), |note| format!(r#""load": "{note}", "#));
        let reasons = reasons.map_or(String::new(), |found| format!(r#""reasons": "{found}", "#));
        let payload = format!(r#"{{{load}{reasons}"why": "{name}"}}"#);
        let cause = self.post(py, job.post)?.cut_event.filter(|_| why == LOST);
        let event = self.event(kind, npc, payload, cause);
        if why != MOVED {
            self.touched(py, event, npc)?
        }
        let post = self.post(py, job.post)?;
        (post.holder, post.since) = (None, now);
        self.save_post(job.post);
        self.open(py, job.post, Some(event))?;
        Ok(event)
    }

    pub(super) fn depart(
        &mut self,
        py: Python,
        npc: i64,
        payload: Option<Arc<str>>,
    ) -> PyResult<()> {
        let (why, note, post): (i64, Option<String>, Option<i64>) =
            self.ask(py, "told", (payload.as_deref(),))?.extract()?;
        self.go(py, npc, why, note, post, None)
    }

    /// Leave with no new job (`depart` in hiring.py).
    fn go(
        &mut self,
        py: Python,
        npc: i64,
        why: i64,
        note: Option<String>,
        ends: Option<i64>,
        reasons: Option<Arc<str>>,
    ) -> PyResult<()> {
        let stays = |p: &Person| match (&p.job, ends) {
            (None, _) => true,
            (Some(_), None) => p.accepted.is_some(),
            (Some(job), Some(post)) => job.post != post,
        };
        if !self.known(py, npc)?
            || stays(self.person(npc))
            || (why == STOPPED && !self.may_retire(py, npc)?)
        {
            self.count("departures_skipped", 1);
            return Ok(());
        }
        let started = self.person(npc).job.as_ref().unwrap().started;
        self.leave(py, npc, why, note.as_deref(), reasons.as_deref())?;
        self.count(
            match why {
                LOST => "departed_lost",
                LEFT => "departed_left",
                STOPPED => "departed_retired",
                _ => "departed_moved",
            },
            1,
        );
        if why == STOPPED {
            self.put(RETIREMENT, [npc, self.now, 0], row![npc, self.now]);
            self.change(npc).state = RETIRED;
        } else {
            let now = self.now;
            if self.person(npc).accepted.is_some() {
                // between two jobs, with the next one arranged
                let p = self.change(npc);
                (p.state, p.searching) = (LOOKING, Some(now));
                self.put(SEARCH, [npc, now, 0], row![npc, now, None, None]);
                self.count("searches_started", 1);
                self.save_person(npc);
                return Ok(());
            }
            self.change(npc).state = OUT;
            if why == LOST && self.may_retire(py, npc)? {
                let purpose = format!("retire on losing a job {}", self.now);
                if self.retires(py, npc, &purpose)? {
                    return Ok(());
                }
            }
            let born = self.person(npc).born;
            let share = if why == LOST { self.rules.lost_at_once } else { self.rules.left_at_once };
            let chance = share * by_age((self.now - born) as f64 / YEAR as f64, &self.rules.older);
            if self.old_enough(py, born)? && self.draw(npc, "look at once", started) < chance {
                self.count("searches_at_once", 1);
                return self.start_looking(py, npc);
            }
        }
        self.save_person(npc);
        Ok(())
    }

    fn may_retire(&self, py: Python, npc: i64) -> PyResult<bool> {
        self.reached(py, self.person(npc).born, RETIRES_FROM)
    }

    fn next_birthday(&mut self, py: Python, npc: i64) -> PyResult<()> {
        let born = self.person(npc).born;
        let when = self.ask(py, "following_birthday", (born, self.now))?.extract()?;
        self.later(when, CIRCUMSTANCE, "retire", npc)
    }

    pub(super) fn birthday(&mut self, py: Python, npc: i64) -> PyResult<()> {
        if !self.known(py, npc)?
            || self.person(npc).state == RETIRED
            || !self.may_retire(py, npc)?
        {
            return Ok(());
        }
        if self.person(npc).accepted.is_none() && self.person(npc).since != self.now {
            let born = self.person(npc).born;
            let age: i64 = self.ask(py, "age", (born, self.now))?.extract()?;
            if self.retires(py, npc, &format!("retire at {age}"))? {
                return Ok(());
            }
        }
        self.next_birthday(py, npc)
    }

    fn retires(&mut self, py: Python, npc: i64, purpose: &str) -> PyResult<bool> {
        self.count("thought_of_retiring", 1);
        let (now, p) = (self.now, self.person(npc));
        let why = self.retiring(p);
        let a_year = by_age((now - p.born) as f64 / YEAR as f64, &self.rules.retire);
        let chance = -(-a_year * tilt(&why, self.rules.retire_usual)).exp_m1();
        if self.draw(npc, purpose, 0) >= chance {
            return Ok(false);
        }
        let reasons = strongest(why);
        if self.person(npc).state == WORKING {
            self.go(py, npc, STOPPED, None, None, Some(reasons))?;
            return Ok(true);
        }
        if self.person(npc).state == LOOKING {
            self.stop_looking(py, npc)?
        }
        if self.person(npc).state != RETIRED {
            let payload = format!(r#"{{"reasons": "{reasons}", "why": "retired"}}"#);
            let event = self.event("retirement", npc, payload, None);
            self.touched(py, event, npc)?;
            self.count("retired_out_of_work", 1);
            self.put(RETIREMENT, [npc, now, 0], row![npc, now]);
            self.change(npc).state = RETIRED;
        }
        self.save_person(npc);
        Ok(true)
    }

    /// School and training. education.py reads, decides and writes: nobody in them has a place
    /// in this memory yet.
    pub(super) fn study(&mut self, py: Python, kind: &str, subject: i64) -> PyResult<()> {
        type Found = (Vec<(String, i64, String)>, Vec<(i64, i64, String, i64)>, Vec<i64>);
        let (events, later, entering): Found =
            self.ask(py, "study", (kind, subject, self.now))?.extract()?;
        for (name, npc, payload) in events {
            self.event(listed(&LEARNING, &name)?, npc, payload, None);
        }
        for (when, priority, name, npc) in later {
            self.later(when, priority, listed(&KINDS, &name)?, npc)?
        }
        for npc in entering {
            self.enter(py, npc)?
        }
        Ok(())
    }

    pub(super) fn enter(&mut self, py: Python, npc: i64) -> PyResult<()> {
        if matches!(self.people.get(&npc), Some(Some(_))) {
            return Ok(());
        }
        // Python writes down whoever is not there yet, and says when anyone under 16 may begin.
        let (admitted, wait): (bool, Option<i64>) =
            self.ask(py, "enter", (npc, self.now))?.extract()?;
        if let Some(birthday) = wait {
            return self.later(birthday, ENDING, "work_entry", npc);
        }
        if !admitted {
            return Ok(());
        }
        self.people.remove(&npc);
        self.known(py, npc)?;
        self.count("entered", 1);
        if self.draw(npc, "look at once", self.now) < self.rules.education_at_once {
            self.count("searches_after_education", 1);
            self.start_looking(py, npc)?;
        }
        Ok(())
    }

    /// Workplaces that grow, shrink, close and open. workplaces.py reads and decides, from what
    /// is written down here first. What touches a job or a vacancy is done here.
    pub(super) fn workplace(&mut self, py: Python, kind: &str, place: i64) -> PyResult<()> {
        type Found = (
            Vec<(String, Option<i64>, String, Vec<i64>)>,
            Vec<(i64, i64, Option<usize>)>,
            Vec<(i64, i64, i64, i64, usize)>,
            Vec<i64>,
            Vec<(i64, i64, String, i64)>,
        );
        self.settle(py, place)?;
        let (told, cut, notices, opened, later): Found =
            self.ask(py, "workplace", (kind, place, self.now))?.extract()?;
        let mut events = vec![];
        for (name, npc, payload, staff) in told {
            let name = listed(&OF_WORKPLACES, &name)?;
            events.push(match npc {
                Some(npc) => self.event(name, npc, payload, None),
                None => self.event_at(name, payload, staff),
            })
        }
        for (post, why, event) in cut {
            self.cut(py, post, why, event.map(|at| events[at]))?
        }
        for (id, holder, ends, why, event) in notices {
            let post = self.post(py, id)?;
            (post.cut_at, post.cut_why, post.cut_event) = (Some(ends), Some(why), Some(events[event]));
            self.save_post(id);
            self.count("notices_given", 1);
            let payload = format!(r#"{{"post": {id}, "why": "lost"}}"#);
            self.later_with(ends, ENDING, "job_end", holder, Some(payload.into()))?;
        }
        for post in opened {
            self.count("posts_opened", 1);
            self.open(py, post, None)?
        }
        for (when, priority, name, subject) in later {
            self.later(when, priority, listed(&KINDS, &name)?, subject)?
        }
        Ok(())
    }

    fn cut(&mut self, py: Python, post_id: i64, why: i64, event: Option<i64>) -> PyResult<()> {
        let now = self.now;
        self.count("empty_posts_cut", 1);
        let post = self.post(py, post_id)?;
        (post.cut_at, post.cut_why, post.cut_event) = (Some(now), Some(why), event);
        self.save_post(post_id);
        let Some(id) = self.by_post.get(&post_id).copied() else { return Ok(()) };
        let (applicants, holder) =
            (self.vacancies[&id].applicants.clone(), self.vacancies[&id].holder);
        for npc in applicants {
            let state = self.applications[&(id, npc)].state;
            if state != OFFERED && state != ACCEPTED {
                continue;
            }
            if state == ACCEPTED && holder == Some(npc) && self.known(py, npc)? {
                self.change(npc).accepted = None;
                self.save_person(npc);
                self.event("hiring_cancelled", npc, format!(r#"{{"vacancy": {id}}}"#), None);
                if self.person(npc).state == LOOKING {
                    self.later(now + self.rules.look_days * DAY, SEEKING, "seek", npc)?;
                }
            }
            self.application(id, npc).state = LAPSED;
        }
        let v = self.vacancies.get_mut(&id).unwrap();
        (v.state, v.ended, v.holder, v.starts) = (CUT, Some(now), None, None);
        self.summarize(py, id)
    }
}
