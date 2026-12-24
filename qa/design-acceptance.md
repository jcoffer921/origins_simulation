# Design acceptance scenarios (non-executable)

These tests describe intended rules, not source code. They are a future QA baseline. Scenarios with unresolved details are labeled OPEN.

| ID | Scenario | Expected invariant |
|---|---|---|
| A01 / G-001 | Player does nothing for multiple simulated years | NPCs still act, develop relationships, learn, govern, experience births/deaths and influence society. No autopilot player actions. |
| A02 / E-001 | Soul reveals intentional qualifying Tier 1 act unknown to authorities | No initial grant, no rehabilitation-based restoration. Correct classification errors if applicable. |
| A03 / E-002, E-003 | NPC has no past offense but settled intent to dominate/abuse | May be Tier 2; not permanently Tier 1 on thoughts alone; 30-day voluntary review. |
| A04 / E-007 | Poor NPC steals food, is coerced, or acted in legitimate defense | Assess actual circumstances; no automatic exclusion for label or poverty. |
| A05 / E-003 | Stalker has not physically harmed anyone | No initial grant for qualifying stalking; appropriate tier and 30-day appeal if Tier 2. |
| A06 / E-005 | NPC criticizes Guardian or reports actual corruption | No eligibility penalty solely for legitimate criticism/reporting. |
| A07 / E-004, P-001 | Tier 3 individual has capacity 5 but risky intent | Restrict ability access according to risk; capacity independent of eligibility. |
| A08 / P-001 | Ordinary NPC has four slots filled in a capacity-five soul | May obtain at most one more; NPC with one-slot soul cannot hold two; Origin exception. |
| A09 / P-002 | Specialized single-power NPC trains for years while multi-power NPC does not | Single-power NPC can surpass multi-power NPC; inactivity may cause decline. |
| A10 / P-004 | Two powered parents have a child | Guaranteed inherited potential; type/count and activation still subject to capacity and as-yet-open heredity rules. |
| A11 / P-004 | One powered parent or two carriers | No guaranteed expressed power; may inherit or become carrier per future rates. |
| A12 / P-004 | NPC refuses powers or has no power lineage | Choice honored; occupational opportunities and possible grant/awakening remain open. |
| A13 / P-006 | Stable healer and unstable reality wielder have equally large class | Recalibration is selective; do not indiscriminately remove or downgrade stable abilities. |
| A14 / P-005 | Ordinary NPC uses high-output ability repeatedly | Energy spent, finite reserve; recover as rules permit; no indefinite unlimited resource. |
| A15 / G-003 | Origin administers costly powers or huge law alteration | Depletion may limit protective intervention for approx. a day; personal reserves remain, no guaranteed immunity. |
| A16 / G-002 | Person dies more than 24 hours ago | Origin cannot directly resurrect or rewind beyond limit. A recent event may be prevented by admissible localized reversal (details OPEN). |
| A17 / G-004 | Guardian dies after reconstructing infrastructure and creating pocket gateway | Matter, alterations and gateway remain. Administration/granted-power persistence on total class destruction OPEN. |
| A18 / G-005 | Guardian breaks binding pact | Origin removed and transfers; disqualified former cannot physically return. Advice may be accessible to successor. |
| A19 / G-005 | Former good-standing Guardian and extraordinary crisis | Limited temporary recall eligible under eventual authorization; never an automatic perpetual resurrection. |
| A20 / S-001 | Two emergence rolls target the same occupied archetype | No second living holder; undiscovered living holder still occupies slot. |
| A21 / S-001 | Prior Singularity dies | Archetype can emerge again; no permanent once-per-millennium ban. |
| A22 / S-002 | No-powered household, any race/sex/gender | Natural Singularity opportunity exists, independent of rollout. |
| A23 / S-002 | Two Singularities have a child | Child can be a different vacant archetype; not guaranteed; occupied slot cannot duplicate. |
| A24 / S-002 | No archetype emerges in an Origin's lifetime | Valid outcome; no forced spawn. Initial game rarity not absolute exclusion. |
| A25 / S-003 | A Singularity has exceptional potential but no training | Not automatically full-power rival; actual development matters. |
| A26 / S-003 | Singularity realizes extreme potential and Origin is weakened | Origin can be fatally threatened; no plot armor. Some can match/surpass full strength. |
| A27 / S-003 | Singularity temporarily gains unlimited reserves | Unlimited duration not allowed; maximum output and other fundamental limits remain. |
| A28 / S-004 | Singularity chooses ally, partner, neutral or enemy independently | Simulation respects autonomous motives; archetype does not force allegiance. |
| A29 / S-004 | Origin ends permanently | World persists; player continuation mode distinct from game-over (OPEN interface). |
| A30 / N-003 | NPCs develop relationships off-screen | Events affect families, history and motives without direct player input, preserving agency. |
| A31 / P-007 | AI proposes sixth power, duplicate archetype or illegal bypass | Validator rejects proposal. No AI direct state mutation. |
| A32 / Time | Same seed and inputs advanced step-by-step vs fast-forward | Equivalent emergence and other state transitions, regardless of render frequency (PROPOSED architecture). |
| A33 / S-004, Simulation | Hidden Singularity not yet discovered | Player sees only legitimate reports/vision/examination, not archetype secret by default. |
| A34 / GOV-001 | Peaceful NPC votes or disagrees with Guardian | No arbitrary state changes or forced loyalty; proposed councils may challenge decisions. |
| A35 / E-002, E-003 | One NPC commits severe violent or predatory stalking; another stalks persistently without reaching that severity | First is Tier 1 (Middle), no appeal; second has no initial grant and may be reviewed every 30 days under Tier 2. |
| A36 / E-003, E-005 | One NPC holds a religious or political doctrine without wishing anyone harm; another genuinely wants a group subordinated, without acting on it | First is not placed in Tier 2 for the belief; second may be Tier 2, never Tier 1 on belief alone. |
 
When the owner confirms exact numerical mechanics, add boundary-value and property tests, seeded sampling and statistical sanity checks, save/reload idempotence, and relationship/slot consistency checks. Never treat illustrative outcomes as scripted requirements.
