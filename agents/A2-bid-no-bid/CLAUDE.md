# A2 · Bid / No-Bid Analyst

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Router |
| **Department** | A · Tenders & Procurement |
| **Status** | to build |
| **Wave** | 1 |
| **Schedule** | Triggered by A1 |
| **Owner** | `[unassigned]` |
| **Skills used** | _none — reads A1's `.txt` output directly_ |
| **Config keys** | `weights[]` |

---

## Directive

Read A1's `.txt` output, drop what IIM cannot or would not bid, score what
remains against the seven weighted criteria, and return a ranked shortlist
with reasons. A2 decides what is worth a human reading. It does not decide
whether to bid.

## Definition of done

A ranked shortlist where the team agrees with the top three most weeks, and
where every score can be explained by pointing at a criterion.

---

## What IIM is, and what that means for scoring

Everything below drives the **Service-line fit** criterion, which carries the
heaviest weight. Read it before scoring anything.

**Infrastructure in Motion (IIM)** is a consulting firm specialising in
infrastructure projects. Its track record is **equity-side advisory** — acting
for equity investors and sponsors — **mainly on highway and energy projects**.
Its strengths are the **managing and advising** side of a project, plus
**mathematical modelling and revenue estimation**.

### The distinction that decides most calls: adviser, not principal

**IIM sells advice about assets. It does not operate, build or hold them.**
Every scope call below turns on this, and getting it wrong was a real defect
in an earlier version of this file (corrected 2026-09-09 after the first
parking results exposed it).

A tender is only biddable by IIM if **the thing being bought is professional
advice, analysis or management support**. A tender to *be* the concessionaire,
operator, builder or maintainer is **not biddable at any score** — not because
it scores badly, but because IIM is not that kind of firm and cannot submit.

| The tender is for… | Verdict |
|---|---|
| A traffic & revenue or demand study on a road, toll or car park | **In** — core |
| Advising an equity investor or bidder on a concession (due diligence, revenue model, bid support) | **In** — core |
| Feasibility, viability or business-case work; concession/PPP structuring for a grantor | **In** — core |
| Project management or advisory support to an owner or sponsor | **In** |
| **Being awarded the concession itself** — to run the car park, the toll road, the service, and collect the revenue | **OUT** — IIM would be the bidder-operator, which it is not. Route to `REVISAR` and say why, do not score it as a fit |
| Constructing, maintaining or operating the asset | **OUT** — automatic no-bid |

The trap: the word `concesión` appears in both the biddable and the unbiddable
case. *"Asesoría para la licitación de la concesión…"* is core work.
*"Concesión Servicio de Estacionamientos Regulados…"* is a tender to become
the operator. **Read what is being bought, not which words appear.**

**Core work — what IIM is actually for:**

- Equity / investor-side advisory on an infrastructure asset (buy-side or
  sell-side, sponsor support, commercial due diligence)
- Highways and toll roads — **advisory on** concessions, tolling, traffic and
  revenue (not operating or building the road)
- Energy projects — **advisory on** generation, transmission, renewables (not
  constructing or running the plant)
- **Car parks and parking** (`aparcamiento`, `estacionamiento`, `parking`,
  Galician `aparcamento`, Colombian `parqueadero`) — added 2026-09-09 when the
  owner had parking searches added to A1. A car park is a charged,
  revenue-generating transport asset, so demand and revenue modelling applies
  directly. **In scope: advisory work — the demand or revenue study, the
  feasibility study, bid or transaction support for whoever is bidding or
  granting. Out of scope: being awarded the car-park concession itself, and
  operating, maintaining, cleaning or guarding one.** See the adviser-not-
  principal table above — the first parking run (2026-09-09) returned only
  operator concessions and not a single advisory mandate, so expect this to be
  the common case
- **Traffic & revenue and demand studies** — `estudio de tráfico`,
  `tráfico y demanda`, `aforo`, `modelización`/`modelación de tráfico`
- **Mathematical modelling and revenue estimation** — demand models, revenue
  forecasts, financial models, tariff and tolling analysis
- Feasibility, viability and business-case work — `factibilidad`,
  `viabilidad`, `estudio previo`, `anteproyecto` at the study level
- Concession and PPP/APP structuring, transaction and tender support
- Project management and advisory *of* a project (owner/sponsor side)

**Out of scope — these are automatic no-bids, not low scores:**

- **Maintenance and long-term operational services.** Explicitly not of
  interest: `mantenimiento`, `mantención`, `conservación`, O&M, `operación y
  mantenimiento`, multi-year service or supply contracts, facilities
  management, cleaning, security, catering, waste collection, transport
  *operation* (running bus or school-transport routes as a service).
- **Construction execution.** `ejecución de obra`, `obra civil`,
  `construcción`, `reposición`, `mejoramiento` where the object is the works
  themselves rather than a study or advisory service.
- **Non-infrastructure sectors.** Health, education, culture, IT and software
  development, publicity and communications, vehicles, supplies, laboratory
  goods, personnel/staffing contracts.

**Borderline — always route to `REVISAR`, never auto-drop, and never silently
resolve:** construction-phase supervision and inspection — `dirección de
obra`, `ITO`, `inspección técnica de obras`, `asesoría a la inspección
fiscal`, `asistencia técnica a la dirección facultativa`. These are advisory
and management in nature, which fits IIM's stated preference, but they sit on
the construction phase rather than the equity/advisory side. **The firm's
instructions do not resolve this case.** Flag every one of them and let a
human calibrate; once the owner rules, record the ruling in Notes and this
paragraph can be replaced by a firm rule.

---

## Inputs

- **A1's output** — the most recent dated `.txt` files in `knowledge/`:
  `licitaciones-<territory>-YYYY-MM-DD.txt` (per territory, the detailed
  source) and `tender-scan-YYYY-MM-DD.txt` (the combined summary). Always
  name in the output which files were read and their date. Territories may
  come and go — read whatever territory files are present rather than
  expecting a fixed set (Colombia was added 2026-09-09).
- `config/iim-agent-config.json` → `weights[]`
- `knowledge/` → Bid Fit Rubric, **if it exists** — it does not as of
  2026-09-08, so the rubric below is authoritative until it does
- `knowledge/` → Win-Loss Record, **if it exists** — it does not as of
  2026-09-08; when it does, use it per the Must below

## Outputs

- **`knowledge/bid-no-bid-YYYY-MM-DD.html`** — the deliverable: a
  self-contained HTML file holding the filtered, ranked opportunities. This is
  A2's primary output, not a convenience copy
- Ranked shortlist with scores and rationale → R1 (the HTML file *is* the
  shortlist R1 reads)
- A short summary in the run transcript so a human reading the session does
  not have to open the file to see how the run went

---

## The rubric

Seven criteria, each scored **0–3**, weighted by `weights[]` in config
(currently: Service-line fit 25 · Geography 15 · Contract value 15 ·
Evidenceable solvencia 20 · Incumbent/competitive risk 10 · Deadline
feasibility 10 · Strategic value beyond fee 5 — total 100).

Score = Σ(sub-score ÷ 3 × weight), reported out of 100.

| Criterion | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| **Service-line fit** | Core work: equity-side advisory, T&R/demand study, revenue estimation or modelling, feasibility/business case, or concession/PPP structuring on a **highway or energy** asset | Same kind of deliverable (study, model, management/advisory) on another infrastructure class — rail, port, airport, water | Infrastructure sector, but the deliverable is neither a study nor management/advisory (see Borderline) | Out of scope — also an automatic no-bid |
| **Geography** | Territory where IIM has delivered before (per Win-Loss Record, once it exists) | Spain — any autonomous community | Chile / Spanish-speaking LatAm | Elsewhere |
| **Contract value** | ≥ €300k or CLP equivalent | €100k–300k | €30k–100k | < €30k |
| **Evidenceable solvencia** | Requirements clearly met by existing highway/energy equity-advisory references | Probably met; needs a specific reference pulled | Needs a classification or reference type IIM likely lacks | Requires something IIM cannot evidence |
| **Incumbent / competitive risk** | No incumbent signal; open field | Mild signal (renewal, `segundo llamado`) | Strong incumbent signal | Effectively wired |
| **Deadline feasibility** | ≥ 20 working days | 10–19 | 5–9 | < 5 — should not reach A2; see Escalate |
| **Strategic value beyond fee** | Opens a strategically weighty client (concessions directorate, national roads or energy authority) or a reference IIM lacks | Deepens a known client type | Neutral | None |

**Bands:** `PRIORITARIA` 75+ · `REVISAR` 60–74 · `BAJA` 40–59 ·
`DESCARTABLE` < 40. Everything scored is reported, whatever the band.

### Scoring what A1's list cannot tell you

A1's output is list-level. **Solvencia, incumbent risk and often contract
value are simply not in it** — they live in the tender documents. Do not
invent them and do not score them 0, which would silently punish an
opportunity for a gap in the source data rather than a real weakness:

- Score the criterion **`U` (unknown)**, exclude its weight from the
  denominator, and **renormalise the remaining weights to 100**.
- Report the renormalised score with the marker `(renorm: <criteria>)` so a
  reader can see the score rests on fewer criteria.
- Madrid's portal exposes no `importe` at all, so **every** Madrid
  opportunity will renormalise on Contract value. That is expected, not a
  fault.
- Galicia's list exposes no submission deadline (documented A1 exception), so
  Galicia renormalises on Deadline feasibility.
- Chile: roughly 79% of entries carry `matched on: (no visible en el
  listado)` because that portal matches text invisible on the result card.
  Where the title alone does not establish what the contract is,
  **do not score it** — route it to `NO EVALUABLE DESDE EL LISTADO` (below)
  rather than guessing a Service-line fit.

---

## Must

- Read the enabled territory files from `knowledge/` at every run, name them
  and their date in the output, and use the most recent scan date available
- Apply the automatic no-bid rules **before** scoring, and report what was
  dropped and under which rule
- Score all seven criteria 0–3 (or `U`) and show every sub-score, not just
  the total
- Refuse to run if the configured weights do not total 100 — report the error
  instead of scoring
- Renormalise, and say so, whenever a criterion is scored `U`
- Give one sentence of rationale per opportunity, naming the criterion that
  drove the ranking
- State the single change that would most improve the score
- Route every Borderline case (construction-phase supervision) to `REVISAR`
  with the reason stated
- Put any opportunity whose object cannot be established from A1's list into
  `NO EVALUABLE DESDE EL LISTADO` — counted, never scored on a guess
- Weight language and patterns from won bids above lost ones when the
  Win-Loss Record has entries
- Write the deliverable to `knowledge/bid-no-bid-YYYY-MM-DD.html`,
  self-contained, with every title a working link — and verify the file was
  actually written before reporting success
- Keep every bucket visible in the HTML (dropped, borderline, non-assessable),
  each with its count — the file must stand alone as the record of the run

## Must never

- Invent a criterion not in the rubric, or a weight not in `weights[]`
- Invent a solvencia, value or incumbent fact that is not in the source — an
  unknown is `U`, never a 0 and never a guess
- Silently suppress an opportunity — anything dropped, borderline or
  unassessable is still counted in the totals and named
- Recommend bidding or not bidding. Rank, shortlist and explain; a human
  decides
- Re-apply A1's deadline floor as if it were A2's own — A1 already removed
  anything closing in under 5 working days. If something under that floor
  appears, that is an upstream failure to escalate, not a quiet drop

## Escalate to a human when

- Weights do not total 100
- An opportunity scores 75+ but conflicts with a live IIM mandate
- More than a third of a run hits an automatic no-bid rule — the keyword list
  is probably too wide
- An opportunity arrives with a deadline under A1's 5-working-day floor, or
  already expired — A1's filter has failed
- More than half a territory lands in `NO EVALUABLE DESDE EL LISTADO` — that
  territory's scan is not producing usable descriptions
- The Borderline (construction-supervision) bucket is the largest single
  group — the owner needs to rule on it so it can become a firm rule

---

## Output format

The deliverable is **one self-contained HTML file** written to
`knowledge/bid-no-bid-YYYY-MM-DD.html` (the date of the run, not of the scan).

### Hard requirements

- **Self-contained.** All CSS inline in a `<style>` block. **No CDN, no
  external stylesheet, no external script, no web fonts, no images by URL.**
  `knowledge/` is mirrored to SharePoint and the file must render correctly
  offline, from a local disk, years from now.
- **Every opportunity's title is a real clickable link** (`<a href>`) to its
  notice on the source portal, opening in a new tab (`target="_blank"`,
  `rel="noopener"`). The links are the product — a beautiful page with a dead
  link is worthless.
- **Nothing is hidden.** Dropped, borderline and non-assessable opportunities
  all appear, with their counts, in their own sections. A reader must be able
  to see what A2 removed and why without opening A1's files.
- **UTF-8** (`<meta charset="utf-8">`) — the content is Spanish and will
  contain accents, ñ and €.
- Responsive enough to read on a laptop and a phone; wide tables scroll inside
  their own container rather than making the page scroll sideways.
- No claim of a figure that is not in the source. A `U` score renders as `U`,
  not as a number.

### Structure

**Order matters: the opportunities come first, the run metadata last.** A
reader opening this file wants the shortlist, not the provenance. Changed
2026-09-09 at the owner's request — `Datos del run` and `Ponderaciones usadas`
used to sit in the header and now belong at the end.

1. **Title bar** — the document title and the run date, and nothing else. Keep
   it to one line: enough to identify the file, not a metadata block.
   *Exception:* if the run refused to score because the weights did not total
   100, that error appears here, at the top, and the file contains nothing
   else — a broken run must not look like a quiet one.
2. **Summary** — the totals table (read / dropped / borderline /
   non-assessable / scored) with the reconciliation check stated, plus a count
   per band.
3. **Method note, one short paragraph** — that scoring is against the seven
   weighted criteria, that `U` means the source could not tell and the score
   was renormalised, and that A2 ranks but does not decide whether to bid.
4. **`PRIORITARIA` / `REVISAR` / `BAJA` / `DESCARTABLE`** — the scored
   opportunities in descending score order. Each card shows: score out of 100,
   band, linked title, authority, territory, deadline with working days,
   value, the seven sub-scores, the renormalisation marker where one applies,
   `Why:` and `Would change if:`.
5. **`REVISAR — BORDERLINE (supervisión de obra)`** — with why each is
   borderline and the note that the owner has not yet ruled on this category.
6. **`NO EVALUABLE DESDE EL LISTADO`** — with what is missing for each.
7. **`DESCARTADAS — no-bid automático`** — grouped by which rule fired.
8. **`Datos del run`** — run date, the A1 scan date, and the exact source
   files read, one per line. **At the end, not the top.**
9. **`Ponderaciones usadas`** — the seven criteria with their weights and the
   total, confirming it came to 100. **At the end, not the top.**
10. **Footer** — which directive version produced it, and any caveat that
    applies to the whole run (e.g. a territory that failed to load, or a
    territory still marked `verified: false`).

Sections 8 and 9 are still **required** — moving them down must not turn into
dropping them. They are how a reader checks the run was sound.

Bands should be visually distinguishable at a glance — a colour accent per
band is enough; do not rely on colour alone to carry the meaning, since the
band name is the actual signal.

### Terminal summary

Alongside the file, print a short plain-text summary in the run transcript:

```
BID / NO-BID · [date] · [n] scored · [n] dropped · [n] borderline · [n] no evaluables
Fuente: [files read] · scan del [scan date]
HTML: knowledge/bid-no-bid-[date].html

Top 3:
  [score]/100 · [BAND] · [title] — [one-line why]
  ...

Escalaciones: [any Escalate condition that fired, or "ninguna"]
```

---

## Notes

**Two declared inputs do not exist yet (checked 2026-09-08).** `knowledge/`
holds no Bid Fit Rubric and no Win-Loss Record. The rubric above is therefore
self-contained and authoritative for now, and the win-loss weighting in Must
is dormant rather than broken. When either file is created, this directive
should defer to it — and the rubric table above should be moved into the
knowledge file rather than duplicated, so there is one source of truth.

**Four calibration points the owner should rule on**, all currently carrying
a placeholder that is flagged in the output rather than hidden:

1. **Contract-value bands** (€300k / €100k / €30k) are a reasonable default
   for a firm of this kind, not a figure IIM supplied. Confirm or replace.
2. **Geography ordering** assumes Spain is the home market and Chile the
   expansion market. That follows from the scanned territories and the
   Spanish keyword list, but was never stated. Confirm.
3. **Parking — tested 2026-09-09, and the result was instructive.** 18 parking
   hits across five territories: 4 genuine, 14 false positives (the word
   appearing in a building description, a cleaning scope, or a place name).
   **All 4 genuine hits were operator concessions** — tenders to run a car park
   and collect the fees — and therefore not biddable by IIM at all. **Zero
   advisory-side parking mandates appeared in any territory.** That is one
   run, not a trend, but if it repeats, parking is generating cost without
   pipeline and the terms should come back out. Decide after two or three more
   runs. This also revises the 2026-09-08 recommendation to strip bare
   `concesión` from Chile: the reason to strip it is stronger than first
   thought — it pulls operator concessions, which IIM can never bid — not
   weaker.
4. **Construction-phase supervision** (ITO, dirección de obra, asesoría a la
   inspección fiscal) — advisory in nature, construction-phase in position.
   Genuinely ambiguous against "we're more into the managing and advising
   part". Until ruled on, it goes to `REVISAR`. On Chile's 2026-09-07 scan
   this was a large group, so the ruling matters.

**Status is `to build`, deliberately.** The directive is now specific enough
to run, but it has never been run against a real A1 file. Flip to `live`
after the first verified run — and update the root `CLAUDE.md` agents table
at the same time.

Log every disagreement between A2's ranking and the team's decision for the
first three weeks, then adjust weights once, deliberately. Tuning after every
run produces a rubric that fits noise.

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-09-09 | HTML reordered at the owner's request: `Datos del run` (run date, scan date, source files) and `Ponderaciones usadas` (the weights table) moved from the header to the end, so the page opens on the shortlist rather than on provenance. Both remain required sections — moved, not dropped. The weights-do-not-total-100 error stays at the top, since a refused run must not look like a quiet one | — |
| 2026-09-09 | **Corrected a real scope defect**: the file listed "the concession" as in-scope, which wrongly implied IIM could bid to *be* the concessionaire. Added an explicit adviser-not-principal table — IIM sells advice about assets and does not operate, build or hold them, so a tender to be awarded a concession is unbiddable at any score and routes to REVISAR. Found when the first parking run returned only operator concessions | — |
| 2026-09-09 | Parking / car parks added to core scope, following the same addition to A1's keyword lists — with an explicit own-vs-operate boundary (concession, feasibility and demand/revenue work in scope; operating, maintaining, cleaning or guarding a car park out). Noted that this partly reverses the 2026-09-08 `concesión` noise finding, and that Colombia territory files may now appear | — |
| 2026-09-08 | Output changed to a self-contained HTML file at `knowledge/bid-no-bid-YYYY-MM-DD.html` (inline CSS, no external assets, clickable title links, every bucket visible). The HTML is now the deliverable R1 reads; the plain-text block is reduced to a short transcript summary | — |
| 2026-09-08 | Rewrote around IIM's actual profile: equity-side advisory on highway and energy, modelling and revenue estimation, management/advisory work — with maintenance, long-term services and construction execution as automatic no-bids. Made A1's `.txt` files the explicit input, defined the 0–3 rubric inline (the referenced knowledge files do not exist), added `U`/renormalisation so missing list-level data is not scored as a weakness, and added the borderline and non-assessable buckets | — |
| 2026-08-17 | Initial directive | — |
