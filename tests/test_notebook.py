"""Проверки сохранённого ноутбука и файла посылки.

Данные соревнования в репозиторий не входят (правила Kaggle), поэтому тесты проверяют
сохранённый результат. С данными в `data/` и `RERUN_NOTEBOOKS=1` ноутбук выполняется заново,
а текстовый вывод сверяется с сохранённым.
"""

import csv
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = ROOT / "notebooks" / "tutor_price.ipynb"
SUBMISSION = ROOT / "submissions" / "submission.csv"
TEST_ROWS = 1516
EXPECTED = [
    "Цен меньше 1 руб./мин: 455 (10.0%)",
    "MSE итоговой схемы на OOF",
    "Анкет теста с ценой из train",
]
FORBIDDEN = re.compile(r"/home/|/Users/|[A-Z]:\\\\|/mnt/[a-z]/|/content/drive|google\.colab")


def load() -> dict:
    return json.loads(NOTEBOOK.read_text(encoding="utf-8"))


def text_outputs(nb: dict) -> list[str]:
    result = []
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        for out in cell.get("outputs", []):
            if out["output_type"] == "stream":
                result.append("".join(out["text"]))
            elif "data" in out and "text/plain" in out["data"]:
                result.append("".join(out["data"]["text/plain"]))
    return result


class SavedNotebookTest(unittest.TestCase):
    def test_executed_in_order_without_errors(self):
        cells = [c for c in load()["cells"] if c["cell_type"] == "code"]
        self.assertEqual([c["execution_count"] for c in cells], list(range(1, len(cells) + 1)))
        self.assertEqual(
            [o for c in cells for o in c["outputs"] if o["output_type"] == "error"], []
        )

    def test_expected_results_present(self):
        output = "\n".join(text_outputs(load()))
        for fragment in EXPECTED:
            self.assertIn(fragment, output)

    def test_no_local_paths_or_colab_traces(self):
        self.assertIsNone(FORBIDDEN.search(NOTEBOOK.read_text(encoding="utf-8")))

    def test_leaderboard_screenshot_attached(self):
        cells = [c for c in load()["cells"] if c["cell_type"] == "markdown"]
        self.assertTrue(any("leaderboard.png" in c.get("attachments", {}) for c in cells))


class SubmissionFormatTest(unittest.TestCase):
    def test_columns_rows_and_values(self):
        with open(SUBMISSION, encoding="utf-8") as f:
            reader = csv.reader(f)
            self.assertEqual(next(reader), ["index", "mean_price"])
            rows = list(reader)
        self.assertEqual([int(r[0]) for r in rows], list(range(TEST_ROWS)))
        prices = [float(r[1]) for r in rows]
        self.assertTrue(all(0 < p < 200 for p in prices))


@unittest.skipUnless(os.environ.get("RERUN_NOTEBOOKS"), "повторный запуск: RERUN_NOTEBOOKS=1")
class RerunNotebookTest(unittest.TestCase):
    def test_rerun_reproduces_outputs(self):
        import nbformat
        from nbclient import NotebookClient

        if not (ROOT / "data" / "train.xlsx").exists():
            self.skipTest("нет данных в data/")
        saved = load()
        nb = nbformat.read(NOTEBOOK, as_version=4)
        NotebookClient(
            nb, timeout=3000, resources={"metadata": {"path": str(NOTEBOOK.parent)}}
        ).execute()
        self.assertEqual(text_outputs(json.loads(nbformat.writes(nb))), text_outputs(saved))


if __name__ == "__main__":
    unittest.main()
