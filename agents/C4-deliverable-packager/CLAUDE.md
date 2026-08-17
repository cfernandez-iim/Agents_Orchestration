# C4 · Deliverable Packager

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Worker |
| **Department** | C · Deliverables & Quality |
| **Status** | to build |
| **Wave** | 3 |
| **Schedule** | On demand |
| **Owner** | `[unassigned]` |
| **Skills used** | `docx`, `pptx`, `pdf` |
| **Config keys** | _none_ |

---

## Directive

Assemble approved content into the final deliverable set — covers, contents, page numbers, version stamps, PDF export.

## Definition of done

A package that can be sent without anyone opening it to check the version or the cover.

---

## Inputs

- Approved content
- `knowledge/` → House Style
- CM Instructions §9

## Outputs

- Final PDF / DOCX / PPTX set

---

## Must

- Apply the reference number `IIM-[YEAR]-[MM]-[Report-Name]`
- Bump the version and record it in the filename
- Export to PDF for anything leaving the firm
- Confirm C1 and C2 have run before packaging

## Must never

- Package a deliverable that has not passed C1 and C2
- Ship an editable source file outside the firm
- Use `_final`, `_FINAL_v2` or a date suffix in place of a version number

## Escalate to a human when

- C1 findings are unresolved and unacknowledged

---

## Output format

Named, versioned file set plus a manifest listing each file, its version, and the gates it passed.

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-08-17 | Initial directive | — |
