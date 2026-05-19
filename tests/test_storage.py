import json
import tempfile
import unittest
from pathlib import Path

from habit_cli import storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "data.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_load_returns_empty_when_missing(self):
        data = storage.load(self.path)
        self.assertEqual(data, {"habits": []})

    def test_roundtrip(self):
        original = {"habits": [{"name": "Run", "target": None, "progress": {}}]}
        storage.save(original, self.path)
        loaded = storage.load(self.path)
        self.assertEqual(loaded, original)

    def test_save_creates_file(self):
        storage.save({"habits": []}, self.path)
        self.assertTrue(self.path.exists())

    def test_save_overwrites(self):
        storage.save({"habits": [{"name": "A", "target": None, "progress": {}}]}, self.path)
        storage.save({"habits": [{"name": "B", "target": None, "progress": {}}]}, self.path)
        data = storage.load(self.path)
        self.assertEqual(data["habits"][0]["name"], "B")

    def test_saved_file_is_valid_json(self):
        storage.save({"habits": []}, self.path)
        with open(self.path, encoding="utf-8") as f:
            parsed = json.load(f)
        self.assertIn("habits", parsed)

    def test_corrupt_file_raises_value_error(self):
        self.path.write_text("not json {{{", encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load(self.path)

    def test_wrong_schema_raises_value_error(self):
        self.path.write_text('{"version": 1}', encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load(self.path)


class TestMigration(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "data.json"

    def tearDown(self):
        self._tmp.cleanup()

    def _load_old(self, habits_list):
        self.path.write_text(json.dumps({"habits": habits_list}), encoding="utf-8")
        return storage.load(self.path)

    def test_completions_converted_to_progress(self):
        data = self._load_old([{
            "id": "x", "name": "Run", "created": "2026-01-01",
            "completions": ["2026-01-01", "2026-01-02"],
        }])
        h = data["habits"][0]
        self.assertNotIn("completions", h)
        self.assertEqual(h["progress"], {"2026-01-01": 1, "2026-01-02": 1})

    def test_target_null_added_when_missing(self):
        data = self._load_old([{
            "id": "x", "name": "Run", "created": "2026-01-01",
            "completions": [],
        }])
        self.assertIsNone(data["habits"][0]["target"])

    def test_existing_target_preserved(self):
        data = self._load_old([{
            "id": "x", "name": "Steps", "created": "2026-01-01",
            "target": 10, "progress": {"2026-01-01": 5},
        }])
        self.assertEqual(data["habits"][0]["target"], 10)

    def test_migration_is_idempotent(self):
        already_migrated = [{
            "id": "x", "name": "Run", "created": "2026-01-01",
            "target": None, "progress": {"2026-01-01": 1},
        }]
        data = self._load_old(already_migrated)
        self.assertEqual(data["habits"][0]["progress"], {"2026-01-01": 1})
        self.assertNotIn("completions", data["habits"][0])

    def test_empty_completions_gives_empty_progress(self):
        data = self._load_old([{
            "id": "x", "name": "Run", "created": "2026-01-01",
            "completions": [],
        }])
        self.assertEqual(data["habits"][0]["progress"], {})


if __name__ == "__main__":
    unittest.main()
