---
name: madrid-contract-scan
description: Scans the Comunidad de Madrid public contracting portal (contratos-publicos.comunidad.madrid) for live "Servicios" tender opportunities matching a saved keyword list, prunes out-of-scope ones, and returns a .txt list of links, titles and submission deadlines. Use this skill whenever the user mentions Madrid tenders, licitaciones, contratos públicos, "contratación pública de Madrid", the Madrid contracting portal, checking for new contract opportunities, business-development pipeline scanning, or asks what public tenders are open right now — even if they don't name the portal or ask for a .txt file. Also use it when they say things like "check for new opportunities", "any new licitaciones this week", "run the Madrid scan", or paste a contratos-publicos.comunidad.madrid link. Requires browser automation (Claude in Chrome).
---

# Madrid public contracting portal scan

## What this is for

Rafa uses this to keep a business-development pipeline warm. The Comunidad de
Madrid publishes new tenders continuously, and the ones worth chasing are
consulting-and-studies work in energy, transport and mobility — not construction
execution, not facilities management, not healthcare. The portal has no saved
searches and no alerts, so the scan has to be re-run by hand. That's what you're
automating.

Two things follow from the purpose, and they should guide your judgement
throughout:

- **A missed opportunity costs far more than a noisy one.** When in doubt about
  whether something is in scope, keep it and flag it. Never silently drop a
  borderline match.
- **The links are the product.** A beautifully formatted list with a broken or
  missing URL is worthless — the user's next action is always to click through
  and read the tender documents.

## Before you start

Read `references/keywords.md`. It holds the search keywords and the exclusion
filters, and it is the file the user edits when their focus shifts. Never
hard-code the lists from memory — read them each run so an edit takes effect
immediately.

You also need today's date in `DD/MM/YYYY` form, because the scan only wants
tenders still open for submission.

## Browser workflow

Load the Chrome tools you need in one `ToolSearch` call, then navigate to:

```
https://contratos-publicos.comunidad.madrid/contratos#busqueda-avanzada
```

Take a screenshot after loading. The portal is a Drupal site whose layout shifts
between releases, so trust what you see on screen over the coordinates described
below. The Spanish field labels are stable, though — use `find` on the label text
to locate a control rather than guessing at pixel positions.

### Set up the advanced search

1. **Deadline floor.** Click the field labelled `Fecha límite de presentación
   (desde)` — a text input with a calendar icon on its right edge. A month grid
   opens; today's number is highlighted. Click it. This restricts results to
   tenders whose submission window is still open. If the calendar widget misbehaves,
   typing the date directly into the input as `DD/MM/YYYY` usually works and is
   worth trying before fighting the picker.

2. **Contract type.** Find the `Tipo de contrato o encargo` dropdown, which reads
   `- Cualquiera -` by default, and choose `Servicios`. The other options (Obras,
   Concesión de obras, Concesión de servicios, Suministro, Gestión de Servicios
   Públicos, Administrativo Especial, Patrimonial, Otros) are all out of scope —
   consulting and studies are procured as Servicios.

3. **Run it.** Scroll to the bottom right of the advanced search panel and click
   the blue magnifying-glass `Buscar` button. Don't click `Limpiar` next to it —
   that wipes the form.

Screenshot the results and confirm the filters actually applied before going
further. A form that silently reset is the most common failure here, and every
downstream step inherits the mistake.

### Harvest the whole result set, then match keywords yourself

Don't loop the results-page search box once per keyword. Submitting the advanced
search turns every filter into a plain GET query string, which means the entire
`Servicios` result set is reachable by appending `&page=N` to the URL you land on.
Fetching all of it and matching the keywords locally is both faster and more
complete: the portal's own text index misses matches, and ten sequential box
searches cost ten round-trips to cover the same ground. A typical run is around a
hundred tenders across eleven pages — small enough to hold all at once.

Read `references/portal-mechanics.md` for the DOM selectors, the pagination
pattern, and the harvest script that works around the CDP execution timeout.
Those details were established against the live site and will save you from
rediscovering them.

Once you have every record, match locally on the tender title:

- Normalise both sides before comparing — strip accents and lowercase — so
  `Energía` matches `energia` and `GESTIÓN` matches `gestión`. This is why the
  portal's inconsistent handling of diacritics stops mattering.
- Match on substrings, which means a short keyword like `Plan` also hits
  `Planta de tratamiento` and `imPLANtación`. Don't fight it — keep the match and
  sort it out at the filtering stage.
- De-duplicate on `Número expediente`, the portal's unique identifier.

Reconcile your count against the total the portal reports (`Filtrar (N
resultados)`) before moving on. If you're one or two short, you've almost
certainly filtered out a legitimately short title — some tenders are named things
like `Codificación Clínica`, barely twenty characters. A silent shortfall here is
exactly the kind of miss this scan exists to prevent, so chase the discrepancy
rather than rounding it off.

## Capture each opportunity

Every result card carries these fields. Capture all of them internally even
though the final output only shows three — you need the entity and the
description to apply the exclusions, and the expediente number to de-duplicate.

| Field | Spanish label on the card |
|---|---|
| Contract description | the blue hyperlinked title |
| Link | the `href` behind that title |
| Last update | `Fecha y hora de la última actualización:` |
| Publication type | `Tipo de publicación:` |
| File number | `Número expediente:` |
| Hiring entity | `Entidad Adjudicadora:` |
| Contract type | `Tipo de contrato:` |
| Submission deadline | `Fecha límite de presentación:` |
| Status | `Estado o situación:` |

Resolve links to absolute URLs. Card titles often carry relative hrefs like
`/contratos/-/contrato/...`; prefix them with
`https://contratos-publicos.comunidad.madrid` so the user can click straight from
the .txt. Verify at least one link before writing the file — a systematic prefix
mistake ruins the whole output.

## Apply the exclusions

Drop an opportunity when any exclusion term from `references/keywords.md` appears
in either the **contract description** or the **hiring entity**. The entity
matters because healthcare work is out of scope no matter how the title is
phrased — a tender from `Hospital Universitario La Paz` is out even if its
description is a clean keyword match.

Match case- and accent-insensitively: `gestión`, `Gestion` and `GESTIÓN` are the
same term.

Then use judgement on the residue. Two situations deserve special handling
instead of a silent drop:

- **Ambiguous exclusions.** `Plan de gestión de la movilidad` contains `Gestión`,
  but it is a mobility planning study — exactly the target work. When the
  exclusion term is describing something other than the nature of the contract,
  keep it and note why.
- **Spurious keyword hits.** `Planta de tratamiento de residuos` matched only
  because `Plan` is a substring. It isn't a consulting opportunity, but you
  shouldn't be the one to decide that unilaterally.

Put both kinds in a `PARA REVISAR` section at the end of the output rather than
discarding them. Ten seconds of the user's eyes is cheap; a lost tender isn't.

## Deadline floor — applies to this scan's output

Per `agents/A1-tender-scout/CLAUDE.md` (rule set 2026-09-08), anything closing
in **fewer than 5 working days** — counted Monday–Friday from the day after
the run — and anything already expired is **excluded from the output**. A
tender closing inside a working week cannot be turned into an offer in time.

**Apply it upstream.** This portal takes the submission-date floor as a query
parameter, so set `fin_presentacion` to **today + 5 working days** instead of
harvesting everything and discarding afterwards — fewer rows fetched, same
result. Confirm the resulting URL carries the shifted date before trusting the
result set.

Rules that apply in every case:

- An entry with a **blank or missing closing date** is kept and flagged
  (`sin fecha de cierre`). A missing date is not a short deadline — never drop
  on missing data.
- **Report the excluded count**, splitting under-floor from already-expired,
  and state `matched` (what the keywords found) separately from `reported`
  (what survived the floor). The gap must always be visible, never silent.

## Output

Write a plain-text file named `licitaciones-madrid-YYYY-MM-DD.txt`. If no file
tool is available in the current surface, print the same content in a single
copyable code block instead.

```
LICITACIONES COMUNIDAD DE MADRID — [DD/MM/YYYY]
Tipo de contrato: Servicios | Fecha límite desde: [DD/MM/YYYY]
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
   Motivo: [why it's uncertain — e.g. "contiene 'Gestión' pero es un
   estudio de movilidad"]
   [absolute URL]
```

Sort the in-scope list by submission deadline, soonest first — that's the order
the user acts in. Keep the header block even when there are no results, so a
quiet week is visibly a completed scan rather than a failed one; write
`Resultados: 0 en alcance` and say plainly in your reply which keywords you
searched.

Alongside the file, give a two-or-three-sentence summary in chat: how many
opportunities, which deadlines are imminent, and anything that stands out.

## When things go wrong

The portal is occasionally slow and sometimes returns a blank results area while
still loading. Screenshot again after a few seconds before concluding there are
no results.

If a step fails twice — the calendar won't open, the dropdown won't accept a
selection, results never render — stop and tell the user what you tried and what
you saw, rather than cycling on the same click. Partial output with an honest
account of the gap is far more useful than a confident empty list.
