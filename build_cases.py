"""Generate the fictional support tickets and a separate answer key."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Each first example is a specialist-confirmed incident. Later tickets use new wording.
CASES = [
    ("OFFSET", "Shift all cues by the signed offset and check at both ends.",
     ["The first and last captions are both two seconds late.",
      "Every subtitle lands 800 ms after the voice, even in the credits.",
      "Voices lead the text by exactly a second at both ends of my film.",
      "Cả đầu và cuối phim, phụ đề đều xuất hiện muộn đúng hai giây.",
      "Moving the entire caption track left fixes both the opening and the ending."]),
    ("DRIFT", "Match the subtitle timebase to the cut and verify two distant sync points.",
     ["Captions start in sync but are eight seconds late by the credits.",
      "The opener matches speech perfectly. Each reel drifts a little farther away.",
      "A fixed shift repairs the ending but breaks the opening.",
      "Đầu phim khớp lời, càng về cuối phụ đề càng chạy chậm.",
      "The first cue is accurate. The lag increases steadily over ninety minutes."]),
    ("GLYPHS", "Use a subtitle font covering the script and embed or package it for playback.",
     ["My Vietnamese title displays as boxes, but copying it gives the correct text.",
      "Selecting these little squares and pasting in a different font shows the right letters.",
      "The exported captions lose some glyphs. In a typeface with Vietnamese support they render.",
      "Chữ biến thành ô vuông; sao chép sang trình soạn thảo thì vẫn đúng dấu.",
      "The source characters survived. Only the player font draws tofu blocks."]),
    ("ENCODING", "Reopen the source with its original encoding, then export as UTF-8 and verify the decoded text.",
     ["Vietnamese letters became sequences like Tiáº¿ng even when copied to another editor.",
      "Every font shows the same garbled accented letters after importing the old subtitle file.",
      "Pasting the text elsewhere reproduces the scrambled diacritics, not square glyphs.",
      "Đổi phông vẫn sai dấu; dán qua ứng dụng khác vẫn thấy chuỗi ký tự rác.",
      "The preview already says FranÃ§ais before I choose the export font."]),
    ("TRACK", "Select the subtitle track matching the requested language in the playback menu.",
     ["The file contains English and French tracks but my player starts in French.",
      "I can pick the correct captions from the menu. How do I stop seeing the other language?",
      "My English captions exist under a second track, while Spanish opens first.",
      "Danh sách có hai ngôn ngữ; trình phát đang chọn nhầm bản tiếng Pháp.",
      "Both subtitle streams are present and readable. The wrong one is active."]),
    ("BURNED", "Request a clean video master. Embedded picture text cannot be toggled with subtitle controls.",
     ["The words are visible in a still frame even after every subtitle track is disabled.",
      "I hid all caption streams, but the same letters stay in the picture.",
      "A raw decoded video frame already contains the subtitles.",
      "Tắt hết track phụ đề, chữ vẫn nằm trong ảnh chụp khung hình gốc.",
      "The file has no subtitle streams. The translated lines are part of the video pixels."]),
]
UNKNOWN = [
    "There is a sync issue; I have not compared two points yet.",
    "After an export some text looks odd. I have no screenshot or source file.",
    "My subtitle project vanished from the project list after an update.",
    "Can we recover a deleted recording from a broken memory card?",
    "Một dòng phụ đề trông lạ, mình chưa biết lỗi ở đâu.",
    "Can I change the account used for the monthly invoice?",
]

def write_json(name, value):
    (ROOT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def main():
    fixes = {code: resolution for code, resolution, _ in CASES}
    tickets, answers = [], {}
    for wave in range(5):
        for j in range(len(CASES)):
            code, resolution, examples = CASES[(j + wave) % len(CASES)]
            ticket_id = f"T{len(tickets)+1:02d}"
            ticket = {"id": ticket_id, "message": examples[wave]}
            if wave == 0:
                ticket["specialist_resolution"] = {"fix_id": code, "instruction": resolution}
            tickets.append(ticket)
            answers[ticket_id] = code
        for message in UNKNOWN[wave:wave+1] if wave < 4 else UNKNOWN[4:]:
            ticket_id = f"T{len(tickets)+1:02d}"
            tickets.append({"id": ticket_id, "message": message})
            answers[ticket_id] = "ESCALATE"
    write_json("tickets.json", tickets)
    write_json("answer-key.json", answers)
    write_json("fixes.json", fixes)

if __name__ == "__main__":
    main()
