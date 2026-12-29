"""What a command changed of what an advance keeps in memory.

A birth, a death or another command in the middle of a page works on the save directly. The job
market (desk.py, rust/src/world.rs) and what the step between people remembers (social.py) stay in
memory meanwhile, so the command says what it changed: `tell(store, Changed(...))`. Only that is
read again.

**A command that says nothing changed everything**, and all of it is read again. That takes about
0.08 s at 100,000 people, but it is never wrong. tests/memory_check.py compares what was kept with
the save after every command (docs/superpowers/specs/2026-12-26-births-deaths-memory.md).
"""
import dataclasses

from origin.store.db import Store


@dataclasses.dataclass(frozen=True)
class Changed:
    """Nothing, unless it is named here."""
    # (who, when they were born, the towns they are within reach of, as in the notices)
    born: tuple[tuple[int, int, int], ...] = ()
    died: tuple[tuple[int, int, int], ...] = ()
    vacancies: tuple[int, ...] = ()  # each with its applications
    posts: tuple[int, ...] = ()


NOTHING = Changed()
# What queued work reads of all that a page may have changed. Only that is written before it, and
# the events and numbers always are. Work that is not listed reads everything.
# A birth asks who the parents are, where they live and how many places are free. No page changes that.
READS_NOTHING = ("delivery", "hold_expiry")
# A death reads the job market, and the timers and queued work of whoever dies.
READS_ONE_PERSON = ("death",)


def tell(store: Store, what: Changed) -> None:
    store.changed = what


def of_desk(store: Store, desk, what: Changed | None) -> None:
    """Python's job market after a command."""
    if what is None:
        store.desk = None
    elif desk is not None:
        desk.after(what)


def of_social(store: Store, what: Changed | None) -> None:
    """What the step between people remembers. Both versions use the same step."""
    if what is None:
        store.social = None
    elif store.social is not None:
        store.social.after(what)


def of_world(store: Store, config, world, what: Changed | None):
    """Rust's, and the page it is in the middle of. Returns the one to carry on with."""
    from origin.engine import rust_page  # which works through this module
    from origin.engine.page import last_id

    if what is not None:
        rust_page._after(world, what)
        return world
    world.save_page(last_id(store, "queue"), last_id(store, "event"))
    following = rust_page._world(store, config)
    world.hand_over(following, last_id(store, "queue"), last_id(store, "event"))
    return following
