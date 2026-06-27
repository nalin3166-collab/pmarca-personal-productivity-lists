# Gatekeeper v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a repository-local Gatekeeper that must run for list additions and blocks unchecked changes before commit.

**Architecture:** `scripts/gatekeeper.py` owns validation, Gatekeeper classification, and CLI-based entry creation. `tests/test_gatekeeper.py` verifies the public CLI behavior. `.git/hooks/pre-commit` runs validation as the final repository-local backstop.

**Tech Stack:** Python 3.12, PyYAML 6.0.3, pytest, Git hooks.

---

### Task 1: Gatekeeper Tests

**Files:**
- Create: `tests/test_gatekeeper.py`

- [ ] Write tests for validator rejection when an entry lacks `gatekeeper` metadata.
- [ ] Write tests for To Do rejection when required user-confirmed fields are missing.
- [ ] Write tests for `needs_confirmation` To Do entries that contain inferred fields.
- [ ] Write tests for CLI add behavior that writes a fully confirmed active To Do entry.
- [ ] Run `python -m pytest tests/test_gatekeeper.py -q` and confirm tests fail because `scripts/gatekeeper.py` does not exist yet.

### Task 2: Gatekeeper CLI and Validator

**Files:**
- Create: `scripts/gatekeeper.py`

- [ ] Implement `validate --root <path>`.
- [ ] Implement `add --root <path> --list to-do --title ... --why ... --next-action ... --done-when ...`.
- [ ] Implement Gatekeeper metadata generation.
- [ ] Implement list-specific validation for To Do, Watch, Later, and Anti-To-Do.
- [ ] Run `python -m pytest tests/test_gatekeeper.py -q` and confirm tests pass.

### Task 3: Apply Metadata to Current Entries

**Files:**
- Modify: `lists/to-do.yaml`

- [ ] Mark the three June 28 entries as `status: needs_confirmation`.
- [ ] Add Gatekeeper metadata showing `title` as user-confirmed and `why`, `next_action`, and `done_when` as inferred.
- [ ] Run `python scripts/gatekeeper.py validate --root .` and confirm validation passes.

### Task 4: Hook and Documentation

**Files:**
- Create: `.git/hooks/pre-commit`
- Modify: `lists/README.md`

- [ ] Add a local pre-commit hook that runs `python scripts/gatekeeper.py validate --root .`.
- [ ] Document the CLI entry point, validation rule, and confirmation policy.
- [ ] Run the hook directly with `.git/hooks/pre-commit`.

### Task 5: Final Verification

- [ ] Run `python -m pytest tests/test_gatekeeper.py -q`.
- [ ] Run `python scripts/gatekeeper.py validate --root .`.
- [ ] Run `.git/hooks/pre-commit`.
- [ ] Check `git status --short`.

