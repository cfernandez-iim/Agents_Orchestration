# Portal mechanics — extensively tested 2026-08-19, scan NOT yet completed

Search, pagination and card extraction are all **confirmed working**. What is
**not** solved is producing an output of the same quality as the other three
territories — see "The unsolved problem" at the bottom. Read this whole file
before attempting a run; it encodes a long, expensive debugging session and
several traps that cost hours.

## The results page lives in an iframe — this caused most of the early confusion

`document.body.innerText` on the outer page is ~474 characters of header and
footer. **The entire results app is inside `#form-iframe`.** Everything —
the search input, the result cards, the paginator, the result count — must be
reached through:

```js
const doc = document.getElementById('form-iframe').contentDocument;
const win = document.getElementById('form-iframe').contentWindow;
```

Same-origin, so this is directly accessible. Reading the outer document makes
a working page look broken and empty.

## Entry point — SUPERSEDED 2026-08-26, kept for reference

**The directive now says to go straight to
`https://www.mercadopublico.cl/Home/BusquedaLicitacion` and use that page's
own search bar ("¿Qué deseas buscar?").** Everything in this section describes
the *Home page* entry route instead. It is retained because it documents the
POST mechanism and the quote-mangling source, both of which explain past
failures — but the Home-page box is no longer the intended entry point. Note on the old "empty shell" caveat: **it did not reproduce on
2026-08-26.** A direct load of `/Home/BusquedaLicitacion` rendered a fully
working page — iframe, search box, `$.Busqueda`, and 10 default cards. The
direct-load route is confirmed usable; the empty-shell behaviour recorded
below appears not to be a reliable property of the page.

### Original Home-page entry notes

The results page is reached by a **POST** form submit, which is why every
GET-based attempt failed:

- `https://www.mercadopublico.cl/Home/BusquedaLicitacion` loaded directly
  renders an **empty shell** — the POST body carries the query, not the URL.
- Passing the query as a GET parameter (`?QSearch=transporte`) is **ignored**.
- On `https://www.mercadopublico.cl/Home#` the form is `#formBusqueda`
  (`method="post"`, action `/Home/BusquedaLicitacion`) carrying an
  `__RequestVerificationToken`. Its visible input `#txtBuscar` has **no
  `name`**, so it is never submitted directly — `#btnBuscar`'s handler
  injects the real hidden fields (`QSearch`, `QOrigen`) and then submits.

**Reliable entry (strongly preferred):** call the page's own function
directly instead of clicking anything —

```js
redireccionABusquedaElasticSearch('trafico', '1');   // term, QOrigen
```

Clicking the magnifying glass works only intermittently: it silently failed
roughly half the time across this session, with no console error and no
overlay, and no amount of re-`find`ing the element made it dependable.
Calling the function worked first time, every time.

Once on the results page, **stay there** — never navigate away, and drive
everything else through the iframe (below).

### Root cause of the broken quoting, from the source

`redireccionABusquedaElasticSearch` contains:

```js
if (qParam.indexOf('"') >= 0) {          // any double-quote present?
    qParam = qParam.replace(/"/g, "");   // strip every quote
    qParam = '&quot;' + qParam + '&quot;';// wrap the WHOLE string in one pair
}
```

So `"peaje" or "energia"` becomes the single literal phrase
`&quot;peaje or energia&quot;` — which matches nothing. This is the confirmed
mechanism behind the zero-result behaviour documented below, not a guess.
Never put a double-quote in a query for this portal.

## Searching and paginating programmatically (reliable)

```js
doc.getElementById('textoBusqueda').value = 'trafico';
win.$.Busqueda.iniciarBusqueda();          // run the search
win.$.Busqueda.buscar(n);                  // go to page n
```

- Cards: `doc.querySelectorAll('.lic-bloq-wrap')`, 10 per page.
- Active page: `doc.querySelector('.paginador li.current')` — **poll this
  until it equals your target page** before extracting. Without that check,
  extraction silently reads the previous page and whole pages get skipped.
- Detail URL, from each card's title-link `onclick`
  (`$.Busqueda.verFicha('...')`), follows the pattern
  `https://www.mercadopublico.cl/Procurement/Modules/RFB/DetailsAcquisition.aspx?idlicitacion={ID}`
  — recorded for the output; **do not open these**, the scan is list-only.

### Trap: the result count is stale unless you cross-check it

The header reads `Se han encontrando N resultados para la búsqueda de X.`
Reading `N` too early returns the **previous query's** count. A 2.2-second
wait was not enough and produced wrong numbers throughout an entire pass
(`transito` was measured as 11; its real count is 51).

**Always confirm the header names your own search term before trusting N:**

```js
const m = doc.body.innerText.match(
  /encontrando\s*(más de\s*)?(\d[\d.]*)\s*resultados para la búsqueda de ([^.]+)\./i);
if (m && m[3].trim().toLowerCase() === kw.toLowerCase()) { /* N is m[2] */ }
```
Poll that in a loop (~600 ms, up to ~12 s). Zero results instead render
"no se han encontrado".

### Trap: in-page state gets wiped without warning

`window.*` variables were silently cleared **three separate times** mid-run,
losing accumulated harvests (once at 984 items, once at 141). The page
appears to self-reload periodically. **Persist to `localStorage`**, which
survives it:

```js
const K='iimChile2026';
const load=()=>JSON.parse(localStorage.getItem(K)||'{}');
const save=o=>localStorage.setItem(K, JSON.stringify(o));
```

### Trap: long sessions degrade

CDP `Runtime.evaluate` calls started timing out at 45 s as the session went
on, eventually on as little as two page navigations. Note the script usually
**keeps running in the page** after the tool call times out, so check
progress rather than assuming failure and redoing work. Keep each call small
(one search, or 2–3 pages).

## Query syntax — CORRECTED 2026-08-26

**The quoted-OR syntax works.** This supersedes the 2026-08-19 conclusion
below, which was measured against the wrong search box.

Verified on the **results page** box ("¿Qué deseas buscar?", `#textoBusqueda`,
submitted via `$.Busqueda.iniciarBusqueda()`):

| Query form | Result |
|---|---|
| Full 16-term config query, each term quoted, joined by unquoted `or` | **865** — works |
| `"servicio de"` vs `"de servicio"` (same tokens, different order) | **1,986 vs 291** — proves genuine phrase matching, not token-OR |
| A single quoted phrase with **no** `or` in the string | **0** — the `or` is load-bearing |
| `trafico` (bare word) | 40 |
| `trafico energia` (bare, space-separated) | 487 — space is OR |
| `estudio de trafico` (bare, unquoted phrase) | 4,391 — OR-explodes |

**The 2026-08-19 measurements that said quoting returns zero were taken on
the Home-page box**, whose `redireccionABusquedaElasticSearch` strips quotes
and re-wraps the entire input as one literal phrase (source quoted earlier in
this file). That function is not in the path when you use the results-page
box. The lesson worth keeping: on this portal, *which box you type into*
changes the query semantics.

Matching is accent-insensitive (`trafico` and `tráfico` return the same set).

### Scale of the configured query

The full 16-term config query returns ~865 results (≈87 pages). Dropping the
six generic terms (`energía`, `plan`, `transporte`, `infraestructura`,
`asesoría`, `consultoría`) and keeping the ten domain terms returns **22
results (3 pages)** — measured 2026-08-26. Propose that narrowing rather than
adopting it unilaterally; see `../SKILL.md`.

## Verified result counts (cross-checked, 2026-08-19)

| Term | N | Term | N |
|---|---|---|---|
| `peaje` | 0 → **6 on 2026-08-26** | `concesion` | 38 |
| `aforo` | 1 | `trafico` | 40 |
| `autopista` | 1 | `transito` | 51 |
| `movilidad` | 18 | `vialidad` | 55 |

Measured **before** the cross-check fix and therefore unreliable — re-measure
before use: `carretera` ~108, `demanda` ~68, `factibilidad` ~11.

Generic terms are unusable on this portal: `plan` 108, `estudio` 69,
`consultoria` 131, `asesoria` 89, `energia` 138, `transporte` 356,
`proyecto` 455, `asistencia tecnica` 405, `apoyo tecnico` 369. A harvest
across the eight least-bad of those reached **984 unique records** and the
two-term exclusion list removed only **23 of them (2.3%)** — the exclusion
list cannot carry the filtering load here the way it does elsewhere.

## The unsolved problem: the portal matches content you cannot see

This is the real blocker, and it is not a bug to fix — it is what the portal
does.

The search matches deep tender content (line items, full descriptions), not
just the title shown on the result card. Confirmed examples, both verified
with a clean 6-second wait:

- `aforo` → 1 result: *"ADQUISICION DE INSUMOS DE MEDIOS DE CULTIVOS"*.
  A genuine match: in laboratory Spanish *aforo* means volumetric
  calibration (*matraz de aforo* = volumetric flask). Right word, completely
  wrong domain.
- `autopista` → 1 result: *"Libros Digitales BP digital"*. Nothing about
  highways is visible anywhere on the card.

Consequences, and why this matters more than it first appears:

1. **Madrid's "harvest everything, then match keywords locally" strategy
   does not transfer.** There, the match basis is the visible title, so local
   substring matching both filters and explains each hit. Here the match
   basis is invisible, so local title-matching would discard genuine hits and
   could never produce a truthful `matched on:` line.
2. **Relevance cannot be judged from the list card.** For a large share of
   results there is no way to tell from the list why the tender matched, or
   whether it is remotely in scope, without opening its detail page — which
   the skill forbids, and which would mean hundreds of page loads.

So a list-only scan of this portal cannot reach the curation quality the
Madrid, Galicia and Andalucía scans deliver. That is a property of Mercado
Público, not of the approach taken.

## Site availability — it went down mid-session

At the end of the 2026-08-19 session the whole site began returning
**HTTP 503 "Service Unavailable"**, on `/Home` as well as the results page.
The portal's own banner earlier that day had announced scheduled maintenance
for **Wednesday 19 August, 21:00–23:00** ("no estará disponible el Módulo
para Ofertar"), so the outage is plausibly that window rather than anything
caused by the scan. Check the site is actually up before concluding the
mechanics above are broken — and note that the progressive slowdown observed
earlier (CDP timeouts creeping up) may have been the site degrading ahead of
the maintenance window rather than a client-side problem.

## Recommended next step: the results export

The results page offers **"Descargar resultados — se descargarán los primeros
1.000 resultados"**. That is very likely the correct tool for this portal: it
would return all fields for up to 1,000 results in one action, sidestepping
pagination, the state-wipe problem, the session degradation, and quite
possibly exposing the description/line-item text that the list view hides —
which would fix the relevance problem above.

It was **not used**, deliberately: triggering it saves a file, which requires
the user's explicit permission first, and the same restraint was applied to
Andalucía's CSV export. Ask before using it. If the export turns out to be a
plain GET endpoint, fetching and parsing its text in-page (no file saved)
would be preferable and would not need that permission — worth checking, as
the link's handler was not successfully inspected before the session
degraded.

## State of the harvest at the time of writing

Nothing was written to `knowledge/`. The only harvested data is whatever sits
in `localStorage['iimChile2026']` in that browser tab: about 20 `trafico`
records. Treat it as scratch, not as a result — and note that earlier,
larger harvests in this session are known to have contained mis-tagged
keyword attributions from the stale-count trap before it was diagnosed.
