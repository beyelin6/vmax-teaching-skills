import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from openpyxl import load_workbook

SCRIPT = Path(__file__).resolve().parents[1] / "skills/vmax-social-teaching/scripts/create_kahoot_xlsx.py"
spec = importlib.util.spec_from_file_location("social_kahoot", SCRIPT)
kahoot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kahoot)


def question():
    return dict(question="地圖的圖例有何功能？", answer1="說明符號", answer2="故事", answer3="歌曲",
                answer4="日期", correct=1, explanation="圖例說明符號的意義。")


class KahootTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "questions.xlsx"

    def test_default_count(self):
        kahoot.create_xlsx([question() for _ in range(10)], self.path)
        wb = load_workbook(self.path)
        try:
            self.assertEqual(wb.active.max_row, 11)
            self.assertEqual(wb.active["F2"].value, 1)
            self.assertEqual(wb.active["G2"].value, 60)
        finally:
            wb.close()

    def test_requested_count_and_text_cells(self):
        item = question()
        item["question"] = "=1+1"
        kahoot.create_xlsx([item, question()], self.path, expected_count=2)
        wb = load_workbook(self.path)
        try:
            self.assertEqual(wb.active.max_row, 3)
            self.assertEqual(wb.active["A2"].data_type, "s")
            self.assertEqual(wb.active["A2"].value, "=1+1")
        finally:
            wb.close()

    def test_invalid_questions_do_not_create_output(self):
        for overrides in ({"correct": 5}, {"correct": True}, {"correct": "1"},
                          {"answer4": ""}, {"answer4": " 說明符號 "},
                          {"question": " "}, {"time_limit": 0},
                          {"time_limit": False}, {"explanation": None}):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    kahoot.create_xlsx([dict(question(), **overrides)], self.path, expected_count=1)
                self.assertFalse(self.path.exists())
        for count in (0, True, 2):
            with self.subTest(count=count), self.assertRaises(ValueError):
                kahoot.create_xlsx([question()], self.path, expected_count=count)
        self.assertFalse(self.path.exists())

    def test_no_overwrite(self):
        self.path.write_bytes(b"previous")
        with self.assertRaises(FileExistsError):
            kahoot.create_xlsx([question()], self.path, expected_count=1)
        self.assertEqual(self.path.read_bytes(), b"previous")

    def test_cli(self):
        source = self.path.with_suffix(".json")
        source.write_text(json.dumps([question(), question()], ensure_ascii=False), encoding="utf-8")
        command = [sys.executable, str(SCRIPT), str(source), str(self.path)]
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
        self.assertFalse(self.path.exists())
        result = subprocess.run(command + ["--count", "2"], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.path.exists())


if __name__ == "__main__":
    unittest.main()
