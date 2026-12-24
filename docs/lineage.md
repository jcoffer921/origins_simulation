# Lineage and the Lineage Explorer

Family ancestry and the interface that shows it. This is not Origin succession consequences, which are in [legacy.md](legacy.md).

## LG-001 — Permanent genealogical graph (CONFIRMED)

Family lineage is a core gameplay and historical system. Maintain actual genealogical links from birth onward; an NPC belongs to ancestry networks regardless of name, occupation, eligibility, residence, lifespan or recognition.

Required data includes biological parent-child links, siblings/half-siblings derived from these links, adoptive parent-child relationships, guardianship, extended family, current and former spouses/partners, descendants, birth and death dates, name changes, and relevant confirmed supernatural inheritance history. All links must refer to persistent NPC IDs, not names. Biological, adoptive, guardian, partner, and household links must be typed separately. Relationships can change without mutating ancestry.

A surname is a label, not the identity of a lineage. Marriage, adoption, name changes, multiple surnames and new family branches do not erase prior ancestry. Different surnames may share descendants; people with the same surname may be unrelated; people can belong to multiple overlapping ancestries. Biological ancestry and social/familial relationships are both meaningful and should be viewable without treating one as proof of the other.

The initial population's generated past can supply ancestors and histories that are valid in the initialized record. When such records are not known, indicate unknown ancestry rather than inventing endless ancestors. Never infer a direct genealogical link solely from a shared surname, visual resemblance, ability type, demographic identity, or social relationship.

**PROPOSED implementation:** stable relationship-edge IDs with source and target NPC IDs, typed linkage, validity/effective times, provenance, and versioned event references. Index parent-to-child, child-to-parent, adoption, partner, household and archival links. Validate against impossible ancestry cycles; reconcile child-before-parent chronology using only explicitly permitted existing supernatural exceptions. Partner and family relationship events must not automatically modify biological parentage. Do not duplicate whole trees for every individual: derive trees/lineage graphs from indexed shared edges. Use pagination or bounded traversal to scale to millennia-long descendant sets, and deduplicate individuals in aggregate counts even when multiple ancestral paths exist.

## LG-002 — Origin and Singularity heritage (CONFIRMED)

Each applicable lineage tree highlights current or former Origins and Singularities in the family history. Display the unique role/status on the relevant individual node as well as lineage-level indicators or counts. Preserve incarnation dates/history and the recorded Singularity type where applicable under approved supernatural rules. A descendant does not inherit Origin or Singularity status simply because an ancestor had that status. Genealogical heritage alone cannot grant eligibility, special soul capacity, class, uniqueness, or guaranteed power inheritance.

Marker examples (visual/icon examples, not mandatory colors): crown or distinct gold indicator for Origin, distinct purple or star indicator for Singularity, DNA or hereditary-ability indicator for applicable confirmed inheritance, and optional historical-contribution marker. Use labels/tooltips in addition to color so the meaning is clear. Provide a distinct indication for current versus former status.

The canonical role history must be permanently retained. Recognized current and historical roles must be highlighted.

Undiscovered Singularity roles are never shown, including after death or lineage extinction, directly or through counts, filters or icons: [singularities.md](singularities.md) (S-006). A discovered role is marked normally.

## LG-003 — Family lifecycles (CONFIRMED)

Lineage survival is not guaranteed for a predetermined number of years. A starting lineage may end within a few years, within the early centuries, near the end, or survive all 1,000 years. New families and branches may form at any stage and similarly vary in lifespan. Family sizes, mergers/shared descendant networks, prestige, wealth, migration, and survival arise from the behavior of NPCs and world conditions. A lineage can include ordinary NPCs, famous leaders, powerful individuals, Origin, or Singularities; none of these automatically preserve it.

Example possible family trajectories (not scripted quotas or canon):

| Lineage scenario | Emergent result |
|---|---|
| Initial family lasting throughout 2026–3026 | Living or new generations across the simulation. |
| Initial family lasting briefly | Last relevant biological descendant dies early in the simulation; archive remains available. |
| Initial family ending midway | Continues for several generations, then no living biological descendants remain. |
| New lineage forming in a later era | Begins well after 2026 and may survive to 3026 or end after a short span. |
| Historically powerful lineage | Includes an Origin or Singularity but still becomes extinct when no living biological descendants remain. |
| Surname disappears | Descendants remain alive under other names; biological lineage is not extinct. |

Possible causes of decline or extinction include descendants choosing not to have children, death, fertility or health complications, disasters, conflict and demographic changes. Do not prescribe any predetermined cause, impose family survival targets, guarantee demographic replacement, or require individuals to reproduce. Extended lifespans can delay death but do not guarantee a biological descendant or invulnerability.

## LG-004 — Lineage states (CONFIRMED concepts)

| State | Meaning |
|---|---|
| Active | Living descendants and ongoing family development. |
| Declining | The number of relevant living descendants is shrinking. |
| Dormant | Living descendants exist, but no new generations are currently emerging. |
| Extinct | No living biological descendants remain for the evaluated ancestry/branch. |

States describe the evaluated lineage at a particular time, not a forecast or predetermined outcome. A dormant family can later develop new generations. Decline need not lead to extinction. Extinct biological lineages retain historical and adoptive/social family records and remain viewable. Where a founder has no descendants but is still alive, reflect living founder status; do not prematurely classify the branch as extinct solely because they have not had a child. Exact observation windows and classification priority for overlapping active/declining/dormant indicators are open balancing/UI considerations; never declare biological extinction when a relevant living descendant exists.

Any exceptional change to living status (e.g., an existing-law temporal reversal) must be reconciled through the authoritative engine and update derived ancestry status as appropriate; this document does not create any new method of resurrection.

## LG-005 — Lineage Explorer, a required core interface (CONFIRMED)

### Purpose and access

The Lineage Explorer is a dedicated, important game interface, not merely a minor field in a profile or a late optional cosmetic feature. Every NPC, including archived individuals and those belonging to extinct lineages, has a viewable genealogical record. The player can reach it from an individual profile, the global NPC directory and historical archives. Provide search and navigation across centuries, not just the player character's immediate family.

### Required functional capabilities

| Capability | Expected behavior |
|---|---|
| Interactive family tree | Visualize chronological generations and parent-child connections. Pan, zoom, expand or collapse branches, and recenter on a selected individual. Include biological/adoptive distinctions and meaningful partner/family relationships with clear edge labels or styles. |
| Individual selection | Selecting a living NPC opens their profile; selecting a deceased NPC opens the archived profile. Relevant identity and recorded lifetime dates appear in nodes or details. |
| Role highlights | Mark applicable current/former Origin and Singularity members; indicate lineage-level presence or counts. Preserve markers in historical views after death/extinction. |
| Search | Find a person, ancestor, descendant, or a family/branch by name or identity. Disambiguate same-name people. Filter relevant lineage information without disclosing hidden profile fields. |
| Historical time navigation | Choose a past simulation year and view membership, living status, roles, and known events as of that time. Avoid projecting future births, role awakenings or events into earlier snapshots. |
| Timeline/history view | Browse important births, deaths, family developments, role incarnations, and civilizational contributions within the selected scope. |
| Ability/inheritance view | Display relevant known abilities, classes and validated inheritance provenance through generations, without exposing exact potential or inventing causal links. |
| Bookmarked lineages | Save an NPC or ancestry focus/branch so the player may return centuries later; bookmarks persist when the family becomes extinct or members change names. |
| Statistics and state | Display clearly scoped member/living descendant counts, lifespan window, lineage status, applicable known origins/singularities, and available career, wealth, ability, contribution and historical statistics. Respect information visibility; indicate unavailable or unknown data. |
| Extinct lineage access | An extinct lineage remains fully accessible as a historical graph, timeline and archive. Do not remove its bookmark or identity from browsing. |

The interface should support large, densely interconnected trees without attempting to render every NPC in the universe simultaneously. Use generation lanes, node expansion, search focus, viewport virtualization/pagination, legible edge labels, filters and role indicators. Show which individual or branch is the focus of counts. The exact layout/style is to be developed in UI design; the functionality is confirmed. Color alone is not sufficient to communicate special roles or status.

### Illustrative player experience

The player meets an ordinary child in 2026 and bookmarks their family tree. Generations later, the player sees descendants in different careers, a successful scientist who founded a research institution, and a distant relative who manifested as a Singularity. Another bookmarked family becomes extinct near the start; its historical records remain browsable. These are examples of possible discoveries, not event scripts or required family outcomes.

