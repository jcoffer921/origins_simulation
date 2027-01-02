//! What the step between people remembers: a faster and smaller copy of engine/social_memory.py,
//! which is the reference and explains every question. Facts only. Whom somebody turns to and
//! what they do is chosen in choosing.rs, what that changes is in changing.rs, and every other rule
//! is in Python (engine/social.py).
use pyo3::exceptions::{PyKeyError, PyValueError};
use pyo3::prelude::*;
use std::collections::HashMap;

const YEAR: i64 = 31_557_600;
const ALWAYS: i64 = 1 << 62;
const NOBODY: u32 = u32::MAX;
const HOUSEHOLD: usize = 0;
const FAMILY: usize = 1;
pub const NEIGHBORS: usize = 2;
const COWORKERS: usize = 3;
const FORMER: usize = 4;
const SCHOOLMATES: usize = 5;

struct Job {
    place: i64,
    started: i64,
    ended: i64,
}

struct Feeling {
    about: i64,
    value: i64,
    times: i64,
    changed: bool,
}

type Side = (i64, i64, i64, i64, i64, i64, i64, Option<i64>);
type Felt = (i64, i64, i64, i64, i64, i64, Option<i64>);
pub const MARK: i64 = 1 << 62;
pub const OPEN: i64 = 23;

/// People are numbered in the order of their IDs. Every list holds those numbers.
struct Person {
    id: i64,
    born: i64,
    died: i64,
    six: i64,
    teen: i64,
    grown: i64,
    home: i64,
    house: u32,
    near: u32,
    elsewhere: Box<[u32]>,
    siblings: Box<[u32]>, // of the young, the elder first
    jobs: Vec<Job>,
    school: Option<(i64, i64, i64)>,
    kept: bool,
    feelings: Vec<Feeling>,
    last: Option<i64>,
}

impl Person {
    fn here(&self, at: i64) -> bool {
        self.six <= at && at <= self.died
    }
    fn job(&self, at: i64) -> Option<i64> {
        self.jobs.iter().find(|job| job.started < at && at <= job.ended).map(|job| job.place)
    }
    fn year(&self, at: i64) -> Option<i64> {
        self.school.filter(|s| s.1 < at && at <= s.2).map(|s| s.0)
    }
}

struct Group {
    begins: i64,
    ends: i64,
    people: Vec<u32>,
}

type Key = (usize, i64, i64);

#[pyclass]
pub struct Memory {
    year_of: Py<PyAny>,
    years: HashMap<i64, i64>,
    former: i64,
    since: i64,
    numbers: Vec<u32>, // ID -> number
    people: Vec<Person>,
    houses: HashMap<i64, u32>,
    members: Vec<Vec<u32>>,
    nears: Vec<Vec<u32>>,
    staff: HashMap<i64, Vec<u32>>,
    classes: HashMap<(i64, i64), Vec<u32>>,
    moved: HashMap<(i64, i64), (i64, i64)>, // (settlement, year) -> (from when, where it goes)
    comes: HashMap<(i64, i64), Vec<i64>>,
    groups: HashMap<Key, Group>,
    // What `around` was last asked, for `there`.
    me: u32,
    household: Vec<u32>,
    family: Vec<u32>,
    asked: [Option<Key>; 6],
    // What `rows` gives next. A person is listed once for each of their feelings that changed.
    sides: Vec<Side>,
    changed: Vec<u32>,
}

fn insert(list: &mut Vec<u32>, one: u32) {
    if let Err(place) = list.binary_search(&one) {
        list.insert(place, one);
    }
}

impl Memory {
    pub fn count(&self) -> usize {
        self.people.len()
    }

    pub fn known(&self, id: i64) -> Option<u32> {
        let found = usize::try_from(id).ok().and_then(|id| self.numbers.get(id));
        found.copied().filter(|number| *number != NOBODY)
    }

    pub fn number(&self, id: i64) -> PyResult<usize> {
        self.known(id).map(|n| n as usize).ok_or_else(|| PyKeyError::new_err(id))
    }

    fn of(&self, id: i64) -> PyResult<&Person> {
        Ok(&self.people[self.number(id)?])
    }

    fn feelings(&mut self, id: i64) -> PyResult<&mut Person> {
        let number = self.number(id)?;
        let person = &mut self.people[number];
        if person.kept { Ok(person) } else { Err(PyKeyError::new_err(id)) }
    }

    /// Makes sure that the group is in memory as it is on this date.
    fn those(&mut self, key: Key, at: i64) -> usize {
        if let Some(group) = self.groups.get(&key) {
            if group.begins <= at && at < group.ends {
                return group.people.len();
            }
        }
        let mut group = Group { begins: -ALWAYS, ends: ALWAYS, people: Vec::new() };
        let people = &self.people;
        let mut add = |number: u32, first: i64, last: i64| {
            let person = &people[number as usize];
            let (first, last) = (first.max(person.six), last.min(person.died + 1));
            if first >= last {
                return;
            }
            for edge in [first, last] {
                if edge > at {
                    group.ends = group.ends.min(edge);
                } else {
                    group.begins = group.begins.max(edge);
                }
            }
            if first <= at && at < last {
                group.people.push(number);
            }
        };
        let (kind, of, part) = key;
        if kind == COWORKERS {
            for &number in self.staff.get(&of).into_iter().flatten() {
                for job in &people[number as usize].jobs {
                    if job.place == of && job.ended >= self.since {
                        add(number, job.started + 1, job.ended + 1);
                    }
                }
            }
        } else if kind == SCHOOLMATES {
            for year in part - 1..=part + 1 {
                let until = self.moved.get(&(of, year)).map_or(ALWAYS, |found| found.0);
                let others = self.comes.get(&(of, year)).into_iter().flatten();
                let others = others.map(|home| (*home, self.moved[&(*home, year)].0, ALWAYS));
                for (home, first, last) in std::iter::once((of, -ALWAYS, until)).chain(others) {
                    for &number in self.classes.get(&(home, year)).into_iter().flatten() {
                        let (_, started, ended) = people[number as usize].school.expect("a pupil");
                        add(number, first.max(started + 1), last.min(ended + 1));
                    }
                }
            }
        } else {
            for &number in &self.nears[of as usize] {
                let birthday = people[number as usize].grown;
                if part == 1 {
                    add(number, birthday, ALWAYS);
                } else {
                    add(number, -ALWAYS, birthday);
                }
            }
        }
        group.people.shrink_to_fit();
        let size = group.people.len();
        self.groups.insert(key, group);
        size
    }

    fn school_town(&self, home: i64, year: i64, at: i64) -> i64 {
        match self.moved.get(&(home, year)) {
            Some(&(from, town)) if from <= at => town,
            _ => home,
        }
    }

    fn class_changed(&mut self, home: i64, year: i64) {
        for town in [home, self.school_town(home, year, ALWAYS)] {
            for middle in year - 1..=year + 1 {
                self.groups.remove(&(SCHOOLMATES, town, middle));
            }
        }
    }

    fn are_classmates(&self, a: &Person, b: &Person, at: i64) -> bool {
        match (a.year(at), b.year(at)) {
            (Some(one), Some(two)) => {
                self.school_town(a.home, one, at) == self.school_town(b.home, two, at)
            }
            _ => false,
        }
    }
}

#[pymethods]
impl Memory {
    #[new]
    fn new(year_of: Py<PyAny>, former_years: i64) -> Self {
        Memory {
            year_of,
            years: HashMap::new(),
            former: former_years * YEAR,
            since: 0,
            numbers: Vec::new(),
            people: Vec::new(),
            houses: HashMap::new(),
            members: Vec::new(),
            nears: Vec::new(),
            staff: HashMap::new(),
            classes: HashMap::new(),
            moved: HashMap::new(),
            comes: HashMap::new(),
            groups: HashMap::new(),
            me: 0,
            household: Vec::new(),
            family: Vec::new(),
            asked: [None; 6],
            sides: Vec::new(),
            changed: Vec::new(),
        }
    }

    // Reading

    fn people(&mut self, rows: &Bound<PyAny>, young: i64, birthdays: &Bound<PyAny>)
        -> PyResult<usize> {
        for row in rows.try_iter()? {
            let (id, born, died, home, house): (i64, i64, Option<i64>, i64, i64) = row?.extract()?;
            let place = usize::try_from(id).map_err(|_| PyValueError::new_err("an ID below 0"))?;
            if self.people.last().is_some_and(|before| before.id >= id) {
                return Err(PyValueError::new_err("people come in the order of their IDs"));
            }
            let (six, teen, grown) = if born < young { (born, born, born) }
                                     else { birthdays.call1((born,))?.extract()? };
            let number = self.people.len() as u32;
            self.numbers.resize(place + 1, NOBODY);
            self.numbers[place] = number;
            let next = self.members.len() as u32;
            let house = *self.houses.entry(house).or_insert(next);
            if house == next {
                self.members.push(Vec::new());
            }
            self.members[house as usize].push(number);
            self.people.push(Person {
                id,
                born,
                died: died.unwrap_or(ALWAYS),
                six,
                teen,
                grown,
                home,
                house,
                near: NOBODY,
                elsewhere: Box::default(),
                siblings: Box::default(),
                jobs: Vec::new(),
                school: None,
                kept: false,
                feelings: Vec::new(),
                last: None,
            });
        }
        Ok(self.people.len())
    }

    fn neighbors(&mut self, groups: Vec<Vec<i64>>) {
        for houses in groups {
            let mut near = Vec::new();
            for house in houses {
                if let Some(&house) = self.houses.get(&house) {
                    near.extend_from_slice(&self.members[house as usize]);
                }
            }
            for &number in &near {
                self.people[number as usize].near = self.nears.len() as u32;
            }
            self.nears.push(near);
        }
    }

    fn families(&mut self, rows: &Bound<PyAny>) -> PyResult<()> {
        let mut children: HashMap<i64, Vec<u32>> = HashMap::new();
        let mut parents: Vec<Vec<i64>> = vec![Vec::new(); self.people.len()];
        for row in rows.try_iter()? {
            let (parent, child): (i64, i64) = row?.extract()?;
            if let Some(child) = self.known(child) {
                children.entry(parent).or_default().push(child);
                parents[child as usize].push(parent);
            }
        }
        for number in 0..self.people.len() {
            let mut found: Vec<u32> = Vec::new();
            found.extend(children.get(&self.people[number].id).into_iter().flatten());
            for parent in &parents[number] {
                found.extend(&children[parent]);
                found.extend(self.known(*parent));
            }
            let house = &self.members[self.people[number].house as usize];
            found.retain(|other| !house.contains(other));
            found.sort_unstable();
            found.dedup();
            if self.people[number].grown != self.people[number].born {
                let all = parents[number].iter().flat_map(|parent| &children[parent]);
                let mut siblings: Vec<u32> = all.copied().filter(|one| *one != number as u32).collect();
                siblings.sort_unstable_by_key(|one| (self.people[*one as usize].born, *one));
                siblings.dedup();
                self.people[number].siblings = siblings.into_boxed_slice();
            }
            self.people[number].elsewhere = found.into_boxed_slice();
        }
        Ok(())
    }

    fn work(&mut self, rows: &Bound<PyAny>, since: i64) -> PyResult<()> {
        self.since = since;
        for row in rows.try_iter()? {
            let (id, place, started, ended): (i64, i64, i64, Option<i64>) = row?.extract()?;
            let Some(number) = self.known(id) else { continue };
            let ended = ended.unwrap_or(ALWAYS);
            let jobs = &mut self.people[number as usize].jobs;
            jobs.retain(|old| old.started != started);
            if jobs.len() > 1 {
                // Of the jobs that ended before `since`, only the last can still matter.
                let past = jobs.iter().filter(|old| old.ended < since);
                let past = past.map(|old| (old.ended, old.place)).max();
                jobs.retain(|old| old.ended >= since || Some((old.ended, old.place)) == past);
            }
            jobs.push(Job { place, started, ended });
            self.groups.remove(&(COWORKERS, place, 0));
            if ended >= since {
                insert(self.staff.entry(place).or_default(), number);
            }
        }
        Ok(())
    }

    fn moves(&mut self, rows: Vec<(i64, i64, i64, i64)>) {
        for (home, year, at, town) in rows {
            self.moved.insert((home, year), (at, town));
            self.comes.entry((town, year)).or_default().push(home);
        }
    }

    fn pupils(&mut self, py: Python, rows: &Bound<PyAny>) -> PyResult<()> {
        for row in rows.try_iter()? {
            let (id, started, ended): (i64, i64, Option<i64>) = row?.extract()?;
            let Some(number) = self.known(id) else { continue };
            let year = match self.years.get(&started) {
                Some(year) => *year,
                None => {
                    let year = self.year_of.call1(py, (started,))?.extract(py)?;
                    self.years.insert(started, year);
                    year
                }
            };
            let person = &mut self.people[number as usize];
            let home = person.home;
            if person.school.is_none() {
                insert(self.classes.entry((home, year)).or_default(), number);
            }
            person.school = Some((year, started, ended.unwrap_or(ALWAYS)));
            self.class_changed(home, year);
        }
        Ok(())
    }

    /// Somebody died at this second. Every group they were in is worked out again.
    fn died(&mut self, id: i64, at: i64) {
        let Some(number) = self.known(id) else { return }; // born since this was read
        let person = &mut self.people[number as usize];
        person.died = at;
        for part in 0..2 {
            self.groups.remove(&(NEIGHBORS, person.near as i64, part));
        }
        for job in &person.jobs {
            self.groups.remove(&(COWORKERS, job.place, 0));
        }
        let (home, school) = (person.home, person.school);
        if let Some((year, _, _)) = school {
            self.class_changed(home, year);
        }
    }

    // Facts of one date

    fn person(&self, id: i64) -> PyResult<(i64, i64)> {
        self.of(id).map(|person| (person.born, person.home))
    }

    fn here(&self, id: i64, at: i64) -> bool {
        self.known(id).is_some_and(|number| self.people[number as usize].here(at))
    }

    fn grown(&self, id: i64, at: i64) -> PyResult<bool> {
        Ok(at >= self.of(id)?.grown)
    }

    fn job(&self, id: i64, at: i64) -> PyResult<Option<i64>> {
        Ok(self.of(id)?.job(at))
    }

    fn last_job(&self, id: i64, at: i64) -> PyResult<Option<i64>> {
        let past = self.of(id)?.jobs.iter().filter(|j| at - self.former <= j.ended && j.ended < at);
        Ok(past.map(|job| (job.ended, job.place)).max().map(|found| found.1))
    }

    fn year(&self, id: i64, at: i64) -> PyResult<Option<i64>> {
        Ok(self.of(id)?.year(at))
    }

    pub fn classmates(&self, one: i64, two: i64, at: i64) -> PyResult<bool> {
        Ok(self.are_classmates(self.of(one)?, self.of(two)?, at))
    }

    fn family(&self, one: i64, two: i64) -> PyResult<bool> {
        let (a, b) = (self.of(one)?, self.number(two)?);
        Ok(a.house == self.people[b].house || a.elsewhere.contains(&(b as u32)))
    }

    fn siblings(&self, id: i64) -> PyResult<Vec<i64>> {
        let siblings = self.of(id)?.siblings.iter();
        Ok(siblings.map(|one| self.people[*one as usize].id).collect())
    }

    pub fn playmates(&self, one: i64, two: i64, at: i64) -> PyResult<usize> {
        let (one, two) = (self.number(one)?, self.number(two)?);
        let (a, b) = (&self.people[one], &self.people[two]);
        Ok(if at >= a.teen && at >= b.teen {
            0
        } else if a.siblings.contains(&(two as u32)) || b.siblings.contains(&(one as u32)) {
            2
        } else {
            (at < a.teen && at < b.teen) as usize
        })
    }

    pub fn share(&self, one: i64, two: i64, at: i64) -> PyResult<Option<&'static str>> {
        let (a, b) = (self.of(one)?, self.of(two)?);
        let work = a.job(at);
        Ok(if a.house == b.house {
            Some("household")
        } else if work.is_some() && work == b.job(at) {
            Some("coworkers")
        } else if self.are_classmates(a, b, at) {
            Some("schoolmates")
        } else if a.near == b.near && (at >= a.grown) == (at >= b.grown) {
            Some("neighbors")
        } else {
            None
        })
    }

    #[allow(clippy::type_complexity)]
    pub fn around(&mut self, me: i64, at: i64)
        -> PyResult<(bool, usize, usize, usize, usize, usize, usize)> {
        let number = self.number(me)?;
        self.me = number as u32;
        self.asked = [None; 6];
        let (mut household, mut family) =
            (std::mem::take(&mut self.household), std::mem::take(&mut self.family));
        household.clear();
        family.clear();
        let person = &self.people[number];
        let here = |other: &u32| self.people[*other as usize].here(at);
        let house = &self.members[person.house as usize];
        household.extend(house.iter().copied().filter(|other| *other != self.me && here(other)));
        family.extend(person.elsewhere.iter().copied().filter(here));
        let grown = at >= person.grown;
        let (home, near, job, year) = (person.home, person.near, person.job(at), person.year(at));
        let last = if job.is_none() && grown { self.last_job(me, at)? } else { None };
        self.household = household;
        self.family = family;
        let mut sizes = [0; 6];
        let near = (NEIGHBORS, near as i64, grown as i64);
        sizes[NEIGHBORS] = self.those(near, at);
        self.asked[NEIGHBORS] = Some(near);
        let all = &self.groups[&near].people;
        let house = &self.members[self.people[number].house as usize];
        sizes[NEIGHBORS] -= house.iter().filter(|other| all.contains(other)).count();
        if let Some(place) = job {
            self.asked[COWORKERS] = Some((COWORKERS, place, 0));
            sizes[COWORKERS] = self.those((COWORKERS, place, 0), at).saturating_sub(1);
        }
        if let Some(place) = last {
            self.asked[FORMER] = Some((COWORKERS, place, 0));
            sizes[FORMER] = self.those((COWORKERS, place, 0), at);
        }
        if let Some(year) = year {
            let town = self.school_town(home, year, at);
            self.asked[SCHOOLMATES] = Some((SCHOOLMATES, town, year));
            sizes[SCHOOLMATES] = self.those((SCHOOLMATES, town, year), at).saturating_sub(1);
        }
        Ok((grown, self.household.len(), self.family.len(), sizes[NEIGHBORS], sizes[COWORKERS],
            sizes[FORMER], sizes[SCHOOLMATES]))
    }

    #[allow(clippy::type_complexity)]
    pub fn there(&self, way: usize, shares: (f64, f64, f64)) -> PyResult<(Vec<i64>, Vec<(i64, i64)>)> {
        let nobody = || PyValueError::new_err("nobody is there");
        let person = &self.people[self.me as usize];
        let beyond: Vec<u32>;
        let there: &[u32] = match way {
            HOUSEHOLD => &self.household,
            FAMILY => &self.family,
            _ => {
                let key = self.asked.get(way).copied().flatten().ok_or_else(nobody)?;
                let all = &self.groups[&key].people;
                if way == NEIGHBORS {
                    let house = &self.members[person.house as usize];
                    beyond = all.iter().copied().filter(|other| !house.contains(other)).collect();
                    &beyond
                } else {
                    all
                }
            }
        };
        let (mut size, mut own) = (there.len(), there.len());
        if way == COWORKERS || way == SCHOOLMATES {
            own = there.iter().position(|other| *other == self.me).ok_or_else(nobody)?;
            size -= 1;
        }
        let mut found = Vec::with_capacity(3);
        for share in [shares.0, shares.1, shares.2] {
            let place = (share * size as f64) as usize;
            let number = there.get(if place < own { place } else { place + 1 }).ok_or_else(nobody)?;
            found.push(self.people[*number as usize].id);
        }
        let known = person.feelings.iter().filter(|feeling| {
            self.known(feeling.about).is_some_and(|other| there.contains(&other))
        });
        Ok((found, known.map(|feeling| (feeling.about, feeling.value)).collect()))
    }

    // Feelings

    fn forget(&mut self) {
        self.sides.clear();
        self.changed.clear();
        for person in &mut self.people {
            person.kept = false;
            person.feelings = Vec::new();
            person.last = None;
        }
    }

    fn size(&self) -> usize {
        self.people.iter().map(|person| person.feelings.len()).sum()
    }

    #[pyo3(signature = (wanted))]
    fn missing(&mut self, wanted: Option<Vec<i64>>) -> Vec<i64> {
        let wanted = wanted.unwrap_or_else(|| self.people.iter().map(|person| person.id).collect());
        let mut found = Vec::new();
        for id in wanted {
            let Some(number) = self.known(id) else { continue };
            if !std::mem::replace(&mut self.people[number as usize].kept, true) {
                found.push(id);
            }
        }
        found
    }

    fn keep(&mut self, rows: &Bound<PyAny>) -> PyResult<()> {
        for row in rows.try_iter()? {
            let (one, about, value, times): (i64, i64, i64, i64) = row?.extract()?;
            if let Some(number) = self.known(one) {
                let feeling = Feeling { about, value, times: -times, changed: false };
                self.people[number as usize].feelings.push(feeling);
            }
        }
        Ok(())
    }

    fn newest(&mut self, rows: &Bound<PyAny>) -> PyResult<()> {
        for row in rows.try_iter()? {
            let (id, encounter): (i64, i64) = row?.extract()?;
            if let Some(number) = self.known(id) {
                self.people[number as usize].last = Some(encounter);
            }
        }
        Ok(())
    }

    fn feeling(&mut self, one: i64, two: i64) -> PyResult<Option<i64>> {
        Ok(self.feelings(one)?.feelings.iter().find(|f| f.about == two).map(|f| f.value))
    }

    fn mark(&mut self, one: i64, two: i64, feeling: i64) -> PyResult<()> {
        let known = self.feelings(one)?.feelings.iter_mut().find(|f| f.about == two);
        known.ok_or_else(|| PyKeyError::new_err(two))?.value = feeling;
        Ok(())
    }

    #[allow(clippy::too_many_arguments)]
    pub fn felt(&mut self, encounter: i64, role: i64, one: i64, two: i64, why: i64, old: i64, new: i64)
        -> PyResult<()> {
        let number = self.number(one)? as u32;
        let person = self.feelings(one)?;
        let before = person.last.replace(encounter);
        let place = match person.feelings.iter().position(|f| f.about == two) {
            Some(place) => place,
            None => {
                person.feelings.push(Feeling { about: two, value: new, times: 0, changed: false });
                person.feelings.len() - 1
            }
        };
        let known = &mut person.feelings[place];
        known.value = new;
        known.times += 1;
        if !std::mem::replace(&mut known.changed, true) {
            self.changed.push(number);
        }
        let change = |part: i64| (new >> part & 127) - (old >> part & 127);
        self.sides.push((encounter, role, one, why, change(0), change(7), change(14), before));
        Ok(())
    }

    #[allow(clippy::type_complexity)]
    fn rows(&mut self) -> (Vec<Side>, Vec<Felt>, Vec<(i64, i64)>) {
        let mut changed = std::mem::take(&mut self.changed);
        changed.sort_unstable();
        changed.dedup();
        let (mut felt, mut newest) = (Vec::<Felt>::new(), Vec::with_capacity(changed.len()));
        for number in changed {
            let person = &mut self.people[number as usize];
            let first = felt.len();
            for f in person.feelings.iter_mut().filter(|f| f.changed) {
                f.changed = false;
                let value = f.value ^ MARK;
                let quarrel = Some(value >> OPEN).filter(|quarrel| *quarrel != 0);
                felt.push((person.id, f.about, value & 127, value >> 7 & 127, value >> 14 & 127,
                           f.times, quarrel));
            }
            felt[first..].sort_unstable_by_key(|row| row.1);
            newest.extend(person.last.map(|last| (person.id, last)));
        }
        (std::mem::take(&mut self.sides), felt, newest)
    }
}
