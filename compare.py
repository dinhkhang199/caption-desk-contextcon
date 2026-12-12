"""Evaluate routing separately from the memory placement control."""
from pathlib import Path
import json
import sys
from score import load, score
from triage import run

ROOT = Path(__file__).resolve().parent


def compare(out):
    tickets = load(ROOT / "tickets.json")
    fixes = load(ROOT / "fixes.json")
    first = [t for t in tickets if "specialist_resolution" in t]
    if tickets[:len(first)] != first:
        raise ValueError("This control expects all specialist cases first.")
    decisions, trace = run(tickets, fixes)
    # Swap worker assignments only after memory seeding. No ticket is reordered.
    # With separate stores, a worker can only access its own earlier fixes.
    labels = {item["id"]: ("A", "B")[i % 2] for i, item in enumerate(first)}
    runs = {"shared": decisions}
    used = {}
    for name, invert in [("as_listed", False), ("swapped_after_examples", True)]:
        own = {}
        cross = 0
        for row in trace:
            worker = {"A":"B", "B":"A"}[row["worker"]] if invert else row["worker"]
            other = row["reference"] is not None and labels[row["reference"]] != worker
            cross += int(other)
            own[row["ticket"]] = "ESCALATE" if other else row["decision"]
        used[name] = cross
        runs["isolated_" + name] = own
    out.mkdir(parents=True, exist_ok=False)
    for name, prediction in runs.items():
        (out / (name + ".json")).write_text(json.dumps(prediction, indent=2), encoding="utf8")
    (out / "trace.json").write_text(json.dumps(trace, indent=2), encoding="utf8")
    # Access labels only after all prediction files have been committed to disk.
    report = {"opposite_worker_references": used,
              "scores": {name: score(load(out / (name + ".json"))) for name in runs}}
    (out / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
