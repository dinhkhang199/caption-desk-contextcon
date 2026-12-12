import unittest
from triage import run, signals


class RouterTests(unittest.TestCase):
    def test_two_languages(self):
        examples = {
            "OFFSET": ["Every line is 900 ms ahead.", "Mọi câu đều trễ một giây."],
            "DRIFT": ["Timing grows worse over the film.", "Càng xem càng lệch dần."],
            "GLYPHS": ["Boxes become readable when I paste.", "Đổi phông thì hết ô vuông."],
            "ENCODING": ["The file opens as gibberish.", "Mở tệp thấy lỗi mã."],
            "TRACK": ["Wrong language selected in the menu.", "Menu tự chọn tiếng Anh."],
            "BURNED": ["Text stays after subtitles are disabled.", "Tắt phụ đề nhưng chữ vẫn hiện."],
        }
        for code, messages in examples.items():
            for message in messages:
                with self.subTest(message=message):
                    self.assertEqual(signals(message), {code})

    def test_uncertain_and_conflicts(self):
        for msg in ["Not sure if every line is early.", "Không chắc có bị trôi dần.",
                    "There is no audio.", "Không có hình.", "Every word is late and the file opens as gibberish."]:
            with self.subTest(message=msg):
                self.assertNotEqual(len(signals(msg)), 1)

    def test_future_memory_is_invisible(self):
        case = {"message": "Every line is late."}
        seed = {"fix_id": "OFFSET", "instruction": "Check both ends."}
        data = [dict(case, id="before"), dict(case, id="expert", specialist_resolution=seed),
                dict(case, id="after"), dict(case, id="again")]
        pred, trace = run(data, {"OFFSET": seed["instruction"]})
        self.assertEqual(pred, {"before": "ESCALATE", "after": "OFFSET", "again": "OFFSET"})
        self.assertEqual([r["reference"] for r in trace], [None, "expert", "expert"])
        self.assertTrue(trace[1]["from_other_worker"])
        self.assertFalse(trace[2]["from_other_worker"])


if __name__ == "__main__":
    unittest.main()
