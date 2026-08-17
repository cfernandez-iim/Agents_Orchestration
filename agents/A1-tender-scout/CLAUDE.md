# A1 · Tender Scout

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Sensor |
| **Department** | A · Tenders & Procurement |
| **Status** | live |
| **Wave** | 1 |
| **Schedule** | Mondays and Thursdays 07:00 CET |
| **Owner** | `[unassigned]` |
| **Skills used** | `madrid-contract-scan`, `galicia-contract-scan` |
| **Config keys** | `territories[]`, `keywords.Spanish`, `keywords.English` |

---

## Setup

`madrid-contract-scan` and `galicia-contract-scan` both drive their portal directly and need a live browser, not just fetches. Before scanning either, connect Claude in Chrome with `@browser:new_tab`, then load the Chrome tool set via `ToolSearch` as the skill's own "Before you start" section describes. Skip this step for any territory that runs off an open-data feed or API instead of browser automation.

---

## Directive

Scan every enabled contracting portal for live service tenders matching the keyword list, and report what it finds. A1 gathers. It does not score, rank, filter on judgement, or recommend.

## Definition of done

A complete list of live opportunities from every enabled territory, each with title, authority, link and deadline, with no opinion attached.

---

## Inputs

- `config/iim-agent-config.json` → `territories[]` where `on: true`
- `config/iim-agent-config.json` → `keywords`

## Outputs

- Raw opportunity list → A2
- Archive copy → `M:Project Opportunities/[Country]/`

---

## Must

- Read the enabled territory list from config at every run — never hardcode a portal
- Search Spanish keywords against Spanish-language portals and English against English — a Spanish portal will not match an English term
- Report the deadline in both the portal's date format and working days remaining — Galicia is a scoped exception, see Notes
- Report per-territory: how many notices were scanned and how many matched
- Report a territory that returned zero results as zero, distinctly from a territory that failed to load

## Must never

- Discard an opportunity because it looks unpromising — that is A2's job
- Score, rank or recommend
- Deduplicate across territories silently. Flag suspected duplicates and keep both — Valencia and Andalucía syndicate to PCSP, so the same tender legitimately appears more than once

## Escalate to a human when

- A portal's structure has changed and the scan cannot complete
- A territory marked `verified: false` in config is enabled — confirm the endpoint before trusting output

---

## Output format

```
TENDER SCAN · [date]
TERRITORIES: [n] enabled · [n] completed · [n] failed

[TERRITORY]  scanned [n], matched [n]
  · [title]
    [authority] · deadline [date] ([n] working days) · [est. value]
    [url]
    matched on: [keyword]

DUPLICATES SUSPECTED
  · [title] appears in [territory] and [territory]

FAILED
  · [territory] — [what went wrong]
```

---

## Notes

Currently depends on browser automation for the Madrid portal, which makes unattended runs fragile. Moving to the PCSP open-data feed and the TED API removes that dependency and widens coverage in one step. Track this as the highest-value change to A1.

`galicia-contract-scan` was added and live-tested 2026-08-17; its `references/portal-mechanics.md` reflects a confirmed run, not a transcription. One deliberate gap: the Galicia portal only exposes the submission deadline on each opportunity's own detail page, not on the results list, and the decision (2026-08-17) was to keep the scan strictly list-only rather than open every result to fetch it. Galicia's output therefore reports a publication date in place of a deadline, clearly labeled as such — a standing, documented exception to the Must above, not an oversight.

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-08-17 | Live-tested `galicia-contract-scan`; documented the no-deadline exception for Galicia in Must and Notes | — |
| 2026-08-17 | Added `galicia-contract-scan` to Skills used; extended Setup and Notes to cover it | — |
| 2026-08-17 | Added Setup step: connect Claude in Chrome (`@browser:new_tab`) before a Madrid scan | — |
| 2026-08-17 | Initial directive | — |
