import json
import os
import tempfile
from pathlib import Path

DATA_DIR = Path.home() / ".habit-cli"
DATA_FILE = DATA_DIR / "data.json"


def _migrate(data: dict) -> None:
    for h in data["habits"]:
        if "completions" in h:
            h["progress"] = {d: 1 for d in h["completions"]}
            del h["completions"]
        if "target" not in h:
            h["target"] = None
        if "progress" not in h:
            h["progress"] = {}


def load(path: Path = DATA_FILE) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {"habits": []}
    except json.JSONDecodeError as e:
        raise ValueError(f"Data file is corrupt and cannot be read ({path}): {e}") from e
    if not isinstance(data.get("habits"), list):
        raise ValueError(f"Data file has an unexpected format — missing 'habits' list ({path})")
    _migrate(data)
    return data


def save(data: dict, path: Path = DATA_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, path)
    except Exception:
        os.unlink(tmp)
        raise
