# Births and deaths without reloading the job market

**CONFIRMED by the owner, 2026-12-26, as the first task of M3 (since 2026-12-27 it comes before part 3 of M3, not part 1, [M3 design](2026-12-27-m3-how-people-affect-each-other.md), section 7), with an aim of 0.5 s a quarter. Above 1 s, work stops. Authorized and built on 2026-12-28, awaiting review: 250 births and 250 deaths add about 0.5 s with and without Rust ([report](../../benchmarks/stage1a-births-deaths-numbers.md)). Since that day births come before partners, so before all of part 3.** What follows is the plan as it was written. It covers speed. What a death does to someone's job is a separate rule, under [Found on the way](#found-on-the-way).

## The problem

During an advance, both versions keep the job market in memory: open vacancies, applications, and the people who have come up so far. A birth, death or other command writes to the save directly. Afterwards that memory is thrown away and read again for everyone, in case the command changed something.

A quarter of a year at 100,000 people, seed 2026, one run each, in seconds:

| In the quarter | Rust part | Python only | The reviewer |
|---|---|---|---|
| Neither | 1.63 | 2.57 | 1.6 and 2.9 |
| 125 deaths | 12.61 | 13.82 | |
| 250 deaths | 22.40 | 22.62 | 19.2 and 18.8 |
| 250 births | 22.80 | 23.79 | |
| 250 of each | 42.74 | 41.19 | |

- **Confirmed: about 0.08 s for each death, and the same for each birth,** in both versions. They always gave the same world.
- **At a rough 1,000 births and 1,000 deaths a year, that is about 165 s a year,** against the 12.0 s limit.
- A death that can be reversed probably costs twice as much, because the end of its restoration window is a second such command. Those were not measured.

**Where it goes,** from profiles with 60 deaths or births:

| | Share of the extra time |
|---|---|
| Reading state and birth date of all 78,747 workers again | Most of it, about 0.07 to 0.08 s each time |
| Reading people back one at a time as they come up, instead of together | Most of the rest |
| The birth or death itself, and writing the page early | About 0.001 s |

The last row was measured with the job market emptied: 250 deaths or births then add 0.2 to 0.3 s, so 1.0 to 1.3 ms each.

## What a command really changes

| Command | In the job market's memory |
|---|---|
| Birth | Nothing. A newborn is not among the people who could work |
| End of a restoration window | Nothing |
| Death | One person, who can no longer act. Their applications stay until each vacancy deals with them, as now |
| Restoration, moving house | One person, to be read again |
| A closure announced, and anything new | Treated as everything, as now |

## Proposal

1. **Keep the memory through a command.** The page is still written first, so the command sees a complete save.
2. **Each command says what it changed:** nobody, these people, or everything. **Everything is the default,** so a new command that says nothing is slow but never wrong.
3. **After the command, forget only those people.** They are read again if they come up. Someone who has died is then found to be dead by the reading that exists today. Their short entry in the list of workers is refreshed too, so no old state stays behind.
4. Event and queue numbers are read again after every command, as now.

In Python this changes `Page.outside` and `Desk`. In Rust, `rust_page.py` keeps the same `World` instead of building a new one, and `World` gains one method to forget people. No rule, random draw or saved table changes.

**Expected:** 1 to 2 ms for each birth or death, so 250 deaths would add under 0.5 s. At 2,000 events a year that is 2 to 4 s. This is an estimate. If M3 needs more, the next step is to stop writing the page early for each event. That is a larger change and is not proposed now.

## Showing that worlds stay identical

Keeping the memory is already known to equal reading it again: advances that are stepped, stopped and reopened give one world. What is new is that a command happens in between. So:

- **A check after every command, in tests:** build a fresh memory from the save and compare it with the kept one, field by field. A command that claims too little fails at once, at the place of the mistake.
- **Whole worlds:** the present code, the new Python and the new Rust, at several seeds, page lengths and steps, with births, both kinds of death, restorations and ends of windows.
- **Prepared cases:** a death of someone who is looking, has applied, holds an offer, has accepted, works, or is due to start that same second. Two deaths in one second. A birth and a death in one household. A restoration on the same page.
- Killed inside a page and resumed, by either version.

## Order of work

1. The comparison check, run on the present code.
2. Python, then its worlds against the present ones.
3. Rust, then whole worlds again. The timings above are the recorded benchmark for moving it.
4. `tools/m2b_first_step.py lives` before and after. **CONFIRMED:** 250 births and 250 deaths should add about 0.5 s to the quarter. Above 1 s, work stops.

## Found on the way

**A death leaves a person's working life unfinished, in both versions.** Every run with deaths ended with the save check reporting "someone looking for work has no date to look again". The dead person still counts as looking. When their next date comes, it is dropped. A dead worker also still holds their post.

If they are restored after that date was dropped, they would be looking for work but never look again on schedule. This follows from the code; no test covers it yet. Ordinary worlds have no deaths, so none is affected today.

**Settled by the owner, 2026-12-26:** in M3 a death ends the person's working life at once and their post is advertised ([N-016](../../npc-system.md)). The restoration code stays as it is.

- **This changes the table above.** A death then touches the person, their vacancies and their post, so the command must name all three as changed.
- **OPEN:** what a restored person gets back.

**The limit and the yearly budget did not fit.** 1 s a quarter is up to 4 s a year. Full M2 is expected at about 9.0 s, so M2 with births and deaths could take 13.0 s. **Decided on 2026-12-27:** 12.0 s covers M2 only, and M3 gets its own limits after measurement ([step A plan](2026-12-26-m2b-step-a-plan.md), section 9).

## Reproduce

```powershell
py -3.14 tools/m2b_first_step.py bases <empty folder>   # first
py -3.14 tools/m2b_first_step.py lives <same folder>
```
