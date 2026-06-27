# Personal Productivity Lists

This project maintains four private productivity lists based on the
`pmarca-personal-productivity-lists` skill.

Current local date basis: Asia/Shanghai.

## Lists

- `to-do.yaml`: current user-owned actions with a concrete next action and done condition.
- `watch.yaml`: waiting items where another person, system, or external event controls the next move.
- `later.yaml`: valuable but non-committed ideas, readings, opportunities, and projects.
- `anti-to-do.yaml`: completed work evidence, grouped as concrete results, not future tasks.

## Gatekeeping

Before adding or moving an item:

1. Classify it using this order: already completed, waiting, not committed now, current user-owned action.
2. Reject vague To Do items until they have `next_action`, `done_when`, and a reason they matter now.
3. Put waiting states in Watch, not To Do.
4. Keep Later permissive, but require a review date or activation condition.
5. Add only completed work with concrete results to Anti-To-Do.

## Required Entry Point

Use the Gatekeeper CLI for new list entries instead of editing YAML directly.

```powershell
python scripts/gatekeeper.py add --list to-do --title "..." --why "..." --next-action "..." --done-when "..." --priority medium --review-at YYYY-MM-DD --date YYYY-MM-DD
```

Validate the repository at any time:

```powershell
python scripts/gatekeeper.py validate --root .
```

A repository-local Git `pre-commit` hook runs the same validation as a backstop. Enable it once per clone:

```powershell
git config core.hooksPath .githooks
```

Direct YAML edits are allowed for drafting, but entries without `gatekeeper` metadata or with unconfirmed active To Do fields will be blocked before commit.

For active To Do entries, `why`, `next_action`, and `done_when` must be user-confirmed. Assistant-inferred versions of those fields must stay in `status: needs_confirmation` until confirmed.

Private task contents stay in this workspace. The public skill repository should contain only generic rules,
templates, and workflow improvements.
