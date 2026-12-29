//! The page loop, timers, job search and hiring: a faster copy of what Python does.
//!
//! Python is the reference. Every rule is written there first and copied here only if it runs
//! often; tools/m2b_first_step.py same then compares whole worlds. SQLite and the calendar stay
//! in Python: `helper` (engine/rust_page.py) reads and writes for this part.
//!
//! | Here          | Python                                       |
//! |---------------|----------------------------------------------|
//! | world.rs      | page.py, _run_event_page in scheduler.py     |
//! | timers.rs     | processes.py, levels.py, routine.py          |
//! | desk.rs       | desk.py                                      |
//! | choice.rs     | job_rules.py                                 |
//! | hiring.rs     | hiring.py                                    |
use crate::exact::{draw, floor_div, rescaled, round, wait};
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList, PyTuple};
use std::borrow::Cow;
use std::cmp::Reverse;
use std::collections::{BTreeMap, BTreeSet, BinaryHeap, HashMap, HashSet};
use std::sync::Arc;

const DAY: i64 = 86_400;
const YEAR: i64 = 31_557_600;
const MARK: i64 = 30 * DAY;
const MOST: f64 = 1.6;
const RETIRES_FROM: i64 = 60;
const ASPIRATIONS_LIMIT: i64 = 20;
// worker.state, job.why, search.result, vacancy.state, application.state: store/work.py
const WORKING: i64 = 1;
const LOOKING: i64 = 2;
const OUT: i64 = 3;
const RETIRED: i64 = 4;
const MOVED: i64 = 1;
const LOST: i64 = 2;
const LEFT: i64 = 3;
const STOPPED: i64 = 4;
const HIRED: i64 = 1;
const GAVE_UP: i64 = 2;
const OPEN: i64 = 0;
const CHOOSING: i64 = 1;
const RESERVED: i64 = 2;
const FILLED: i64 = 3;
const UNFILLED: i64 = 4;
const CUT: i64 = 5;
const SENT: i64 = 0;
const OFFERED: i64 = 1;
const DECLINED: i64 = 2;
const ACCEPTED: i64 = 3;
const WITHDREW: i64 = 4;
const LAPSED: i64 = 5;
const CHANGED: i64 = 6;
// Order within one second: hiring.py and scheduler.py
const ENDING: i64 = 12;
const STARTING: i64 = 13;
const NOTICE: i64 = 14;
const CLOSING: i64 = 15;
const ANSWER: i64 = 16;
const TIMER: i64 = 40;
const SEEKING: i64 = 45;
const ROUTINE: i64 = 50;
const CIRCUMSTANCE: i64 = 30;
const MASTER: i64 = 1;
// The tables of store/work.py, in the order they are written.
const POST: usize = 0;
const VACANCY: usize = 1;
const JOB: usize = 3;
const WORKER: usize = 4;
const PROFICIENCY: usize = 5;
const SEARCH: usize = 6;
const RETIREMENT: usize = 7;
const APPLICATION: usize = 8;
const REFUSAL: usize = 9;
const REFUSAL_MARK: usize = 10;
const EXPOSURE: usize = 11;
const TABLES: usize = 12;

type Kind = Cow<'static, str>;
const KINDS: [&str; 23] = [
    "seek",
    "vacancy_close",
    "offer_next",
    "post_open",
    "reply",
    "job_start",
    "job_end",
    "work_entry",
    "workplace_review",
    "workplace_closed",
    "workplace_missing",
    "routine",
    "age_rate",
    "beliefs",
    "retire",
    "promotion",
    "school_start",
    "high_school_start",
    "school_year",
    "intake",
    "training_start",
    "training_doubt",
    "training_end",
];
/// What workplaces.py records. Its rules exist only there.
const OF_WORKPLACES: [&str; 3] = ["post_cut", "closure", "workplace_opened"];
/// What education.py records. Its rules, dates and choices exist only there.
const LEARNING: [&str; 7] = [
    "school_start",
    "high_school_start",
    "school_finish",
    "school_leave",
    "training_start",
    "training_finish",
    "training_leave",
];

fn listed(names: &[&'static str], name: &str) -> PyResult<&'static str> {
    let found = names.iter().find(|known| **known == name);
    found.copied().ok_or_else(|| PyValueError::new_err(format!("{name} is not known here")))
}

fn kind_of(name: &str) -> Kind {
    match KINDS.iter().find(|k| **k == name) {
        Some(k) => Cow::Borrowed(k),
        None => Cow::Owned(name.into()),
    }
}

#[derive(Clone)]
enum Value {
    Null,
    Int(i64),
    Text(Arc<str>),
}
impl From<i64> for Value {
    fn from(v: i64) -> Self {
        Value::Int(v)
    }
}
impl From<Option<i64>> for Value {
    fn from(v: Option<i64>) -> Self {
        v.map_or(Value::Null, Value::Int)
    }
}
impl From<&Arc<str>> for Value {
    fn from(v: &Arc<str>) -> Self {
        Value::Text(v.clone())
    }
}
macro_rules! row { ($($v:expr),* $(,)?) => { vec![$(Value::from($v)),*] } }

// After the macro, which they use.
mod choice;
mod desk;
mod hiring;
mod timers;

fn tuple<'py>(py: Python<'py>, row: &[Value]) -> PyResult<Bound<'py, PyTuple>> {
    let mut cells = Vec::with_capacity(row.len());
    for value in row {
        cells.push(match value {
            Value::Null => py.None().into_bound(py),
            Value::Int(v) => v.into_pyobject(py)?.into_any(),
            Value::Text(v) => (&**v).into_pyobject(py)?.into_any(),
        });
    }
    PyTuple::new(py, cells)
}

#[derive(Clone)]
enum What {
    Timer { initiative: bool, occurrence: i64, mean: i64 },
    Queued { kind: Kind, payload: Option<Arc<str>> },
}

#[derive(Clone)]
struct Item {
    key: (i64, i64, i64, i64),
    what: What,
} // (due, priority, subject, id or place)
impl PartialEq for Item {
    fn eq(&self, o: &Self) -> bool {
        self.key == o.key
    }
}
impl Eq for Item {}
impl PartialOrd for Item {
    fn partial_cmp(&self, o: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(o))
    }
}
impl Ord for Item {
    fn cmp(&self, o: &Self) -> std::cmp::Ordering {
        self.key.cmp(&o.key)
    }
}

#[derive(Clone, Debug)]
struct Job {
    started: i64,
    workplace: i64,
    post: i64,
    occupation: i64,
    grade: i64,
    experienced: Option<i64>,
    senior: Option<i64>,
    place: i64,
}
impl Job {
    fn held_grade(&self) -> i64 {
        if self.senior.is_some() {
            2
        } else if self.experienced.is_some() {
            self.grade.max(1)
        } else {
            self.grade
        }
    }
}

#[derive(Debug)]
struct Person {
    home: i64,
    reach: i64,
    born: i64,
    state: i64,
    since: i64,
    last_post: Option<i64>,
    accepted: Option<i64>,
    ambition: f64,
    adaptability: f64,
    means: i64,
    beliefs: [i64; 10],
    aptitude: Vec<u8>,
    aspirations: Vec<(i64, i64, i64, i64, i64)>,
    skills: Vec<(i64, [i64; 3])>,
    job: Option<Job>,
    searching: Option<i64>,
}

impl Person {
    fn skill(&self, occupation: i64) -> Option<&[i64; 3]> {
        self.skills.iter().find(|s| s.0 == occupation).map(|s| &s.1)
    }
    fn years(&self, occupation: i64, now: i64) -> i64 {
        let mut worked = self.skill(occupation).map_or(0, |s| s[1]);
        if let Some(job) = &self.job {
            if job.occupation == occupation {
                worked += now - job.started
            }
        }
        floor_div(worked, YEAR)
    }
    fn proficiency(&self, occupation: i64, now: i64) -> i64 {
        (self.skill(occupation).map_or(0, |s| s[0]) + (6 * self.years(occupation, now)).min(60))
            .min(100)
    }
    fn travel(&self) -> i64 {
        12 - round(4.0 * self.adaptability) - floor_div(self.beliefs[6] * self.beliefs[7], 2000)
    }
    fn circumstances(&self) -> f64 {
        let drive = (self.ambition - 0.5) * 0.5
            + ((self.beliefs[0] - 50) * self.beliefs[1]) as f64 / 20_000.0;
        let need = (3 - self.means) as f64 * 0.1;
        let mut push = drive + need + if self.aspirations.is_empty() { -0.05 } else { 0.05 };
        if self.state == LOOKING && self.accepted.is_none() {
            push = -push
        }
        MOST.min(0.4f64.max(1.0 + push))
    }
}

type Rows = BTreeMap<[i64; 3], Option<Vec<Value>>>;

#[derive(Debug)]
struct Vacancy {
    post: i64,
    opening: i64,
    opened: i64,
    closes: i64,
    state: i64,
    ended: Option<i64>,
    holder: Option<i64>,
    starts: Option<i64>,
    cause: Option<i64>,
    occupation: i64,
    grade: i64,
    place: i64,
    reach: i64,
    workplace: i64,
    key: String,
    applicants: Vec<i64>,
}

#[derive(Clone, Debug)]
struct Application {
    applied: i64,
    source: Arc<str>,
    reasons: Arc<str>,
    state: i64,
    place: Option<i64>,
    offered: Option<i64>,
    reply_by: Option<i64>,
    refused: Option<i64>,
}

#[derive(Debug)]
struct Post {
    workplace: i64,
    occupation: i64,
    grade: i64,
    holder: Option<i64>,
    openings: i64,
    cut_at: Option<i64>,
    since: i64,
    cut_why: Option<i64>,
    cut_event: Option<i64>,
    place: i64,
    reach: i64,
}

/// The settings of config "work" and the catalogue, all handed over by Python.
#[derive(FromPyObject)]
struct Rules {
    look: Vec<(f64, f64)>,
    leave: Vec<(f64, f64)>,
    retire: Vec<(f64, f64)>,
    leave_usual: i64,
    retire_usual: i64,
    back: Vec<(f64, f64)>,
    older: Vec<(f64, f64)>,
    stop_looking: f64,
    return_retired: f64,
    reconsider: f64,
    lost_at_once: f64,
    left_at_once: f64,
    education_at_once: f64,
    youngest: i64,
    weighed: usize,
    look_days: i64,
    open_days: i64,
    reply_days: i64,
    start_days: i64,
    seeker_bar: i64,
    stay_bonus: i64,
    offer_ease: i64,
    drop_lower: bool,
    long_training: i64,
    important: i64,
    p_escalate: f64,
    active_review: i64,
    high_review: i64,
    quiet_decay: i64,
    grade_years: Vec<i64>,
    training: Vec<i64>,
    wage: Vec<i64>,
    helping: Vec<bool>,
    steps: Vec<Vec<Vec<i64>>>,
}

fn by_age(age: f64, table: &[(f64, f64)]) -> f64 {
    let mut found = table[0].1;
    for (since, value) in table {
        if age < *since {
            break;
        }
        found = *value
    }
    found
}

type Loaded = (
    (i64, i64, i64, i64, i64, i64, Option<i64>, Option<i64>),
    (f64, f64, i64),
    [i64; 10],
    Vec<u8>,
    Vec<(i64, i64, i64, i64)>,
    Vec<(i64, i64, i64, i64, i64)>,
    Option<(i64, i64, i64, i64, i64, Option<i64>, Option<i64>, i64)>,
    Option<i64>,
);

#[pyclass(unsendable)]
pub struct World {
    helper: Py<PyAny>,
    seed: i64,
    rules: Rules,
    now: i64,
    // The page
    heap: BinaryHeap<Reverse<Item>>,
    end: (i64, i64, i64, i64),
    left: usize,
    gone: HashSet<i64>,
    timers: BTreeMap<(i64, bool), (i64, i64, i64, i64)>,
    levels: HashMap<i64, (String, i64)>,
    changed_levels: HashSet<i64>,
    queued: BTreeMap<i64, Item>,
    by_subject: HashMap<(Kind, i64), Vec<i64>>,
    finished: Vec<i64>,
    events: Vec<(i64, i64, &'static str, String, Option<i64>, Option<i64>)>,
    staff: Vec<(i64, i64)>, // of a workplace that an event is about
    last_place: i64,
    last_event: i64,
    tally: HashMap<&'static str, i64>,
    // The desk
    people: HashMap<i64, Option<Person>>,
    standing: HashMap<i64, (i64, i64, i64, Option<i64>)>,
    posts: HashMap<i64, Post>,
    vacancies: HashMap<i64, Vacancy>,
    by_post: HashMap<i64, i64>,
    notices: HashMap<(i64, i64), Vec<(i64, i64, Vec<i64>)>>,
    known: HashMap<i64, i64>,
    applications: HashMap<(i64, i64), Application>,
    sent: HashMap<i64, Vec<i64>>,
    marks: HashMap<(i64, i64), HashSet<i64>>,
    last_vacancy: i64,
    /// Moments of initiative that work left free: (when, who, which of theirs)
    free: Vec<(i64, i64, i64)>,
    pending: [Rows; TABLES],
    /// workplace -> its (posts, vacancies) that changed and are not written yet
    unwritten: HashMap<i64, [BTreeSet<i64>; 2]>,
    source: Arc<str>,
    reads_nothing: Vec<String>, // engine/changed.py
    reads_one_person: Vec<String>,
}

#[pymethods]
impl World {
    #[new]
    fn new(
        helper: Py<PyAny>,
        seed: i64,
        rules: Rules,
        reads_nothing: Vec<String>,
        reads_one_person: Vec<String>,
        last_vacancy: i64,
        standing: Vec<(i64, i64, i64, i64, Option<i64>)>,
    ) -> Self {
        World {
            helper,
            seed,
            rules,
            now: 0,
            heap: BinaryHeap::new(),
            end: (0, 0, 0, 0),
            left: 0,
            gone: HashSet::new(),
            timers: BTreeMap::new(),
            levels: HashMap::new(),
            changed_levels: HashSet::new(),
            queued: BTreeMap::new(),
            by_subject: HashMap::new(),
            finished: vec![],
            events: vec![],
            staff: vec![],
            last_place: 0,
            last_event: 0,
            tally: HashMap::new(),
            free: Vec::new(),
            people: HashMap::new(),
            standing: standing
                .into_iter()
                .map(|(n, s, since, b, a)| (n, (s, since, b, a)))
                .collect(),
            posts: HashMap::new(),
            vacancies: HashMap::new(),
            by_post: HashMap::new(),
            notices: HashMap::new(),
            known: HashMap::new(),
            applications: HashMap::new(),
            sent: HashMap::new(),
            marks: HashMap::new(),
            last_vacancy,
            pending: std::array::from_fn(|_| BTreeMap::new()),
            unwritten: HashMap::new(),
            source: "public notice".into(),
            reads_nothing,
            reads_one_person,
        }
    }

    /// A notice or hiring that was going on when this advance began.
    fn keep_vacancy(
        &mut self,
        id: i64,
        post: i64,
        opening: i64,
        opened: i64,
        closes: i64,
        state: i64,
        more: (Option<i64>, Option<i64>, Option<i64>, Option<i64>),
        kind: (i64, i64, i64, i64, i64),
    ) {
        self.keep(
            id,
            Vacancy {
                post,
                opening,
                opened,
                closes,
                state,
                ended: more.0,
                holder: more.1,
                starts: more.2,
                cause: more.3,
                occupation: kind.0,
                grade: kind.1,
                place: kind.2,
                reach: kind.3,
                workplace: kind.4,
                key: format!("{post}:{opening}"),
                applicants: vec![],
            },
        );
    }

    fn keep_application(
        &mut self,
        vacancy: i64,
        npc: i64,
        applied: i64,
        source: &str,
        reasons: &str,
        state: i64,
        more: (Option<i64>, Option<i64>, Option<i64>, Option<i64>),
    ) {
        self.vacancies.get_mut(&vacancy).unwrap().applicants.push(npc);
        self.sent.entry(npc).or_default().push(vacancy);
        self.applications.insert(
            (vacancy, npc),
            Application {
                applied,
                source: source.into(),
                reasons: reasons.into(),
                state,
                place: more.0,
                offered: more.1,
                reply_by: more.2,
                refused: more.3,
            },
        );
    }

    /// `rows` as scheduler.py read them, in order. `full` says there may be more than these.
    fn open_page(
        &mut self,
        py: Python,
        rows: Vec<Bound<PyTuple>>,
        limit: i64,
        size: usize,
        last_place: i64,
        last_event: i64,
    ) -> PyResult<()> {
        self.heap.clear();
        self.gone.clear();
        (self.left, self.last_place, self.last_event) = (size, last_place, last_event);
        let mut items = Vec::with_capacity(rows.len() * 2);
        for row in &rows {
            let key = (
                row.get_item(0)?.extract()?,
                row.get_item(1)?.extract()?,
                row.get_item(2)?.extract()?,
                row.get_item(3)?.extract()?,
            );
            let name = row.get_item(4)?;
            let name: &str = name.extract()?;
            let what = if name == "timer" {
                What::Timer {
                    initiative: row.get_item(5)?.extract::<&str>()? == "initiative",
                    occurrence: row.get_item(6)?.extract()?,
                    mean: row.get_item(7)?.extract()?,
                }
            } else {
                What::Queued {
                    kind: kind_of(name),
                    payload: row.get_item(5)?.extract::<Option<&str>>()?.map(Arc::from),
                }
            };
            items.push(Reverse(Item { key, what }));
        }
        self.end =
            if rows.len() == size { items[size - 1].0.key } else { (limit + 1, i64::MIN, 0, 0) };
        self.prepare(py, &items)?;
        self.heap = BinaryHeap::from(items);
        Ok(())
    }

    /// Works through the page. A birth, death or other command comes back to Python as
    /// (due, priority, subject, id, kind, payload), after what it may read has been written.
    fn run(
        &mut self,
        py: Python,
    ) -> PyResult<Option<(i64, i64, i64, i64, String, Option<String>)>> {
        while self.left > 0 {
            let Some(Reverse(item)) = self.heap.pop() else { break };
            let (due, priority, subject, id) = item.key;
            if self.gone.contains(&id) {
                continue;
            }
            self.now = due;
            self.left -= 1;
            let (kind, payload) = match item.what {
                What::Timer { initiative, occurrence, mean } => {
                    self.fire(py, subject, initiative, occurrence, mean)?;
                    continue;
                }
                What::Queued { kind, payload } => (kind, payload),
            };
            self.finish(&kind, subject, id);
            match &*kind {
                "seek" => self.seek(py, subject)?,
                "vacancy_close" => self.close(py, subject)?,
                "offer_next" => self.pass_on(py, subject)?,
                "post_open" => self.open(py, subject, None)?,
                "reply" => self.reply(py, subject)?,
                "job_start" => self.start(py, subject)?,
                "job_end" => self.depart(py, subject, payload)?,
                "work_entry" => self.enter(py, subject)?,
                "retire" => self.birthday(py, subject)?,
                "promotion" => self.promotion(py, subject)?,
                "school_start" | "high_school_start" | "school_year" | "intake"
                | "training_start" | "training_doubt" | "training_end" => self.study(py, &kind, subject)?,
                "workplace_review" | "workplace_closed" | "workplace_missing" => {
                    self.workplace(py, &kind, subject)?
                }
                "routine" => self.review(py, subject)?,
                "age_rate" => self.age_rate(py, subject)?,
                "beliefs" => {
                    self.ask(py, "form", (subject,))?;
                }
                _ => {
                    if self.reads_nothing.iter().any(|name| *name == *kind) {
                        self.write_events(py)?;
                        self.ask(py, "number", (self.last_place,))?;
                    } else if self.reads_one_person.iter().any(|name| *name == *kind) {
                        self.write_for(py, subject)?;
                    } else {
                        self.write(py)?;
                    }
                    return Ok(Some((
                        due,
                        priority,
                        subject,
                        id,
                        kind.into_owned(),
                        payload.map(|p| p.to_string()),
                    )));
                }
            }
        }
        self.write(py)?;
        Ok(None)
    }

    fn join_row(&mut self, row: (i64, i64, i64, i64, String, Option<String>)) {
        self.join(Item {
            key: (row.0, row.1, row.2, row.3),
            what: What::Queued { kind: kind_of(&row.4), payload: row.5.map(Arc::from) },
        });
    }
    fn join_timer(
        &mut self,
        due: i64,
        npc: i64,
        place: i64,
        kind: &str,
        occurrence: i64,
        mean: i64,
    ) {
        self.join(Item {
            key: (due, TIMER, npc, place),
            what: What::Timer { initiative: kind == "initiative", occurrence, mean },
        });
    }
    fn drop_ids(&mut self, ids: Vec<i64>) {
        self.gone.extend(ids)
    }
    /// A command changed these in the save, where everything else had been written before it
    /// (desk.py, after). The people are named with how they stand now, if they could work.
    /// Vacancies that still go on follow through keep_vacancy and keep_application.
    fn after(
        &mut self,
        people: Vec<(i64, Option<(i64, i64, i64, Option<i64>)>)>,
        vacancies: Vec<i64>,
        posts: Vec<i64>,
        last_vacancy: Option<i64>,
        last_place: i64,
        last_event: i64,
    ) {
        for (npc, stands) in people {
            self.people.remove(&npc);
            if let Some(stands) = stands {
                self.standing.insert(npc, stands);
            }
        }
        for id in posts {
            self.posts.remove(&id);
        }
        for id in vacancies {
            self.take_down(id);
            let Some(old) = self.vacancies.remove(&id) else { continue };
            self.by_post.remove(&old.post);
            for npc in old.applicants {
                self.applications.remove(&(id, npc));
                if let Some(sent) = self.sent.get_mut(&npc) {
                    sent.retain(|other| *other != id)
                }
            }
        }
        self.last_vacancy = last_vacancy.unwrap_or(self.last_vacancy);
        (self.last_place, self.last_event) = (last_place, last_event);
    }

    /// Before everything is read again.
    fn save_page(&mut self, py: Python, last_place: i64, last_event: i64) -> PyResult<()> {
        (self.last_place, self.last_event) = (last_place, last_event);
        self.write(py)
    }

    #[getter]
    fn helper(&self, py: Python) -> Py<PyAny> {
        self.helper.clone_ref(py)
    }

    /// For tests only (tests/memory_check.py): reads these, so that two memories can be compared.
    fn look_up(
        &mut self,
        py: Python,
        people: Vec<i64>,
        posts: Vec<i64>,
        marks: Vec<(i64, i64)>,
    ) -> PyResult<()> {
        self.load(py, people)?;
        for id in posts {
            self.post(py, id)?;
        }
        for (npc, search) in marks {
            let found: Vec<i64> = self.ask(py, "marked", (npc, search))?.extract()?;
            self.marks.insert((npc, search), found.into_iter().collect());
        }
        Ok(())
    }

    /// For tests only: everything the job market remembers, in words.
    fn remembered<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
        let found = PyDict::new(py);
        let part = |name: &str| -> PyResult<Bound<'py, PyDict>> {
            let part = PyDict::new(py);
            found.set_item(name, &part)?;
            Ok(part)
        };
        let (people, stands) = (part("people")?, part("stands")?);
        for (npc, person) in &self.people {
            let skills = person.as_ref().map(|person| {
                let mut skills = person.skills.clone();
                skills.sort_unstable();
                skills
            });
            let rest = person.as_ref().map(|p| {
                format!(
                    "{:?}",
                    (
                        (p.home, p.reach, p.born, p.state, p.since, p.last_post, p.accepted),
                        (p.ambition, p.adaptability, p.means, p.searching),
                        (&p.beliefs, &p.aptitude, &p.aspirations, &p.job)
                    )
                )
            });
            people.set_item(npc, format!("{rest:?} {skills:?}"))?;
            if let Some(found) = self.stands(*npc) {
                stands.set_item(npc, found)?;
            }
        }
        for npc in self.standing.keys() {
            stands.set_item(npc, self.stands(*npc))?;
        }
        let (vacancies, of_posts) = (part("vacancies")?, part("of posts")?);
        for (id, vacancy) in &self.vacancies {
            vacancies.set_item(id, format!("{vacancy:?}"))?;
        }
        for (post, id) in &self.by_post {
            of_posts.set_item(post, id)?;
        }
        let (applications, sent) = (part("applications")?, part("sent")?);
        for (key, application) in &self.applications {
            applications.set_item(key, format!("{application:?}"))?;
        }
        for (npc, ids) in self.sent.iter().filter(|row| !row.1.is_empty()) {
            let mut ids = ids.clone();
            ids.sort_unstable();
            sent.set_item(npc, ids)?;
        }
        let (notices, known) = (part("notices")?, part("known")?);
        for (at, kinds) in &self.notices {
            for (grade, place, ids) in kinds {
                let mut ids = ids.clone();
                ids.sort_unstable();
                notices.set_item((at.0, at.1, grade, place), ids)?;
            }
        }
        for (reach, number) in self.known.iter().filter(|row| *row.1 != 0) {
            known.set_item(reach, number)?;
        }
        let (posts, marks) = (part("posts")?, part("marks")?);
        for (id, post) in &self.posts {
            posts.set_item(id, format!("{post:?}"))?;
        }
        for (key, concerns) in &self.marks {
            let mut concerns: Vec<_> = concerns.iter().copied().collect();
            concerns.sort_unstable();
            marks.set_item(key, concerns)?;
        }
        let waiting = self.pending.iter().filter(|rows| !rows.is_empty()).count();
        found.set_item("to write", waiting + self.events.len() + self.queued.len())?;
        found.set_item("last vacancy", self.last_vacancy)?;
        Ok(found)
    }

    /// After a command, carry this page on with a desk that has read the save again.
    fn hand_over(&mut self, next: &mut World, last_place: i64, last_event: i64) {
        next.heap = std::mem::take(&mut self.heap);
        next.gone = std::mem::take(&mut self.gone);
        (next.end, next.left, next.now) = (self.end, self.left, self.now);
        (next.last_place, next.last_event) = (last_place, last_event);
        next.tally = std::mem::take(&mut self.tally);
    }

    fn take_tally(&mut self) -> HashMap<&'static str, i64> {
        std::mem::take(&mut self.tally)
    }
    fn take_free(&mut self) -> Vec<(i64, i64, i64)> {
        std::mem::take(&mut self.free)
    }
    #[getter]
    fn now(&self) -> i64 {
        self.now
    }
    #[getter]
    fn left(&self) -> usize {
        self.left
    }
}

impl World {
    fn ask<'py, A: pyo3::call::PyCallArgs<'py>>(
        &self,
        py: Python<'py>,
        name: &str,
        args: A,
    ) -> PyResult<Bound<'py, PyAny>> {
        self.helper.bind(py).call_method1(name, args)
    }
    fn count(&mut self, name: &'static str, number: i64) {
        *self.tally.entry(name).or_insert(0) += number
    }
    fn draw(&self, npc: i64, purpose: &str, occurrence: impl std::fmt::Display) -> f64 {
        draw(self.seed, npc, purpose, occurrence)
    }

    // The page (page.py)

    fn join(&mut self, item: Item) {
        if item.key < self.end {
            self.heap.push(Reverse(item))
        }
    }
    fn next_place(&mut self) -> i64 {
        self.last_place += 1;
        self.last_place
    }

    fn later(
        &mut self,
        when: i64,
        priority: i64,
        kind: &'static str,
        subject: i64,
    ) -> PyResult<()> {
        self.later_with(when, priority, kind, subject, None)
    }

    fn later_with(
        &mut self,
        when: i64,
        priority: i64,
        kind: &'static str,
        subject: i64,
        payload: Option<Arc<str>>,
    ) -> PyResult<()> {
        if when <= self.now {
            return Err(PyValueError::new_err("work can only be scheduled in the future"));
        }
        let id = self.next_place();
        let kind: Kind = Cow::Borrowed(kind);
        let item = Item {
            key: (when, priority, subject, id),
            what: What::Queued { kind: kind.clone(), payload },
        };
        self.queued.insert(id, item.clone());
        self.by_subject.entry((kind, subject)).or_default().push(id);
        self.join(item);
        Ok(())
    }

    fn cancel(&mut self, py: Python, kind: &'static str, subject: i64) -> PyResult<()> {
        for id in self.by_subject.remove(&(Cow::Borrowed(kind), subject)).unwrap_or_default() {
            self.queued.remove(&id);
            self.gone.insert(id);
        }
        let ids: Vec<i64> = self.ask(py, "cancel", (kind, subject))?.extract()?;
        self.gone.extend(ids);
        Ok(())
    }

    fn finish(&mut self, kind: &Kind, subject: i64, id: i64) {
        if self.queued.remove(&id).is_none() {
            self.finished.push(id);
            return;
        }
        if let Some(ids) = self.by_subject.get_mut(&(kind.clone(), subject)) {
            ids.retain(|other| *other != id)
        }
    }

    fn event(&mut self, kind: &'static str, npc: i64, payload: String, cause: Option<i64>) -> i64 {
        self.last_event += 1;
        self.events.push((self.last_event, self.now, kind, payload, cause, Some(npc)));
        self.last_event
    }
    /// Of a workplace, with everyone who works there.
    fn event_at(&mut self, kind: &'static str, payload: String, staff: Vec<i64>) -> i64 {
        self.last_event += 1;
        self.events.push((self.last_event, self.now, kind, payload, None, None));
        self.staff.extend(staff.into_iter().map(|npc| (self.last_event, npc)));
        self.last_event
    }

    fn set_timer(&mut self, npc: i64, initiative: bool, occurrence: i64, mean: i64, due: i64) {
        let place = self.next_place();
        self.timers.insert((npc, initiative), (occurrence, mean, place, due));
        self.join(Item {
            key: (due, TIMER, npc, place),
            what: What::Timer { initiative, occurrence, mean },
        });
    }

    fn write_events(&mut self, py: Python) -> PyResult<()> {
        if self.events.is_empty() {
            return Ok(());
        }
        let events = PyList::empty(py);
        let subjects = PyList::empty(py);
        for (id, at, kind, payload, cause, npc) in self.events.drain(..) {
            events.append((id, at, kind, payload, cause))?;
            if let Some(npc) = npc {
                subjects.append((id, npc))?
            }
        }
        let staff = std::mem::take(&mut self.staff);
        self.ask(py, "write_events", (events, subjects, staff))?;
        Ok(())
    }

    fn write_rows(&self, py: Python, table: usize, rows: Rows) -> PyResult<()> {
        if rows.is_empty() {
            return Ok(());
        }
        let (puts, drops) = (PyList::empty(py), PyList::empty(py));
        for (key, row) in rows {
            match row {
                Some(row) => puts.append(tuple(py, &row)?)?,
                None => drops.append((key[0], key[1]))?,
            }
        }
        self.ask(py, "write_table", (table, puts, drops))?;
        Ok(())
    }

    /// Writes down what this workplace may read of its own: its posts and their vacancies.
    fn settle(&mut self, py: Python, workplace: i64) -> PyResult<()> {
        let Some(changed) = self.unwritten.remove(&workplace) else { return Ok(()) };
        self.write_events(py)?; // which posts and vacancies name
        for (table, ids) in [POST, VACANCY].into_iter().zip(changed) {
            let pending = &mut self.pending[table];
            let rows = ids.into_iter().filter_map(|id| pending.remove_entry(&[id, 0, 0])).collect();
            self.write_rows(py, table, rows)?
        }
        Ok(())
    }

    /// The job market, and only this person's timers and queued work. The rest can wait.
    fn write_for(&mut self, py: Python, npc: i64) -> PyResult<()> {
        let mut timers = std::mem::take(&mut self.timers);
        for key in [(npc, false), (npc, true)] {
            self.timers.extend(timers.remove_entry(&key));
        }
        let mut queued = std::mem::take(&mut self.queued);
        for kind in KINDS {
            // Taken out, so what is written now is never written again.
            for id in self.by_subject.remove(&(Cow::Borrowed(kind), npc)).unwrap_or_default() {
                self.queued.extend(queued.remove_entry(&id));
            }
        }
        let by_subject = std::mem::take(&mut self.by_subject);
        let finished = std::mem::take(&mut self.finished);
        let levels = std::mem::take(&mut self.levels);
        let changed_levels = std::mem::take(&mut self.changed_levels);
        self.write(py)?;
        (self.timers, self.queued, self.finished) = (timers, queued, finished);
        (self.levels, self.changed_levels, self.by_subject) = (levels, changed_levels, by_subject);
        Ok(())
    }

    fn write(&mut self, py: Python) -> PyResult<()> {
        self.write_events(py)?;
        self.unwritten.clear();
        for table in 0..TABLES {
            let rows = std::mem::take(&mut self.pending[table]);
            self.write_rows(py, table, rows)?
        }
        let timers = PyList::empty(py);
        for ((npc, initiative), (occurrence, mean, place, due)) in std::mem::take(&mut self.timers)
        {
            timers.append((
                occurrence,
                mean,
                place,
                due,
                npc,
                if initiative { "initiative" } else { "chance" },
            ))?;
        }
        let levels = PyList::empty(py);
        for npc in self.changed_levels.drain() {
            let (level, since) = &self.levels[&npc];
            levels.append((level, since, npc))?;
        }
        self.levels.clear();
        let finished: Vec<(i64,)> = self.finished.drain(..).map(|id| (id,)).collect();
        let queue = PyList::empty(py);
        for (_, item) in std::mem::take(&mut self.queued) {
            let What::Queued { kind, payload } = item.what else { unreachable!() };
            queue.append((
                item.key.0,
                item.key.1,
                item.key.2,
                item.key.3,
                &*kind,
                payload.as_deref(),
            ))?;
        }
        self.by_subject.clear();
        self.ask(py, "write_page", (timers, levels, finished, queue, self.last_place))?;
        Ok(())
    }
}
