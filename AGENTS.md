# AGENTS.md

Instructions for coding agents working in this repository.

## Project

Origin is a single-player, 2D civilization simulation set from 2026 to 3026. The player controls one Guardian; everyone else acts on their own.

The Simulation Agent and Overseer Agent in [docs/simulation.md](docs/simulation.md) are parts of the game design, not instructions for coding agents.

**Status: pre-production.** The repository holds design documents only. There is no application code, build, test suite or dependency manifest. Python and SQLite are the provisional foundation; benchmarks decide whether to keep them. Runtime code needs a separate authorization.

## Read first

1. [docs/index.md](docs/index.md): document map and rule status.
2. The domain doc for the topic you are changing.
3. [IMPLEMENTATION_HANDOFF.md](IMPLEMENTATION_HANDOFF.md): product definition and documentation work order. Its rule list is partly superseded; domain docs win.

## Layout

| Path | Contents |
|---|---|
| `docs/*.md` | Canonical design, one subject per file |
| `docs/superpowers/specs/` | Draft specs. Not authoritative until the owner approves them |
| `config/design-defaults.json` | Proposed numeric tuning |
| `qa/design-acceptance.md` | Acceptance criteria in prose, not executable tests |

## Rule status

- **CONFIRMED**: explicit owner decision. Change it only when the owner does.
- **PROPOSED**: a suggestion. It may be tuned or replaced; never treat it as mandatory.
- **OPEN**: undecided. Ask the owner instead of filling the gap.

## Editing rules

- Define each rule once, in its domain doc, and link to it elsewhere.
- Keep rule IDs (for example `G-006`, `P-008`, `BP-01`) stable. A prefix does not always tell you the file (`M-` and `GOV-` rules span several), so search `docs/` for the ID.
- Pact clauses are `BP-`; ability rules are `P-`.
- Re-read a file before editing it. Other sessions may be changing the docs.
- When a decision changes, update the domain doc, then any affected entry in `config/` and `qa/`.
- A new design doc also goes in the table in [docs/index.md](docs/index.md).
- Point out contradictions to the owner rather than silently choosing a side.
- Never score demographic identity as morality, or encode real-world political views as traits of a character, faction or race.

## Not authorized without a separate request

Writing application code, installing dependencies, deploying, publishing, changing repository visibility or pushing commits.

## Git

- `master` is the main branch; work on a topic branch.
- Commit only when asked.
- Keep secrets, accounts and personal data out of version control.
