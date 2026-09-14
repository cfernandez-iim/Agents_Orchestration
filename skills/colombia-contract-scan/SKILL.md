---
name: colombia-contract-scan
description: Scans SECOP II, Colombia's national public procurement portal (community.secop.gov.co, Agencia Nacional de Contratación Pública — Colombia Compra Eficiente), for live tender opportunities matching a saved keyword list, prunes out-of-scope ones, and returns a .txt list of links, contract descriptions and submission deadlines. Use this skill whenever the user mentions Colombia tenders, licitaciones colombianas, SECOP, SECOP II, Colombia Compra Eficiente, CCE, procesos de contratación in Colombia, checking for new contract opportunities in Colombia, business-development pipeline scanning for Colombia, or asks what public tenders are open right now in Colombia — even if they don't name the portal or ask for a .txt file. Also use it when they say things like "check for new opportunities in Colombia", "any new licitaciones in Colombia this week", "run the Colombia scan", or paste a secop.gov.co link. Requires browser automation (Claude in Chrome).
---

# SECOP II (Colombia) contract scan

## What this is for

Same job as `madrid-contract-scan`, `galicia-contract-scan`,
`andalucia-contract-scan` and `chile-contract-scan`, for Colombia's national
procurement portal. IIM's interest is the **managing and advising** side of
infrastructure — studies, advisory, modelling, revenue estimation — mainly on
**highway, energy and parking** assets. Not construction execution, not
maintenance, not long-term operational services.

Two things follow from the purpose, and they govern every judgement call:

- **A missed opportunity costs far more than a noisy one.** When in doubt
  about whether something is in scope, keep it and flag it. Never silently
  drop a borderline match.
- **The links are the product.** A beautifully formatted list with a broken or
  missing URL is worthless — the user's next action is always to click through
  and read the process documents.

---

## VERIFIED 2026-09-09 — and three recipe corrections

A full 13-keyword scan ran end to end on 2026-09-09 and returned 120 unique
records. The mechanics are confirmed. **Three things in the original recipe
were wrong**, and getting them wrong makes the scan silently return nothing:

1. **The keyword field is `Descripción` (`txtDescription`), not "Datos de
   proceso".** "Datos de proceso" is a section *heading*; the input with that
   internal name returns zero results.
2. **There are two `Buscar` buttons.** Use **`btnSearchButton`** (the advanced
   search). `btnGoButton` is the quick search and **ignores the form's
   filters**, so it looks like it did nothing.
3. **Date format is `D/MM/YYYY h:mm AM|PM`** — 12-hour clock, no leading zero
   on the day.

Also settled: the **reCAPTCHA gate that blocked 2026-09-08 was transient**
(the portal had exhausted its reCAPTCHA Enterprise quota), and `Page=login` is
a theme parameter, not an authentication requirement — **no account is
needed**. If the gate reappears, retry later; never solve or bypass it, and
never enter credentials.

Full detail, field ids and per-keyword counts: `references/portal-mechanics.md`.

## The date window — SOLVED, and better than the recipe

The recipe's two date bounds would have made this scan useless, and the portal
offers a field that fixes it properly.

**What the recipe said:** `Fecha de publicación desde` = now, and
`Fecha de presentación de ofertas hasta` = today + 7 days. The first excludes
everything already published; the second bounds the deadline from *above*,
overlapping A1's five-working-day floor by **one single day**.

**What the scan does instead:** leave both of those empty, and set
**`Fecha de presentación de ofertas DESDE`** (`dtmbTendersDeadlineFrom_txt`) to
the floor date. The recipe never mentioned this field. It is a *lower* bound on
the deadline — exactly what A1's floor is — so the floor is applied **upstream,
in the query**. Three wins at once:

- **Volume.** `Estudio` went from 188+ rows to **8**. The whole 13-keyword scan
  came to 120 records instead of the low thousands it was heading for.
- **The floor is enforced by the portal**, not by post-filtering.
- **The missing-deadline problem disappears.** Before the filter, **72% of rows
  (206 of 285) had no deadline at all**. A1's rule requires keeping and
  flagging a missing date rather than dropping it — so post-filtering would
  have produced an output mostly made of records A2 cannot score. With the
  floor in the query, **0 of 120 records lacked a deadline**.

`Fecha de publicación desde` is left at the portal's own pre-filled default
(today − 3 months); the page states that this section shows only the last
three months regardless.

---

## Before you start

Read `references/keywords.md` for both the search keywords and the exclusion
list — never hard-code either from memory. Read it at run time so an owner
edit takes effect immediately.

Load the Chrome tools you need in one `ToolSearch` call. This portal needs a
live browser; it is not fetchable.

---

## Browser workflow

Navigate to:

```
https://community.secop.gov.co/Public/Tendering/ContractNoticeManagement/Index?currentLanguage=es-CO&Page=login&Country=CO&SkinName=CCE
```

Then, in the **advanced search form**:

1. **`Fecha de publicación desde`** — **leave as the portal pre-fills it**
   (today − 3 months). Do not set it to "now".

2. **`Fecha de presentación de ofertas hasta`** — **leave empty.** Instead set
   **`Fecha de presentación de ofertas DESDE`** to A1's floor date (today + 5
   working days) — see "The date window" above. This is the step that makes
   the scan usable.

   If the form refuses to search with either field blank, fall back to
   `publicación desde` = today − 60 days and `presentación hasta` = today + 90
   days. The interaction, per the owner's recipe, is: click the bar, type the
   value, then press the **OK** button that appears. Format is
   `DD/MM/YYYY hh:mm` — the recipe wrote `DD/MM,YYYY hh:mm` and the comma is
   almost certainly a typo for a slash, so **confirm what the field actually
   accepts**, and **read the value back after setting it**. A rejected date
   usually fails silently, which leaves the filter unset and makes the result
   set wrong rather than empty — the worst failure available here, because it
   looks like success. State in the output which route was used.

3. **`Estado`** — open the dropdown next to this label and select
   **`Publicado`**.

4. **`Descripción`** (`txtDescription`) — this is the keyword field, and it
   takes **one keyword at a time**. NOT "Datos de proceso", which is a section
   heading whose look-alike input returns zero results:

   For each keyword in `references/keywords.md`:
   - type the keyword into `Datos de proceso`
   - press **`Buscar`** — specifically `btnSearchButton`, not `btnGoButton`
   - scroll to the bottom of the results and press **`Ver más`** repeatedly
     **until it stops appearing** — that is the signal the full set for that
     keyword is loaded
   - harvest every result card on the page before moving to the next keyword
   - de-duplicate across keywords by process id / link, and keep a record of
     which keyword(s) matched each result so `matched on:` can be populated
     honestly

   **Thirteen keywords means thirteen searches** (ten originals plus the
   three parking terms added 2026-09-09). Verify `Estado` is still set after
   each `Buscar` — forms like this often reset a field silently, and
   a scan that loses the `Estado` filter halfway through is worse than one
   that fails outright, because it looks like it worked.

5. **Never open an individual process.** Stay on the results list — every
   field this skill outputs is on the card itself.

**Do not trigger any file download.** If the portal offers an export, it needs
the user's explicit permission first; the same restraint applies here as to
Andalucía's CSV and Chile's results export.

---

## Capture each opportunity

Each result card is expected to expose these fields, in this order:

| Field | Contents |
|---|---|
| País | Country |
| Entidad Estatal | The contracting public entity |
| Descripción | The process description — the object of the contract |
| Fase actual | Current phase |
| Fecha de publicación | Publication date |
| Fecha de presentación de ofertas | **Submission deadline** |
| Cuantía | Estimated value |
| Estado | Status — should read `Publicado` given the filter |

Capture **every** field internally even though the output surfaces a subset:
the description and entity are needed to apply the exclusions, and the entity
and cuantía are needed downstream by A2 (see Output).

Resolve links to absolute URLs if a card exposes a relative `href`. **Verify
at least one link actually resolves before writing the file.**

---

## Determine which keyword(s) matched

Because the portal's own search box does the keyword filtering here — one
keyword per search — you already know which keyword produced each result.
Record it as the search proceeds and use it to populate `matched on:`.

Where a result was returned by a keyword that does not visibly appear in the
description (SECOP II may match fields not shown on the card, the way Mercado
Público does), say so — write `matched on: <keyword> (no visible en la
descripción)` rather than implying the word is in the text. Never invent an
attribution.

---

## Apply the exclusions

Drop an opportunity when an exclusion term from `references/keywords.md`
appears in the **description** or the **entity**, matched case- and
accent-insensitively.

Use judgement on the residue exactly as the other four scans do — an exclusion
term firing for an unrelated reason goes to `PARA REVISAR` with the reason
stated, not to a silent drop. The patterns already seen on the other portals
will recur here:

- `Salud` inside `seguridad y salud` (workplace health and safety, not the
  health sector)
- `Gestión` inside a planning study *about* management
- an exclusion term appearing in the contracting entity's own name rather than
  in the object of the contract

---

## Deadline floor — applies to this scan's output

Per `agents/A1-tender-scout/CLAUDE.md`, anything closing in **fewer than 5
working days**, and anything already expired, is excluded from the output.
**Read the blocking conflict at the top of this file first** — as specified,
the search window and this floor barely overlap.

Rules that apply in every case:

- An entry with a **blank or missing** `Fecha de presentación de ofertas` is
  kept and flagged. A missing date is not a short deadline.
- **Report the excluded count**, split into under-floor and already-expired,
  and state `matched` separately from `reported` so the gap is visible.

---

## Output

Write a plain-text file named `licitaciones-colombia-YYYY-MM-DD.txt`. If no
file tool is available in the current surface, print the same content in a
single copyable code block instead.

The owner's spec asks for three fields per opportunity — **link, description
and submission deadline**. Those three are mandatory. The entity and cuantía
are included as well, deliberately: A2 scores Geography, Contract value and
Strategic value from them, and omitting them would force A2 to score `U` and
renormalise on almost every Colombian opportunity, weakening the ranking for
no benefit. If the owner wants the leaner three-field file, delete the two
extra lines from the template below.

```
LICITACIONES SECOP II (COLOMBIA) — [DD/MM/YYYY]
Búsqueda: [keywords used, one search each]
Filtros: Estado = Publicado · Fecha de publicación desde [value] · Fecha de presentación de ofertas hasta [value]
Exclusiones: Ejecución, Gestión, Hospital, Salud
Resultados: [N] en alcance | [M] para revisar
Excluidas por plazo: [n] ([n] bajo el suelo de 5 días hábiles, [n] vencidas)
================================================================

1. [DESCRIPCIÓN]
   Fecha de presentación de ofertas: [DD/MM/YYYY] ([n] días hábiles)
   Entidad Estatal: [entidad] · Cuantía: [cuantía]
   matched on: [keyword]
   [absolute URL]

================================================================
PARA REVISAR ([M])

A. [DESCRIPCIÓN]
   Fecha de presentación de ofertas: [DD/MM/YYYY] ([n] días hábiles)
   Entidad Estatal: [entidad] · Cuantía: [cuantía]
   Motivo: [why it is uncertain]
   [absolute URL]
```

Sort the in-scope list by submission deadline, soonest first — that is the
order the user acts in. Keep the header block even when there are no results,
so a quiet week is visibly a completed scan rather than a failed one.

---

## When things go wrong

- **A date field silently rejects the value.** The most likely failure on this
  portal, and the most dangerous, because the filter is then simply unset and
  the result set is wrong rather than empty. After setting each date, read the
  field back and confirm it holds what you typed.
- **A filter resets after `Buscar`.** Re-check `Estado` and both dates between
  keyword searches.
- **`Ver más` stops responding before the list is complete.** Do not assume
  the list is finished because the button stopped working — reconcile against
  any result count the portal reports, and if they disagree, say so.
- **Zero results for a keyword.** Report it as a zero for that keyword,
  distinctly from a keyword that failed to search.
- If a step fails twice, stop and tell the user what you tried and what you
  saw. Partial output with an honest account of the gap beats a confident
  wrong list.
