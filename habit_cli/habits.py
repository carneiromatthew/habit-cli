import uuid
from datetime import date, timedelta


def _today() -> str:
    return date.today().isoformat()


def _is_done(habit: dict, day: str) -> bool:
    target = habit["target"] or 1
    return habit["progress"].get(day, 0) >= target


def add(data: dict, name: str, target: int | None = None) -> None:
    name = name.strip()
    if not name:
        raise ValueError("Habit name cannot be empty.")
    if any(h["name"].lower() == name.lower() for h in data["habits"]):
        raise ValueError(f"Habit '{name}' already exists. Use 'list' to see all habits.")
    if target is not None and target < 1:
        raise ValueError("Target must be at least 1.")
    data["habits"].append({
        "id": str(uuid.uuid4()),
        "name": name,
        "created": _today(),
        "target": target,
        "progress": {},
    })


def complete(data: dict, name: str, on: str | None = None) -> None:
    day = on or _today()
    habit = _find(data, name)
    if habit["target"] is not None:
        raise ValueError(
            f"'{habit['name']}' has a target of {habit['target']}. "
            f"Use 'progress' to log progress."
        )
    if habit["progress"].get(day, 0) >= 1:
        raise ValueError(f"'{habit['name']}' already marked complete for {day}.")
    habit["progress"][day] = 1


def add_progress(data: dict, name: str, amount: int, on: str | None = None) -> None:
    if amount <= 0:
        raise ValueError("Amount must be a positive integer.")
    habit = _find(data, name)
    if habit["target"] is None:
        raise ValueError(
            f"'{habit['name']}' is a boolean habit. Use 'complete' instead."
        )
    day = on or _today()
    habit["progress"][day] = habit["progress"].get(day, 0) + amount


def list_habits(data: dict) -> list:
    return data["habits"]


def summary(data: dict, days: int = 7) -> list:
    today = date.today()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]
    return [
        {
            "name": h["name"],
            "target": h["target"],
            "dates": dates,
            "done": [_is_done(h, d) for d in dates],
            "counts": [h["progress"].get(d, 0) for d in dates],
        }
        for h in data["habits"]
    ]


def streak(data: dict, name: str, as_of: date | None = None) -> dict:
    habit = _find(data, name)

    pivot = as_of or date.today()

    done_dates = {
        date.fromisoformat(d)
        for d in habit["progress"]
        if _is_done(habit, d)
    }

    if not done_dates:
        return {"current": 0, "longest": 0}

    anchor = pivot if pivot in done_dates else pivot - timedelta(days=1)
    current = 0
    if anchor in done_dates:
        day = anchor
        while day in done_dates:
            current += 1
            day -= timedelta(days=1)

    sorted_days = sorted(done_dates)
    longest = run = 1
    for i in range(1, len(sorted_days)):
        if (sorted_days[i] - sorted_days[i - 1]).days == 1:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 1

    return {"current": current, "longest": longest}


def delete(data: dict, name: str) -> None:
    habit = _find(data, name)
    data["habits"].remove(habit)


def _find(data: dict, name: str) -> dict:
    for h in data["habits"]:
        if h["name"].lower() == name.lower():
            return h
    raise ValueError(f"Habit '{name}' not found. Use 'list' to see all habits.")
