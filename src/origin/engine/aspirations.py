"""The 12 aspirations M2 uses (C-002), and which jobs are a step towards each.

They are private. `step` is only a direction: importance and commitment set the weight, and
all of a person's aspirations share one limit (job_rules.py).
"""
from origin.engine.occupations import OCCUPATIONS, pay

(MASTER, RECOGNITION, LEAD, MENTOR, SUCCESS, SECURITY, INDEPENDENCE, ADVERSITY, EDUCATION,
 HEALTHCARE, PROTECT, AGRICULTURE) = range(1, 13)
NAMES = {
    MASTER: "Master a profession", RECOGNITION: "Achieve professional recognition",
    LEAD: "Lead an organization", MENTOR: "Mentor others",
    SUCCESS: "Become financially successful", SECURITY: "Provide financial security",
    INDEPENDENCE: "Achieve financial independence", ADVERSITY: "Overcome personal adversity",
    EDUCATION: "Improve education", HEALTHCARE: "Expand healthcare",
    PROTECT: "Protect vulnerable populations", AGRICULTURE: "Improve agriculture"}
_SECTOR = {EDUCATION: "Education", HEALTHCARE: "Healthcare", AGRICULTURE: "Agriculture"}
_AT_RISK = {"Social worker", "Police officer", "Firefighter", "Paramedic"}
_TEACHING = {"Teacher", "Vocational instructor"}


def step(entry: int, target: int, occupation: int, grade: int) -> int:
    """How far a job leads towards an aspiration: -1 away, 0 neither, 1 to 3 towards."""
    work = OCCUPATIONS[occupation]
    if entry == MASTER:
        return 1 + grade if occupation == target else -1
    if entry in _SECTOR:
        return 2 if work.sector == _SECTOR[entry] else 0
    if entry == PROTECT:
        return 2 if work.name in _AT_RISK else 0
    if entry in (RECOGNITION, LEAD):
        return 2 if grade == 2 else 0
    if entry == MENTOR:
        return 1 if grade == 2 or work.name in _TEACHING else 0
    wage = pay(occupation, grade)
    if entry == SUCCESS:
        return 2 if wage >= 4 else 1 if wage == 3 else -1 if wage == 1 else 0
    if entry == INDEPENDENCE:
        return 1 if wage >= 3 else 0
    return 1 if wage >= 2 else 0  # security and adversity: steady work
