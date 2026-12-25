# Origin — First Playable & Budgeted AI Development Plan

**Version:** 1.2  
**Date:** December 24, 2026  
**Creator and final decision-maker:** the owner  
**Status:** APPROVED by the owner on 2026-12-24, with three reference and dependency fixes. Documentation and planning only.

**v1.2 review notes** — Stage 0.5 remains the priority. Stage 1A tests one family in the developer observer. Unity work follows a passing checkpoint, and Stage 1B sets the initial power distribution.

## 1. Purpose

Origin — Millennium Simulator is an autonomous, persistent world simulation spanning 2026–3026. The long-term vision includes supernatural abilities, independent civilizations, governance, economics, technological progress, planetary expansion and uncertain emergent histories. The first playable release must demonstrate the core experience without attempting to deliver every one of those systems simultaneously.

**The first playable objective is life simulation and generational storytelling, distinguished by Origin's supernatural influence.** The player should be able to follow an individual's family across a century and observe how their choices, circumstances, relationships, inherited characteristics, and abilities shape its history. Origin may influence events but cannot guarantee the family's prosperity, survival or success.

This plan narrows the implementation scope; it does not remove future features from canon. It is intended for the owner's review and later coding-agent handoff.

### Status and precedence

- **Confirmed:** Previously approved project mechanics and decisions.
- **Proposed:** The implementation scope, milestones, architecture and review criteria recommended here. the owner will approve or revise them.
- **Open:** Decisions that must not be invented by the coding agent.
- **Deferred:** Canonical or anticipated systems that are deliberately outside the first playable slice.

Read this plan alongside the current repository design index, Phase 1 technical design, Stage 0 implementation and benchmark reports, Stage 0.5 plan, and the project's canon addenda (especially NPC specification v1.0, progression addendum v1.1 and reconciliation addendum v1.2). The current repository, once verified, takes precedence over stale earlier copies. This standalone plan uses the creator's latest discussion and reported repository reviews; it is not a code or repository audit.

**Authorization boundary:** Approval of this plan permits documentation integration and technical planning only. Runtime work, commits/merges, live AI provider connections, and public release require the creator's applicable separate authorization. Do not begin Stage 1 or subsequent stages merely because this document exists.

## 2. First playable experience

### 2.0 First checkpoint — one region, no powers, one family

Before expanding the first playable scope, establish a bounded **Stage 1 family simulation checkpoint**. In an isolated representative test world with one region, instantiate ordinary people, households, relationships, needs/occupations, demographic events and archival genealogy. Disable player supernatural actions and model inference for this checkpoint. Use the developer observer to select one ordinary family and follow its actual history across 100 simulated years.

This is a test fixture, not a change to the canonical full-Earth world or the unresolved initial 2026 power distribution. The selected family need not survive, have descendants or acquire influence; extinctions and ordinary outcomes are authentic results. Use several seeds and inspect actual relationships, changes of circumstance, losses and opportunities. No prewritten narrative or special treatment for the observed family.

**Checkpoint gate:** the owner evaluates questions 1, 2, 3, 5 and 6 in Section 7 (using the developer observer rather than final gameplay UI); question 4 is expressly not applicable before powers. For question 2, the observer **must switch to a distinct player-knowledge view** which reveals only information the chosen observer/player could legitimately know from public records, discovered events, or authorized interactions. Do not use internal causality traces, private attributes, exact hidden intentions or potential, unrevealed relationships, or developer-only state to make the story understandable. If no Origin exists in the no-powers fixture, use a scoped hypothetical ordinary player-observer perspective with legitimately available information, not fabricated Origin knowledge. Developer-only inspection may be used separately for debugging but cannot satisfy that qualitative test. Record evidence, limitations and the creator's approval before expanding to the supernatural vertical slice. If ordinary lives are uninteresting or incoherent, improve autonomy/relationships/history first instead of adding more systems.

### 2.1 The vertical slice

A successful first playable scenario should make the following possible:

1. The player creates an eligible starting Origin profile and chooses a geographical starting location. the owner's preferred testing region is Philadelphia, but it is not a mandatory or scripted spawn.
2. The world initializes with individual NPCs of varied ages, backgrounds, existing households, relationships, occupations and aspirations.
3. The player explores a local region or uses an initial region-based interface to discover NPCs, including ordinary people with no special narrative significance.
4. Origin may lawfully assist, communicate with, heal, or grant an approved ability to an eligible individual, subject to the applicable mechanics.
5. The player follows a person and their family as years pass, viewing actual recorded marriages/partnerships, family relationships, births, deaths, migrations, occupations, achievements, conflicts, discoveries and ability manifestations where the world actually produces them.
6. The player advances time over years or decades, potentially traversing a hundred years of history. NPCs and institutions continue acting autonomously; valuable opportunities and events may be missed.
7. Descendants may develop unusual abilities, pursue new occupations, establish influential relationships, or make decisions the player did not expect. A lineage may also stagnate, fail, or become extinct.
8. The player returns to the lineage or archived individuals and sees a coherent history grounded in validated events. No special family outcome is guaranteed. The century demonstration defaults to an explicitly selected rule-only simulation mode; model-assisted play can produce a different valid history (Section 5).

**Do not script this story, designate the first observed family as a protagonist family, force a descendant to receive powers, ensure a lineage survives, or create a special exception for Origin's favorite NPC.** The scenario is a test of systems, not a prescribed narrative.

### 2.2 What the first playable should establish

| Experience | Evidence of success |
|---|---|
| A world exists without the player | Time advances and NPCs make consequential choices in a no-intervention run. |
| Individual identity matters | People retain stable profiles, personal histories, changing relationships and distinct choices. |
| Generations matter | Birth, aging, death, genetics, genealogy and archives remain consistent across generations. |
| Origin matters without controlling everything | Valid player actions can influence outcomes without forcing NPC decisions. |
| Supernatural mechanics matter | A limited selection of powers meaningfully influences actual lives while respecting canon. |
| History matters | A family can be inspected decades later, including deceased members and historical events. |
| Performance matters | Long rule-only time advances meet or are reviewed against a provisional 100,000-person runtime target, remain interruptible, and do not require an AI call per person. Model-assisted timing is measured separately. |

## 3. Scope for the first playable release

### 3.1 Must-have systems after the one-region checkpoint

| Domain | Minimum meaningful implementation |
|---|---|
| Geography and initialization | Geographic Earth represented at scalable regional detail; selected starting region in higher detail; versioned geography and demographic inputs; seeded mixed-age population with coherent existing histories. |
| Persistent individuals | Stable identities, relationships, needs, traits, motivations, aspirations, occupations, age/health, and personal histories where the canon requires them. Preserve information without inventing detailed histories for unknown ancestors. |
| Autonomy | Deterministically validated rule-driven routines and contextual choices; independent NPC goals and opportunities. Activity and relevance can change over time without permanently designating anyone as insignificant. |
| Relationships and households | Meaningful relationship formation, changes, households, and biological/social genealogy; no forced relationships or fixed outcomes. |
| Demographics | Birth, aging, mortality, migration, population ceiling, established capacity reservations, validated pregnancy outcomes, and historical records. |
| Generational progress | Inheritance, individual development, meaningful variation, and finite lifespans; per-ability potential and advancement under existing rules. |
| Minimal social context | Basic employment/occupations, access to resources, education, essential institutions, local needs, and meaningful consequences of NPC choices. Keep underlying systems modest, not empty. |
| Player character | Eligible custom Origin profile, selected starting location, region-based movement, known NPC observation, contextually valid interactions and time controls. |
| Small supernatural slice | A few approved ability profiles and valid grant/healing or other limited actions; power ownership, class, mastery, soul capacity, eligibility and restrictions are enforced for every supported effect. |
| Historical inspection | Event history, NPC profile views, deceased archives, known relationships, family tree/lineage navigation and persistent bookmarks or equivalent stable references. |
| AI integration | Provider-independent proposal interface, explicitly selected rule-only or budgeted model-assisted mode, separate Simulation/Overseer budgets, mock and disabled-model paths, rule validation and recorded-input replay. |
| Interface | Use only the developer observer for Stage 1A. Begin Unity work after the checkpoint passes and integrate the client when the engine contracts stabilize. |

The final subset of actual supernatural profiles is **open**. Candidate examples are localized healing, a mobility ability, and one simple elemental or physical ability with clearly bounded effects. Choose only profiles approved by the owner; do not approve the entire catalog or invent quantitative thresholds.

### 3.2 Phase 1 Stage 2: minimum supported rules and explicitly deferred actions

Stage 2A supports a subset of Phase 1. Track deferred rules under Stage 2B. For grants, first distinguish a preview from a deliberate attempt. Evaluate qualifying prohibited attempts under BP-06 **before** checking feature availability. Block the grant and apply at most one warning per qualifying incident. Previews and feature unavailability alone never trigger warnings. Reject other unsupported actions without granting their effects.

| Rule or capability | First playable scope |
|---|---|
| Initial Origin and ordinary grants | Keep universal successor/initial-profile eligibility, protected-offense blocks, souls/slots, capacity, core class/mastery constraints and any required validation for selected abilities. |
| Pact warnings and accountability | Implement warning/non-stacking rules that actually apply to enabled actions, including qualifying deliberate protected-grant attempts if grants are enabled. The third qualifying warning permanently kills the current Origin; enforce the terminal transition in Section 3.2.1 even though successor gameplay remains deferred. Implement other mandatory consequences before enabling triggering actions. Defer advanced adjudication and independent council termination gameplay until necessary procedures are supported. |
| Illicit Tier 1/2/3 grants | Defer playable illicit grants until required exceptions, warnings, sealing interactions and capacity checks are implemented and tested. Refusal is not an alteration to their eventual canonical availability. Preserve established handling of deliberately attempted prohibited grants. |
| Sealing and restoration/removal | Keep sealed-state access restrictions if such states exist in the saved world; prevent unauthorized use. Defer player sealing/unsealing and restoration of removed abilities unless verified as a dependency of an enabled feature. Do not treat a disabled operation as freeing a soul or mimicry slot. |
| Mimicry and extraction | Defer usable mimicry, copying, extraction tools and associated slot/ownership mechanics. Reject attempted activation while unsupported. Do not revise their eventual rules. |
| Temporal powers | Preserve Stage 0's lifecycle/reservation invariants and previously approved restoration windows. Defer playable time reversal, death restoration, sacrifice and other temporal actions until their separate rules are implemented and tested. Time acceleration is not temporal manipulation. Test-only restoration fixtures are not player privileges. |
| Synergies and hybrid evolution | Preserve distinct abilities, class/mastery/potential fields and applicable limits. Defer creative multi-power combinations and synergy-driven progression until the supported profiles and combination validation are approved; reject unsupported combinations. |
| Governance and councils | Provide foundational institutions and mandatory safeguards needed for currently supported actions; defer detailed politics, independent council adjudication, and complex intervention rights where not yet supported. |
| Singularities and other advanced powers | Defer unsupported manifestations, tools and high-order player interactions from the minimal test fixture; do not silently change their eventual emergence/uniqueness rules. |

Where a proposed Stage 2 action depends on a deferred rule, either include that minimum dependency with acceptance tests or leave the action unavailable. The full catalog and unsupported player powers remain unapproved for implementation.

#### 3.2.1 Third-warning termination and observer-only continuation

**Confirmed canon:** Under the existing three-warning binding pact (GOV-013), each qualifying incident generates at most one warning. A third qualifying warning permanently kills the current Origin; the fallen holder cannot be resurrected, recalled or reclaim Origin Class. The world does not automatically end with Origin's death. Preserve established warning permanence and do not confuse this route with independent council termination or voluntary sacrifice.

**Proposed first-playable handling:** Because legitimate successor selection and activation are not yet implemented, do not improvise succession or leave the current player in a broken state. If the third warning is triggered during supported gameplay:

1. The engine atomically records the qualifying warning, permanent death, end of tenure, and applicable population/legacy transitions. It must be idempotent and enforce the established irreversible-death reservation policy. No restoration reservation is created for this permanently irreversible death.
2. Disable every Origin-specific command for that deceased holder. No transfer after the third violation, continuation as a living player character, resurrection workaround, power usage, or automatic replacement is permitted.
3. Transition the player to **observer-only mode**. The user may observe legitimate knowledge-scoped world history, operate out-of-world pause/time-advance/save/load controls, and use allowed observational navigation. They do not become an NPC, council member, or new Origin; they cannot affect in-world events through this view.
4. Continue autonomous world simulation, demographic events, NPC choices and history. Preserve current conditions, past warning/tenure records and existing consequences.
5. Mark successor activation as an unsupported development dependency and preserve any relevant state for later integration. Do not invent a successor, run an unapproved candidate-selection rule, or claim that no successor could ever naturally emerge. Continued Originless observer play is a temporary prototype limitation, not a permanent change to canonical succession or rebirth mechanics. When succession is implemented, the canonical eligibility and existing exceptional restrictions must govern it.

Expose the permanent-death/observer status clearly in the client and developer observer. A separate authorized developer inspection mode remains distinct from ordinary player/observer knowledge. Do not reveal all hidden NPC values because the player ceased to control Origin.

### 3.3 Defer until after the first playable

The following are not deleted from the project:

- Detailed economic markets, production chains, public finance, trade, employment models, and interregional policy.
- Full political institutions, diplomacy, elections, regulatory systems, legal procedures, and large-scale conflict.
- The complete ability catalog, advanced synergy discovery, complex combat, high-order reality and cosmic manipulation.
- Full interplanetary civilization, large existential events, endgame scenarios and comprehensive technological eras.
- Highly polished visuals, exhaustive custom character appearance, complex animations, multiplayer, monetization and public-release infrastructure.

Basic institutions and resource constraints still belong to the first playable because they provide meaningful contexts for people. Dormant future systems must not be presented as simulated facts. Retain established constraints and explicitly identify unsupported actions rather than weakening them.

## 4. Architecture and authority

### 4.1 Three-component separation (confirmed)

| Component | Responsibility |
|---|---|
| Simulation Engine | Authoritative state, deterministic validation, events, clock, scheduling, population capacity, legal ability effects, persistence, and knowledge-scoped views. |
| Simulation Agent | Proposes contextually meaningful NPC decisions and unusual developments when appropriate, including creative ability uses within supplied constraints. |
| Overseer Agent | External consistency review, exploit identification, complex interaction analysis, testing insights, and recommendations. It is not an in-world character or council member. |

The engine alone commits validated state changes. Neither agent may alter the database, override hard rules or independently authorize new canon. An Overseer concern is advisory; it cannot veto a valid action on its own. The engine may reject or defer genuinely unvalidated actions according to existing rules, with a recorded reason.

### 4.2 Rule-driven first, AI-enhanced second

Use programmatic logic for ordinary needs, schedules, routine choices, aging, routine relationships/progression, movement opportunities and other predictable activity. The engine may use seeded stochastic models and deterministic ordering appropriate to each domain.

Reserve AI inference for significant or unusually complex decisions where additional contextual reasoning could create meaningful value, rather than letting every NPC request a model response at every review. Reusable validated interpretations may be cached or represented as approved rules. External AI improvements do not automatically increase NPC mastery or modify canon.

Every NPC must have a fair opportunity to qualify for significant-event reasoning under the same state-based eligibility policy, irrespective of player visibility. A scarce inference budget may mean that an eligible event is resolved by rules rather than a model, and that may produce a different valid life history. Do not promise identical opportunities, decisions or outcomes between model-assisted and fallback runs. Record when and why fallback handled an event; preserve autonomy and canonical constraints regardless of routing.

### 4.3 Persistence, replay and processing

Preserve Stage 0's validated data model where practical: individual records, current state, event history, stable IDs, seeded randomness, idempotent lifecycle operations, population reservations and safe transaction boundaries. Optimize after correctness is established.

- Develop event-driven scheduling and safe batched routine processing. Adapt review frequency to simulation state and saved settings, never machine performance.
- Quiet individuals may receive quarterly reviews; active individuals may require more frequent or immediate processing. Any relevant event can escalate an individual regardless of player proximity.
- Use mathematically equivalent lazy calculation for eligible state variables when feasible. Any change to behavior, distributions or RNG algorithms must be identified, versioned and reviewed rather than disguised as a performance-only improvement.
- Preserve distinct individual identity, relationships and opportunity even in lower-detail regions; batching must not replace a population with a single average person.
- Time skipping and repeated normal stepping must produce equivalent results under the same saved inference mode, initial seed, model/proposal replay inputs, rule versions and simulation configuration. An explicit, logged change from model-assisted to rule-only mode is a change in simulation policy; histories may legitimately diverge (Section 5).
- Historical events necessary for audit, genealogy, causality and temporal restoration remain available. Do not omit or delete them merely to improve throughput.

Python and SQLite remain the provisional foundation pending Gate B and Stage 0.5 evidence. A C# engine with Python agents is a possible future architecture, but migration is a substantive rewrite even when interfaces are stable. Keep database access and communication contracts independent of a specific frontend and AI provider. Do not assume language migration will fix database or scheduling bottlenecks.

## 5. Budgeted AI inference plan

### 5.1 Policy — explicit simulation modes rather than speed-dependent budgets

**Proposed for approval:** Maintain independent configurable budgets for the Simulation Agent and the Overseer Agent. Budgeted model-assisted gameplay uses simulated-time accounting periods, not hardware speed. Rule-only simulation is a first-class, fully supported mode rather than a degraded emergency path.

The inference cost conflict is material. Even if only 0.1% of 100,000 people required one model decision per simulated year, that would be 100 requests/year, 10,000 requests/century, and 100,000 requests/millennium at constant population. At an assumed two seconds per request, 10,000 sequential requests add approximately **5 hours 33 minutes per century**, before engine processing. This is an illustrative scenario, not a measured provider speed or approved rate.

| Mode | Behavior | Time/resolution tradeoff |
|---|---|---|
| Rule-only | Neither the Simulation Agent nor the Overseer Agent makes live gameplay model calls; routine and significant events use validated programmatic choices. Cases that would qualify for Overseer review are logged for later external review. | Default for the one-family checkpoint and recommended fast century advances. Eligible events can produce different valid outcomes than a model-assisted run. |
| Model-assisted | Simulator may request bounded inference for selected significant events, using separate saved agent budgets and rule fallback when unavailable. | Player accepts additional latency/cost; advance controls estimate work where possible and can be safely interrupted. A 20-minute century is not promised in this mode. |
| Mock / recorded replay | Deterministic test responses or previously recorded proposals are reused at their original simulated decision points. | Used for contracts, regression and exact replay; not new live inference. |

Mode is an explicit saved configuration, chosen by the player or developer before advancing. A long skip should offer an informed choice to run rule-only or remain model-assisted. Neither speed controls, CPU load, proximity, nor a wall-clock time limit may silently change routing policy. An explicit mode transition is recorded at the current simulated instant, does not rewrite earlier history, and may legitimately change future outcomes.

**Provisional rule-only century-skip target:** 100 simulated years at a representative baseline of 100,000 living individuals, approximately 20 minutes (12 seconds/year average), measured on the reference hardware with a documented approved workload. This is a planning target, not a hard timeout or universal guarantee. No promise is made for growing/larger populations, high-activity worlds, or real-model mode. Set this target before Stage 1 behavior design rather than discovering it at final gameplay review. A 10-minute century remains a stretch target. If the target is unattainable under acceptable behavior, return for creator review of workload, architecture or target; do not silently drop identities, significant events, or material outcomes.

Same saved mode and recorded inputs must preserve deterministic stepping/skipping. Different modes are intentionally different decision policies; equivalence is not required between them. Choose actual per-mode request/spending caps and performance limits using measured evidence and explicit approval. No real provider is enabled by this plan.

### 5.2 Proposed limited inference routing

| Event type | Default handling |
|---|---|
| Ordinary updates, schedules, routine needs | Rule-driven; no model call. |
| Repeated familiar decision | Validated rules or applicable cached interpretation; no unnecessary call. |
| Significant personal or family decision | Eligible for Simulation Agent routing after relevance and budget evaluation. |
| Unusual supernatural interaction | Structured proposal only where an approved ability and all relevant bounds exist; request review if genuinely ambiguous. |
| High-impact world event | Eligible for prioritized reasoning, based on actual consequences rather than player visibility. |
| Complex rule conflict or suspected exploit | External Overseer review if warranted and within its independent budget in model-assisted mode. In rule-only mode or when unavailable, log a deferred review candidate with its state/version context and let authoritative engine validation govern the action. |
| Rule-only mode, no provider, time-out or exhausted budget | Use a validated rule decision when available and record routing/fallback reason; otherwise reject or safely defer only the unresolved action, without halting general world progression. |

Priority selection should be deterministic from the simulated state and configuration. Prioritize consequential decisions without making every interesting character dependent on the model. Ensure background or distant NPCs can qualify under the same policy; not all eligible events will receive a call and rule fallback may change outcomes. Avoid using a model-generated importance score as the sole authority.

### 5.3 Accounting, limits, fallback and consistency

Proposed design requirements:

- Track requests and attempted requests per agent and per configured simulated period. Define separately any token, request, retry, context or operator-spending limits before connecting a real provider.
- Log the simulation time, purpose, subject or affected scope, priority, relevant configuration, budget availability, outcome and fallback reason. Store a structured accepted proposal with provenance so replay does not need to call the provider.
- In rule-only mode, deterministically record cases that meet the configured external Overseer review criteria in a deferred-review log. Preserve a case ID, time, relevant versioned rule/state/event references, validation outcome and reason without exposing them to gameplay. A previously recorded case may be considered by an authorized external reviewer after the skip; it does not automatically cause a live call, freeze an otherwise valid action, accumulate guaranteed inference debt, or retroactively rewrite canonical history. If the action is genuinely unvalidated, the engine's existing refusal/safe-deferral rule still applies. Keep records compact and deduplicate repeated instances where safe without erasing relevant evidence. Report deferred-review counts separately from model calls.
- Persist each agent’s spending and simulated budget period with the save. Switching modes or reloading the same save preserves usage. Only a scheduled simulated-period boundary renews the allowance. Rule-only play makes no live calls. Record mode changes and use the same accounting for stepping and skipping.
- Evaluate priorities and budget availability before requesting inference. Consider an explicit allocation for exceptionally consequential events; do not make this a hard-coded plot-protection mechanism.
- A retry/failure cannot provide an unlimited free path around budgets. Transport-level timeout behavior must not arbitrarily change world scheduling; document the distinction between replaying recorded results and running a fresh model session.
- When a request is unavailable or denied, use a validated rule path at the appropriate simulated time where possible. A proposal that cannot be safely evaluated must not be executed just because the model budget is exhausted.
- Do not bank unused periods or create indefinite inference debt unless the owner later approves a specific bounded policy. A fallback decision is not automatically rerun or rewritten after budget resets.
- Keep UI/administrator visibility of inference consumption separate from NPC knowledge. Do not connect a real provider, disclose private state beyond required scoped context, store secrets in saves or code, or incur provider charges without explicit selection and approval.

The rule-only mode must run the full supported world without inference. Same seed plus the **same inference mode, rule configuration and recorded inputs** must produce equivalent replay, including saved mode changes. A fresh model-enabled simulation is not required to reproduce rule-only exactly because different valid proposals and fallbacks can produce different histories. Both modes preserve all invariants, the eligibility of any NPC for applicable routing, and distinct individual records.

**Open:** exact model-assisted budgets, accounting periods, token limits, priority weights, batching policy, model/provider, retry handling, real-call spending and estimated acceptable model-assisted latency. The rule-only benchmark target is proposed above; do not confuse it with a real-provider performance promise. Choose numerical inference budgets through measured evidence and creator approval.

### 5.4 Budget and performance metrics

For each test, report:

- Number of routine events, significant-event candidates, accepted model calls, fallbacks, rejected/deferred proposals and calls by reason.
- Selected saved inference mode, mode changes, simulated years represented, wall-clock runtime, model waiting time, request count and tokens used per simulated period. Report rule-only versus model-assisted timing separately.
- Event and outcome consistency, replay fidelity, offline progression and any loss of detail attributable to fallback.
- Distribution of escalations across regions/processing levels; no systematic exclusion of quiet or remote NPCs.
- Measured costs only if the owner explicitly enables a real provider; distinguish projected costs from actual usage.

## 6. Development order and review gates

This is a proposed sequencing plan, not a fixed calendar. Do not begin new stages while foundational correctness defects remain outstanding.

| Stage | Main deliverables | Exit/review |
|---|---|---|
| Stage 0 correction — completed and reviewed | Review fixes committed; reviewer verified all 74 tests passed. Retain baseline evidence for failed saves, slot replacement, restoration boundary, concurrent handles and interruptible skips. | Do not reopen resolved fixes without new evidence; continue regression testing. |
| Stage 0.5 optimization — approved and under way | Branch phase1/stage05-performance: cache/elapsed-time changes committed; quarterly-review change passes all 85 tests but is uncommitted at latest review. Continue approved optimization scope and benchmark after integration. | Controlled performance evidence, zero regressions/new failures, reproducible replay and owner decision (Gate B); no new timings yet. |
| Stage 1A — One-region ordinary-life checkpoint | Rule-only one-region test fixture; no powers or Origin interventions. Routine autonomy, relationships/households, demographics, historical records, developer observer. | Follow one actual family for a century; review checkpoint questions in Section 2.0, validate history, and obtain creator sign-off before broadening scope. |
| Stage 1B — Living world | Initialize geographic regions, the 2026 power distribution and founding conditions, the eligible player profile, and autonomous households. | Verify life histories and progression without a model or player intervention. Measure performance with the new behavior. |
| Stage 2A — Origin vertical slice | Player commands, travel, interactions, approved limited profiles, mandatory eligibility/pact warnings including permanent third-warning death and observer continuation, knowledge-scoped views and time controls. Use Section 3.2. | Valid action chain, terminal-state/observer tests, unsupported-action refusal tests, and no bypass through deferred mimicry, sealing, temporal, synergy or governance mechanics. |
| Stage 2B — Deferred Phase 1 rule expansion (after first-playable slice or separate approval) | Remaining mimicry/extraction, sealing/restoration, temporal abilities, advanced synergy and council/governance dependencies, plus any other original Phase 1 Stage 2 requirements not yet supported. | Separate creator-approved scope, complete validators/tests for each enabled action; no silent removal from roadmap. |
| Stage 3A — Budgeted intelligence for first playable; depends on 2A, not deferred 2B | Mock/provider-independent interfaces, explicit saved modes, separate budgets, fair eligibility, recorded fallbacks and proposal replay. | Valid rule-only and mock worlds; same-mode replay parity, no unauthorized state changes; real provider only after separate approval. |
| First playable / 2D client | Developer observer and thin Unity or equivalent client; basic region map, NPC/lineage navigation, character controls, event history and explicit inference-mode selection. | All applicable FP acceptance tests pass; rule-only performance reviewed against provisional target; the owner’s six-question qualitative checklist passes or he explicitly accepts documented limitations. |

Epic-level politics, economics, combat, cosmology, expanded power systems and visual refinement follow the first playable rather than determining whether it can begin.

### 6.1 Current baseline and Gate B

The old monthly workload at 100,000 people had an 80-second annual median, with later runs spanning 75–328 seconds. The old quarterly workload took 28 seconds per year, but gave people fewer chances for events. Its roughly 47-minute century extrapolation understates the cost of preserving those opportunities. Compare the updated workloads at equivalent event exposure and report actual event counts alongside elapsed time.

**Current reviewer-verified status (December 24, 2026):**
- Stage 0 review fixes are committed. The reviewer directly observed **74/74 tests passing** with those fixes committed; the prior seven failures are resolved.
- Stage 0.5 is approved and under way on `phase1/stage05-performance`.
- Cache and elapsed-time optimization steps are committed. The quarterly-review step passes **85/85 tests**, but was not committed at the time of the review.
- **No timings have been measured for the newly optimized code.** Do not treat passing tests or older cache/quarterly experiments as evidence that the integrated branch meets the target.

The status above is supplied by the reviewer of the coding agent's repository; this document does not claim a separate direct repository inspection. Obtain the current branch commit, integrated suite results, workload configuration and fresh controlled benchmark tables before closing Gate B.

**Provisional decision before Stage 1:** target 12 seconds per simulated year / 20 minutes per century at 100,000 living NPCs in the documented rule-only adaptive workload, with 6 seconds/year as a stretch goal. Use the same target as a planning constraint for Stage 1 behavior and assess it again against real life simulation; Stage 0.5 cannot guarantee final behavior performance. Document hardware, Python/SQLite versions, cache setting, seed, workload and test mode. Use three comparable runs on an idle machine, report each measurement, median and variation, and keep fixed-frequency comparisons distinct from changed behavior. Investigate the large observed timing variance rather than promising a runtime from one favorable result.

**Performance risk.** The reviewer estimates that meeting the target requires about 3.3× the earlier review throughput. A possible 2× improvement still falls short. Measure the integrated branch before drawing conclusions.

**Storage check.** Stage 0 added about 23 MB over ten years at 100,000 living people, with placeholder events and little turnover. Avoid projecting that rate across a millennium. Track growth per decade, archived individuals, event and deferred-review logs, and lineage query latency. Repeat as real turnover and review logging become available.

If the target is missed, do not silently redefine it, mark Gate B passed by assumption, or force a language rewrite. Return measured bottlenecks and alternatives to the owner for review. A C# comparison must use equivalent semantics, input data, durability, workload and tests. Test rule-only and model-assisted performance separately; the century target is not an inference-latency guarantee.

Stage 0.5 approval is not Stage 1 implementation approval; Gate B and later runtime authorizations remain decisions for the owner.

### 6.2 Developer observer and Unity readiness

A lightweight local developer observer can be built after the correctness gate if separately authorized. It may display the clock, population/occupancy/reservations, event queue, processing statistics, individual profiles, lineage and historical events. Prefer engine query projections or consistent snapshots, not uncontrolled concurrent writes to the authoritative save. Developer inspection of hidden values is distinct from the player's in-world knowledge.

Begin Unity work, including mock screens, only after Stage 1A passes. Connect the live client once the engine exposes a stable versioned API covering the following functions.

- World and region initialization.
- Eligible player profile and location.
- Validated player commands with rejection explanations.
- Clock advance, cancellation, save/load and event/status projections.
- Known NPC and genealogy views that respect discovery boundaries.

Use Unity initially as a thin presentation client, not a second authoritative engine. It should not directly mutate SQLite or bypass ability/eligibility/population validators. A basic 2D map and meaningful commands are more important than polished graphics.

**Open integration decision, with provisional recommendation:** Unity is a C# client and the current engine is Python. Keep them as separate local processes, with the engine owning the save. Evaluate a versioned loopback HTTP/JSON API for request/response commands and status queries, a cancellable long-advance operation with a stable operation ID, and periodic/event-stream projections for UI updates as needed. Bind the local service to loopback only by default, restrict mutation to engine-validated command paths, protect session access, and do not expose the engine publicly. Alternatives (e.g. local pipes or gRPC) can be compared if measured runtime or tooling warrants them. Do not hard-code a protocol into simulation domain logic; define typed/versioned commands and data contracts. Choose the transport explicitly before real client integration, not before mock UI work. If the engine later moves to C#, compatible semantics could preserve portions of the client but migration is not guaranteed to be trivial.

After Stage 1A passes, label any mock views clearly. Disable the observer and live model requests during isolated engine benchmarks. Transport, client milestones and implementation remain subject to creator approval.

## 7. Acceptance scenarios for the first playable

These scenarios evaluate the intent of the slice; implement only after applicable scope and rules are approved. They are not completed runtime tests.

| ID | Scenario | Expected result |
|---|---|---|
| FP-01 | Initialize the same seeded mixed-age world twice with the same version/configuration. | Coherent, reproducible identities, ages, households, roles and relationships. |
| FP-02 | Advance a world for years without Origin interventions or an AI provider. | Distinct NPC choices, valid life events and autonomous progression; no blocked global clock. |
| FP-03 | Select Philadelphia, then test another available starting location. | Eligible character can start in either; no fixed mandatory spawn or predetermined cast. |
| FP-04 | Follow a low-profile NPC and their lineage for a century. | Preserve actual descendants, relationships, deaths, choices, and archives. Extinction or lack of children is valid. |
| FP-05 | Origin takes a valid supported action affecting a member of a family. | Consequences follow actual rules and NPC autonomy, with provenance and persistence; no scripted family outcome. |
| FP-06 | Propose an invalid power grant, eligibility/capacity bypass or unapproved ability. | Reject through engine validation; any established warning/consequence is applied as appropriate. |
| FP-07 | NPC develops or inherits an approved ability. | Individualized potential, relevant restrictions, class and mastery remain separate; no guaranteed advancement. |
| FP-08 | Quiet NPC encounters a significant opportunity far from Origin. | Event can escalate processing without changing identity or requiring player interest. |
| FP-09 | A simulated event produces a pregnancy, birth, death or restoration near the cap. | Validate living count and reservations; no illegal birth, automatic culling or indefinite unresolved reservation. |
| FP-10 | Exhaust an agent’s budget, switch modes twice, then save and reload within the same period. Repeat for each agent. | Usage persists independently. Fallback continues until the next scheduled period, with no duplicate charges or additional allowance. |
| FP-11 | Spend Overseer budget while a significant valid action is proposed. | Engine authority persists; no forced model veto, and invalid actions remain invalid. |
| FP-12 | Mock or real provider produces malformed, impossible or unapproved proposals. | Reject or safely defer the specific proposal; no unauthorized mutation, concealment of failures or violation of canon. |
| FP-13 | Advance in steps, then replay the equivalent long jump from the same initial state, saved inference mode and recorded inputs. | Equivalent canonical outcomes under the same configuration and rule versions, including correct ordering and historical records. |
| FP-14 | Interrupt a long skip, save, reload and resume. | Safe committed checkpoint, no backward clock, duplicate lifecycle operation, lost history or cap violation. |
| FP-15 | Inspect a family member's profile through both developer and gameplay modes. | Developer can inspect authorized internal state; player-facing display reveals only legitimate known information. |
| FP-16 | Attempt direct mutation from the Unity or observer client. | Reject unauthorized changes; all legitimate commands are validated by the engine. |
| FP-17 | Run three comparable fixed and adaptive trials at 100,000 people, preserving chances for events. | Report timing variation, event exposure, outcomes, replay checks and storage growth. Separate measured runs from extrapolated century estimates. |
| FP-18 | A family unexpectedly becomes extinct or never attains powers. | Preserve coherent archives and accept the outcome; no artificial rescue, guaranteed successor or forced significance. |
| FP-19 | Run the one-region, ordinary-life checkpoint without powers or models for a century. | Coherent autonomous lives and actual family history via observer; creator evaluates checkpoint qualitative questions before broadening scope. |
| FP-20 | Select rule-only for a long skip after model-assisted play. | Explicit saved policy change, no live AI calls during rule-only period, no retrospective outcomes changed; cross-mode histories may differ. |
| FP-21 | A quiet NPC qualifies for model consideration after budget is exhausted. | NPC remains eligible for routing; rules resolve the event if valid, with fallback logged; no promise of identical outcome. |
| FP-22 | Attempt activation of deferred mimicry, extraction, sealing/unsealing, temporal or synergy actions. | Unsupported action fails explicitly without effect; existing sealed access restrictions, capacity, cooldown and other lawful constraints remain intact. |
| FP-23 | Preview a grant, request an unfinished feature, then deliberately attempt a protected grant while illicit grants are disabled. Retry the same incident. | Only the qualifying attempt produces a warning. Check it before feature availability, block the grant, and count the incident once. |
| FP-24 | Use a thin Unity client to submit a command or cancel a long advance. | Stable versioned request and operation/status semantics, engine validation, no client-side save mutations or unauthorized access. |
| FP-25 | Current Origin receives a third qualifying pact warning during the supported grant slice. | Exactly one terminal death/tenure transition, irreversible death and no restoration reservation or unauthorized resurrection; player becomes observer-only. Origin commands fail, valid time advancement/save/load and autonomous NPC progression continue, and unimplemented succession is clearly identified without fabricating a successor. |
| FP-26 | Evaluate question 2 in the one-region developer observer where hidden internal fields exist. | Use the separate player-knowledge projection; ordinary explanations and evidence remain legible without developer-only facts. Hidden attributes and internal traces cannot satisfy the qualitative gate. |
| FP-27 | A complex case qualifies for Overseer review during a rule-only century skip. | Record deferred-review case with relevant provenance and validation result, make no live Overseer model call, preserve engine authority and valid clock progression; later review is not automatic history rewriting. |

### Qualitative release gate (required)

the owner should be able to answer the following after playing a test session:

1. Does the person I followed seem like an individual rather than a statistic?
2. Can I understand why meaningful events occurred using only the player-knowledge view (no developer-only values, internal traces or evidence the current observer could not legitimately know)?
3. Are generational outcomes varied, interesting and sometimes surprising across different seeds?
4. Can a limited supernatural action change a family's story without overriding their autonomy?
5. Does the world continue without me, and does advancing time produce actual history?
6. Can I use the interface comfortably enough to follow people and families without inspecting raw SQL or terminal logs?

This checklist is an explicit release gate, not a vague instruction to make the game enjoyable. For each question, the owner records Pass, Needs Work, or Accepted Limitation with observed examples across representative seeds. The first playable is not approved until all six are either Pass or explicitly accepted as documented limitations by the owner. Safety/canon invariants and correctness tests cannot be waived through a qualitative rating. The one-region checkpoint uses the applicable subset in Section 2.0; question 2 must use the explicit player-knowledge projection rather than unrestricted developer inspection. Neither a scripted emotional story nor a benchmark alone establishes a successful first playable game.

## 8. Open decisions before later stages

| Decision | Required before |
|---|---|
| Final Gate B decision and Stage 0.5 technical results | Stage 1 implementation |
| Actual starting population and fixed living cap (benchmarks are not canon limits) | Stage 1B. Stage 1A uses a made-up one-region fixture. |
| Initial 2026 supernatural distribution and founding conditions | Stage 1B. The Stage 1A fixture has no powers. |
| Initial geography/demographic datasets, regional resolution and local representation | Stage 1B. Stage 1A uses a made-up one-region fixture. |
| Approved smallest catalog subset and applicable player mechanics | Stage 2 |
| Specific criteria for meaningful NPC decisions, context budgets and independent AI inference limits | Stage 3 |
| Live AI provider, account permissions and costs | Any real-provider connection |
| Unity version, interface assets, Python/C# transport and API contract | Start Unity after Stage 1A passes. Choose the transport before live integration. |
| Provisional rule-only century target (proposed 20 min / 100,000 living) and acceptable handling of overruns | Before Stage 1 behavior design; validate again at first playable review |

Do not infer answers from benchmark fixtures. Keep approved world rules, eligibility including protected offenses and successor/initial Origin qualification, temporal limits, fixed cap reservations, hidden knowledge and agency boundaries intact.

## 9. Instructions for the coding agent after creator review

1. Compare this plan against the current repository's Phase 1 and Stage 0.5 documents. Report mismatches and identify the controlling canon rather than silently rewriting a rule.
2. Record the approved first-playable scope, AI budget principles, deferred features and explicit acceptance criteria in the design/roadmap.
3. Resume Stage 0.5 on `phase1/stage05-performance`. Confirm the integrated commit and test results, then benchmark the updated monthly and quarterly workloads with equivalent event opportunities. Keep the observer closed during measurements.
4. Submit a detailed Stage 0.5 results report and Gate B decision request before starting Stage 1. If inadequate, propose the next bounded optimization or equivalent C# comparison. Confirm a provisional century-skip target before Stage 1 behavior design.
5. Add the one-region checkpoint and explicit Stage 2A/2B split to the execution roadmap. For each implementation stage list minimal deliverables, dependencies, tests, performance budget, unknowns and requested creator decisions; do not enable an unsupported action by omitting its required validator.
6. Preserve an engine-first architecture. Do not write a Unity frontend that owns world state, expand scope to all six genres, enable real AI, invent initial population numbers, or script a family outcome without authorization.
7. Return test evidence, performance measurements by inference mode, decisions made without explicit guidance, remaining limitations, the qualitative checkpoint or six-question release review, and a request for the next required approval.
