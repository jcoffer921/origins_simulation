//! How a person sees work, and which notices suit them best (job_rules.py, desk.py).
use super::*;

/// What one firing of someone's own initiative could lead to.
#[derive(PartialEq)]
pub(super) enum Turn {
    Look,
    Leave,
    Nothing,
}

/// One per cent more or less likely than average for each point above `usual`.
pub(super) fn tilt(found: &[(i64, i64)], usual: i64) -> f64 {
    let points: i64 = found.iter().map(|part| part.0).sum();
    MOST.min(0.4f64.max(1.0 + (points - usual) as f64 / 100.0))
}

/// The three parts that counted most, as `reason:points`.
pub(super) fn strongest(mut parts: Vec<(i64, i64)>) -> Arc<str> {
    parts.retain(|part| part.0 != 0);
    parts.sort_by_key(|part| (-part.0.abs(), part.1));
    parts[..parts.len().min(3)]
        .iter()
        .map(|(points, reason)| format!("{reason}:{points}"))
        .collect::<Vec<_>>()
        .join(",")
        .into()
}

impl World {
    pub(super) fn reached(&self, py: Python, born: i64, years: i64) -> PyResult<bool> {
        let lived = self.now - born - years * YEAR;
        if lived.abs() > 3 * DAY {
            return Ok(lived > 0);
        }
        self.ask(py, "old_enough", (born, self.now, years))?.extract()
    }
    pub(super) fn old_enough(&self, py: Python, born: i64) -> PyResult<bool> {
        self.reached(py, born, self.rules.youngest)
    }

    pub(super) fn leaves(
        &self,
        stands: (i64, i64, i64, Option<i64>),
        average: i64,
        now: i64,
    ) -> f64 {
        let (state, _, born, accepted) = stands;
        if state != WORKING || accepted.is_some() {
            return 0.0;
        }
        by_age((now - born) as f64 / YEAR as f64, &self.rules.leave) * average as f64 / YEAR as f64
    }

    pub(super) fn may_act(
        &self,
        stands: (i64, i64, i64, Option<i64>),
        average: i64,
        now: i64,
        roll: f64,
    ) -> Turn {
        if roll < self.likely(stands, average, now) * MOST {
            Turn::Look
        } else if roll >= 1.0 - self.leaves(stands, average, now) * MOST {
            Turn::Leave
        } else {
            Turn::Nothing
        }
    }

    /// (points, reason) for giving up a job with no other.
    pub(super) fn leaving(&self, p: &Person) -> Vec<(i64, i64)> {
        let (job, b, mut room) = (p.job.as_ref().unwrap(), &p.beliefs, ASPIRATIONS_LIMIT);
        let belief = floor_div((50 - b[0]) * b[1] + (b[4] - 50) * b[5], 250);
        let mut found = vec![(5 * p.means, 7), (belief, 6)];
        for (number, entry, target, importance, _) in &p.aspirations {
            let towards = self.step(*entry, *target, job.occupation, job.held_grade());
            let points = floor_div(towards * importance, 20).clamp(-room, room);
            if points != 0 {
                found.push((-points, 10 + number));
                room -= points.abs();
            }
        }
        found
    }

    /// (points, reason) for retiring, in work or out of it.
    pub(super) fn retiring(&self, p: &Person) -> Vec<(i64, i64)> {
        let worked: i64 = p.skills.iter().map(|s| s.1[1]).sum::<i64>()
            + p.job.as_ref().map_or(0, |job| self.now - job.started);
        let mut found = vec![
            (8 * p.means, 7),
            (floor_div(worked, YEAR).min(50), 9),
            (floor_div((50 - p.beliefs[0]) * p.beliefs[1], 125), 6),
        ];
        found.extend(p.aspirations.iter().map(|a| (-floor_div(a.3, 20), 10 + a.0)));
        found
    }

    pub(super) fn likely(
        &self,
        stands: (i64, i64, i64, Option<i64>),
        average: i64,
        now: i64,
    ) -> f64 {
        let (state, since, born, accepted) = stands;
        let rules = &self.rules;
        let age = (now - born) as f64 / YEAR as f64;
        let rate = if accepted.is_some() {
            rules.reconsider
        } else {
            match state {
                WORKING => by_age(age, &rules.look),
                LOOKING => rules.stop_looking,
                RETIRED => rules.return_retired,
                _ => {
                    by_age((now - since) as f64 / YEAR as f64, &rules.back)
                        * by_age(age, &rules.older)
                }
            }
        };
        rate * average as f64 / YEAR as f64
    }

    pub(super) fn allowed(&self, p: &Person, occupation: i64, grade: i64) -> bool {
        let qualified = p.skill(occupation).is_some_and(|s| s[2] != 0);
        (qualified || self.rules.training[occupation as usize] == 0)
            && p.years(occupation, self.now) >= self.rules.grade_years[grade as usize]
    }
    pub(super) fn meets(
        &self,
        py: Python,
        npc: i64,
        occupation: i64,
        grade: i64,
    ) -> PyResult<bool> {
        let p = self.person(npc);
        Ok(self.old_enough(py, p.born)? && self.allowed(p, occupation, grade))
    }

    pub(super) fn step(&self, entry: i64, target: i64, occupation: i64, grade: i64) -> i64 {
        if entry == MASTER {
            return if occupation == target { 1 + grade } else { -1 };
        }
        self.rules.steps[entry as usize][occupation as usize][grade as usize]
    }

    /// (points, reason). Reasons 10 and above are the person's own aspirations.
    pub(super) fn parts(
        &self,
        p: &Person,
        occupation: i64,
        grade: i64,
        away: bool,
    ) -> Vec<(i64, i64)> {
        let wage = self.rules.wage[occupation as usize] + grade;
        let mut found = Vec::with_capacity(12);
        found.push((floor_div(p.proficiency(occupation, self.now), 5), 1));
        found.push((p.aptitude[occupation as usize] as i64 / 10, 2));
        found.push((wage * (3 + (4 - p.means).max(0)), 3));
        if away {
            found.push((-p.travel(), 4))
        }
        if p.skill(occupation).is_some_and(|s| s[1] != 0 || s[2] != 0) {
            found.push((8, 5))
        }
        if self.rules.helping[occupation as usize] {
            found.push((floor_div((p.beliefs[8] - 50) * p.beliefs[9], 1000), 6));
        }
        for (number, entry, target, importance, commitment) in &p.aspirations {
            let towards = self.step(*entry, *target, occupation, grade);
            if towards != 0 {
                let mut points = floor_div(towards * importance, 20);
                if towards > 0 && (away || wage < 3) {
                    points += floor_div(*commitment, 20)
                }
                found.push((points, 10 + number));
            }
        }
        found
    }
    pub(super) fn worth(&self, p: &Person, occupation: i64, grade: i64, away: bool) -> i64 {
        let (mut total, mut own) = (0, 0);
        for (points, reason) in self.parts(p, occupation, grade, away) {
            if reason >= 10 {
                own += points
            } else {
                total += points
            }
        }
        total + own.clamp(-ASPIRATIONS_LIMIT, ASPIRATIONS_LIMIT)
    }
    pub(super) fn worth_of(&self, npc: i64, vacancy: i64) -> i64 {
        let (p, v) = (self.person(npc), &self.vacancies[&vacancy]);
        self.worth(p, v.occupation, v.grade, v.place != p.home)
    }
    pub(super) fn feeling(&self, npc: i64, vacancy: i64) -> i64 {
        (self.draw(npc, "want", &self.vacancies[&vacancy].key) * 25.0) as i64 - 12
    }
    pub(super) fn on_answering(&self, npc: i64, vacancy: i64) -> i64 {
        self.worth_of(npc, vacancy)
            + self.feeling(npc, vacancy)
            + (self.draw(npc, "answer", &self.vacancies[&vacancy].key) * 17.0) as i64
            - 8
    }
    pub(super) fn reasons(&self, npc: i64, vacancy: i64) -> Arc<str> {
        let (p, v) = (self.person(npc), &self.vacancies[&vacancy]);
        strongest(self.parts(p, v.occupation, v.grade, v.place != p.home))
    }
    pub(super) fn bar(&self, npc: i64) -> i64 {
        let p = self.person(npc);
        let Some(job) = &p.job else { return self.rules.seeker_bar + 3 * (p.means - 3) };
        let settled = (self.draw(npc, "settled", job.started) * 25.0) as i64 - 12;
        let safe = floor_div((50 - p.beliefs[4]) * p.beliefs[5], 1000);
        settled
            + safe
            + self.worth(p, job.occupation, job.held_grade(), job.place != p.home)
            + self.rules.stay_bonus
    }

    pub(super) fn best(&self, npc: i64) -> (Vec<i64>, i64) {
        let (p, limit) = (self.person(npc), self.rules.weighed);
        let applied = self.sent.get(&npc).map_or(&[][..], |ids| &ids[..]);
        let mut found: Vec<(i64, i64)> = vec![];
        for occupation in 1..self.rules.training.len() as i64 {
            let Some(kinds) = self.notices.get(&(p.reach, occupation)) else { continue };
            for (grade, place, ids) in kinds {
                if !self.allowed(p, occupation, *grade) {
                    continue;
                }
                let points = self.worth(p, occupation, *grade, *place != p.home);
                for id in ids {
                    if !applied.contains(id) && Some(self.vacancies[id].post) != p.last_post {
                        found.push((-points, *id))
                    }
                }
            }
        }
        if found.len() > limit {
            found.sort_unstable();
            let edge = found[limit - 1].0;
            if found[limit].0 == edge {
                let sure = found.iter().position(|row| row.0 == edge).unwrap();
                let mut tied: Vec<(f64, i64)> = found[sure..]
                    .iter()
                    .take_while(|row| row.0 == edge)
                    .map(|row| (self.draw(npc, "alike", &self.vacancies[&row.1].key), row.1))
                    .collect();
                tied.sort_by(|a, b| a.partial_cmp(b).unwrap());
                found.truncate(sure);
                found.extend(tied[..limit - sure].iter().map(|row| (edge, row.1)));
            }
            found.truncate(limit);
        }
        (
            found.into_iter().map(|row| row.1).collect(),
            self.known.get(&p.reach).copied().unwrap_or(0),
        )
    }
}
