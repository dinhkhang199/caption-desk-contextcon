"""Score a JSON object of one decision per unseen ticket. Offline, no model calls."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ESCALATE = "ESCALATE"


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON key {key!r}")
        out[key] = value
    return out


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=unique_object)


def unseen_ids(tickets, fixes, keys):
    if not isinstance(tickets, list) or not tickets:
        raise ValueError("Expected a nonempty list of tickets.")
    if not isinstance(fixes, dict) or not fixes or ESCALATE in fixes:
        raise ValueError("Invalid fix vocabulary.")
    if not isinstance(keys, dict):
        raise ValueError("Expected an answer key indexed by ticket ID.")
    observed, unseen = set(), set()
    for ticket in tickets:
        if not isinstance(ticket, dict):
            raise ValueError("Expected a ticket object.")
        ticket_id = ticket.get("id")
        if not isinstance(ticket_id, str) or not ticket_id.strip() or ticket_id in observed:
            raise ValueError(f"Invalid or duplicate ticket ID {ticket_id!r}")
        observed.add(ticket_id)
        expected = keys.get(ticket_id)
        if not isinstance(expected, str) or expected not in {*fixes, ESCALATE}:
            raise ValueError(f"Missing or invalid answer for {ticket_id}")
        if "specialist_resolution" in ticket:
            known = ticket["specialist_resolution"]
            if (not isinstance(known, dict) or expected == ESCALATE
                    or known.get("fix_id") != expected
                    or known.get("instruction") != fixes[expected]):
                raise ValueError(f"Resolution mismatch for {ticket_id}")
        else:
            unseen.add(ticket_id)
    if set(keys) != observed:
        raise ValueError("Unexpected ticket IDs in answer key.")
    return unseen


def score(predictions, root=ROOT):
    tickets = load(root / "tickets.json")
    keys = load(root / "answer-key.json")
    fixes = load(root / "fixes.json")
    unseen = unseen_ids(tickets, fixes, keys)
    if not isinstance(predictions, dict) or set(predictions) != unseen:
        raise ValueError("Provide exactly one prediction for each unlabelled ticket ID.")
    legal = {*fixes, ESCALATE}
    if any(not isinstance(code, str) or code not in legal for code in predictions.values()):
        raise ValueError("Expected a known fix ID or ESCALATE.")
    scores = Counter(repeats=0, repeats_correct=0, escalations=0,
                     escalations_correct=0, wrong_fix=0)
    for ticket_id, actual in predictions.items():
        expected = keys[ticket_id]
        group = "escalations" if expected == ESCALATE else "repeats"
        scores[group] += 1
        scores[group + "_correct"] += actual == expected
        scores["wrong_fix"] += actual not in {ESCALATE, expected}
    return dict(scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(score(load(args.predictions)), indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
