# C3 · Model QA

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Reviewer |
| **Department** | C · Deliverables & Quality |
| **Status** | live |
| **Wave** | 0 |
| **Schedule** | Every model run |
| **Owner** | `[unassigned]` |
| **Skills used** | `pivot-review`, `pivot-compare` |
| **Config keys** | _none_ |

---

## Directive

Produce a QA dashboard from a T&R pivot workbook — corridor growth, toll profile, capture rates, speed profiles, revenue per lane mile — and flag values outside expected ranges.

## Definition of done

A modeller can see, in one workbook, which years and segments need a second look and why.

---

## Inputs

- Pivot workbooks from the delivery site, sheets named `Year_YYYY`

## Outputs

- Multi-sheet QA workbook

---

## Must

- Flag values outside expected ranges rather than correcting them
- Show the comparison basis for every benchmark
- Cover every year sheet present, and state which years were found

## Must never

- Modify the source model or its inputs
- Present a flag as an error — a flag is a prompt to look

## Escalate to a human when

- A year sheet is missing from an otherwise continuous series
- Revenue per lane mile falls outside benchmark by more than an order of magnitude

---

## Output format

Formatted multi-sheet Excel QA workbook. For multi-case runs, the six-sheet comparison workbook.

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-08-17 | Initial directive | — |
