from datetime import date

COMMANDS = [
    ("add",      'python habit.py add "Drink water"'),
    ("add",      'python habit.py add "Job apps" --target 5'),
    ("complete", 'python habit.py complete "Drink water"'),
    ("progress", 'python habit.py progress "Job apps" 2'),
    ("list",     "python habit.py list"),
    ("summary",  "python habit.py summary"),
    ("streak",   'python habit.py streak "Drink water"'),
    ("delete",   'python habit.py delete "Drink water"'),
    ("help",     "python habit.py help"),
]

_CMD_COL = 13


def print_help() -> None:
    print(f"{'COMMAND':<{_CMD_COL}}EXAMPLE")
    for cmd, example in COMMANDS:
        print(f"{cmd:<{_CMD_COL}}{example}")


def print_habits(habits: list) -> None:
    if not habits:
        print('No habits yet. Add one with: python habit.py add "<name>"')
        return
    today = date.today().isoformat()
    name_w = max(len(h["name"]) for h in habits)
    name_w = max(name_w, 5)
    print(f"{'#':<4} {'HABIT':<{name_w}}  TODAY")
    for i, h in enumerate(habits, 1):
        if h["target"] is None:
            status = "done" if h["progress"].get(today, 0) >= 1 else "-"
        else:
            count = h["progress"].get(today, 0)
            status = f"{count}/{h['target']}"
        print(f"{i:<4} {h['name']:<{name_w}}  {status}")


def print_streak(name: str, data: dict) -> None:
    def _fmt(n: int) -> str:
        return f"{n} day{'s' if n != 1 else ''}"

    label_w = 16
    print(f"{'Habit:':<{label_w}} {name}")
    print(f"{'Current streak:':<{label_w}} {_fmt(data['current'])}")
    print(f"{'Longest streak:':<{label_w}} {_fmt(data['longest'])}")


def print_summary(rows: list) -> None:
    if not rows:
        print("No habits to summarize.")
        return

    dates = rows[0]["dates"]
    labels = [d[5:] for d in dates]
    col_w = 7

    name_w = max(len(r["name"]) for r in rows)
    name_w = max(name_w, 5)

    header = f"{'HABIT':<{name_w}}" + "".join(f"{lbl:>{col_w}}" for lbl in labels)
    print(header)

    for row in rows:
        cells = []
        for done, count in zip(row["done"], row["counts"]):
            if row["target"] is None:
                cell = "+" if done else "-"
            else:
                cell = f"{count}/{row['target']}" if count > 0 else "-"
            cells.append(f"{cell:>{col_w}}")
        print(f"{row['name']:<{name_w}}" + "".join(cells))
