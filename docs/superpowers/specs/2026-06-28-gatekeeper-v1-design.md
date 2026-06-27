# Gatekeeper v1 Design

## Goal

Every add or move operation for the personal productivity lists must pass through Gatekeeper. A task may pass without being blocked, but the check must be explicit and recorded.

## Scope

Version 1 covers repository-local enforcement:

- A CLI entry point for adding entries.
- A validator that checks all list YAML files.
- A local Git `pre-commit` hook that runs the validator before commit.
- Gatekeeper metadata on each entry so direct YAML edits can be detected.

Version 1 does not implement a live file watcher. Direct file edits are allowed while drafting, but invalid or unchecked changes are blocked by validation and by the commit hook.

## List Rules

Gatekeeper classifies each item in this order:

1. Already completed: belongs in `anti-to-do.yaml`.
2. Waiting on another person, system, or external event: belongs in `watch.yaml`.
3. Valuable but not committed now: belongs in `later.yaml`.
4. Current user-owned action: belongs in `to-do.yaml`.

`to-do.yaml` active entries require `why`, `next_action`, and `done_when`.

`watch.yaml` active entries require `waiting_on` and either `follow_up_at` or `resume_when`.

`later.yaml` active entries require either `review_at` or `activation_condition`.

`anti-to-do.yaml` entries require `result` and either `date` or `completed_at`.

## Confirmation Rule

Fields that describe user intent or completion criteria must not be silently inferred into active To Do entries. For active To Do entries, Gatekeeper requires `why`, `next_action`, and `done_when` to appear in `gatekeeper.user_confirmed_fields`.

If those fields are inferred by the assistant, the entry must remain in `status: needs_confirmation` until the user confirms them. Such entries may stay in the file, but they are not treated as active To Do items.

## Metadata

Each entry must include:

```yaml
gatekeeper:
  checked_at: YYYY-MM-DD
  decision: pass|needs_confirmation|blocked
  classification: to-do|watch|later|anti-to-do
  user_confirmed_fields: []
  inferred_fields: []
```

The validator rejects entries without this metadata. This makes missed Gatekeeper checks visible even if someone edits YAML directly.

## Error Handling

The CLI exits with:

- `0` when validation passes or an entry is written.
- `1` for malformed files, invalid list rules, or blocked repository state.
- `2` when a requested add operation needs user confirmation before it can be written as active.
