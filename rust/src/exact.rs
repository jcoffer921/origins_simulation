//! Draws, waits and rounding. Every result must equal Python's, bit for bit.
use blake2::digest::consts::{U16, U48, U64, U8};
use blake2::{Blake2b, Digest};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyTuple;
use std::io::Write;

type Hash = Blake2b<U8>;

pub fn draw(seed: i64, subject: i64, purpose: &str, occurrence: impl std::fmt::Display) -> f64 {
    let mut key = [0u8; 160];
    let mut rest = &mut key[..];
    write!(rest, "{seed}:{subject}:{purpose}:{occurrence}").expect("a key is short");
    let left = rest.len();
    let digest = Hash::digest(&key[..160 - left]);
    (u64::from_be_bytes(digest.into()) >> 11) as f64 / (1u64 << 53) as f64
}

pub const UNIT: f64 = 1.0 / (1u64 << 53) as f64;

/// draw_raw of rng.py for eight numbers.
pub fn raw(seed: i64, subject: i64, purpose: &str, occurrence: i64) -> [u64; 8] {
    let mut key = [0u8; 160];
    let mut rest = &mut key[..];
    write!(rest, "{seed}:{subject}:{purpose}:{occurrence}").expect("a key is short");
    let left = rest.len();
    let digest = Blake2b::<U64>::digest(&key[..160 - left]);
    std::array::from_fn(|n| u64::from_be_bytes(digest[8 * n..8 * n + 8].try_into().unwrap()))
}

/// Python's `sum` of floats, which makes up for what rounding loses on the way.
pub fn sum(values: impl Iterator<Item = f64>) -> f64 {
    let (mut high, mut low) = (0.0f64, 0.0f64);
    for value in values {
        let together = high + value;
        low += if high.abs() >= value.abs() { (high - together) + value }
               else { (value - together) + high };
        high = together;
    }
    if low != 0.0 && low.is_finite() { high + low } else { high }
}

/// draw_raw of rng.py: several numbers from one hash, for the lengths that are used often.
#[pyfunction]
fn draw_raw<'py>(py: Python<'py>, seed: i64, subject: i64, purpose: &str, occurrence: i64,
                 count: usize) -> PyResult<Bound<'py, PyTuple>> {
    let mut key = [0u8; 160];
    let mut rest = &mut key[..];
    write!(rest, "{seed}:{subject}:{purpose}:{occurrence}")
        .map_err(|_| PyValueError::new_err("a key is short"))?;
    let left = rest.len();
    let key = &key[..160 - left];
    let values = |bytes: &[u8]| {
        PyTuple::new(py, bytes.chunks_exact(8).map(|b| u64::from_be_bytes(b.try_into().unwrap())))
    };
    match count {
        2 => values(&Blake2b::<U16>::digest(key)),
        6 => values(&Blake2b::<U48>::digest(key)),
        8 => values(&Blake2b::<U64>::digest(key)),
        _ => Err(PyValueError::new_err("2, 6 or 8 values")),
    }
}

pub fn wait(seed: i64, subject: i64, kind: &str, occurrence: i64, mean: i64) -> i64 {
    let mut purpose = [0u8; 32];
    let mut rest = &mut purpose[..];
    write!(rest, "timer:{kind}:1").expect("a kind is short");
    let used = 32 - rest.len();
    let u = draw(seed, subject, std::str::from_utf8(&purpose[..used]).unwrap(), occurrence);
    ((-(-u).ln_1p() * mean as f64).ceil() as i64).max(1)
}

/// Python's `//` for a divisor above zero.
pub fn floor_div(a: i64, b: i64) -> i64 {
    a.div_euclid(b)
}

pub fn rescaled(left: i64, old: i64, new: i64) -> i64 {
    // Wide, because Python's whole numbers never overflow.
    let product = -(left as i128) * new as i128;
    (-product.div_euclid(old as i128)) as i64
}

/// Python's `round`: halves go to the even number.
pub fn round(value: f64) -> i64 {
    value.round_ties_even() as i64
}

#[pyfunction(name = "draw")]
fn py_draw(seed: i64, subject: i64, purpose: &str, occurrence: &Bound<PyAny>) -> PyResult<f64> {
    if let Ok(number) = occurrence.extract::<i64>() {
        return Ok(draw(seed, subject, purpose, number));
    }
    Ok(draw(seed, subject, purpose, occurrence.extract::<&str>()?))
}

#[pyfunction(name = "wait")]
fn py_wait(seed: i64, subject: i64, kind: &str, occurrence: i64, mean: i64) -> i64 {
    wait(seed, subject, kind, occurrence, mean)
}

#[pyfunction(name = "rescaled")]
fn py_rescaled(left: i64, old: i64, new: i64) -> i64 {
    rescaled(left, old, new)
}

#[pyfunction(name = "floor_div")]
fn py_floor_div(a: i64, b: i64) -> i64 {
    floor_div(a, b)
}

#[pyfunction(name = "round")]
fn py_round(value: f64) -> i64 {
    round(value)
}

pub fn add(m: &Bound<PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(py_draw, m)?)?;
    m.add_function(wrap_pyfunction!(draw_raw, m)?)?;
    m.add_function(wrap_pyfunction!(py_wait, m)?)?;
    m.add_function(wrap_pyfunction!(py_rescaled, m)?)?;
    m.add_function(wrap_pyfunction!(py_floor_div, m)?)?;
    m.add_function(wrap_pyfunction!(py_round, m)?)?;
    Ok(())
}
