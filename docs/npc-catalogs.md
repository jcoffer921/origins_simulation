# NPC trait, aspiration and career catalogs

Baseline catalogs (CONFIRMED). They are extensible; entries are not quotas, probabilities or availability dates. The rules that use them are in [npc-system.md](npc-system.md) (N-009 to N-011).

## C-001 — Personality traits, 72 entries (CONFIRMED)


| Category | Traits |
|---|---|
| Intellectual | Curious, Analytical, Creative, Imaginative, Resourceful, Observant, Inquisitive, Philosophical |
| Social | Charismatic, Outgoing, Reserved, Introverted, Compassionate, Loyal, Humorous, Generous |
| Ambition | Ambitious, Competitive, Determined, Disciplined, Perfectionist, Hardworking, Visionary, Independent |
| Moral | Honest, Principled, Selfless, Honorable, Fair-minded, Forgiving, Protective, Idealistic |
| Emotional | Optimistic, Pessimistic, Sensitive, Resilient, Patient, Anxious, Impulsive, Calm |
| Behavioral | Adventurous, Cautious, Rebellious, Spontaneous, Pragmatic, Stubborn, Adaptable, Skeptical |
| Leadership | Authoritative, Diplomatic, Persuasive, Strategic, Decisive, Influential, Cooperative, Assertive |
| Challenging | Arrogant, Selfish, Jealous, Greedy, Controlling, Manipulative, Vindictive, Reckless |
| Lifestyle | Romantic, Artistic, Athletic, Studious, Materialistic, Traditional, Spiritual, Eccentric |

Examples of possible combinations (illustrative, not scripted careers): Curious + Ambitious + Compassionate; Charismatic + Strategic + Controlling; Protective + Rebellious + Impulsive; Resourceful + Competitive + Independent.

**PROPOSED implementation:** each trait catalog entry has a stable ID, label, category, behavioral tendencies, developmental prerequisites, compatibility metadata, and optional age-sensitive expression. Catalog entries can be added without changing schemas or invalidating saved profiles. Define behavioral effects through configurable weights rather than hard-coded moral judgments.


## C-002 — Aspirations, 96 entries (CONFIRMED)


| Category | Initial aspirations |
|---|---|
| Family | Become a parent; build a lasting marriage; reunite with family; establish a family legacy; adopt children; provide financial security; become a grandparent; build a loving household. |
| Career | Master a profession; establish a business; become a respected expert; lead an organization; achieve professional recognition; mentor others; invent a new profession; become financially successful. |
| Supernatural | Master an ability; awaken a new application; reach personal potential; develop a new technique; become a renowned ability user; train future generations; understand soul mechanics; overcome an ability limitation. |
| Humanitarian | Eliminate poverty; fight discrimination; protect vulnerable populations; improve education; end conflicts; expand healthcare; defend civil rights; restore damaged communities. |
| Exploration | Explore space; discover habitable planets; explore oceans; discover new dimensions; establish extraterrestrial settlements; discover unknown civilizations; map unexplored regions; advance transportation. |
| Knowledge | Make a scientific breakthrough; cure a disease; understand consciousness; discover new energy sources; advance artificial intelligence; preserve history; understand the universe; develop revolutionary technology. |
| Personal | Find happiness; achieve financial independence; overcome fear; discover purpose; experience different cultures; become physically stronger; achieve inner peace; overcome personal adversity. |
| Political | Lead a nation; reform government; establish a political movement; unite nations; fight corruption; achieve political independence; create new legislation; negotiate lasting peace. |
| Creative | Become a celebrated artist; write influential literature; compose music; create a cultural movement; preserve cultural traditions; become a filmmaker; design iconic architecture; revolutionize fashion. |
| Environmental | Restore ecosystems; protect endangered species; combat climate change; develop sustainable cities; preserve natural resources; clean polluted oceans; restore damaged planets; improve agriculture. |
| Social | Build lasting friendships; become a community leader; establish an influential network; gain public recognition; create a social organization; unite divided communities; inspire younger generations; preserve cultural identity. |
| Destructive | Gain absolute power; pursue revenge; establish an authoritarian regime; accumulate extreme wealth; manipulate institutions; eliminate rivals; dominate a population; overthrow existing systems. |

This is an expandable catalog, not an obligation to instantiate every aspiration at game start. An aspiration alone is not an offense, achieved outcome, or automatic eligibility determination. Use established moral/eligibility rules and evaluated conduct or qualifying beliefs, not simplistic aspiration labels. An aspiration should influence behavior without granting permission to bypass world rules.


## C-003 — Conventional professions, 165 sector entries (CONFIRMED)


| Sector | Professions |
|---|---|
| Healthcare | Physician, Surgeon, Nurse, Pharmacist, Paramedic, Dentist, Physical therapist, Psychologist |
| Science | Physicist, Chemist, Biologist, Astronomer, Geneticist, Neuroscientist, Geologist, Research scientist |
| Technology | Software engineer, Data scientist, AI researcher, Cybersecurity analyst, Robotics engineer, Systems architect, Game developer, Network engineer |
| Engineering | Civil engineer, Mechanical engineer, Electrical engineer, Aerospace engineer, Biomedical engineer, Environmental engineer, Materials engineer, Nuclear engineer |
| Education | Teacher, Professor, School administrator, Tutor, Academic researcher, Librarian, Vocational instructor, Education specialist |
| Government | Mayor, Governor, President, Legislator, Diplomat, Civil servant, Policy analyst, Public administrator |
| Law | Attorney, Judge, Prosecutor, Public defender, Legal researcher, Mediator, Human rights advocate, Legal consultant |
| Public safety | Police officer, Firefighter, Detective, Emergency dispatcher, Rescue specialist, Forensic analyst, Crisis coordinator, Disaster response worker |
| Military | Officer, Pilot, Combat medic, Intelligence analyst, Military engineer, Logistics specialist, Peacekeeper, Strategist |
| Business | Entrepreneur, Executive, Accountant, Economist, Financial analyst, Marketing specialist, Project manager, Business consultant, Retail worker, Office clerk |
| Skilled trades | Electrician, Plumber, Carpenter, Welder, Mechanic, Machinist, Construction worker, HVAC technician |
| Agriculture | Farmer, Agricultural scientist, Horticulturist, Livestock specialist, Soil scientist, Food scientist, Forester, Aquaculture specialist |
| Arts and entertainment | Actor, Musician, Filmmaker, Writer, Painter, Photographer, Animator, Fashion designer |
| Media | Journalist, Broadcaster, Editor, Producer, Content creator, Investigative reporter, Communications specialist, Publisher |
| Sports | Basketball player, Football player, Runner, Swimmer, Coach, Athletic trainer, Sports analyst, Referee |
| Social services | Social worker, Counselor, Community organizer, Nonprofit director, Youth mentor, Humanitarian worker, Housing specialist, Rehabilitation specialist |
| Transportation | Pilot, Truck driver, Train operator, Ship captain, Logistics coordinator, Transit operator, Air traffic controller, Vehicle technician, Warehouse worker |
| Hospitality | Chef, Restaurant manager, Hotel manager, Baker, Event planner, Bartender, Tour guide, Catering specialist, Food service worker |
| Architecture | Architect, Urban planner, Landscape architect, Interior designer, Surveyor, Housing planner, Infrastructure designer, Architectural engineer |
| Environmental services | Conservationist, Ecologist, Wildlife specialist, Climate researcher, Renewable energy specialist, Park ranger, Environmental consultant, Restoration specialist |
| Facilities | Cleaner |

The owner added Retail worker, Office clerk, Warehouse worker, Food service worker and Cleaner on 2026-12-25. Facilities is a new sector, because Environmental services covers conservation. The catalog has 165 sector-specific entries, including repeated labels in different occupational contexts (e.g., military pilot versus transportation pilot). Use stable sector-qualified identifiers, not globally unique display names. Entries are a baseline; government and occupation availability depend on the relevant institutions and jurisdictions.


## C-004 — Specialized supernatural occupations, 24 examples (CONFIRMED)


| Sector | Professions |
|---|---|
| Supernatural medicine | Temporal surgeon, Regeneration specialist, Energy healer |
| Ability education | Ability instructor, Mastery specialist, Awakening researcher |
| Supernatural research | Soul researcher, Ability geneticist, Dimensional physicist |
| Infrastructure | Elemental engineer, Gravity engineer, Matter fabrication specialist |
| Public safety | Supernatural investigator, Psychic defense specialist, Containment specialist |
| Transportation | Spatial transport operator, Dimensional navigator, Portal engineer |
| Space exploration | Terraforming specialist, Cosmic energy researcher, Planetary restoration engineer |
| Governance | Ability regulation specialist, Supernatural ethics advisor, Power-related legal specialist |

Not all specialized careers are available at initialization. A career arises only when the required abilities, knowledge, technology, institutions, and sufficient practical demand exist. Some work requires a specific power; others remain accessible to non-powered people through training, equipment, knowledge, or collaboration. Do not create a universal class barrier for technical professions.

