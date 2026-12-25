# Origin

Origin is a single-player, 2D civilization
simulation set between 2026 and 3026.

The player assumes the role of the Founding
Guardian, an extraordinary individual capable
of granting supernatural abilities, restoring
communities, protecting life, and assisting
humanity's advancement.

## Vision

Guide humanity toward liberation, peace,
equality, scientific advancement, environmental
restoration, and interplanetary civilization.

The founding mission is equality and equity
across every inhabited world, supported by
[ten foundational pillars](docs/pillars.md).
It is a measure of progress, not a compulsory
win condition.

The player influences civilization but does
not directly control its inhabitants.

## Core Features

- Autonomous NPCs and governments
- Generational population simulation
- Family lineages and a Lineage Explorer
- Supernatural ability creation and distribution
- Ability classes, training and mastery
- Mimicry, ability extraction and supernatural tools
- Mental powers, consent and psychic conflict
- Soul examinations and eligibility assessments
- Criminal rehabilitation and reclassification
- Dynamic political and economic systems
- Global events and humanitarian intervention
- Scientific and technological advancement
- Guardian energy and limitations
- Temporal abilities, sacrifice and Origin rebirth
- Rare, independently emerging Singularities
- Constitutional safeguards and binding pacts
- Pact warnings and independent council oversight
- Guardian succession and inherited consequences
- Interplanetary exploration and settlement
- A persistent 1,000-year simulation

## Development Status

The design baseline is at v0.5.2. There is no
playable game yet. Stage 1A M1 adds a
prototype test world with a headless runner
and a local browser observer: run `py -3.14 -m origin.web` with
`PYTHONPATH` set to `src`. See the
[M1 report](docs/benchmarks/stage1a-m1-report.md).

## Design Documentation

Detailed game mechanics and worldbuilding
are maintained in the docs directory.
Start with the [design index](docs/index.md).

Rules are marked CONFIRMED, PROPOSED or OPEN.
Numbers in
[design-defaults.json](config/design-defaults.json)
are proposals, and expected behavior is listed in
the [acceptance criteria](qa/design-acceptance.md).

## Repository Layout

- `docs/` - design documents
- `docs/superpowers/specs/` - drafts awaiting approval
- `config/` - proposed tuning values
- `qa/` - design acceptance criteria
- `src/origin/` - prototype engine and observer
- `tests/` and `tools/` - test suite and measurement scripts

## Working With Coding Agents

Agent instructions are in [AGENTS.md](AGENTS.md);
[CLAUDE.md](CLAUDE.md) imports it.

## Creator

Jason Coffer