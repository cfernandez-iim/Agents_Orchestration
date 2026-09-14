---
name: chile-contract-scan
description: Scans the Chilean public procurement portal Mercado Público (mercadopublico.cl) for live tender opportunities matching a saved keyword list, prunes out-of-scope ones, and returns a .txt list of links, contract names and closing dates. Use this skill whenever the user mentions Chile tenders, licitaciones chilenas, Mercado Público, ChileCompra, checking for new contract opportunities in Chile, business-development pipeline scanning, or asks what public tenders are open right now in Chile — even if they don't name the portal or ask for a .txt file. Also use it when they say things like "check for new opportunities in Chile", "any new licitaciones this week", "run the Chile scan", or paste a mercadopublico.cl link. Requires browser automation (Claude in Chrome).
---

# Mercado Público (Chile) contract scan

## What this is for

Rafa uses this to keep a business-development pipeline warm, the same way
`madrid-contract-scan` and `galicia-contract-scan` do for their portals. Chile
runs its entire public procurement system through one national portal,
Mercado Público, and the ones worth chasing are consulting-and-studies work
in energy, transport and mobility — not construction execution, not
facilities management.

Two things follow from the purpose, and they should guide your judgement
throughout — the same two that govern the Madrid and Galicia scans:

- **A missed opportunity costs far more than a noisy one.** When in doubt
  about whether something is in scope, keep it and flag it. Never silently
  drop a borderline match.
- **The links are the product.** A beautifully formatted list with a broken
  or missing URL is worthless — the user's next action is always to click
  through and read the tender documents.

## Query syntax — VERIFIED WORKING 2026-08-26

Search terms come from **`references/keywords.md`** (a Chile-specific list of
nine terms, set 2026-08-26), read at run time. Each term is wrapped in double
quotes and the terms are joined by an unquoted `or`:

```
"estudio de tráfico" or "tráfico y demanda" or "peaje" or "plan" or ...
```

`references/keywords.md` is the source for **both** the search terms and the
exclusion list. Do **not** read search terms from config's `keywords.Spanish`
— that array is shared with the Spanish territories and Chile's list is
deliberately different.

**This was confirmed live on 2026-08-26 and it reverses the earlier
"quoting is broken" finding.** The full 16-term config query returned **865
results**, and phrase matching was proven genuine rather than merely
non-zero: the same two tokens in different orders return different counts
(`"servicio de"` → 1,986 vs `"de servicio"` → 291), which a token-OR could
not produce.

Why the earlier finding was wrong: it was measured against the **Home page**
box, whose submit function `redireccionABusquedaElasticSearch` strips every
quote and re-wraps the whole input in one pair. The **results page** box
("¿Qué deseas buscar?") submits through `$.Busqueda.iniciarBusqueda()`, a
separate code path with no such defect. The entry point is the whole
difference.

### The `or` is load-bearing — do not "simplify" the query

A single quoted phrase **with no `or` in the string returns zero**
(`"estudio de tráfico"` alone → 0). The syntax only works in multi-clause
form. Never reduce the query to one quoted phrase to "test" it — you will
get a false negative and conclude the syntax is broken again.

### Scale — narrowed 2026-09-08, but never stop for volume

The keyword list was narrowed on 2026-09-08 to the phrases that describe IIM's
actual practice (highway/tolling/T&R, energy generation and transmission,
feasibility, concession structuring, demand modelling). The six generic terms
that produced almost all the previous volume — `energía`, `plan`,
`transporte`, `infraestructura`, `asesoría`, `consultoría` — are gone. See
`references/keywords.md` for the list and the reasoning.

For reference, the volume this replaced: 866 results on 2026-08-26 and 920 on
2026-09-07, of which 904 fell into "en alcance" and only ~2% were removable by
the two-term exclusion list. The new list is **projected** to return in the
low tens to low hundreds — that is an estimate from prior single-word counts,
**not a measurement**. Record the real figure on the first run that uses it.

**The no-stop rule is unchanged and still binding.** Harvest and print the
full result set regardless of size. Narrowing the query and abandoning a
harvest are different things — volume is never a reason to stop. Only the
operational failures documented in this file (site down, a step failing twice,
unrecoverable session state) justify stopping.

### Deadline floor — applies to this scan's output

Per `agents/A1-tender-scout/CLAUDE.md`, anything closing in **fewer than 5
working days**, and anything already expired, is excluded from the output.
This portal's search box has no date filter, so apply the floor **after**
harvesting. Two rules that matter here:

- An entry with **no closing date** (`SIN FECHA EN EL LISTADO` — 6 such on the
  2026-09-07 run) is kept and flagged. A blank date is not a short deadline.
- Report the excluded count, splitting under-floor from already-expired. The
  2026-09-07 harvest contained expired entries, so this will not be zero.

## Two portal properties that still apply

1. **No contract-type filter.** There is no way to restrict to "Servicios" as
   Madrid, Galicia and Andalucía all do, so the exclusion list carries more of
   the filtering load here. If the query returns a very large set, say so —
   but harvest and classify all of it regardless (see the Scale rule above),
   however many rows that means.
2. **The portal matches content invisible on the result card** — line items
   and full descriptions, not just the title. `aforo` returned a lab-supplies
   tender (in laboratory Spanish *aforo* = volumetric calibration);
   `autopista` returned "Libros Digitales". Consequence: you often cannot tell
   from the list card *why* something matched. Populate `matched on:` only
   where the term genuinely appears in the visible title or description, and
   write `matched on: (no visible en el listado)` otherwise rather than
   inventing an attribution.

**Note on the exclusion list:** unlike Madrid and Galicia, Chile's exclusion
list only has two terms (`Ejecución`, `Gestión`) — no `Hospital`/`Salud`.
That's what was specified when this skill was built; if healthcare-sector
noise turns out to be a real problem on this portal, extending the list is a
config-file edit, not a directive change — see the note in
`references/keywords.md`.

## Before you start

Read `references/keywords.md` — it holds **both** the nine search terms and
the exclusion list. Read it at run time so an edit takes effect immediately.
Chile does **not** use config's shared `keywords.Spanish` array.

## Browser workflow

Load the Chrome tools you need in one `ToolSearch` call, then navigate
straight to the results page:

```
https://www.mercadopublico.cl/Home/BusquedaLicitacion
```

1. **Build the query.** Take the nine terms from `references/keywords.md`,
   wrap each in double quotes, and join them with an unquoted `or` —
   `"estudio de tráfico" or "estudio de viabilidad" or "movilidad" or ...`

2. **Search.** Use the search bar on this page labelled **"¿Qué deseas
   buscar?"** — not the Home page box. Type the query and submit it, then
   **verify the search actually ran** before doing anything else: the results
   header must name your own search string and report a count. Pressing Return
   did nothing on the Home box; if the same is true here, click the
   magnifying-glass icon.

   The results app lives inside an iframe — `document.body` on the outer page
   is nearly empty and will make a working page look broken. Reach everything
   through `document.getElementById('form-iframe').contentDocument` /
   `.contentWindow`. The search box inside it is `#textoBusqueda`, and
   `$.Busqueda.iniciarBusqueda()` submits.

3. **Check the result count before harvesting anything.** Cross-check it
   against your search term (see `references/portal-mechanics.md`) — read too
   early it returns the *previous* query's number. If the count is zero, stop
   and report the quoted-OR conflict described above — that is a genuine
   failure, not a volume judgment. If it runs to many hundreds (or more), that
   is expected: proceed and harvest all of it. **The result count is never,
   by itself, a reason to stop.**

4. **Harvest.** Cards are `.lic-bloq-wrap`, 10 per page. Paginate with
   `$.Busqueda.buscar(n)`, and **poll `.paginador li.current` until it equals
   your target page** before extracting — without that check whole pages are
   silently skipped. Accumulate into `localStorage`, not a `window` variable:
   in-page state has been observed to wipe itself mid-run.

5. **Never open an individual opportunity.** Stay in the results list — every
   field this skill outputs is on the card itself.

## Capture each opportunity

Each result card is expected to expose these fields, in this order:

| Field | Contents |
|---|---|
| ID Licitación | The tender's case number |
| Estado de la licitación | Status, shown in green |
| Nombre de la licitación | Title, shown in blue, linked to the full publication |
| Descripción de la publicación | Longer description |
| Monto | Estimated/budgeted amount |
| Fecha de publicación | Publication date |
| Fecha de cierre | **Submission deadline** — unlike Galicia, this portal does expose it directly on the list |
| Entidad | Hiring entity |
| Cantidad de compras efectuadas | How many purchases this entity has completed |
| Cantidad de reclamos por pago no oportuno | How many complaints this entity has for late payment |

Capture every field internally, even though the final output surfaces a
subset — the description and entity are needed to apply the exclusions, and
the two entity-reliability counts (compras efectuadas, reclamos por pago) are
worth passing through as-is: report them as raw facts for A2 to weigh, never
as a reason to drop or flag an opportunity yourself. That judgement call
belongs to A2, not A1.

Resolve links to absolute URLs if a card exposes a relative `href`. Verify at
least one link resolves before writing the file.

## Determine which keyword(s) matched

The portal's own search has already done the filtering, so this step only
labels — it never removes a result. For each harvested result, check which of
the nine `references/keywords.md` terms appear in the visible title or
description
(case- and accent-insensitive, substring match) to populate `matched on:`.

Because this portal matches text that is not shown on the card, a genuine hit
may show no visible match. Write `matched on: (no visible en el listado)` in
that case — never guess an attribution, and never drop the result for it.

## Apply the exclusions

Drop an opportunity when `Ejecución` or `Gestión` appears in the **contract
name**, **description**, or **entity**, matched case- and
accent-insensitively. Use judgement on the residue exactly as the other two
scans do — an exclusion term firing for an unrelated reason (e.g. "gestión"
inside a mobility-management planning study) goes to `PARA REVISAR` instead
of a silent drop, not a plain exclude.

## Output

Write a plain-text file named `licitaciones-chile-YYYY-MM-DD.txt`. If no file
tool is available in the current surface, print the same content in a single
copyable code block instead.

```
LICITACIONES MERCADO PÚBLICO (CHILE) — [DD/MM/YYYY]
Búsqueda: [la cadena exacta enviada al portal, tal cual]
Exclusiones: Ejecución, Gestión
Resultados: [N] en alcance | [M] para revisar
================================================================

1. [NOMBRE DE LA LICITACIÓN]
   ID: [ID Licitación]
   Entidad: [Entidad]
   Fecha de cierre: [DD/MM/YYYY]
   Monto: [Monto]
   Reclamos por pago no oportuno: [N]
   matched on: [keyword(s)]
   [absolute URL]

================================================================
PARA REVISAR ([M])

A. [NOMBRE DE LA LICITACIÓN]
   Fecha de cierre: [DD/MM/YYYY]
   Motivo: [why it's uncertain]
   [absolute URL]
```

Sort the in-scope list by closing date (`Fecha de cierre`), soonest first —
that's the order the user acts in. Keep the header block even when there are
no results, so a quiet week is visibly a completed scan rather than a failed
one.

Alongside the file, give a two-or-three-sentence summary in chat: how many
opportunities, which closing dates are imminent, and anything that stands
out — including any entity with a notably high "reclamos por pago no
oportuno" count, reported as a fact, not a recommendation.

## When things go wrong

If a step fails twice — the search box won't accept input, the magnifying
glass doesn't trigger a search, results never render, the `>` control
doesn't advance — stop and tell the user what you tried and what you saw,
rather than cycling on the same click. Partial output with an honest account
of the gap is far more useful than a confident empty list.
