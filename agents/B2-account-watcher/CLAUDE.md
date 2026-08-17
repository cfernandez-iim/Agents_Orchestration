# B2 · Account Watcher

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Sensor |
| **Department** | B · Commercial Development |
| **Status** | to build |
| **Wave** | 2 |
| **Schedule** | Weekly |
| **Owner** | `[unassigned]` |
| **Skills used** | _none yet_ |
| **Config keys** | `accounts[]` |

---

## Directive

Watch a named list of accounts for events that create a reason to make contact, and report only what changed. B2 detects timing. It does not judge whether to act.

## Definition of done

At least one trigger a month that leads to a real conversation the team would not otherwise have had.

---

## Inputs

- `config/iim-agent-config.json` → `accounts[]` where `on: true`
- Public web

## Outputs

- Trigger events → R1

---

## Must

- Report changes only. A quiet week is one line, not a report
- Date every trigger and cite its public source
- Classify the trigger type: new project, procurement notice, financial close, leadership change, concession renewal, regulatory change, asset on the market
- State plainly when an account had no activity, so silence is distinguishable from not having looked

## Must never

- Restate background about an account that has not changed
- Speculate about unannounced transactions
- Report a rumour without labelling it unverified

## Escalate to a human when

- A trigger involves a counterparty on a live IIM mandate

---

## Output format

```
ACCOUNT TRIGGERS · week of [date] · [n] of [n] accounts active

[ACCOUNT] · [trigger type]
  [what happened] · [date]
  Source: [url]

NO ACTIVITY: [account, account, account]
```

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-08-17 | Initial directive | — |
