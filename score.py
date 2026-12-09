"""Score predictions for unseen tickets. Usage: python score.py predictions.json"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def score(predictions):
    tickets = load("tickets.json")
    keys = load("answer-key.json")
    legal = set(load("fixes.json")) | {"ESCALATE"}
    unseen = {t["id"] for t in tickets if "specialist_resolution" not in t}
    if not isinstance(predictions, dict) or set(predictions) != unseen:
        raise ValueError("Provide exactly one prediction for each unlabelled ticket ID.")
    if any(code not in legal for code in predictions.values()):
        raise ValueError("Unknown fix ID.")
    scores = Counter()
    for ticket_id, actual in predictions.items():
        expected = keys[ticket_id]
        group = "escalations" if expected == "ESCALATE" else "repeats"
        scores[group] += 1
        scores[group + "_correct"] += actual == expected
        scores["wrong_fix"] += actual not in {"ESCALATE", expected}
    return dict(scores)

if __name__ == "__main__":
    print(json.dumps(score(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))), indent=2))
