# Mental powers, consent and psychic conflict

Eligibility effects and rehabilitation are in [eligibility.md](eligibility.md) (M-009, M-010). Restoring abilities Origin removed is in [guardian.md](guardian.md) (M-011).

## M-001 — Mental powers and individual autonomy

**Confirmed:**

- NPCs may possess mental abilities capable of interacting with others' minds with or without consent. Examples include telepathy, mind reading, memory access, emotional manipulation, perception manipulation, possession, and mental domination.
- An individual does not automatically possess every mental ability merely because they are a psychic. Each effect must be authorized by the relevant established ability profile, its class, mastery, and actual capabilities.
- Consent governs the legitimacy and morality of mental interaction; it is not a universal physical barrier preventing hostile psychics from acting.
- Nonconsensual interference can be a serious offense, evaluated through soul examinations and applicable justice proceedings. Criminal consequences depend on the actual circumstances, culpability, and harm, not merely possession of a psychic ability.
- The Guardian remains bound by the existing consent requirements. The fact that NPCs can violate consent is not a general exemption for the Guardian.
- An individual can resist, defend against, or receive external assistance during mental interference. They are not guaranteed to succeed.
- Psychic ability ownership is not evidence of criminality, dangerous intent, or ineligibility for powers.
- NPCs retain independent personalities, knowledge, decisions, relationships, and goals. Mental control is a real in-world effect, not permission for an external agent to rewrite NPC behavior without an established cause.

### Emergency intervention

Nonconsensual mental intervention may be justified where necessary and proportionate to preventing imminent serious harm. An example is briefly restraining a person mentally to protect another individual from an immediate attack.

Such actions remain subject to subsequent examination. Authority, professional employment, or institutional membership does not grant a blanket exemption. Distinguish legitimate protective action from unnecessary coercion or abuse.

**Constraint:** This justification is not itself a permission for the Guardian; the Guardian's only exception is guardian.md, G-009.

## M-002 — Degrees of mental interaction and contextual consent

**Confirmed:** Mental interaction exists on a spectrum. An assessment must consider intrusion depth, intended effect, relationships and established boundaries, purpose, circumstances, and actual or potential harm.

The following five-level framework describes representative interactions; it does not establish automatic criminal classifications or universal severity multipliers.

| Level | Type | Illustrative application |
|---|---|---|
| 1 | Superficial | Sensing immediate thoughts or emotions; a consenting partner checking what the other wants for dinner. |
| 2 | Personal | Accessing private thoughts, opinions, insecurities, or feelings. |
| 3 | Deep | Accessing memories, intimate secrets, or subconscious material. |
| 4 | Manipulative | Altering perceptions, emotions, or memories. |
| 5 | Dominating | Attempting to override consciousness, autonomy, or bodily control. |

Even superficial reading can violate a known boundary. A deeper intervention may be legitimate when consented to and otherwise lawful, such as appropriate psychological treatment. The same interaction type can have different consequences depending on context.

### Relationship-based consent

- NPCs establish their own boundaries within romantic relationships, families, friendships, therapeutic relationships, and other relationships.
- Consent may be explicit, implied by an established mutual understanding, ongoing, or conditional. An agreed routine does not require a new request for every individual interaction.
- A relationship alone does not constitute consent. An uncommunicated assumption is not the same as an established mutual understanding.
- Permission to read immediate thoughts does not automatically include permission to search memories, alter emotions, or control behavior.
- Consent is revocable, including during an active mental interaction. Withdrawing consent creates an obligation to stop; it does not magically end the ability of a hostile psychic to continue.
- Accidental perception or unsolicited information must be distinguished from deliberate intrusion.
- Knowingly exceeding established boundaries is relevant to soul examinations and justice proceedings.
- Unawareness of an intrusion, silence, fear, or inability to resist is not consent.
- Coerced or psychically manufactured consent is invalid.

**Proposed implementation:** Represent consent as contextual permissions with scope, relationship or individual identities, purpose, relevant limits, whether a mutually understood standing permission exists, and withdrawal in simulated time. Treat uncertain consent as uncertain rather than fabricating permission. Record relevant evidence separately from what each NPC knows.

## M-003 — Mental intrusion detection

**Confirmed:** Detectability is a property of an ability and its use, not an automatic announcement required of all psychics.

A psychic may announce their presence, request permission, or conceal their activity. A target may be unaware of an intrusion. Hostile psychic activity can therefore exist without immediately becoming known to the victim or institutions.

Important detection factors include:

- The intruder's ability class, mastery, natural concealment and specific specialization.
- The target's mental perception, mental defense and training.
- The depth and intensity of the intrusion.
- Duration of the attempted connection.
- Defensive abilities, protective equipment and external intervention.
- Current condition, energy, concentration and environmental effects where relevant.

Deeper, more intense, or prolonged interference is generally harder to conceal, all else being equal. A highly experienced lower-class specialist can be less detectable than an inexperienced higher-class psychic.

### Distinguish awareness, attribution and resistance

A target can be:

- **Unaware:** No detected evidence of intrusion.
- **Suspicious:** An unusual mental sensation or other incomplete evidence.
- **Aware:** Detects that interference is occurring.
- **Identified:** Can determine the responsible individual or relevant source.
- **Resisting:** Actively contests the effect, if capable.

These are descriptions of awareness and action, not a single mandatory progression. Awareness does not automatically identify the attacker, and detection does not automatically grant successful resistance. Resistance may also occur without conscious awareness, depending on natural defenses and the interaction.

Do not grant NPCs omniscient knowledge of the actual event simply because the engine or Overseer knows it.

## M-004 — Universal mental conditioning and psychic attributes

**Confirmed:**

- Non-powered individuals can train their minds and develop meaningful resistance to psychic interference. Mental resilience is not an exclusively supernatural capability.
- Non-powered individuals can qualify for high-level security, intelligence, military, government, and other sensitive positions. Institutions may develop mental-security training programs, safeguards and practices.
- Mental conditioning can improve resistance without granting telepathy, mind reading, or psychic attacks.
- Exceptionally well-trained non-powered individuals may resist inexperienced or poorly trained psychics; immunity and victory are not guaranteed.
- Psychics possess an inherent comparative advantage against mental intrusion. Reading or manipulating another psychic is generally more difficult than targeting an ordinary individual under comparable conditions.
- A psychic's class and mastery both influence their natural defensiveness, mental strength and capacity for covert use. Conditioning, specialization, fatigue, injury, stress and concentration can modify individual outcomes.
- A higher class provides greater potential; it does not guarantee victory over a lower-class specialist. Equally mastered, otherwise comparable psychics generally favor the higher class, subject to ability compatibility and circumstances.

### Independent attributes

Track four distinct baseline mental attributes rather than a single overall psychic score.

| Attribute | Meaning |
|---|---|
| Mental offense | Ability to penetrate, read, influence or manipulate another mind using an available capability. |
| Mental defense | Ability to withstand, resist or repel mental interference. |
| Mental concealment | Ability to conceal psychic activity and avoid detection. |
| Mental perception | Ability to notice, interpret and potentially identify mental interference. |

**Confirmed design direction:** Use a compact numerical scale for these four capabilities. The accepted working scale is **0–20** for baseline attributes, distinct from ordinary supernatural class and 0–100% per-ability mastery. A score does not authorize an action the individual's ability profile does not support.

**Proposed balancing bands:**

| Baseline score | Illustrative description |
|---|---|
| 0 | No applicable capability |
| 1–4 | Basic |
| 5–8 | Developed |
| 9–12 | Advanced |
| 13–16 | Exceptional |
| 17–19 | Elite |
| 20 | Peak baseline |

The bands, starting distributions, progression rates and formulas are provisional. Effective performance may exceed nominal baseline bounds through explicitly authorized class-based, exceptional, or network modifiers without changing the baseline or natural ability class.

Maintain v0.3's separation of natural class, per-ability mastery, and effective output. Do not use mental points as ability slots, as a generic class-promotion mechanism, or as a substitute for a validated capability.

**Open:** Exact mapping from training, class, mastery, exceptional profiles and condition to baseline attributes and effective performance; relative upper limits for powered versus non-powered training; whether attributes are stored directly, derived, or a mixture; prevention of double-counting mastery.

## M-005 — Psychic conflict and retaliation

**Confirmed:** A psychic may actively retaliate through a valid established mental connection, where their abilities support the action. Possible applications include:

- Reversing an intrusion and attempting to access the intruder's mind.
- Feeding false or misleading information to the intruder.
- Disrupting or temporarily trapping the intruder's consciousness.
- Launching a mental counterattack.
- Severing the psychic connection.

These capabilities depend on the defender's actual abilities, class, mastery, capacity, condition and the opposing psychic's defenses. Counterattack is not a free universal power granted to all mental targets.

A successful initial intrusion does not establish guaranteed permanent control. An interaction can change as participants expend energy, detect interference, respond, receive help, or lose the ability to maintain the connection.

**Proposed:** Represent active mental interactions as persistent, contestable effects with scope, participants, selected ability, energy costs, detection and resistance state, and termination conditions. Preserve an event history of valid changes. Do not permit an AI proposal to create a mental link merely to justify an otherwise impossible action.

## M-006 — Origin and Singularity vulnerability

**Confirmed:** Origin and Singularities are extraordinary individuals, not universally impervious beings. They can be targeted by compatible psychic abilities, including mental reading, influence, manipulation and domination.

- Significant natural and exceptional mental defenses make successful intrusion more difficult.
- Maintaining successful effects typically requires considerably more psychic energy and results in shorter durations than comparable interference with ordinary individuals.
- Origin and Singularities may actively resist, interrupt or retaliate against intrusion where their abilities permit.
- Individual Singularities can have different profiles, defenses, specializations and vulnerabilities. Do not assign every archetype identical mental capabilities.
- Exhaustion, injury, distraction and other debilitating circumstances may increase vulnerability.
- Exceptionally capable psychics may, in rare circumstances, temporarily dominate even Origin or a Singularity.
- Maintaining domination requires substantial ongoing effort, and the target may contest it throughout the effect.
- Forcing the target to activate supernatural abilities is significantly more difficult than controlling ordinary physical actions.
- Mental control does not transfer ownership, class, knowledge, mastery or eligibility to the controlling psychic.
- No guaranteed duration, inevitable victory, automatic immunity, or fixed plot outcome is established.

### Preserve explicit exceptional laws

Mental vulnerability is distinct from the previous absolute restrictions on copying and extracting abilities from Origin and Singularities (v0.4). Dominating a target does not enable prohibited extraction or mimicry.

Likewise, control of Origin does not authorize bypassing the Guardian's consent constraints, the laws of temporal restoration, resource limits, or actions that require a conscious and voluntary decision. In particular, an externally compelled Origin sacrifice is not the voluntary sacrifice established in v0.2.

**Proposed implementation safeguard:** Validate forced ability activation using the target's actual capability and resource state, the controller's mental-control effect and limitations, and all hard rules governing the requested action. Do not provide the controller direct access to an arbitrary target's ability inventory.

**Open:** Exceptional defense and energy multipliers, partial and full domination thresholds, maximum durations, recovery behavior, and specific interactions with any Singularity's abilities. Balance these through simulation tests rather than assigning arbitrary immunity or fixed success percentages.

## M-007 — Collective psychic networks

**Confirmed:** Coordinated groups of psychics can establish shared mental networks that act as significant force multipliers. Even individually weaker psychics working together may be capable of overcoming an exceptionally powerful psychic, Singularity, or Origin.

Networks may support:

- Combined mental offense and penetration.
- Shared defenses and mutual support.
- Distribution of energy expenditure.
- Coordinated concealment and mental perception.
- Sustained mental domination.
- Resistance against larger supernatural threats.

Collective effectiveness depends on participating individuals' classes, mastery, training, synchronization, compatibility, coordination, mental stability, trust, number and condition. A group is not simply guaranteed to win because it is larger.

The approved design direction includes diminishing returns for progressively larger networks, and vulnerability to disruption, disagreement, and valid mental counterattacks. Networks are meaningful but not unlimited sources of power.

**Proposed implementation safeguards:**

- Track actual members, link topology or an equivalent bounded representation, assigned roles and active contributions.
- Allocate and account for participant energy expenditure; a contribution cannot be duplicated by placing one psychic in multiple networks at no additional cost.
- Reevaluate the effect when members join, leave, become exhausted, are incapacitated, lose compatibility, or links are disrupted.
- Model coordination and communication requirements without assuming perfect information sharing or identical psychic abilities.
- Prevent unbounded stacking or recursive amplification.
- Enforce existing ability, class and mastery constraints; group performance is collective effective output, not automatic permanent class promotion.

**Open:** Exact network formation/maintenance requirements, maximum practical membership, range and connectivity constraints, synchronization curves, diminishing-return formulas, cost-sharing rules, network counterattack propagation, and whether specific telepathic profiles are needed to organize or join a network.

## M-008 — Emergent social, political and institutional consequences

**Confirmed:** Psychic abilities and especially coordinated psychic networks create valuable strategic capabilities. Psychics may become highly sought after by both lawful and unlawful organizations.

Potential emergent uses and developments include:

| Institution | Possible interests |
|---|---|
| Governments | Protecting officials, sensitive institutions, mental privacy and public safety. |
| Intelligence agencies | Intelligence analysis, counterintelligence, mental defense and investigation. |
| Military organizations | Psychic defense, coordination and specialized supernatural operations. |
| Criminal organizations | Coercion, unauthorized mental interference, exploitation and unlawful intelligence gathering. |
| Healthcare institutions | Consensual mental healthcare and assisted rehabilitation. |
| Private organizations | Mental security, information protection and specialized services. |
| Research institutions | Understanding psychic abilities, resistance and consciousness. |

Psychics may face recruitment pressure, competition, protection demands, exploitation, discrimination, or changing regulations. Non-powered institutions and civilians may develop training, equipment, procedures and other countermeasures.

These are possibilities, not mandatory scripted events. Institutions act in accordance with their resources, policies, cultures, histories, information, individual decisions and available abilities. No faction is inherently good or evil solely because of its profession, power type, identity, or demographics.

