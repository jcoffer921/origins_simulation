"""The 35 occupations of M2 (C-003). Pay, training and weights are PROTOTYPE values.

IDs are stable: saves hold them. Never renumber; add new ones at the end.
"""
import dataclasses

GRADES = ("initial", "experienced", "senior")
# Years in the occupation that each grade requires.
GRADE_YEARS = (0, 2, 6)


@dataclasses.dataclass(frozen=True)
class Occupation:
    id: int
    sector: str
    name: str
    training: int  # years of training it requires; 0 means open to anyone
    wage: int      # 1 to 3; each grade above the first adds one
    weight: int    # how common it is among people who train
    earliest: int = 1950


_ROWS = (
    ("Healthcare", "Physician", 7, 3, 3), ("Healthcare", "Nurse", 3, 2, 10),
    ("Healthcare", "Pharmacist", 5, 3, 2), ("Healthcare", "Paramedic", 2, 2, 2, 1970),
    ("Education", "Teacher", 4, 2, 9), ("Education", "School administrator", 3, 2, 2),
    ("Education", "Vocational instructor", 2, 2, 2), ("Education", "Librarian", 3, 2, 1),
    ("Government", "Civil servant", 3, 2, 4), ("Law", "Attorney", 5, 3, 2),
    ("Public safety", "Police officer", 1, 2, 3), ("Public safety", "Firefighter", 1, 2, 2),
    ("Business", "Accountant", 3, 2, 5), ("Business", "Project manager", 3, 3, 4),
    ("Skilled trades", "Electrician", 3, 2, 5), ("Skilled trades", "Plumber", 3, 2, 3),
    ("Skilled trades", "Carpenter", 2, 2, 4), ("Skilled trades", "Mechanic", 2, 2, 5),
    ("Skilled trades", "Construction worker", 1, 2, 6), ("Agriculture", "Farmer", 1, 1, 4),
    ("Agriculture", "Livestock specialist", 1, 1, 2), ("Transportation", "Truck driver", 1, 2, 6),
    ("Transportation", "Transit operator", 1, 2, 3),
    ("Transportation", "Logistics coordinator", 2, 2, 3), ("Hospitality", "Chef", 2, 2, 3),
    ("Hospitality", "Baker", 1, 1, 2), ("Hospitality", "Bartender", 1, 1, 2),
    ("Hospitality", "Restaurant manager", 2, 2, 2), ("Social services", "Social worker", 3, 2, 4),
    ("Technology", "Software engineer", 3, 3, 4, 1960), ("Business", "Retail worker", 0, 1, 0),
    ("Facilities", "Cleaner", 0, 1, 0), ("Transportation", "Warehouse worker", 0, 1, 0),
    ("Business", "Office clerk", 0, 1, 0), ("Hospitality", "Food service worker", 0, 1, 0))
OCCUPATIONS = {number: Occupation(number, *row) for number, row in enumerate(_ROWS, 1)}
# Where each kind of training is taken (CONFIRMED, 2026-12-27) and what its subject is called.
_STUDIES = {
    "college": {
        "Physician": "medicine", "Nurse": "nursing", "Pharmacist": "pharmacy",
        "Teacher": "education", "School administrator": "school administration",
        "Librarian": "library science", "Civil servant": "public administration",
        "Attorney": "law", "Accountant": "accounting", "Project manager": "project management",
        "Social worker": "social work", "Software engineer": "software engineering"},
    "trade school": {
        "Electrician": "electrical work", "Plumber": "plumbing", "Carpenter": "carpentry",
        "Mechanic": "mechanics", "Chef": "culinary arts", "Baker": "baking"},
    "a training program": {
        "Paramedic": "emergency care", "Vocational instructor": "vocational teaching",
        "Police officer": "policing", "Firefighter": "firefighting",
        "Construction worker": "construction", "Farmer": "farming",
        "Livestock specialist": "livestock care", "Truck driver": "truck driving",
        "Transit operator": "transit driving", "Logistics coordinator": "logistics",
        "Bartender": "bartending", "Restaurant manager": "restaurant management"}}
_STUDY = {name: f"{path}: {field}" for path, fields in _STUDIES.items()
          for name, field in fields.items()}
ENTRY = tuple(o.id for o in OCCUPATIONS.values() if not o.training)
TRAINED = tuple(o.id for o in OCCUPATIONS.values() if o.training)
SECTORS = tuple(dict.fromkeys(o.sector for o in OCCUPATIONS.values()))


def study(occupation: int) -> str:
    """What training for this work is called, such as "college: nursing"."""
    return _STUDY[OCCUPATIONS[occupation].name]


def open_to(occupation: int, graduated: bool) -> bool:
    """Whether someone may train for this work. College asks for having graduated from high
    school; a trade school or a training program does not (CONFIRMED, 2026-12-27)."""
    return graduated or not study(occupation).startswith("college")


def studied(what: str, completed: bool) -> str:
    """How such a study ended."""
    if not completed:
        return f"Dropped out of {what}"
    return f"{'Graduated from' if what.startswith('college') else 'Finished'} {what}"


def pay(occupation: int, grade: int) -> int:
    """1 to 5."""
    return OCCUPATIONS[occupation].wage + grade


def allowed(occupation: int, grade: int, qualified: bool, years: int) -> bool:
    """The real requirements of a post. Nothing else can rule anyone out."""
    return (qualified or not OCCUPATIONS[occupation].training) and years >= GRADE_YEARS[grade]
