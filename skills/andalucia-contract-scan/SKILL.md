---
name: andalucia-contract-scan
description: Scans the Junta de Andalucía public contracting portal (Perfil del Contratante, PDC front público) for live "Servicios" tender opportunities matching a saved keyword list, prunes out-of-scope ones, and returns a .txt list of links, contract descriptions and submission deadlines. Use this skill whenever the user mentions Andalucía tenders, licitaciones, contratos públicos de Andalucía, the Junta de Andalucía contracting portal, checking for new contract opportunities in Andalucía, business-development pipeline scanning, or asks what public tenders are open right now in Andalucía — even if they don't name the portal or ask for a .txt file. Also use it when they say things like "check for new opportunities in Andalucía", "any new licitaciones this week", "run the Andalucía scan", or paste a juntadeandalucia.es link. Requires browser automation (Claude in Chrome).
---

# Junta de Andalucía public contracting portal scan

## What this is for

Rafa uses this to keep a business-development pipeline warm, the same way
`madrid-contract-scan` does for the Comunidad de Madrid portal — and the
resemblance isn't superficial. The given card layout (file number +
description, Tipo de contrato, Órgano de contratación, Importe licitación,
Fecha fin presentación, Estado) and the "Tipo de contrato" dropdown options
(Obras, Concesión de obras, Concesión de servicios, Suministro, **Servicios**,
Gestión de Servicios Públicos, Administrativo Especial, Patrimonial, Otros)
match Madrid's portal field-for-field. Start from Madrid's proven mechanics
as the working hypothesis, not from scratch — but confirm rather than assume,
per "Unverified" below.

The ones worth chasing are consulting-and-studies work in energy, transport
and mobility — not construction execution, not facilities management, not
healthcare. Two things follow from that, the same two that govern the other
scans:

- **A missed opportunity costs far more than a noisy one.** When in doubt
  about whether something is in scope, keep it and flag it. Never silently
  drop a borderline match.
- **The links are the product.** A beautifully formatted list with a broken
  or missing URL is worthless — the user's next action is always to click
  through and read the tender documents.

## Andalucía syndicates to PCSP — don't silently dedupe

The root `CLAUDE.md` and `agents/A1-tender-scout/CLAUDE.md` already flag this:
Andalucía's tenders also appear on the national PCSP platform
(`contrataciondelestado.es`), so the same tender can legitimately surface
from two territories at once if PCSP scanning is ever enabled alongside this
skill. That's an existing firm-wide rule, not something new here — A1 must
flag suspected duplicates and keep both, never deduplicate across territories
on its own judgement.

## Before you start

Read `references/keywords.md` for the search keywords and exclusion list —
never hard-code either from memory, read them each run so an edit takes
effect immediately. This scan's exclusion list is the full four-term one
(`Ejecución`, `Gestión`, `Hospital`, `Salud`), the same as Madrid's and
Galicia's — unlike Chile's narrower two-term list.

## Browser workflow — unverified, confirm on first real run

**Nothing below has been run against the live site.** This skill was
authored from a manual walkthrough while browser tools were unavailable in
the session, the same starting state `chile-contract-scan` is in. Treat every
step and label as a hypothesis, not a fact — trust what you see on screen
over what's written here, use `find` on label text rather than guessing at
pixel positions, and once you've run this for real, write
`references/portal-mechanics.md` with what you actually find, the way
Madrid's and Galicia's were hardened.

Navigate to the confirmed URL (this replaces an earlier truncated guess —
see `references/portal-mechanics.md` for the full history):

```
https://www.juntadeandalucia.es/haciendayadministracionpublica/apl/pdc-front-publico/perfiles-licitaciones/licitaciones-publicadas?busquedaGlobal=&numeroExpediente=&tituloExpediente=&provinciasTM=-1&tiposContratoTM=-1&importeDesde=&importeHasta=&formasPresentacionTM=-1&organismo=-1&organismo2=-1
```

That URL is itself the important discovery: this portal is GET-driven, the
same architecture as Madrid, not a JS form requiring clicks (Madrid) or
session-held state (Galicia). Prefer building the target URL directly over
interacting with the dropdown UI at all:

### Set up the advanced search

1. **Contract type.** The URL's `tiposContratoTM=-1` is the Tipo de contrato
   filter (`-1` = "Todos los tipos"). Read the select's option values
   directly from the page HTML to find what value corresponds to
   **Servicios** — no need to click the dropdown at all — then navigate
   straight to the URL with `tiposContratoTM=<that value>` set. This sidesteps
   the "is it a plain `<select>` or a custom widget" question that mattered
   for Galicia's equivalent field, since you're never actually interacting
   with the widget.

2. **Keywords.** `busquedaGlobal=` is the free-text global search parameter
   the given instructions describe typing keywords into. Try Madrid's
   approach first instead: leave `busquedaGlobal` empty, harvest the whole
   Servicios result set, and match all ten keywords from
   `references/keywords.md` locally against the harvested titles — the same
   reasoning Madrid documents for why its own portal search misses matches a
   local substring match catches likely applies here too. Fall back to
   populating `busquedaGlobal` only if the unfiltered Servicios set turns out
   impractically large.

3. **Run it.** Navigate to (or `fetch`) the constructed URL.

### Harvesting all pages

Check whether clicking **Siguiente** once, live, adds a page parameter to the
URL (e.g. `&pagina=N`) before assuming it needs a real click per page. If it
does, fetch every page in bulk with `Promise.all`, the way
`madrid-contract-scan` does — faster, and it doesn't depend on holding page
state in the DOM. Only fall back to clicking Siguiente one page at a time
(Galicia-style) if the URL stays static across pages. **Never open an
individual opportunity** — every field this skill needs is on the card
itself.

## Capture each opportunity

Every result card is expected to carry these fields, matching Madrid's
layout exactly:

| Field | Label on the card |
|---|---|
| File number + contract description | the green hyperlinked text |
| Link | the `href` behind that text |
| Contract type | `Tipo de contrato:` |
| Hiring entity | `Órgano de contratación:` |
| Tender amount | `Importe licitación:` |
| Submission deadline | `Fecha fin presentación:` |
| Status | `Estado:` |

Capture all of them internally even though the final output only shows three
(link, description, deadline) — you need the entity and description to apply
the exclusions.

Resolve links to absolute URLs if a card exposes a relative `href`. Verify at
least one link resolves before writing the file — a systematic prefix
mistake ruins the whole output.

## Apply the exclusions

Drop an opportunity when any exclusion term from `references/keywords.md`
appears in either the **contract description** or the **hiring entity**,
matched case- and accent-insensitively. Use judgement on the residue exactly
as Madrid's scan does — route two kinds of case to `PARA REVISAR` instead of
a silent drop:

- **Ambiguous exclusions** — e.g. a mobility planning study that happens to
  contain `Gestión`.
- **Spurious keyword hits** — e.g. `Plan` firing only because the
  description contains `implantación` or `planta`.

## Deadline floor — applies to this scan's output

Per `agents/A1-tender-scout/CLAUDE.md` (rule set 2026-09-08), anything closing
in **fewer than 5 working days** — counted Monday–Friday from the day after
the run — and anything already expired is **excluded from the output**. A
tender closing inside a working week cannot be turned into an offer in time.

**Apply it upstream where you can.** This portal's search is GET-driven, so
prefer setting the date floor in the query over post-filtering. If no date
parameter proves reliable, apply the floor after harvesting — but say which
route was used.

Rules that apply in every case:

- An entry with a **blank or missing closing date** is kept and flagged
  (`sin fecha de cierre`). A missing date is not a short deadline — never drop
  on missing data.
- **Report the excluded count**, splitting under-floor from already-expired,
  and state `matched` (what the keywords found) separately from `reported`
  (what survived the floor). The gap must always be visible, never silent.

## Output

Write a plain-text file named `licitaciones-andalucia-YYYY-MM-DD.txt`. If no
file tool is available in the current surface, print the same content in a
single copyable code block instead.

```
LICITACIONES JUNTA DE ANDALUCÍA — [DD/MM/YYYY]
Tipo de contrato: Servicios
Palabras clave: [keywords used, comma-separated]
Exclusiones: [exclusion terms, comma-separated]
Resultados: [N] en alcance | [M] para revisar
================================================================

1. [CONTRACT DESCRIPTION]
   Fecha límite: [DD/MM/YYYY]
   [absolute URL]

2. [CONTRACT DESCRIPTION]
   Fecha límite: [DD/MM/YYYY]
   [absolute URL]

================================================================
PARA REVISAR ([M])

A. [CONTRACT DESCRIPTION]
   Fecha límite: [DD/MM/YYYY]
   Motivo: [why it's uncertain]
   [absolute URL]
```

Sort the in-scope list by submission deadline, soonest first. Keep the header
block even when there are no results, so a quiet week is visibly a completed
scan rather than a failed one.

Alongside the file, give a two-or-three-sentence summary in chat: how many
opportunities, which deadlines are imminent, and anything that stands out.

## When things go wrong

If a step fails twice — the dropdown won't accept a selection, Buscar
produces nothing, results never render, Siguiente doesn't advance — stop and
tell the user what you tried and what you saw, rather than cycling on the
same click. Partial output with an honest account of the gap is far more
useful than a confident empty list.
