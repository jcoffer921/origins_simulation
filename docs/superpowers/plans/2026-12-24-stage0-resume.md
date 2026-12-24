# Stage 0: resume note

Paused at the owner's request after the 100,000 benchmarks, to continue in a new session.

**Read:** this file, then [the plan](2026-12-24-stage0-foundation.md) (Task 8 and the review gates).

**Branch:** `phase1/stage0-foundation`. Implementation started from `9f1e7b0`. `master` is untouched.

## Owner's instructions for this stage
- One implementation agent (the session itself) and one independent reviewer at the end.
- Commit incrementally as tasks are validated.
- Stay within Stage 0: no Stage 1, no real AI provider, no UI, no new mechanics.
- Final report: benchmark results, test coverage, architectural decisions, limitations, and whether Python remains suitable.

## Done
Tasks 1 to 7 are committed; 64 tests passed (`py -3.14 -m unittest discover -s tests -t . -v`).

## Benchmarks
- Raw results: `bench-results/result-*.json` (git-ignored, on this machine only). Profiles: `bench-results/profiles/`.
- 10,000: three runs of every workload, all finished.
- 100,000: started in the background (`bench-results/log-100000.txt`, then `log-100000-profile.txt`). Closing the session may stop it; check that three results exist per workload and rerun any missing with `PYTHONPATH=src bash bench-results/run.sh 100000 <runs> <workloads>`.
- 1,000,000: **not started.**

## Remaining
1. Check the 100,000 results against Gate A (any 1,000,000 workload estimated over 4 hours).
2. 1,000,000: `DAYS=30 PYTHONPATH=src bash bench-results/run.sh 1000000 1 generate routine routine_quarterly surge storage queries journal` (no `skip`).
3. Run `py -3.14 tools/coverage.py` (written, never run, uncommitted), then commit it.
4. Write `docs/benchmarks/stage0-report.md` (tables: `py -3.14 -m origin.bench report --in bench-results`), update the Phase 1 design, apply Gate B.
5. One independent reviewer on `9f1e7b0..HEAD`, with the plan's Review Focus list and the decisions below; fix Critical and Important findings test-first.
6. Report to the owner.

## Decisions made while implementing
- Lifecycle commands take an optional `config`, because creating or restoring a person queues a review.
- A new person's first review is spread randomly across the interval.
- Handler imports in `scheduler.py` are local, to avoid an import cycle.
- `levels.set_level` is shared so a review never queues twice; added `journal.record_many`.
- `deliver` refuses a child count different from the number of places reserved.
- A queued `death` carries no cause event, so the surge workload calls the death command directly.
- The benchmark generator first produced parents younger than their children (dead and living birth years overlap); fixed, and caught by the invariant check.

## Open question for the owner
What happens to a pregnancy when the gestating parent dies and can no longer be restored? Slots stay reserved and the case is flagged `needs_canon_review`.
