"""Markdown tables from the result files: median and worst of each metric."""
import json
import pathlib
import statistics


def render(directory: pathlib.Path) -> str:
    groups: dict[tuple[str, int], list[dict]] = {}
    environment = {}
    for path in sorted(pathlib.Path(directory).glob("result-*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        groups.setdefault((data["workload"], data["size"]), []).append(data)
        environment = data["environment"]
    lines = ["## Environment", ""]
    lines += [f"- {key}: {value}" for key, value in environment.items()]
    for (workload, size), results in sorted(groups.items()):
        lines += ["", f"## {workload}, {size:,} living ({len(results)} runs)", "",
                  "| Metric | Median | Worst |", "|---|---|---|"]
        for metric in results[0]["metrics"]:
            values = [result["metrics"][metric] for result in results]
            worst = min(values) if metric.endswith("_per_second") else max(values)
            lines.append(f"| {metric} | {_show(statistics.median(values))} | {_show(worst)} |")
        for result in results:
            if result.get("profile"):
                lines += ["", "Top functions by cumulative time:", "", "```",
                          *result["profile"], "```"]
    return "\n".join(lines) + "\n"


def _show(value: float) -> str:
    return f"{value:,.0f}" if abs(value) >= 100 else f"{value:.3g}"


# The owner's rule for M2A (2026-12-25). Never scale a timing to fit it.
REFERENCE_SECONDS, TOLERANCE, TARGET_SECONDS = 12.3, 0.10, 6.0


def judge(reference: list[float], measured: list[float]) -> dict:
    """Whether these timings count towards the target, and if so whether they meet it."""
    beside, median = statistics.median(reference), statistics.median(measured)
    counts = abs(beside - REFERENCE_SECONDS) <= TOLERANCE * REFERENCE_SECONDS
    return {"reference_median": beside, "reference_required":
            [round(REFERENCE_SECONDS * (1 + sign * TOLERANCE), 2) for sign in (-1, 1)],
            "median": median, "worst": max(measured), "six_second_target": TARGET_SECONDS,
            "counts": counts, "target_met": median <= TARGET_SECONDS if counts else None}
