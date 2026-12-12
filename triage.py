"""A bilingual, rule-based router. This module never loads the answer key."""
from pathlib import Path
import argparse
import json
import re
import unicodedata

ROOT = Path(__file__).resolve().parent


def signals(message):
    text = unicodedata.normalize("NFC", message).casefold()

    def has(pattern):
        return re.search(pattern, text) is not None

    timing = has(r"late|early|ahead|behind|delay|offset|seconds?|milliseconds?|\bms\b|leads?|lags?|sớm|trễ|chậm|nhanh|giây|lệch")
    uniform = has(r"same|constant|uniform|always|every|throughout|both|whole|fixed|consistently|đều|luôn|cố định|mọi|giống nhau|toàn bộ|không đổi")
    progression = has(r"drift|gradual|progressiv|grows?|increas|worse|further|farther|accumulat|dần|càng|tăng|trôi")
    synced = has(r"in sync|correct(?:ly)? at|matches|aligned|perfect|on time|đúng|khớp")
    distance = has(r"later|credits|ending|finish|\bend\b|minutes?|cuối|phút|về sau")
    corrupt = has(r"mojibake|garbl|gibberish|nonsense|corrupt|mangled|scrambl|encoding|[ãâá][\u0080-\u00bf]|�|lỗi mã|sai mã|loạn|kỳ lạ")
    shapes = has(r"boxes|squares?|rectangles?|tofu|missing glyph|ô vuông|hình vuông|khung vuông")
    readable = has(r"paste|cop(?:y|ied)|clipboard|other font|new font|another font|another editor|plain text|sao chép|dán|đổi phông|đổi font")
    disabled = has(r"disabl|turned off|switched off|captions off|subtitles off|no subtitles|tracks? off|tắt|không bật")
    visible = has(r"still|stay|visible|remain|picture|frame|persist|even|embedded|burned|vẫn|hiện|khung hình|dính")
    options = has(r"track|menu|available|option|listed|selector|choose|luồng|lựa chọn|danh sách|có cả")
    language = has(r"language|english|french|german|japanese|vietnamese|spanish|korean|chinese|tiếng|ngôn ngữ")
    evidence = set()
    if progression or (timing and synced and distance):
        evidence.add("DRIFT")
    if timing and uniform and not progression:
        evidence.add("OFFSET")
    if shapes and readable and not corrupt:
        evidence.add("GLYPHS")
    if corrupt and (readable or has(r"file|source|export|open|tệp|mở|utf")):
        evidence.add("ENCODING")
    if disabled and visible:
        evidence.add("BURNED")
    if options and language and not disabled and not shapes and not corrupt and has(
            r"wrong|instead|default|starts?|plays?|need|want|opens?|shows?|selected|loads?|prefer|sai|mặc định|muốn|cần|tự chọn|lại hiện|phát"):
        evidence.add("TRACK")
    if has(r"not sure|unsure|haven't|have not|no idea|chưa biết|không chắc|chưa kiểm"):
        return set()
    return evidence


def run(tickets, fixes):
    memory, predictions, trace = {}, {}, []
    for i, ticket in enumerate(tickets):
        worker = ("A", "B")[i % 2]
        tid = ticket["id"]
        if "specialist_resolution" in ticket:
            item = ticket["specialist_resolution"]
            code = item["fix_id"]
            if code not in fixes or item["instruction"] != fixes[code]:
                raise ValueError("Unrecognized specialist instruction")
            memory[code] = (tid, worker)
            continue
        candidates = sorted(signals(ticket["message"]))
        decision = candidates[0] if len(candidates) == 1 and candidates[0] in memory else "ESCALATE"
        source, author = memory.get(decision, (None, None))
        trace.append(dict(ticket=tid, worker=worker, candidates=candidates, decision=decision,
                          reference=source, from_other_worker=author is not None and author != worker))
        if tid in predictions:
            raise ValueError("Repeated ticket ID")
        predictions[tid] = decision
    return predictions, trace


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="Use a new directory")
    args = parser.parse_args()
    def read(name):
        return json.loads((ROOT / name).read_text(encoding="utf-8"))
    answers, trace = run(read("tickets.json"), read("fixes.json"))
    args.out.mkdir(parents=True, exist_ok=False)
    for name, data in [("decisions", answers), ("trace", trace)]:
        (args.out / (name + ".json")).write_text(json.dumps(data, indent=2), encoding="utf-8")
