# habit-cli

A command-line habit tracker written in Python with no external dependencies. Supports simple boolean habits (done / not done) and progress-based habits with numeric daily targets.

Built as a portfolio project to demonstrate clean CLI design, module separation, atomic file I/O, and a full unittest suite.

---

## Features

- **Two habit types** — boolean (complete or not) and progress-based (e.g. "5 job applications per day")
- **7-day summary grid** — visual week overview for all habits at once
- **Streak tracking** — current and all-time longest streak; correctly handles progress habits
- **Atomic writes** — data saved via temp-file rename, safe against crashes mid-write
- **Automatic migration** — older data files are upgraded transparently on first load
- **Helpful errors** — wrong command for the habit type, typos in names, invalid arguments all produce clear messages

---

## Requirements

Python 3.10+. Standard library only — nothing to install.

---

## Quick start

```sh
# Boolean habit
python habit.py add "Drink water"
python habit.py complete "Drink water"

# Progress-based habit
python habit.py add "Job applications" --target 5
python habit.py progress "Job applications" 2
python habit.py progress "Job applications" 3
# Progress: 5/5 (Job applications)

# View your habits
python habit.py list
python habit.py summary
python habit.py streak "Drink water"
```

---

## Commands

| Command | Description |
|---|---|
| `add <name> [--target N]` | Add a habit. `--target N` makes it progress-based with a daily target of N. |
| `complete <name>` | Mark a boolean habit done for today. |
| `progress <name> <amount>` | Add to today's count for a progress-based habit. |
| `list` | List all habits with today's status. |
| `summary` | Show a 7-day completion grid. |
| `streak <name>` | Show current and longest streak for a habit. |
| `delete <name>` | Remove a habit and all its history permanently. |
| `help` | Print the commands reference table. |

---

## Example output

**`list`**
```
#    HABIT              TODAY
1    Drink water        done
2    Exercise           -
3    Job applications   3/5
```

**`summary`**
```
HABIT              05-13  05-14  05-15  05-16  05-17  05-18  05-19
Drink water            +      +      -      +      +      -      +
Exercise               -      +      +      -      +      +      -
Job applications     3/5    5/5      -    2/5    5/5      -    4/5
```

**`streak "Drink water"`**
```
Habit:           Drink water
Current streak:  4 days
Longest streak:  12 days
```

---

## Architecture

```
habit_cli/
  habits.py    — business logic (add, complete, progress, summary, streak)
  storage.py   — atomic JSON I/O and automatic data migration
  display.py   — all terminal formatting; pure rendering, no logic
  main.py      — argparse wiring and command dispatch
habit.py       — entry point
tests/
  test_habits.py
  test_storage.py
  test_display.py
```

Data is stored in `~/.habit-cli/data.json`. Each habit has a `progress: {date: count}` dict and an optional `target`. A day counts as done when `progress >= target` (or `>= 1` for boolean habits). This single rule drives summary, streak, and list uniformly.

The `storage` module migrates older data files (which used a flat `completions` list) automatically and idempotently on load.

---

## Tests

```sh
python -m unittest discover tests/ -v
```

78 tests across `test_habits.py`, `test_storage.py`, and `test_display.py`. Streak tests use a fixed anchor date so they are deterministic regardless of when they run.

---

## License

MIT — see [LICENSE](LICENSE).
