import io
import unittest
from unittest.mock import patch

from habit_cli import display


def _capture(fn, *args, **kwargs) -> str:
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        fn(*args, **kwargs)
    return buf.getvalue()


def _boolean_habit(name="Run", done_today=False):
    from datetime import date
    today = date.today().isoformat()
    return {"name": name, "target": None, "progress": {today: 1} if done_today else {}}


def _progress_habit(name="Job apps", target=5, today_count=0):
    from datetime import date
    today = date.today().isoformat()
    progress = {today: today_count} if today_count > 0 else {}
    return {"name": name, "target": target, "progress": progress}


class TestPrintHelp(unittest.TestCase):
    def setUp(self):
        self.output = _capture(display.print_help)
        self.lines = self.output.splitlines()

    def test_header_row(self):
        self.assertIn("COMMAND", self.lines[0])
        self.assertIn("EXAMPLE", self.lines[0])

    def test_all_commands_present(self):
        command_names = {cmd for cmd, _ in display.COMMANDS}
        for cmd in command_names:
            self.assertTrue(
                any(line.startswith(cmd) for line in self.lines),
                msg=f"'{cmd}' not found in help output",
            )

    def test_progress_in_commands_table(self):
        self.assertTrue(any("progress" in line for line in self.lines))

    def test_no_external_library_chars(self):
        self.assertTrue(self.output.isascii())


class TestPrintHabits(unittest.TestCase):
    def test_empty_message(self):
        out = _capture(display.print_habits, [])
        self.assertIn("No habits", out)

    def test_lists_names(self):
        habits = [_boolean_habit("Run"), _boolean_habit("Read")]
        out = _capture(display.print_habits, habits)
        self.assertIn("Run", out)
        self.assertIn("Read", out)

    def test_numbered(self):
        habits = [_boolean_habit("A"), _boolean_habit("B")]
        out = _capture(display.print_habits, habits)
        self.assertIn("1", out)
        self.assertIn("2", out)

    def test_boolean_habit_shows_done(self):
        out = _capture(display.print_habits, [_boolean_habit(done_today=True)])
        self.assertIn("done", out)

    def test_boolean_habit_shows_dash_when_not_done(self):
        out = _capture(display.print_habits, [_boolean_habit(done_today=False)])
        self.assertIn("-", out)

    def test_progress_habit_shows_fraction(self):
        out = _capture(display.print_habits, [_progress_habit(target=5, today_count=3)])
        self.assertIn("3/5", out)

    def test_progress_habit_shows_zero_when_no_progress(self):
        out = _capture(display.print_habits, [_progress_habit(target=5, today_count=0)])
        self.assertIn("0/5", out)


class TestPrintStreak(unittest.TestCase):
    def _out(self, current=3, longest=7):
        return _capture(display.print_streak, "Drink water", {"current": current, "longest": longest})

    def test_shows_habit_name(self):
        self.assertIn("Drink water", self._out())

    def test_shows_current_value(self):
        self.assertIn("3", self._out(current=3))

    def test_shows_longest_value(self):
        self.assertIn("7", self._out(longest=7))

    def test_singular_label(self):
        out = _capture(display.print_streak, "Run", {"current": 1, "longest": 1})
        self.assertIn("1 day", out)
        self.assertNotIn("1 days", out)

    def test_plural_label(self):
        out = _capture(display.print_streak, "Run", {"current": 5, "longest": 5})
        self.assertIn("5 days", out)

    def test_streak_in_commands_table(self):
        out = _capture(display.print_help)
        self.assertTrue(any("streak" in line for line in out.splitlines()))


def _summary_row(name="Yoga", target=None, done=None, counts=None):
    dates = ["2026-05-13", "2026-05-14", "2026-05-15",
             "2026-05-16", "2026-05-17", "2026-05-18", "2026-05-19"]
    return {
        "name": name,
        "target": target,
        "dates": dates,
        "done": done or [False] * 7,
        "counts": counts or [0] * 7,
    }


class TestPrintSummary(unittest.TestCase):
    def test_empty_message(self):
        out = _capture(display.print_summary, [])
        self.assertIn("No habits", out)

    def test_header_contains_dates(self):
        out = _capture(display.print_summary, [_summary_row()])
        self.assertIn("05-13", out)
        self.assertIn("05-19", out)

    def test_boolean_done_shows_plus(self):
        done = [True, False, False, False, False, False, False]
        out = _capture(display.print_summary, [_summary_row(done=done)])
        self.assertIn("+", out)

    def test_boolean_not_done_shows_dash(self):
        out = _capture(display.print_summary, [_summary_row(done=[False] * 7)])
        self.assertIn("-", out)

    def test_progress_shows_fraction_when_nonzero(self):
        counts = [0, 0, 0, 0, 0, 0, 3]
        done = [False] * 6 + [False]
        out = _capture(display.print_summary, [_summary_row(target=5, done=done, counts=counts)])
        self.assertIn("3/5", out)

    def test_progress_shows_dash_when_zero(self):
        out = _capture(display.print_summary, [_summary_row(target=5)])
        lines = out.splitlines()
        data_line = lines[1]
        self.assertIn("-", data_line)

    def test_progress_done_shows_fraction(self):
        counts = [5] * 7
        done = [True] * 7
        out = _capture(display.print_summary, [_summary_row(target=5, done=done, counts=counts)])
        self.assertIn("5/5", out)

    def test_habit_name_in_output(self):
        out = _capture(display.print_summary, [_summary_row("Meditate")])
        self.assertIn("Meditate", out)

    def test_multiple_habits(self):
        rows = [_summary_row("Run"), _summary_row("Sleep")]
        out = _capture(display.print_summary, rows)
        self.assertIn("Run", out)
        self.assertIn("Sleep", out)


if __name__ == "__main__":
    unittest.main()
