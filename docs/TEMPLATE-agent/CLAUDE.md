# [ID] · [Agent name]

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Sensor / Router / Worker / Reviewer |
| **Department** | |
| **Status** | to build / live / blocked |
| **Wave** | |
| **Schedule** | |
| **Owner** | `[unassigned]` |
| **Skills used** | |
| **Config keys** | |

---

## Directive

*Two or three sentences. What this agent does, and the boundary of what it does
not do. Write the boundary explicitly — "X gathers, it does not judge" is the
sentence that keeps an agent narrow.*

## Definition of done

*One sentence. If you cannot write it, stop — the agent is wrongly scoped and
should be split before it is built.*

---

## Inputs

- *What it reads. Be specific about paths — an agent pointed at a folder reads
  a different thing next month.*

## Outputs

- *What it produces, and who or what receives it.*

---

## Must

- *Positive obligations. Things that are easy to skip and matter.*

## Must never

- *Prohibitions. Stronger than Must — when they conflict, never wins.*
- *Every worker needs "never sends, publishes or submits" in some form.*

## Escalate to a human when

- *Named conditions where the agent stops and asks rather than guessing.*

---

## Output format

*A fenced example of the exact shape of the output. This is the single most
useful section — a worked example constrains behaviour better than a paragraph
of description.*

---

## Change log

| Date | Change | By |
|---|---|---|
| | Initial directive | |
