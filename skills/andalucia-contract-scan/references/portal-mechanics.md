# Portal mechanics — verified 2026-08-19, extended 2026-08-24

Confirmed against the live site across two full runs. Supersedes the earlier
DRAFT, which survived on disk longer than it should have: A1's Notes claimed
from 2026-08-19 that this file reflected the verified run, but the rewrite was
never actually made — the draft sat here until the 2026-08-24 scan caught the
discrepancy. Treat the contents below as observed fact; anything not stated
here was not tested.

## URL — confirmed, GET-driven

```
https://www.juntadeandalucia.es/haciendayadministracionpublica/apl/pdc-front-publico/perfiles-licitaciones/licitaciones-publicadas?busquedaGlobal=&numeroExpediente=&tituloExpediente=&provinciasTM=-1&tiposContratoTM=-1&importeDesde=&importeHasta=&formasPresentacionTM=-1&organismo=-1&organismo2=-1
```

Every filter is a GET parameter, so the target state can be built directly in
the URL — no dropdown interaction required. The page title is "Licitaciones
**en plazo de presentación de ofertas**", i.e. it is already restricted to
tenders still open for submission; no separate status filter is needed.

## Contract type — set it in the URL

`tiposContratoTM` holds the contract type. **`SERV` is Servicios** (confirmed
by reading the `#tipoContratoTM` option values). Navigate straight to the URL
with `tiposContratoTM=SERV`; the dropdown then displays "Servicios" without
being touched.

Full option set, for reference: `ADMESP` Administrativo especial, `ARRED`
Arrendamiento, `COLABPUBPR` Colaboración Sector Público Privado, `CPI` Compra
Pública Innovación, `CONOBR` Concesión de Obras, `CONOBRPUB` Concesión de
obras públicas, `CONSERV` Concesión de servicios, `GESSERVPUB` Gestión de
servicios públicos, `OBRA` Obras, `PAT` Patrimoniales, `PRIV` Privado,
**`SERV` Servicios**, `SUM` Suministros, `-1` Todos los tipos.

The form's selects (`#tipoContratoTM`, `#lugarEjecucionTM`, the "Mostrar"
page-size control) are **genuine native `<select>` elements** — `form_input`
works on them. This is unlike Galicia's multiselect widgets and unlike this
portal's own pagination (below).

## Results table

A real `<table>`, 10 rows per page by default, with these `<th>` columns:

| Column | Contents |
|---|---|
| Nº de expediente y título | File number + description, linked |
| Tipo de contrato | e.g. `Servicios` |
| Órgano de contratación | Hiring entity |
| Importe licitación | Amount (`(*)` = amount excluding VAT) |
| Fecha fin presentación | **Submission deadline — present on the list**, unlike Galicia |
| Estado | e.g. `Publicada` |

Detail links resolve to
`/haciendayadministracionpublica/apl/pdc-front-publico/perfiles-licitaciones/detalle-licitacion?idExpediente={id}`.
Recorded for output only — the scan stays list-only.

## Pagination is broken — do not rely on it

**Confirmed 2026-08-24, and this is the important operational finding.**

- The Angular/PrimeNG page buttons carry no `href` and no `onclick`; a
  `find`-and-click on "SIGUIENTE" is unreliable and frequently silent.
- Worse: **paging does not actually change the rows.** Walking all 20 pages
  returned the same first 10 records every time — 200 rows collected, 10
  unique. A `page=N` URL parameter is likewise ignored.
- **Verification trap:** navigation wipes `window` variables, so a naive
  "did the rows change?" check can report success against a cleared store.
  Use `localStorage` when verifying across page changes, or the check itself
  will produce a false positive (this happened on the 2026-08-24 run before
  it was caught and redone).

### What works instead

1. **Page size.** Set the "Mostrar" `<select>` to `100` (options: 10 / 50 /
   100). A native select, so `form_input` works. This alone turns ~200
   results into 2 notional pages and reliably yields the first 100.
2. **Partition the result set with GET filters** to reach everything past the
   first 100 — the 2026-08-24 run partitioned on `provinciasTM` (the 9
   Andalusian provinces: `04` Almería, `11` Cádiz, `14` Córdoba, `18`
   Granada, `21` Huelva, `23` Jaén, `29` Málaga, `41` Sevilla, `98` No
   provincializable), then further on `formasPresentacionTM` and amount
   bands, and de-duplicated across partitions.

### Known residual gap

Partitioning got 190 of 191 reported records. One record carries no province
and no amount, so it falls outside every partition and never appears within
the first 100 under any sort order. Reaching it would mean iterating all ~34
`organismo` values or using the CSV export. Budget for a ~0.5% shortfall, and
**report the gap explicitly** rather than presenting the harvest as complete.

## Export exists but is off-limits without permission

A "Descarga de datos → Descargar CSV" control exists and would sidestep both
the pagination defect and the residual gap. It has deliberately **not** been
used: triggering it saves a file, which requires the user's explicit
permission first, and there is no reliable way to confirm afterwards that a
click did not silently write one. Ask before using it.

## Data-quality note

At least one record (expediente id `000000000011`) has a placeholder-looking
id and **no closing date**, despite passing the "en plazo" filter. Seen on
both the 2026-08-19 and 2026-08-24 runs, so it is persistent, not transient.
Flag such records in the output rather than treating them as ordinary
opportunities.
