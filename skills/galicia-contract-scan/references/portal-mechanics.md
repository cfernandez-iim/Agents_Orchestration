# Portal mechanics — verified 2026-08-17

Confirmed against the live site at `https://www.contratosdegalicia.gal/busqueda.jsp`
in a real run. Update this file again if the portal changes.

## Language toggle — translates chrome only

A `Galego | Castellano` toggle sits top-right
(`?lang=es&cambioIdioma=true` / `?lang=gl&cambioIdioma=true`). Switching to
Castellano re-renders the entire UI — headings, labels, buttons, accordion
titles — in Spanish. **It does not translate the actual data.** The `Objeto`
(contract description) and `Organismo` (entity name) values stay in whatever
language the contracting authority entered them, which is usually Galician,
regardless of the toggle. Switch to Castellano anyway — it makes every label
below match what you'll actually see — but the manual translation step in
`../SKILL.md` is still required.

## Advanced search form

The form has five collapsible sections: Órgano de contratación, Materia de
tramitación (Información general), Tipo de tramitación, Estado de la
tramitación, Ejecución.

Expand **Tipo de tramitación** (a real link, `href="#collapse3L"` — click it,
no special handling needed). It reveals five sub-fields, each a
bootstrap-multiselect widget backed by a native `<select>`:

| # | Sub-field | Underlying select id |
|---|---|---|
| 1 | Tipo de tramitación | `ttLMultiSelect` |
| 2 | Tipo de procedimiento | `tpLMultiSelect` |
| 3 | Tipos de contrato (por razón de su objeto) | `tcLMultiSelect` |
| 4 | Tipos de contrato (por razón de su régimen jurídico aplicable) | `tcrLMultiSelect` |
| 5 | Sistema de contratación | `scLMultiSelect` |

Sub-field 3's options: Concesión de obras (10), Concesión de servicios (11),
Obras (1), **Servicios (4)**, Subministraciones (3), Patrimonial (12). Select
**Servicios**.

### Critical gotcha — these dropdowns need a real click, not a value set

Setting the `<select>`'s value (or an option's `.selected`/checkbox's
`.checked`) via JavaScript, then calling
`jQuery('#tcLMultiSelect').multiselect('refresh')`, updates the visible button
label convincingly (it will show "Servicios") — **but the query engine never
sees it.** The page tracks each field's real state in a separate hidden input
(`#TC_Lic` for sub-field 3, and similarly named hidden inputs for the other
four — not yet confirmed which id maps to which, confirm on the next run if
you need one of them) that is only populated by the multiselect plugin's own
`onChange` callback, which only fires on a genuine click. Clicking "Consultar"
with the hidden input still empty shows a custom in-page "Aviso" dialog
("Debe introducir algún criterio para realizar la consulta") — **this is a
styled HTML modal, not a native browser alert; it's safe to interact with.**
Close it with its "Cerrar" button and fix the real problem rather than
retrying blindly.

The reliable sequence:
1. Click the dropdown button (shows "No seleccionado" or a stale prior value).
2. Click the actual option row/checkbox you want, for real — a `computer`
   click at its on-screen coordinate, not `form_input`.
3. If the option already appears checked from an earlier attempt, click it
   once to uncheck, then again to check — this guarantees a genuine "on"
   click event fires.
4. Verify by reading the hidden input directly
   (`document.getElementById('TC_Lic').value`), not the button's visible
   label — the label can be right while the real field is still empty.

Click **Consultar** to run the search once the hidden field is confirmed set.

## Refining to the current year and open tenders

Results load at a new URL, `resultadoIndex.jsp` (no query string — see
Pagination below). Click **Filtros y refinamiento de la búsqueda** to expand
it; the panel shows your active filters as removable chips ("✕ Servicios")
and, below, refinement links:

- **Año de publicación** — plain `<a>` links per year (2026, 2025, ...),
  `onclick="addRefYear(N)"`. A normal click worked on the first test run, but
  **did not register on a second, later run** — same link, same sequence,
  no chip appeared. Not reliable enough to trust a plain click here.
- **Estado de tramitación** — "En plazo de presentación de ofertas" and
  similar links call `onclick="addRefEst(N)"` (`En plazo de presentación de
  ofertas` = `addRefEst(1)`). A plain click has never reliably registered in
  testing.

**Treat both as unreliable via plain click and call the handler directly as
the default, not just a fallback:** read the link's `onclick` attribute
(`addRefYear(2026)`, `addRefEst(1)`, etc.) and invoke that function via
`javascript_tool` — e.g. `window.addRefYear(2026)`. This has worked every time
it's been tried, on both links, across multiple runs. A plain click may
happen to work, as it did once for the year link, but don't rely on it.

Confirm both "Servicios" and "En plazo de presentación de ofertas" chips (and
"2026") are all present in the Filtros panel before harvesting — a silently
unapplied filter is the most likely failure mode on this portal.

## Results list — a table, not per-item cards

Unlike the labeled-field card layout described when this skill was first
drafted, the actual results list is a plain sortable table with exactly these
columns, confirmed via the table's own `<th>` elements:

| Column | Contents |
|---|---|
| ID | Numeric record id, also a link to the detail page |
| Fecha CPG | Publication date (`DD-MM-YYYY`) — **not a submission deadline** |
| Objeto | File number + contract description, linked (`<a>`, ordinary link colour — not green as originally described) |
| Importe | Tender amount |
| Estado | Status (`En curso`, `Adxudicado`, `Formalizado`, ...) |
| Organismo | Hiring entity, also linked to its own profile page |

No deadline column exists on this table, and the table has no hidden or
off-screen columns (`table.scrollWidth === table.clientWidth`, confirmed).

### CRITICAL: `Objeto` is truncated on screen — match against the full text, not the cell

**This silently costs you real opportunities. Confirmed live 2026-08-24.**

The `Objeto` cell is truncated for display at roughly 200 characters, ending
in `...`. On that run **21 of 58 rows were truncated**. Matching the keyword
list against the *visible* cell text found **16** matches; matching against
the *full* text found **20**. Four genuine opportunities would have been
missed — and the keyword that matched them frequently sits past the cut, so
the loss is silent and there is nothing on screen to suggest it happened.

The full, untruncated text **is available client-side** — the table's own
internal data holds it, so you do **not** need to open a detail page to get
it (the list-only rule below still stands, unbroken). Before matching:

1. Pull the complete `Objeto` string from the table's internal data rather
   than reading `textContent` off the rendered cell.
2. Run keyword *and* exclusion matching against that full string.
3. Keep the full string for the output too — the report should carry the
   whole description, not a `...`-clipped one.

Sanity check for any future run: if a harvested description ends in `...`,
you are matching truncated text and your match count is too low.

Historical note, since it changes how earlier output should be read: the
2026-08-17 run *observed* the truncation (it logged 4 truncated rows and
wrote "descripción truncada" into its output file) but treated it as a
cosmetic display issue rather than a matching defect. That run's match counts
should therefore be assumed low, not authoritative.

### The submission deadline lives only on the detail page

Each detail page (`licitacion?OP=50&N={ID}&lang=es` — `OP=50` is constant
across records, confirmed on 10+ rows; `N` is the same ID shown in the list)
has a "Datos de la presentación de ofertas" → "Presentación electrónica" panel
with a `Fecha y hora límite:` field (e.g. `02/09/2026 14:00`) — this is the
real submission deadline, and it is genuinely not available anywhere on the
list.

**By decision (2026-08-17): the skill does not fetch or open detail pages at
all, and the output does not include a deadline.** The publication date
(`Fecha CPG`) is surfaced instead, clearly labeled as a publication date, not
a deadline — see `../SKILL.md`. If this decision is ever revisited, the detail
page's predictable URL pattern means every result's deadline could be pulled
with a background `fetch()` per ID (the same technique
`madrid-contract-scan` already uses to verify links), without a visible
navigation into any opportunity.

## Pagination — session-based, not a URL parameter

Unlike Madrid, the URL stays exactly `resultadoIndex.jsp` with no query
string through every filter and page change — state lives server-side in the
session. There is no `&page=N` shortcut to fetch the whole result set at
once. Pagination is a real "Siguiente" button below the table
(`Mostrar 1 de 10 hasta 63 resultados`, page number links `1`–`7`,
`Página anterior` / `Siguiente`). A plain click on "Siguiente" worked
reliably and produced genuinely different rows on the next page (confirmed:
page 1 and page 2 had disjoint sets of IDs). Extract every row on a page
before clicking "Siguiente" — there's no way to reconstruct an earlier page
without re-running the whole filter sequence.
