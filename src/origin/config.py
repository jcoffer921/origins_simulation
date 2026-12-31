"""PROTOTYPE tuning values. Confirmed rule numbers live in code with their rule ID."""
import dataclasses
import functools
import json
import pathlib
import tomllib

CONFIG_PATH = pathlib.Path(__file__).resolve().parents[2] / "config" / "prototype-values.json"
NAMES_PATH = CONFIG_PATH.with_name("place-names.toml")  # of private places, saved with each world


@dataclasses.dataclass(frozen=True)
class Config:
    review_interval_seconds: dict[str, int]
    quiet_decay_seconds: int
    page_size: int
    page_span_seconds: int
    journal_enabled: bool
    journal_retention_seconds: int
    p_milestone: float
    p_escalate: float
    cache_mb: int
    reference_period_seconds: int
    # 4 KB pages waiting in the log before it is folded into the save. See store/db.py.
    log_fold_pages: int = 16_000
    initiative_mean_seconds: int = 15_552_000
    chance_mean_seconds: int = 31_536_000
    # [from_age, initiative, chance] in rising age: how many times as often each timer runs
    # from that age on. Empty means everyone runs at the averages above.
    age_rates: list | tuple = ()
    # No circumstance makes anyone's average wait for their own initiative longer than this.
    initiative_longest_mean_seconds: int = 31_536_000
    p_chance_escalate: float = 0.02
    p_same_sex_partnership: float = 0.02  # fixture value: generated starting couples only
    timer_event_log: bool = False  # keep a diagnostic record of every timer firing
    # Hire through the simple version, which reads and writes the save for every item.
    hiring_reference: bool = False
    # Rates and rules of work: generated lives and the simulation read the same ones.
    work: dict = dataclasses.field(default_factory=dict)
    # How often people turn to each other, and what comes of it. See engine/social.py.
    social: dict = dataclasses.field(default_factory=dict)


# Settings that change outcomes. Paging, caching, the log switches and the way hiring
# is computed do not.
RULE_FIELDS = ("review_interval_seconds", "quiet_decay_seconds", "p_milestone", "p_escalate",
               "reference_period_seconds", "initiative_mean_seconds", "chance_mean_seconds",
               "p_chance_escalate", "age_rates", "initiative_longest_mean_seconds", "work", "social")
# Settings that only shape a newly generated world.
GENERATION_FIELDS = ("p_same_sex_partnership",)


def load_config(path: pathlib.Path | None = None) -> Config:
    raw = json.loads((path or CONFIG_PATH).read_text(encoding="utf-8"))
    if "places" in raw["work"]:
        raw["work"]["places"].setdefault("names", tomllib.loads(NAMES_PATH.read_text(encoding="utf-8")))
    return Config(**{field.name: raw[field.name] for field in dataclasses.fields(Config)})


@functools.cache
def default_config() -> Config:
    return load_config()
