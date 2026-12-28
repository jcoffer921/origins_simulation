//! Timers, levels of detail and reviews (processes.py, levels.py, routine.py).
use super::*;

impl World {
    pub(super) fn fire(
        &mut self,
        py: Python,
        npc: i64,
        initiative: bool,
        occurrence: i64,
        mean: i64,
    ) -> PyResult<()> {
        let kind = if initiative { "initiative" } else { "chance" };
        let due = self.now + wait(self.seed, npc, kind, occurrence + 1, mean);
        self.set_timer(npc, initiative, occurrence + 1, mean, due);
        if initiative {
            if !self.initiative(py, npc, occurrence, mean)? {
                self.free.push((self.now, npc, occurrence));
            }
            return Ok(());
        }
        if self.draw(npc, "placeholder:raise", occurrence) < self.rules.p_escalate
            && self.level(py, npc)?.0 == "background"
        {
            self.set_level(npc, "active", "placeholder_chance");
            self.cancel(py, "routine", npc)?;
            self.later(self.now + self.rules.active_review, ROUTINE, "routine", npc)?;
        }
        Ok(())
    }

    pub(super) fn level(&mut self, py: Python, npc: i64) -> PyResult<(String, i64)> {
        if !self.levels.contains_key(&npc) {
            let found = self.ask(py, "level", (npc,))?.extract()?;
            self.levels.insert(npc, found);
        }
        Ok(self.levels[&npc].clone())
    }

    pub(super) fn set_level(&mut self, npc: i64, level: &str, reason: &str) {
        self.levels.insert(npc, (level.into(), self.now));
        self.changed_levels.insert(npc);
        self.event(
            "level_change",
            npc,
            format!(r#"{{"level": "{level}", "reason": "{reason}"}}"#),
            None,
        );
    }

    pub(super) fn review(&mut self, py: Python, npc: i64) -> PyResult<()> {
        let (mut level, since) = self.level(py, npc)?;
        if level != "background" && self.now - since >= self.rules.quiet_decay {
            level = if level == "high_impact" { "active" } else { "background" }.into();
            self.set_level(npc, &level, "quiet");
        }
        if level != "background" {
            let interval =
                if level == "active" { self.rules.active_review } else { self.rules.high_review };
            self.later(self.now + interval, ROUTINE, "routine", npc)?;
        }
        Ok(())
    }

    pub(super) fn age_rate(&mut self, py: Python, npc: i64) -> PyResult<()> {
        // Averages, the next birthday and the calendar stay in Python.
        type Found = ([i64; 2], [Option<(i64, i64, i64, i64)>; 2], Option<i64>, bool);
        let (means, saved, birthday, sixty): Found =
            self.ask(py, "age_rate", (npc, self.now))?.extract()?;
        for (at, initiative) in [(0, false), (1, true)] {
            let (occurrence, old, place, due) = match self.timers.get(&(npc, initiative)) {
                Some(found) => *found,
                None => saved[at]
                    .ok_or_else(|| PyRuntimeError::new_err("a living person without a timer"))?,
            };
            if means[at] != old {
                self.gone.insert(place);
                let due = self.now + rescaled(due - self.now, old, means[at]);
                self.set_timer(npc, initiative, occurrence, means[at], due);
            }
        }
        if let Some(due) = birthday {
            self.later(due, CIRCUMSTANCE, "age_rate", npc)?
        }
        if sixty {
            self.birthday(py, npc)?
        }
        Ok(())
    }
}
