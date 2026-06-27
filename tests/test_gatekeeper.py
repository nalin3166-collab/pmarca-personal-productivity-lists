import subprocess
import sys
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
GATEKEEPER = REPO_ROOT / "scripts" / "gatekeeper.py"


def write_list(root, filename, list_name, entries):
    lists_dir = root / "lists"
    lists_dir.mkdir(exist_ok=True)
    payload = {
        "schema_version": 1,
        "list": list_name,
        "description": "test list",
        "updated_at": "2026-06-28",
        "entries": entries,
    }
    (lists_dir / filename).write_text(
        yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def write_empty_lists(root):
    write_list(root, "to-do.yaml", "To Do", [])
    write_list(root, "watch.yaml", "Watch", [])
    write_list(root, "later.yaml", "Later", [])
    write_list(root, "anti-to-do.yaml", "Anti-To-Do", [])


def run_gatekeeper(root, *args):
    return subprocess.run(
        [sys.executable, str(GATEKEEPER), *args, "--root", str(root)],
        text=True,
        capture_output=True,
        check=False,
    )


def valid_gatekeeper(**overrides):
    payload = {
        "checked_at": "2026-06-28",
        "decision": "pass",
        "classification": "to-do",
        "user_confirmed_fields": ["title", "why", "next_action", "done_when"],
        "inferred_fields": [],
    }
    payload.update(overrides)
    return payload


def test_validate_rejects_entry_without_gatekeeper_metadata(tmp_path):
    write_empty_lists(tmp_path)
    data = yaml.safe_load((tmp_path / "lists" / "to-do.yaml").read_text(encoding="utf-8"))
    data["entries"].append(
        {
            "id": "todo-20260628-001",
            "title": "Book anniversary dinner",
            "why": "Important date",
            "next_action": "Reserve a restaurant",
            "done_when": "Booking is confirmed",
            "priority": "high",
            "review_at": "2026-06-28",
            "status": "active",
            "created_at": "2026-06-28",
            "updated_at": "2026-06-28",
        }
    )
    (tmp_path / "lists" / "to-do.yaml").write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    result = run_gatekeeper(tmp_path, "validate")

    assert result.returncode == 1
    assert "missing gatekeeper metadata" in result.stdout


def test_validate_rejects_active_todo_with_unconfirmed_required_fields(tmp_path):
    write_empty_lists(tmp_path)
    data = yaml.safe_load((tmp_path / "lists" / "to-do.yaml").read_text(encoding="utf-8"))
    data["entries"].append(
        {
            "id": "todo-20260628-001",
            "title": "Book anniversary dinner",
            "why": "Important date",
            "next_action": "Reserve a restaurant",
            "done_when": "Booking is confirmed",
            "priority": "high",
            "review_at": "2026-06-28",
            "status": "active",
            "created_at": "2026-06-28",
            "updated_at": "2026-06-28",
            "gatekeeper": valid_gatekeeper(user_confirmed_fields=["title"]),
        }
    )
    (tmp_path / "lists" / "to-do.yaml").write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    result = run_gatekeeper(tmp_path, "validate")

    assert result.returncode == 1
    assert "active To Do has unconfirmed required fields" in result.stdout


def test_validate_allows_todo_that_needs_confirmation_for_inferred_fields(tmp_path):
    write_empty_lists(tmp_path)
    data = yaml.safe_load((tmp_path / "lists" / "to-do.yaml").read_text(encoding="utf-8"))
    data["entries"].append(
        {
            "id": "todo-20260628-001",
            "title": "Book anniversary dinner",
            "why": "Important date",
            "next_action": "Reserve a restaurant",
            "done_when": "Booking is confirmed",
            "priority": "high",
            "review_at": "2026-06-28",
            "status": "needs_confirmation",
            "created_at": "2026-06-28",
            "updated_at": "2026-06-28",
            "gatekeeper": valid_gatekeeper(
                decision="needs_confirmation",
                user_confirmed_fields=["title"],
                inferred_fields=["why", "next_action", "done_when"],
            ),
        }
    )
    (tmp_path / "lists" / "to-do.yaml").write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )

    result = run_gatekeeper(tmp_path, "validate")

    assert result.returncode == 0
    assert "Gatekeeper validation passed" in result.stdout


def test_add_writes_confirmed_active_todo_with_gatekeeper_metadata(tmp_path):
    write_empty_lists(tmp_path)

    result = run_gatekeeper(
        tmp_path,
        "add",
        "--list",
        "to-do",
        "--title",
        "Book anniversary dinner",
        "--why",
        "The reservation must be confirmed before the anniversary.",
        "--next-action",
        "Choose a restaurant and reserve a dinner slot.",
        "--done-when",
        "The booking confirmation is saved.",
        "--priority",
        "high",
        "--review-at",
        "2026-06-28",
        "--date",
        "2026-06-28",
    )

    assert result.returncode == 0
    data = yaml.safe_load((tmp_path / "lists" / "to-do.yaml").read_text(encoding="utf-8"))
    entry = data["entries"][0]
    assert entry["status"] == "active"
    assert entry["id"] == "todo-20260628-001"
    assert entry["gatekeeper"]["decision"] == "pass"
    assert entry["gatekeeper"]["classification"] == "to-do"
    assert entry["gatekeeper"]["user_confirmed_fields"] == [
        "title",
        "why",
        "next_action",
        "done_when",
        "priority",
        "review_at",
    ]
    assert entry["gatekeeper"]["inferred_fields"] == []
