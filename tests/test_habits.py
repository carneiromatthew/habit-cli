import unittest
from datetime import date
from habit_cli import habits


def _empty() -> dict:
    return {"habits": []}


class TestAdd(unittest.TestCase):
    def test_adds_habit(self):
        data = _empty()
        habits.add(data, "Exercise")
        self.assertEqual(len(data["habits"]), 1)
        self.assertEqual(data["habits"][0]["name"], "Exercise")

    def test_stores_id_and_created(self):
        data = _empty()
        habits.add(data, "Read")
        h = data["habits"][0]
        self.assertIn("id", h)
        self.assertIn("created", h)
        self.assertEqual(h["progress"], {})
        self.assertIsNone(h["target"])

    def test_add_with_target(self):
        data = _empty()
        habits.add(data, "Job apps", target=5)
        h = data["habits"][0]
        self.assertEqual(h["target"], 5)
        self.assertEqual(h["progress"], {})

    def test_add_invalid_target_raises(self):
        with self.assertRaises(ValueError):
            habits.add(_empty(), "Bad habit", target=0)

    def test_duplicate_raises(self):
        data = _empty()
        habits.add(data, "Run")
        with self.assertRaises(ValueError):
            habits.add(data, "Run")

    def test_duplicate_case_insensitive(self):
        data = _empty()
        habits.add(data, "Run")
        with self.assertRaises(ValueError):
            habits.add(data, "RUN")

    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            habits.add(_empty(), "   ")


class TestComplete(unittest.TestCase):
    def _with_habit(self, name="Meditate"):
        data = _empty()
        habits.add(data, name)
        return data

    def test_marks_complete(self):
        data = self._with_habit()
        habits.complete(data, "Meditate", on="2026-01-01")
        self.assertEqual(data["habits"][0]["progress"].get("2026-01-01"), 1)

    def test_already_complete_raises(self):
        data = self._with_habit()
        habits.complete(data, "Meditate", on="2026-01-01")
        with self.assertRaises(ValueError):
            habits.complete(data, "Meditate", on="2026-01-01")

    def test_unknown_habit_raises(self):
        with self.assertRaises(ValueError):
            habits.complete(_empty(), "Ghost")

    def test_case_insensitive_lookup(self):
        data = self._with_habit("Walk")
        habits.complete(data, "walk", on="2026-01-02")
        self.assertEqual(data["habits"][0]["progress"].get("2026-01-02"), 1)

    def test_complete_on_progress_habit_raises(self):
        data = _empty()
        habits.add(data, "Job apps", target=5)
        with self.assertRaises(ValueError):
            habits.complete(data, "Job apps")


class TestAddProgress(unittest.TestCase):
    def _with_progress_habit(self, name="Steps", target=10):
        data = _empty()
        habits.add(data, name, target=target)
        return data

    def test_accumulates_progress(self):
        data = self._with_progress_habit()
        habits.add_progress(data, "Steps", 3, on="2026-01-01")
        habits.add_progress(data, "Steps", 4, on="2026-01-01")
        self.assertEqual(data["habits"][0]["progress"]["2026-01-01"], 7)

    def test_marks_done_when_target_reached(self):
        data = self._with_progress_habit(target=5)
        habits.add_progress(data, "Steps", 5, on="2026-01-01")
        self.assertTrue(habits._is_done(data["habits"][0], "2026-01-01"))

    def test_not_done_below_target(self):
        data = self._with_progress_habit(target=5)
        habits.add_progress(data, "Steps", 3, on="2026-01-01")
        self.assertFalse(habits._is_done(data["habits"][0], "2026-01-01"))

    def test_exceeding_target_still_done(self):
        data = self._with_progress_habit(target=5)
        habits.add_progress(data, "Steps", 7, on="2026-01-01")
        self.assertTrue(habits._is_done(data["habits"][0], "2026-01-01"))

    def test_on_boolean_habit_raises(self):
        data = _empty()
        habits.add(data, "Exercise")
        with self.assertRaises(ValueError):
            habits.add_progress(data, "Exercise", 1)

    def test_zero_amount_raises(self):
        data = self._with_progress_habit()
        with self.assertRaises(ValueError):
            habits.add_progress(data, "Steps", 0)

    def test_negative_amount_raises(self):
        data = self._with_progress_habit()
        with self.assertRaises(ValueError):
            habits.add_progress(data, "Steps", -1)

    def test_unknown_habit_raises(self):
        with self.assertRaises(ValueError):
            habits.add_progress(_empty(), "Ghost", 1)


class TestDelete(unittest.TestCase):
    def test_deletes_habit(self):
        data = _empty()
        habits.add(data, "Run")
        habits.delete(data, "Run")
        self.assertEqual(data["habits"], [])

    def test_delete_leaves_others_intact(self):
        data = _empty()
        habits.add(data, "Run")
        habits.add(data, "Sleep")
        habits.delete(data, "Run")
        self.assertEqual(len(data["habits"]), 1)
        self.assertEqual(data["habits"][0]["name"], "Sleep")

    def test_unknown_habit_raises(self):
        with self.assertRaises(ValueError):
            habits.delete(_empty(), "Ghost")

    def test_delete_case_insensitive(self):
        data = _empty()
        habits.add(data, "Run")
        habits.delete(data, "RUN")
        self.assertEqual(data["habits"], [])


class TestListHabits(unittest.TestCase):
    def test_returns_empty_list(self):
        self.assertEqual(habits.list_habits(_empty()), [])

    def test_returns_all_habits(self):
        data = _empty()
        habits.add(data, "A")
        habits.add(data, "B")
        names = [h["name"] for h in habits.list_habits(data)]
        self.assertEqual(names, ["A", "B"])


class TestSummary(unittest.TestCase):
    def test_empty_data(self):
        self.assertEqual(habits.summary(_empty()), [])

    def test_returns_seven_days(self):
        data = _empty()
        habits.add(data, "Yoga")
        rows = habits.summary(data)
        self.assertEqual(len(rows[0]["dates"]), 7)
        self.assertEqual(len(rows[0]["done"]), 7)

    def test_row_includes_counts_and_target(self):
        data = _empty()
        habits.add(data, "Yoga")
        rows = habits.summary(data)
        self.assertIn("counts", rows[0])
        self.assertIn("target", rows[0])

    def test_marks_completed_day(self):
        data = _empty()
        habits.add(data, "Yoga")
        today = data["habits"][0]["created"]
        habits.complete(data, "Yoga", on=today)
        rows = habits.summary(data)
        self.assertTrue(rows[0]["done"][-1])

    def test_progress_habit_done_when_target_met(self):
        data = _empty()
        habits.add(data, "Steps", target=3)
        today = date.today().isoformat()
        habits.add_progress(data, "Steps", 3, on=today)
        rows = habits.summary(data)
        self.assertTrue(rows[0]["done"][-1])
        self.assertEqual(rows[0]["counts"][-1], 3)

    def test_progress_habit_not_done_below_target(self):
        data = _empty()
        habits.add(data, "Steps", target=5)
        today = date.today().isoformat()
        habits.add_progress(data, "Steps", 2, on=today)
        rows = habits.summary(data)
        self.assertFalse(rows[0]["done"][-1])
        self.assertEqual(rows[0]["counts"][-1], 2)

    def test_unmarked_days_are_false(self):
        data = _empty()
        habits.add(data, "Swim")
        rows = habits.summary(data)
        self.assertFalse(any(rows[0]["done"]))


_ANCHOR = date(2026, 5, 19)


class TestStreak(unittest.TestCase):
    def _make(self, *date_strings):
        data = _empty()
        habits.add(data, "Test")
        for d in date_strings:
            habits.complete(data, "Test", on=d)
        return data

    def test_no_completions_returns_zeros(self):
        data = _empty()
        habits.add(data, "Test")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 0)
        self.assertEqual(result["longest"], 0)

    def test_only_today(self):
        data = self._make("2026-05-19")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 1)
        self.assertEqual(result["longest"], 1)

    def test_consecutive_days_ending_today(self):
        data = self._make("2026-05-17", "2026-05-18", "2026-05-19")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 3)
        self.assertEqual(result["longest"], 3)

    def test_yesterday_keeps_streak_alive(self):
        data = self._make("2026-05-17", "2026-05-18")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 2)

    def test_gap_resets_current_to_one(self):
        data = self._make("2026-05-17", "2026-05-19")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 1)

    def test_old_completions_give_zero_current(self):
        data = self._make("2026-05-10", "2026-05-11", "2026-05-12")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 0)
        self.assertEqual(result["longest"], 3)

    def test_longest_exceeds_current(self):
        data = self._make(
            "2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04", "2026-05-05",
            "2026-05-18", "2026-05-19",
        )
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 2)
        self.assertEqual(result["longest"], 5)

    def test_single_old_completion_longest_is_one(self):
        data = self._make("2026-05-01")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["longest"], 1)

    def test_unknown_habit_raises(self):
        with self.assertRaises(ValueError):
            habits.streak(_empty(), "Ghost", as_of=_ANCHOR)

    def test_streak_progress_habit_counts_done_days(self):
        data = _empty()
        habits.add(data, "Test", target=3)
        habits.add_progress(data, "Test", 3, on="2026-05-18")
        habits.add_progress(data, "Test", 3, on="2026-05-19")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 2)

    def test_streak_partial_progress_not_counted(self):
        data = _empty()
        habits.add(data, "Test", target=5)
        habits.add_progress(data, "Test", 2, on="2026-05-19")
        result = habits.streak(data, "Test", as_of=_ANCHOR)
        self.assertEqual(result["current"], 0)


if __name__ == "__main__":
    unittest.main()
