//! Whom somebody turns to, and what they do: a faster copy of engine/social_choice.py, which is the
//! reference and explains every step. What may be done, how much it weighs and the reasons given are
//! data from there. An act added in Python needs no change here, unless it needs a new circumstance.
use crate::exact::{raw, sum, UNIT};
use crate::memory::{Memory, MARK, NEIGHBORS, OPEN};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyString, PyTuple};
use std::collections::HashMap;

const OWN: i64 = 1 << 21;
const MOST: f64 = 3.0; // social_rules.py
const QUALITY: f64 = 1.5;
const BEST_KNOWN: usize = 5;
const QUALITIES: usize = 4; // how many social_rules.py has
const WAYS: [&str; 6] =
    ["household", "family", "neighbors", "coworkers", "former coworkers", "schoolmates"];

/// What a set of traits does to one of social_rules.ASKED, or the quality that decides instead.
enum Leaning {
    Says(f64, Py<PyString>),
    Quality(usize),
}

struct Mind {
    traits: usize,
    qualities: [f64; QUALITIES],
}

struct Row {
    weight: f64,
    hurt: f64,
    asked: Option<usize>,
    act: Py<PyString>,
    resentment: bool,
    otherwise: Py<PyString>,
    fond: i64,
}

type Ways = (f64, Vec<(usize, f64)>);

#[pyclass]
pub struct Choice {
    memory: Py<Memory>,
    seed: i64,
    ways: Vec<Ways>,
    starts: Vec<f64>,
    chance: f64,
    unsettled: f64,
    options: Vec<Vec<Row>>,
    minds: Vec<Mind>, // numbered as in Memory
    leanings: Vec<Vec<Leaning>>,
    names: Vec<Py<PyString>>, // of the qualities
    ties: Vec<Py<PyString>>,
    nothing: Py<PyString>,
    resentment: Py<PyString>,
}

fn by_quality(value: f64) -> (f64, bool) {
    let off = (value - 0.5) * 2.0 * (QUALITY - 1.0);
    let factor = if off >= 0.0 { 1.0 + off } else { 1.0 / (1.0 - off) };
    (factor, factor > 1.2)
}

/// social_rules.decide, from (weight, times by personality).
fn decide(options: &mut [(f64, f64)], roll: f64) -> usize {
    let most = options.iter().map(|option| option.1).fold(f64::MIN, f64::max);
    let widest = most / options.iter().map(|option| option.1).fold(f64::MAX, f64::min);
    let shrink = if widest > MOST { Some(MOST.ln() / widest.ln()) } else { None };
    for option in options.iter_mut() {
        option.0 *= shrink.map_or(option.1, |shrink| option.1.powf(shrink));
    }
    let mut left = roll * sum(options.iter().map(|option| option.0));
    for (number, option) in options.iter().enumerate() {
        left -= option.0;
        if left < 0.0 {
            return number;
        }
    }
    options.len() - 1
}

impl Choice {
    fn leaning(&self, py: Python, number: usize, which: usize) -> (f64, Py<PyString>) {
        let mind = &self.minds[number];
        match &self.leanings[mind.traits][which] {
            Leaning::Says(factor, why) => (*factor, why.clone_ref(py)),
            Leaning::Quality(quality) => {
                let (factor, strong) = by_quality(mind.qualities[*quality]);
                let why = if strong { &self.names[*quality] } else { &self.nothing };
                (factor, why.clone_ref(py))
            }
        }
    }
}

#[pymethods]
impl Choice {
    #[new]
    #[allow(clippy::too_many_arguments)]
    fn new(py: Python, memory: Py<Memory>, seed: i64, rules: &Bound<PyDict>,
           ways: Vec<Ways>, options: Vec<Vec<Bound<PyTuple>>>, minds: &Bound<PyDict>,
           qualities: Vec<f64>, leaning: &Bound<PyDict>, no_traits: Bound<PyTuple>,
           names: Vec<Bound<PyString>>) -> PyResult<Self> {
        let rule = |name: &str| {
            rules.get_item(name)?.ok_or_else(|| PyValueError::new_err(name.to_string()))
        };
        let [close, others, _]: [f64; 3] = rule("starts")?.extract()?;
        let read = |set: &Bound<PyTuple>| -> PyResult<Vec<Leaning>> {
            set.iter().map(|one| Ok(match one.extract::<usize>() {
                Ok(quality) => Leaning::Quality(quality),
                Err(_) => {
                    let (factor, why): (f64, Bound<PyString>) = one.extract()?;
                    Leaning::Says(factor, why.unbind())
                }
            })).collect()
        };
        let average: [f64; QUALITIES] = qualities[..QUALITIES].try_into().expect("all qualities");
        let mut leanings = vec![read(&no_traits)?];
        let mut sets: HashMap<usize, usize> = HashMap::new(); // one object for each set of traits
        let mut found = Vec::new();
        {
            let memory = memory.borrow(py);
            found.resize_with(memory.count(), || Mind { traits: 0, qualities: average });
            for (id, first) in minds.iter() {
                if let Some(number) = memory.known(id.extract()?) {
                    let first: usize = first.extract()?;
                    let own = qualities[first..first + QUALITIES].try_into().expect("all qualities");
                    found[number as usize].qualities = own;
                }
            }
            for (id, set) in leaning.iter() {
                let Some(number) = memory.known(id.extract()?) else { continue };
                let place = match sets.get(&(set.as_ptr() as usize)) {
                    Some(place) => *place,
                    None => {
                        leanings.push(read(set.cast::<PyTuple>()?)?);
                        sets.insert(set.as_ptr() as usize, leanings.len() - 1);
                        leanings.len() - 1
                    }
                };
                found[number as usize].traits = place;
            }
        }
        let row = |row: &Bound<PyTuple>| -> PyResult<Row> {
            #[allow(clippy::type_complexity)]
            let (weight, hurt, asked, (act, resentment, otherwise, fond)): (
                f64, f64, Option<usize>, (Bound<PyString>, bool, Bound<PyString>, i64)) =
                row.extract()?;
            Ok(Row { weight, hurt, asked, act: act.unbind(), resentment,
                     otherwise: otherwise.unbind(), fond })
        };
        Ok(Choice {
            memory,
            seed,
            ways,
            starts: (0..6).map(|way| if way < NEIGHBORS { close } else { others }).collect(),
            chance: rule("chance_draws")?.extract::<f64>()? * UNIT,
            unsettled: rule("unsettled_draws")?.extract()?,
            options: options.iter().map(|rows| rows.iter().map(row).collect())
                .collect::<PyResult<_>>()?,
            minds: found,
            leanings,
            names: names.into_iter().map(Bound::unbind).collect(),
            ties: WAYS.iter().map(|tie| PyString::intern(py, tie).unbind()).collect(),
            nothing: PyString::intern(py, "").unbind(),
            resentment: PyString::intern(py, "resentment").unbind(),
        })
    }

    fn lean(&self, py: Python, id: i64, which: usize) -> PyResult<(f64, Py<PyString>)> {
        let number = self.memory.borrow(py).number(id)?;
        Ok(self.leaning(py, number, which))
    }

    #[allow(clippy::type_complexity)]
    fn whom(&self, py: Python, at: i64, me: i64, which: i64, roll: f64, shares: (f64, f64, f64))
        -> PyResult<Option<(i64, Py<PyString>, Option<i64>)>> {
        let mut memory = self.memory.borrow_mut(py);
        let (grown, one, two, three, four, five, six) = memory.around(me, at)?;
        let mut reached = if grown { 64 } else { 0 };
        for (way, count) in [one, two, three, four, five, six].into_iter().enumerate() {
            if count > 0 {
                reached |= 1 << way;
            }
        }
        let (together, ways) = &self.ways[reached];
        let Some(&(mut way, _)) = ways.last() else { return Ok(None) };
        let mut left = roll * together;
        for (one, weight) in ways {
            left -= weight;
            if left < 0.0 {
                way = *one;
                break;
            }
        }
        let (mut fit, known) = memory.there(way, shares)?;
        let mut pulled: Vec<(f64, i64)> = Vec::with_capacity(known.len());
        for (other, feeling) in &known {
            let settle = if (feeling ^ MARK) >> OPEN != 0 { self.unsettled } else { 0.0 };
            let draws = (feeling >> 7 & 127) - (feeling >> 14 & 127);
            pulled.push((draws as f64 + settle, *other));
        }
        let of = |other: i64| pulled.iter().find(|one| one.1 == other).map(|one| one.0);
        if pulled.len() <= BEST_KNOWN {
            fit.extend(pulled.iter().map(|one| one.1));
        } else {
            let mut best = pulled.clone();
            best.sort_unstable_by(|a, b| b.0.total_cmp(&a.0).then(a.1.cmp(&b.1)));
            fit.extend(best[..BEST_KNOWN].iter().map(|one| one.1));
        }
        fit.sort_unstable();
        fit.dedup();
        let mut other = fit[0];
        if fit.len() > 1 {
            let mut best = -1000.0;
            let numbers = raw(self.seed, me, "social whom", which);
            for (&one, number) in fit.iter().zip(numbers) {
                let start = of(one).unwrap_or(self.starts[way]);
                let draws = self.chance * (number >> 11) as f64 + start;
                if draws > best {
                    (best, other) = (draws, one);
                }
            }
        }
        let school = way == NEIGHBORS && memory.classmates(me, other, at)?;
        let tie = &self.ties[if school { WAYS.len() - 1 } else { way }];
        let felt = known.iter().find(|one| one.0 == other).map(|one| one.1);
        Ok(Some((other, tie.clone_ref(py), felt)))
    }

    #[allow(clippy::too_many_arguments)]
    fn act(&self, py: Python, at: i64, me: i64, other: i64, tie: &str, felt: i64, roll: f64,
           again: bool) -> PyResult<(Py<PyString>, Py<PyString>)> {
        let memory = self.memory.borrow(py);
        let (number, playmates) = (memory.number(me)?, memory.playmates(me, other, at)?);
        let resentment = felt >> 14 & 127;
        let close = tie == WAYS[0] || tie == WAYS[1];
        let rows = &self.options[
            close as usize + 2 * again as usize + if felt & OWN != 0 { 4 } else { 0 } + 8 * playmates];
        let mind = &self.minds[number];
        let leanings = &self.leanings[mind.traits];
        let mut options: Vec<(f64, f64)> = rows.iter().map(|row| {
            let factor = row.asked.map_or(1.0, |asked| match &leanings[asked] {
                Leaning::Says(factor, _) => *factor,
                Leaning::Quality(quality) => by_quality(mind.qualities[*quality]).0,
            });
            (row.weight + resentment as f64 * row.hurt, factor)
        }).collect();
        let row = &rows[decide(&mut options, roll)];
        let mut why = match row.asked {
            _ if row.resentment && resentment >= 20 => self.resentment.clone_ref(py),
            Some(asked) => self.leaning(py, number, asked).1,
            None => self.nothing.clone_ref(py),
        };
        if why.bind(py).is_empty()? && felt >> 7 & 127 >= row.fond {
            why = row.otherwise.clone_ref(py);
        }
        Ok((row.act.clone_ref(py), why))
    }
}
