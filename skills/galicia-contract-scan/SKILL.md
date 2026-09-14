---
name: galicia-contract-scan
description: Scans the Xunta de Galicia public contracting portal (contratosdegalicia.gal) for live "Servicios" tender opportunities matching a saved keyword list, prunes out-of-scope ones, and returns a .txt list of links and contract descriptions (translated to Spanish). Use this skill whenever the user mentions Galicia tenders, licitacións, contratos públicos de Galicia, the Xunta de Galicia contracting portal, checking for new contract opportunities in Galicia, business-development pipeline scanning, or asks what public tenders are open right now in Galicia — even if they don't name the portal or ask for a .txt file. Also use it when they say things like "check for new opportunities in Galicia", "any new licitacións this week", "run the Galicia scan", or paste a contratosdegalicia.gal link. Requires browser automation (Claude in Chrome).
---

# Xunta de Galicia public contracting portal scan

## What this is for

Rafa uses this to keep a business-development pipeline warm, the same way
`madrid-contract-scan` does for the Comunidad de Madrid portal. The Xunta de
Galicia publishes new tenders continuously on `contratosdegalicia.gal`, and the
ones worth chasing are consulting-and-studies work in energy, transport and
mobility — not construction execution, not facilities management, not
healthcare. Results on the portal are only in Galician, so the working list
Rafa reads needs the contract description translated to Spanish before it's
usable.

Two things follow from the purpose, and they should guide your judgement
throughout — the same two that govern the Madrid scan:

- **A missed opportunity costs far more than a noisy one.** When in doubt about
  whether something is in scope, keep it and flag it. Never silently drop a
  borderline match.
- **The links are the product.** A beautifully formatted list with a broken or
  missing URL is worthless — the user's next action is always to click through
  and read the tender documents. This matters even more here than on Madrid:
  see "No deadline in the output" below.

## Before you start

Read `references/keywords.md`. As with Madrid's scan, this file holds the
search keywords and exclusion filters, and it's the file the user edits when
their focus shifts — never hard-code the lists from memory, read them each
run. The two scans start out with the same list by design, but they live in
two separate files (one per portal) so either can be tuned independently
later. Note that the Galicia list also carries the Galician spellings of every
term (`Enerxía`, `Xestión`, `Saúde`, ...) — the source text on this portal is
Galician, not Spanish, so matching only the Spanish forms would miss most real
hits.

## Browser workflow

Load the Chrome tools you need in one `ToolSearch` call, then navigate to:

```
https://www.contratosdegalicia.gal/busqueda.jsp
```

This skill's mechanics were verified against the live site on 2026-08-17 —
see `references/portal-mechanics.md` for the confirmed selectors, gotchas and
exact behaviour. If the portal has changed since, trust what you see on
screen over what's written there, and update that file once you've confirmed
the new behaviour.

Switch to **Castellano** (top-right toggle) first. It re-renders the whole UI
in Spanish, which makes every label below match what's on screen. **It does
not translate the actual contract descriptions** — those stay in Galician
regardless, confirmed live — so the manual translation step later in this
skill is still required either way.

### Set up the advanced search

The form has five collapsible sections: Órgano de contratación, Materia de
tramitación (Información general), Tipo de tramitación, Estado de la
tramitación, Ejecución.

1. **Expand "Tipo de tramitación".** Click its header bar. It opens into five
   sub-fields; the third is *Tipos de contrato (por razón de su objeto)*,
   options: Concesión de obras, Concesión de servicios, Obras, **Servicios**,
   Subministraciones, Patrimonial.

2. **Contract type.** Click the dropdown button for that third sub-field to
   open its option list, then click **Servicios** for real. Setting the value
   any other way (script, `form_input`) will *look* selected but won't
   register with the actual query — this is the single most important gotcha
   on this portal. Read "Critical gotcha" in `references/portal-mechanics.md`
   before attempting this any other way, and verify by reading the hidden
   `#TC_Lic` field's value, not the button's visible label.

3. **Run it.** Click **Consultar**. If a dialog titled "Aviso" appears saying
   a criterion is required, the selection above didn't really register —
   this is a styled in-page modal, not a native browser alert, so it's safe
   to close (its "Cerrar" button) and redo the selection properly rather than
   retrying blindly.

4. **Refine to the current year and open tenders.** Once results load, click
   **Filtros y refinamiento de la búsqueda**. Both refinement links below it
   (**Año de publicación** → 2026, **Estado de tramitación** → En plazo de
   presentación de ofertas) have failed to register from a plain click across
   different runs — don't trust a click on either. Read the link's `onclick`
   attribute (`addRefYear(2026)`, `addRefEst(1)`) and call that function
   directly via `javascript_tool` instead; that has worked every time.

Confirm all three filter chips (Servicios, En plazo de presentación de
ofertas, 2026) are present in the Filtros panel before harvesting anything —
a silently unapplied filter is the most common failure mode here.

### Harvesting all pages

The URL stays static (`resultadoIndex.jsp`, no query string) through every
filter and page change — this portal holds search state server-side in the
session, unlike Madrid's plain `&page=N`. There is no shortcut to fetch every
page at once:

- Click **Siguiente** below the results table to advance a page. A plain
  click works reliably.
- Extract every row on a page before advancing — there's no way to
  reconstruct an earlier page without redoing the whole filter sequence.
- Stop when **Siguiente** is gone/disabled, or the page number stops
  advancing. The result count (`Mostrar X de Y hasta Z resultados`) tells you
  how many pages to expect.
- **Never open an individual opportunity.** Everything this skill outputs
  (link, file number, description) is on the results table itself.

## Capture each result

The results list is a plain table, not per-item cards, with exactly these
columns:

| Column | Contents |
|---|---|
| ID | Numeric record id; also links to the detail page |
| Fecha CPG | Publication date — **not a submission deadline** |
| Objeto | File number + contract description, linked |
| Importe | Tender amount |
| Estado | Status (filtering already restricts this to open tenders) |
| Organismo | Hiring entity, also linked |

Capture the Objeto and Organismo text internally even though the final output
only shows two fields (link, description) — you need both to apply the
exclusions.

Resolve links to absolute URLs. Verify at least one resolves before writing
the file — a systematic prefix mistake ruins the whole output.

### No deadline in the output — by design

The submission deadline only exists on each opportunity's own detail page (a
"Fecha y hora límite" field), not on the results list. **Do not fetch or open
any detail page to get it** — that was a deliberate decision (2026-08-17),
trading off completeness against staying strictly list-only. Surface the
`Fecha CPG` publication date in its place, **clearly labeled as a publication
date, not a deadline**, and rely on the link for anyone who needs the real
one. See `references/portal-mechanics.md` if this trade-off is ever
revisited — the detail page's URL is fully predictable from the ID already on
the list (`licitacion?OP=50&N={id}&lang=es`), which would make a background
fetch straightforward without ever visually opening a page.

## Apply the exclusions

Same mechanics as Madrid: drop an opportunity when any exclusion term from
`references/keywords.md` (Spanish or Galician form) appears in either the
**contract description** or the **hiring entity**, matched case- and
accent-insensitively. Use judgement on the residue exactly as the Madrid scan
does — route two kinds of case to `PARA REVISAR` instead of a silent drop:

- **Ambiguous exclusions** — e.g. a mobility planning study that happens to
  contain `Xestión`/`Gestión`.
- **Spurious keyword hits** — e.g. `Plan` firing only because the description
  contains `implantación` or `planta`.

## Translate

The portal's results are in Galician regardless of the UI language toggle.
Translate the contract description into Spanish before it goes in the
output — a real rewrite, not a word-for-word substitution, so a reader can
act on it without knowing Galician. Leave the file number/expediente code
exactly as published; it's an identifier, not prose, and translating it would
break the ability to look the tender up again.

## Deadline floor — applies to this scan's output

Per `agents/A1-tender-scout/CLAUDE.md` (rule set 2026-09-08), anything closing
in **fewer than 5 working days** — counted Monday–Friday from the day after
the run — and anything already expired is **excluded from the output**. A
tender closing inside a working week cannot be turned into an offer in time.

**This is the one territory where the floor cannot be applied.** The results
list exposes no submission deadline at all — only `Fecha CPG`, a publication
date (the standing documented exception, decided 2026-08-17). **Do not
substitute the publication date for a deadline to make the rule fit**; that
would silently drop live opportunities whose deadline is weeks away. Pass
Galicia's matches through unfiltered and state plainly in the output that the
floor could not be applied here, and why. If the floor ever needs to hold for
Galicia too, that requires a decision to fetch detail pages — which this
skill currently forbids.

Rules that apply in every case:

- An entry with a **blank or missing closing date** is kept and flagged
  (`sin fecha de cierre`). A missing date is not a short deadline — never drop
  on missing data.
- **Report the excluded count**, splitting under-floor from already-expired,
  and state `matched` (what the keywords found) separately from `reported`
  (what survived the floor). The gap must always be visible, never silent.

## Output

Write a plain-text file named `licitaciones-galicia-YYYY-MM-DD.txt`. If no
file tool is available in the current surface, print the same content in a
single copyable code block instead.

```
LICITACIONES XUNTA DE GALICIA — [DD/MM/YYYY]
Tipo de contrato: Servicios | Año de publicación: 2026 | Solo en plazo de presentación
Palabras clave: [keywords used, comma-separated]
Exclusiones: [exclusion terms, comma-separated]
Resultados: [N] en alcance | [M] para revisar
Nota: el plazo de presentación no figura en el listado del portal; usa el enlace de cada oportunidad para consultarlo.
================================================================

1. [CONTRACT DESCRIPTION — traducida al español]
   Fecha de publicación: [DD-MM-YYYY]
   [absolute URL]

2. [CONTRACT DESCRIPTION — traducida al español]
   Fecha de publicación: [DD-MM-YYYY]
   [absolute URL]

================================================================
PARA REVISAR ([M])

A. [CONTRACT DESCRIPTION — traducida al español]
   Fecha de publicación: [DD-MM-YYYY]
   Motivo: [why it's uncertain]
   [absolute URL]
```

Sort the in-scope list by publication date, most recent first — that's the
closest available proxy for "what's new since last time" without a real
deadline to sort by. Keep the header block even when there are no results, so
a quiet week is visibly a completed scan rather than a failed one.

Alongside the file, give a two-or-three-sentence summary in chat: how many
opportunities, anything that stands out, and a reminder that deadlines need
the individual link since they aren't in this output.

## When things go wrong

If a step fails twice — the accordion won't expand, a dropdown selection
doesn't stick, the "Aviso" dialog keeps appearing, Siguiente doesn't advance —
stop and tell the user what you tried and what you saw, rather than cycling
on the same click. Partial output with an honest account of the gap is far
more useful than a confident empty list.
