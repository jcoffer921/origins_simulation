//! What an act changes between two people: a faster copy of engine/social_changes.py, which is the
//! reference and explains every step. How strong each act works is data from the world's settings.
use crate::exact::{round, UNIT};
use crate::memory::{Memory, MARK};
use pyo3::exceptions::{PyKeyError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyString};

const DAY: i64 = 86_400;
const FAULT: i64 = 21;
// The states of store/encounters.py, as `why_code` gives them.
const OWN_FAULT: i64 = 100;
const THEIR_FAULT: i64 = 200;
const ACCEPTED: i64 = 300;
const NOT_ACCEPTED: i64 = 400;

type Effect = [f64; 3];

#[pyclass]
pub struct Changes {
    memory: Py<Memory>,
    effects: Vec<(String, String, [Effect; 2])>,
    fault: [f64; 2],
    turned_away: Option<[f64; 2]>,
    again: f64,
    days: f64,
}

/// A number of draw_raw as one in [0, 1).
fn share(number: u64) -> f64 {
    (number >> 11) as f64 * UNIT
}

fn moved(feeling: i64, strength: f64, by: f64) -> i64 {
    (feeling + round(strength * by)).clamp(0, 100)
}

#[allow(clippy::too_many_arguments)]
fn change(memory: &mut Memory, number: i64, role: i64, me: i64, other: i64, felt: i64,
          effect: Effect, drawn: u64, why: i64, opens: i64) -> PyResult<()> {
    let strength = 0.6 + 0.8 * share(drawn);
    let trust = moved(felt & 127, strength, effect[0]);
    let affection = moved(felt >> 7 & 127, strength, effect[1]);
    let resentment = moved(felt >> 14 & 127, strength, effect[2]);
    memory.felt(number, role, me, other, why, felt,
                MARK | opens << FAULT | resentment << 14 | affection << 7 | trust)
}

#[pymethods]
impl Changes {
    #[new]
    fn new(memory: Py<Memory>, rules: &Bound<PyDict>) -> PyResult<Self> {
        let rule = |name: &str| {
            rules.get_item(name)?.ok_or_else(|| PyValueError::new_err(name.to_string()))
        };
        let mut effects = Vec::new();
        for (act, outcomes) in rule("effects")?.cast::<PyDict>()?.iter() {
            let act: String = act.extract()?;
            if act == "protect" {
                continue; // it has three sides, and comes in through `feel`
            }
            for (outcome, both) in outcomes.cast::<PyDict>()?.iter() {
                effects.push((act.clone(), outcome.extract()?, both.extract()?));
            }
        }
        let turned_away = rules.get_item("turned_away")?;
        Ok(Changes {
            memory,
            effects,
            fault: rule("fault")?.extract()?,
            turned_away: turned_away.map(|rate| rate.extract()).transpose()?,
            again: rule("again")?.extract()?,
            days: rule("again_days")?.extract()?,
        })
    }

    #[allow(clippy::too_many_arguments, clippy::type_complexity)]
    fn act(&self, py: Python, number: i64, at: i64, one: i64, two: i64, act: &Bound<PyString>,
           outcome: &Bound<PyString>, mishap: bool, follows: Option<i64>, mine: i64, theirs: i64,
           mut why: i64, mut their_why: i64, drawn: [u64; 8])
        -> PyResult<(bool, Option<(i64, i64, i64)>)> {
        let (act, outcome) = (act.to_str()?, outcome.to_str()?);
        let [_, my_fault, their_fault, mine_by, theirs_by, again, days, begins] = drawn;
        let (mut opens, mut their_open) = ((mine ^ MARK) >> FAULT, (theirs ^ MARK) >> FAULT);
        let accepted = outcome == "accepted";
        let faults = match act {
            "argue" => Some(self.fault),
            "join" if outcome == "refused" => {
                Some(self.turned_away.ok_or_else(|| PyKeyError::new_err("turned_away"))?)
            }
            _ => None,
        };
        if let Some(faults) = faults {
            let blame = |drawn: u64, rate: f64| if share(drawn) < rate {
                (number << 2 | 1, OWN_FAULT)
            } else {
                (number << 2 | 2, THEIR_FAULT)
            };
            let state;
            (opens, state) = blame(my_fault, faults[0]);
            why += state;
            let state;
            (their_open, state) = blame(their_fault, faults[1]);
            their_why += state;
        } else if act == "apologize" {
            their_why += if accepted { ACCEPTED } else { NOT_ACCEPTED };
            if !mishap {
                opens = 0;
                if accepted && their_open >> 2 == follows.unwrap_or(0) {
                    their_open = 0;
                }
            }
        } else if act == "join" {
            their_why += ACCEPTED;
        }
        let kind = if mishap { "mishap" } else { act };
        let effects = self.effects.iter().find(|row| row.0 == kind && row.1 == outcome)
            .ok_or_else(|| PyKeyError::new_err((kind.to_string(), outcome.to_string())))?.2;
        let mut memory = self.memory.borrow_mut(py);
        change(&mut memory, number, 0, one, two, mine, effects[0], mine_by, why, opens)?;
        change(&mut memory, number, 1, two, one, theirs, effects[1], theirs_by, their_why, their_open)?;
        if faults.is_none() || share(again) >= self.again || memory.share(one, two, at)?.is_none() {
            return Ok((faults.is_some(), None));
        }
        let (first, second) = if share(begins) < 0.5 { (one, two) } else { (two, one) };
        let wait = (share(days) * (self.days - 1.0) * DAY as f64) as i64;
        Ok((true, Some((at + DAY + wait, first, second))))
    }

    #[allow(clippy::too_many_arguments)]
    fn feel(&self, py: Python, number: i64, role: i64, me: i64, other: i64, felt: i64,
            effect: Effect, number_drawn: u64, why: i64, opens: i64) -> PyResult<()> {
        change(&mut self.memory.borrow_mut(py), number, role, me, other, felt, effect, number_drawn,
               why, opens)
    }
}
