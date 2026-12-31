//! The Rust part of Origin's engine. Python runs the same world without it, only slower.
use pyo3::panic::PanicException;
use pyo3::prelude::*;
mod changing;
mod choosing;
mod exact;
mod memory;
mod world;

/// RULES_VERSION of store/db.py that this code copies. Python never uses a part that differs.
const RULES: i64 = 15;

#[pymodule]
fn origin_rust(m: &Bound<PyModule>) -> PyResult<()> {
    m.add("RULES", RULES)?;
    // A mark of the sources it was built from, given by tools/build_rust.py.
    m.add("SOURCE", option_env!("ORIGIN_SOURCE").unwrap_or(""))?;
    m.add("PanicException", m.py().get_type::<PanicException>())?;
    m.add_class::<world::World>()?;
    m.add_class::<memory::Memory>()?;
    m.add_class::<choosing::Choice>()?;
    m.add_class::<changing::Changes>()?;
    exact::add(m)
}
