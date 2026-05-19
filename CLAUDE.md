# CLAUDE.md — habit-cli

## Project purpose

A terminal habit tracker CLI written in pure Python (standard library only, no third-party packages). Users can track boolean habits (done/not done) and progress-based habits (e.g. "5 job applications per day"). Data is stored locally in `~/.habit-cli/data.json`.

Entry point: `python habit.py <command>`.

## Module layout

```
habit_cli/
  habits.py   — all business logic (add, complete, progress, summary, streak)
  storage.py  — JSON load/save + migration of old data formats
  display.py  — all terminal formatting; no logic, only rendering
  main.py     — argparse wiring and command dispatch only
habit.py      — thin runner
tests/
  test_habits.py
  test_storage.py
  test_display.py
```

Keep this separation strict. `main.py` should contain no business logic. `habits.py` should not import `storage` or `display`.

## Data model

Each habit has `target: int | null` and `progress: {date_str: int}`. A day is "done" when `progress.get(day, 0) >= (target or 1)`. Boolean habits use `target: null`; progress habits have a numeric target.

`storage._migrate()` runs on every `load()` to upgrade old files that used a `completions: [date]` list. It is idempotent.

## Coding style

- Python 3.10+. Use `int | None` union syntax, not `Optional[int]`.
- Functions that mutate `data` in place return `None` — do not return the dict as well.
- No comments unless the *why* is non-obvious. No docstrings.
- No external libraries. Standard library only.
- Raise `ValueError` for all user-facing validation errors. `main.py` catches and prints them.
- Use `argparse.ArgumentTypeError` for CLI argument validation (see `_positive_int` in `main.py`).
- Error messages should hint at the corrective action (e.g. "Use 'list' to see all habits.").

## Testing

Run the full suite from `habit-cli/`:

```
python -m unittest discover tests/ -v
```

There are 78 tests across three files. All must pass before any change is considered done.

- `test_habits.py` — pure function tests, no I/O. Uses `_ANCHOR = date(2026, 5, 19)` for deterministic streak tests.
- `test_storage.py` — uses `tempfile.TemporaryDirectory` to avoid touching `~/.habit-cli`.
- `test_display.py` — captures stdout with `patch("sys.stdout", io.StringIO())`.

When adding a new command or behaviour, add tests before marking the task complete.

## Rules

1. **Always run the full test suite before claiming a task is done.** If any test fails, fix it first.
2. **Keep all CLI commands documented in README.md.** The commands table near the top and the per-command sections must both be updated whenever a command is added, removed, or its interface changes.
3. **Do not add third-party dependencies.** Standard library only.
4. **Do not add error handling for cases that cannot happen.** Only validate at the CLI boundary (`main.py`) and at the storage boundary (`storage.py`). Trust internal function contracts.
