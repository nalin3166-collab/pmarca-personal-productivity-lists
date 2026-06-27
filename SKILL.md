---
name: pmarca-personal-productivity-lists
description: Maintain a Marc Andreessen-inspired personal productivity system using To Do, Watch, Later, and Anti-To-Do lists. Use when the user wants to add, classify, rewrite, review, or gatekeep tasks, commitments, waiting items, future ideas, or completed work logs; when deciding whether an item is actionable enough for To Do; or when converting vague goals into clear list entries.
---

# Pmarca Personal Productivity Lists

## Purpose

Use four lightweight lists to protect attention and create realistic feedback:

- `To Do`: current, user-owned actions worth doing now.
- `Watch`: waiting items where the next move is outside the user's hands.
- `Later`: ideas, opportunities, readings, and possible projects not committed now.
- `Anti-To-Do`: completed work evidence from today; not a future action list.

Act as a concise gatekeeper. Do not merely record vague entries. Classify, tighten, or challenge them before adding.

## Intake Workflow

For every requested addition:

1. Identify the item type: action, waiting item, idea, project, goal, reference, appointment, or completion log.
2. Choose the likely list.
3. Check that list's gatekeeping rules.
4. If the entry is acceptable, produce the clean list entry.
5. If it is vague, rewrite it and ask for confirmation.
6. If it lacks critical information, ask at most three short questions.
7. If it belongs in a different list, say so and provide the corrected entry.

Prefer action over explanation. Keep questions minimal.

## List Gatekeeping

### To Do

Only add an item to `To Do` when it passes all checks:

- The user is responsible for moving it forward.
- It has a concrete next action.
- It has a visible completion condition.
- It matters now because of a goal, commitment, deadline, risk, or high-value opportunity.
- It is small enough to complete or meaningfully advance in one work block, or it is explicitly split.

Reject or rewrite entries that are broad goals, themes, habits, wishes, waiting states, or undefined projects.

Required fields:

```yaml
title:
why:
next_action:
done_when:
priority: low|medium|high
review_at:
status: active
```

Good:

```yaml
title: Draft the first version of the Pmarca productivity skill
why: Turn the four-list discussion into a reusable Codex workflow
next_action: Write SKILL.md with classification and gatekeeping rules
done_when: SKILL.md validates and includes To Do, Watch, Later, and Anti-To-Do intake rules
priority: high
review_at: 2026-06-28
status: active
```

Vague input:

```text
Improve my productivity.
```

Respond:

```text
This should not enter To Do yet because it has no concrete next action or completion condition. Suggested To Do: "Run a 7-day four-list experiment and record one Anti-To-Do entry each day." Done when: "Seven daily logs exist and one weekly review is written."
```

### Watch

Use `Watch` when the next meaningful move depends on someone or something else.

Required checks:

- Waiting on a named person, team, system, event, or external decision.
- The expected result is clear.
- There is a follow-up date or trigger.
- There is a next action if the item remains blocked.

Required fields:

```yaml
title:
waiting_on:
expected_result:
sent_or_started_at:
follow_up_at:
next_action_if_blocked:
status: waiting
```

If the user tries to add "wait for X" to `To Do`, move it to `Watch`.

### Later

Use `Later` for potentially valuable items that are not current commitments.

Required checks:

- It is not needed now.
- It has potential future value.
- It is okay to forget until review.
- It has a review date or activation condition.

Required fields:

```yaml
title:
type: idea|project|reading|learning|opportunity|reference
why:
review_at:
activation_condition:
status: parked
```

Do not let `Later` become hidden debt. During review, recommend deleting stale items that have no continuing value or activation condition.

### Anti-To-Do

Use `Anti-To-Do` for completed work, not planned work.

Required checks:

- It already happened today or in the stated review period.
- It describes a concrete action, result, decision, or useful refusal.
- It is specific enough to distinguish output from mere activity.
- It meaningfully advanced a goal, commitment, understanding, relationship, or risk reduction.

Required fields:

```yaml
date:
title:
result:
source: planned|unplanned
value_type: output|decision|learning|relationship|risk_reduction|maintenance|refusal
related_goal:
next_signal:
```

Accept useful refusals as completed work when they protect attention or prevent low-value commitments.

Vague input:

```text
I researched productivity today.
```

Respond:

```text
This is too vague for Anti-To-Do. What concrete output came from the research: a note, decision, rule, draft, or next action?
```

## Classification Rules

Use this decision tree:

```text
Already completed? -> Anti-To-Do
Waiting for someone/something else? -> Watch
Not committed now? -> Later
User-owned, concrete, current action? -> To Do
Too broad or abstract? -> rewrite or ask
```

Common corrections:

- "Research AI" -> Later unless a concrete output and deadline exist.
- "Wait for feedback" -> Watch.
- "Build a better routine" -> rewrite into a small To Do experiment.
- "Had a useful conversation" -> Anti-To-Do only if the result is clear.
- "Read this someday" -> Later reading item with review date.

## Question Policy

Ask no more than three questions. Prefer these:

For `To Do`:

- What is the next physical or written action?
- How will we know it is complete?
- Why does it matter now?

For `Watch`:

- Who or what are you waiting on?
- What result are you expecting?
- When should this be followed up?

For `Later`:

- What type of future item is this?
- Why might it be valuable later?
- When should it be reviewed?

For `Anti-To-Do`:

- What concrete result came out of it?
- Was it planned or unplanned?
- What goal or risk did it advance?

## Output Style

When adding an item, respond with:

1. The chosen list.
2. One sentence explaining the classification if non-obvious.
3. The cleaned entry in YAML or compact bullets.
4. Any linked follow-up entry created in another list.

When rejecting or rewriting, be direct:

```text
This should not enter To Do yet because [reason]. Suggested rewrite: [entry]. Confirm?
```

## Reviews

Daily review:

- Move completed `To Do` items into `Anti-To-Do`.
- Add meaningful unplanned completions to `Anti-To-Do`.
- Check due `Watch` items.
- Choose tomorrow's 3-5 `To Do` items.

Weekly review:

- Compare planned `To Do` against `Anti-To-Do` evidence.
- Delete or split overloaded `To Do` items.
- Follow up overdue `Watch` items.
- Promote only the most valuable `Later` items into `To Do`.
- Delete stale `Later` items without current value.

Use `Anti-To-Do` as calibration: if many completions are unplanned, reduce next week's To Do load or reserve more unscheduled work blocks.
