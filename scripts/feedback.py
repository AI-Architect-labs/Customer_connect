"""Review private feedback from a trusted operator shell."""

import argparse
import json
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.backend.app.db.session import SessionLocal
from apps.backend.app.models import Feedback

STATES = ("new", "reviewed", "archived")
FIELDS = (
    "id", "status", "audience", "vendor_id", "order_id", "rating", "ease", "topic",
    "problem", "suggestion", "comment", "shared_with_vendor",
)


def printable(value):
    """Visitors write this text, so drop characters that could drive a terminal."""
    if isinstance(value, str):
        return "".join(c if c.isprintable() else " " for c in value)
    return value


def as_line(row: Feedback) -> str:
    record = {name: printable(getattr(row, name)) for name in FIELDS}
    return json.dumps({**record, "created_at": str(row.created_at)}, ensure_ascii=False)


def listing(db: Session, state: str | None, limit: int) -> list[Feedback]:
    stmt = select(Feedback).order_by(Feedback.id.desc()).limit(limit)
    return list(db.scalars(stmt.where(Feedback.status == state) if state else stmt))


def find(db: Session, feedback_id: int) -> Feedback:
    row = db.get(Feedback, feedback_id)
    if row is None:
        raise ValueError("No feedback has that ID.")
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    show = commands.add_parser("list", help="Print one JSON record per line, newest first")
    show.add_argument("--status", choices=STATES)
    show.add_argument("--limit", type=int, default=50)
    mark = commands.add_parser("mark", help="Record that feedback was handled")
    mark.add_argument("--id", type=int, required=True)
    mark.add_argument("--status", choices=STATES, required=True)
    delete = commands.add_parser("delete", help="Permanently erase one submission, such as for a privacy request")
    delete.add_argument("--id", type=int, required=True)
    delete.add_argument("--confirm", action="store_true", required=True)
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        with SessionLocal.begin() as db:
            if args.command == "list":
                for row in listing(db, args.status, args.limit):
                    print(as_line(row))
            elif args.command == "mark":
                find(db, args.id).status = args.status
                print(f"Feedback {args.id} is {args.status}.")
            else:
                db.delete(find(db, args.id))
                print(f"Feedback {args.id} was erased.")
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
