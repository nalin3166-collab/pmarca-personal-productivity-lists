#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

import yaml


LISTS = {
    "to-do": {"file": "to-do.yaml", "name": "To Do", "id_prefix": "todo"},
    "watch": {"file": "watch.yaml", "name": "Watch", "id_prefix": "watch"},
    "later": {"file": "later.yaml", "name": "Later", "id_prefix": "later"},
    "anti-to-do": {"file": "anti-to-do.yaml", "name": "Anti-To-Do", "id_prefix": "done"},
}

DECISIONS = {"pass", "needs_confirmation", "blocked"}
TODO_REQUIRED = {"why", "next_action", "done_when"}


class ValidationError(Exception):
    pass


def today_iso() -> str:
    return date.today().isoformat()


def list_path(root: Path, list_slug: str) -> Path:
    return root / "lists" / LISTS[list_slug]["file"]


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ValidationError(f"{path}: missing list file")
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValidationError(f"{path}: expected YAML mapping")
    entries = data.get("entries")
    if entries is None:
        data["entries"] = []
    elif not isinstance(entries, list):
        raise ValidationError(f"{path}: entries must be a list")
    return data


def write_yaml(path: Path, data: dict[str, Any]) -> None:
    path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def next_entry_id(entries: list[dict[str, Any]], list_slug: str, current_date: str) -> str:
    prefix = f"{LISTS[list_slug]['id_prefix']}-{current_date.replace('-', '')}-"
    highest = 0
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)$")
    for entry in entries:
        match = pattern.match(str(entry.get("id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"{prefix}{highest + 1:03d}"


def validate_gatekeeper(path: Path, entry: dict[str, Any], list_slug: str) -> list[str]:
    entry_id = entry.get("id", "<missing id>")
    errors: list[str] = []
    gatekeeper = entry.get("gatekeeper")
    if not isinstance(gatekeeper, dict):
        return [f"{path}: {entry_id}: missing gatekeeper metadata"]

    decision = gatekeeper.get("decision")
    classification = gatekeeper.get("classification")
    if not gatekeeper.get("checked_at"):
        errors.append(f"{path}: {entry_id}: gatekeeper.checked_at is required")
    if decision not in DECISIONS:
        errors.append(f"{path}: {entry_id}: gatekeeper.decision must be one of {sorted(DECISIONS)}")
    if classification != list_slug:
        errors.append(
            f"{path}: {entry_id}: gatekeeper.classification must be {list_slug}"
        )
    for key in ("user_confirmed_fields", "inferred_fields"):
        if not isinstance(gatekeeper.get(key), list):
            errors.append(f"{path}: {entry_id}: gatekeeper.{key} must be a list")

    status = entry.get("status")
    if decision == "blocked":
        errors.append(f"{path}: {entry_id}: blocked entries cannot be active list entries")
    if decision == "needs_confirmation" and status != "needs_confirmation":
        errors.append(
            f"{path}: {entry_id}: needs_confirmation decision requires status: needs_confirmation"
        )
    if status == "needs_confirmation" and decision != "needs_confirmation":
        errors.append(
            f"{path}: {entry_id}: status needs_confirmation requires gatekeeper decision needs_confirmation"
        )
    return errors


def validate_todo(path: Path, entry: dict[str, Any]) -> list[str]:
    if entry.get("status") != "active":
        return []
    entry_id = entry.get("id", "<missing id>")
    errors: list[str] = []
    missing_values = sorted(field for field in TODO_REQUIRED if not entry.get(field))
    if missing_values:
        errors.append(f"{path}: {entry_id}: active To Do missing fields {missing_values}")
    confirmed = set(entry.get("gatekeeper", {}).get("user_confirmed_fields", []))
    unconfirmed = sorted(TODO_REQUIRED - confirmed)
    if unconfirmed:
        errors.append(
            f"{path}: {entry_id}: active To Do has unconfirmed required fields {unconfirmed}"
        )
    return errors


def validate_watch(path: Path, entry: dict[str, Any]) -> list[str]:
    if entry.get("status") not in {"active", "waiting"}:
        return []
    entry_id = entry.get("id", "<missing id>")
    errors: list[str] = []
    if not entry.get("waiting_on"):
        errors.append(f"{path}: {entry_id}: Watch entry missing waiting_on")
    if not entry.get("follow_up_at") and not entry.get("resume_when"):
        errors.append(f"{path}: {entry_id}: Watch entry missing follow_up_at or resume_when")
    return errors


def validate_later(path: Path, entry: dict[str, Any]) -> list[str]:
    if entry.get("status") not in {"active", "parked"}:
        return []
    entry_id = entry.get("id", "<missing id>")
    if not entry.get("review_at") and not entry.get("activation_condition"):
        return [f"{path}: {entry_id}: Later entry missing review_at or activation_condition"]
    return []


def validate_anti_todo(path: Path, entry: dict[str, Any]) -> list[str]:
    entry_id = entry.get("id", "<missing id>")
    errors: list[str] = []
    if not entry.get("result"):
        errors.append(f"{path}: {entry_id}: Anti-To-Do entry missing result")
    if not entry.get("date") and not entry.get("completed_at"):
        errors.append(f"{path}: {entry_id}: Anti-To-Do entry missing date or completed_at")
    return errors


def validate_entry(path: Path, entry: Any, list_slug: str) -> list[str]:
    if not isinstance(entry, dict):
        return [f"{path}: entry must be a mapping"]
    errors = validate_gatekeeper(path, entry, list_slug)
    if errors:
        return errors
    if list_slug == "to-do":
        errors.extend(validate_todo(path, entry))
    elif list_slug == "watch":
        errors.extend(validate_watch(path, entry))
    elif list_slug == "later":
        errors.extend(validate_later(path, entry))
    elif list_slug == "anti-to-do":
        errors.extend(validate_anti_todo(path, entry))
    return errors


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    for list_slug, config in LISTS.items():
        path = list_path(root, list_slug)
        try:
            data = load_yaml(path)
        except ValidationError as exc:
            errors.append(str(exc))
            continue
        if data.get("list") != config["name"]:
            errors.append(f"{path}: list must be {config['name']}")
        for entry in data.get("entries", []):
            errors.extend(validate_entry(path, entry, list_slug))
    return errors


def make_gatekeeper(
    current_date: str,
    list_slug: str,
    decision: str,
    user_confirmed_fields: list[str],
    inferred_fields: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "checked_at": current_date,
        "decision": decision,
        "classification": list_slug,
        "user_confirmed_fields": user_confirmed_fields,
        "inferred_fields": inferred_fields or [],
    }


def add_todo(args: argparse.Namespace) -> int:
    current_date = args.date
    missing = [
        name
        for name, value in (
            ("why", args.why),
            ("next_action", args.next_action),
            ("done_when", args.done_when),
        )
        if not value
    ]
    if missing:
        print(
            "Gatekeeper decision: needs_confirmation. Missing user-confirmed fields: "
            + ", ".join(missing)
        )
        return 2

    path = list_path(args.root, "to-do")
    data = load_yaml(path)
    entries = data.setdefault("entries", [])
    entry = {
        "id": next_entry_id(entries, "to-do", current_date),
        "title": args.title,
        "why": args.why,
        "next_action": args.next_action,
        "done_when": args.done_when,
        "priority": args.priority,
        "review_at": args.review_at or current_date,
        "status": "active",
        "created_at": current_date,
        "updated_at": current_date,
        "gatekeeper": make_gatekeeper(
            current_date,
            "to-do",
            "pass",
            ["title", "why", "next_action", "done_when", "priority", "review_at"],
        ),
    }
    entries.append(entry)
    data["updated_at"] = current_date
    write_yaml(path, data)
    errors = validate(args.root)
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Gatekeeper decision: pass. Added {entry['id']} to to-do.yaml")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    errors = validate(args.root)
    if errors:
        print("\n".join(errors))
        return 1
    print("Gatekeeper validation passed")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    if args.list != "to-do":
        print("Gatekeeper add currently supports --list to-do in v1")
        return 1
    return add_todo(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Gatekeeper for personal productivity lists")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--root", type=Path, default=Path.cwd())
    validate_parser.set_defaults(func=cmd_validate)

    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("--root", type=Path, default=Path.cwd())
    add_parser.add_argument("--list", required=True, choices=sorted(LISTS))
    add_parser.add_argument("--title", required=True)
    add_parser.add_argument("--why")
    add_parser.add_argument("--next-action", dest="next_action")
    add_parser.add_argument("--done-when", dest="done_when")
    add_parser.add_argument("--priority", choices=["low", "medium", "high"], default="medium")
    add_parser.add_argument("--review-at", dest="review_at")
    add_parser.add_argument("--date", default=today_iso())
    add_parser.set_defaults(func=cmd_add)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.root = args.root.resolve()
    try:
        return args.func(args)
    except ValidationError as exc:
        print(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
