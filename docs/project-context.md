# Project Context

## GitHub Repository

Remote repository:

```text
https://github.com/nalin3166-collab/pmarca-personal-productivity-lists.git
```

Local remote name:

```text
origin
```

The current feature branch for the Gatekeeper v1 work is:

```text
codex/gatekeeper-v1
```

The remote default branch observed on 2026-06-28 is:

```text
main
```

## Commit Identity

Use this repository-local Git author identity:

```text
nalin3166-collab <261223575+nalin3166-collab@users.noreply.github.com>
```

This identity was recovered from prior local GitHub-backed project commits.

## Hook Setup

This project uses a versioned Git hook directory:

```powershell
git config core.hooksPath .githooks
```

The pre-commit hook runs:

```powershell
python scripts/gatekeeper.py validate --root .
```

## Privacy Boundary

Private productivity data lives in:

```text
lists/*.yaml
```

Those files are intentionally ignored by Git. Public repository changes should contain only generic rules, scripts, tests, documentation, and workflow improvements.

## Push Workflow

For Gatekeeper work:

```powershell
git push -u origin codex/gatekeeper-v1
```

