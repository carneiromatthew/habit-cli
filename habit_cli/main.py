import argparse
import sys
from datetime import date

from . import display, habits, storage


def _positive_int(value: str) -> int:
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected a whole number, got '{value}'")
    if n < 1:
        raise argparse.ArgumentTypeError(f"must be 1 or greater, got {n}")
    return n


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="habit",
        description="Terminal habit tracker",
        add_help=True,
    )
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="Add a new habit")
    p_add.add_argument("name", help="Habit name")
    p_add.add_argument("--target", type=_positive_int, default=None, metavar="N",
                       help="Daily completion target (makes this a progress habit)")

    p_complete = sub.add_parser("complete", help="Mark a boolean habit complete for today")
    p_complete.add_argument("name", help="Habit name")

    p_progress = sub.add_parser("progress", help="Log progress toward a habit's daily target")
    p_progress.add_argument("name", help="Habit name")
    p_progress.add_argument("amount", type=_positive_int, help="Amount to add (whole number, 1 or greater)")

    sub.add_parser("list", help="List all habits with today's status")
    sub.add_parser("summary", help="Show 7-day completion summary")

    p_streak = sub.add_parser("streak", help="Show current and longest streak for a habit")
    p_streak.add_argument("name", help="Habit name")

    p_delete = sub.add_parser("delete", help="Remove a habit permanently")
    p_delete.add_argument("name", help="Habit name")

    sub.add_parser("help", help="Show commands table")

    args = parser.parse_args()

    if args.command is None or args.command == "help":
        display.print_help()
        return

    data = storage.load()

    try:
        if args.command == "add":
            habits.add(data, args.name, target=args.target)
            storage.save(data)
            if args.target:
                print(f"Added: {args.name} (target: {args.target}/day)")
            else:
                print(f"Added: {args.name}")

        elif args.command == "complete":
            habits.complete(data, args.name)
            storage.save(data)
            print(f"Marked complete: {args.name}")

        elif args.command == "progress":
            habits.add_progress(data, args.name, args.amount)
            storage.save(data)
            today = date.today().isoformat()
            for h in data["habits"]:
                if h["name"].lower() == args.name.lower():
                    count = h["progress"].get(today, 0)
                    print(f"Progress: {count}/{h['target']} ({h['name']})")
                    break

        elif args.command == "list":
            display.print_habits(habits.list_habits(data))

        elif args.command == "summary":
            display.print_summary(habits.summary(data))

        elif args.command == "streak":
            display.print_streak(args.name, habits.streak(data, args.name))

        elif args.command == "delete":
            habits.delete(data, args.name)
            storage.save(data)
            print(f"Deleted: {args.name}")

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Error: could not read or write data — {e}", file=sys.stderr)
        sys.exit(1)
