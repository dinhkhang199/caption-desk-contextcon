"""An offline lexical baseline. It sees only earlier tickets with specialist fixes."""
from collections import Counter
import json
import math
from pathlib import Path
import re
from score import score

ROOT = Path(__file__).resolve().parent
STOP = set("a an the and of by for in is as on to are was with from but my i it or all".split())

def words(text):
    return Counter(word for word in re.findall(r"[^\W_]+", text.casefold()) if word not in STOP)

def predict(message, memory):
    if not memory:
        return "ESCALATE"
    query = words(message)
    df = Counter(word for doc in memory.values() for word in doc.keys())
    def weight(word):
        return 1 + math.log((1 + len(memory)) / (1 + df[word]))
    def norm(doc):
        return math.sqrt(sum((n * weight(word)) ** 2 for word, n in doc.items()))
    ranked = []
    for code, doc in memory.items():
        dot = sum(n * doc[word] * weight(word) ** 2 for word, n in query.items())
        ranked.append((dot / (norm(query) * norm(doc) or 1), code))
    ranked.sort(reverse=True)
    best, code = ranked[0]
    runner_up = ranked[1][0] if len(ranked) > 1 else 0
    return code if best >= 0.12 and best - runner_up >= 0.03 else "ESCALATE"

def main():
    memory, predictions = {}, {}
    for ticket in json.loads((ROOT / "tickets.json").read_text(encoding="utf-8")):
        fix = ticket.get("specialist_resolution")
        if fix:
            memory[fix["fix_id"]] = words(ticket["message"] + " " + fix["instruction"])
        else:
            predictions[ticket["id"]] = predict(ticket["message"], memory)
    print(json.dumps({"predictions": predictions, "score": score(predictions)}, indent=2))

if __name__ == "__main__":
    main()
