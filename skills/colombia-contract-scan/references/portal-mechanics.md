# Portal mechanics — VERIFIED 2026-09-09

Confirmed against the live site on 2026-09-09: a full 13-keyword scan ran end
to end and returned 120 unique records. Everything below is observed, not
transcribed. Where the owner's original recipe was wrong, this file says so
and gives the correction — the recipe was wrong in three material ways.

## The reCAPTCHA gate was transient, not permanent

The 2026-09-08 attempt was blocked by a Google reCAPTCHA v2 interstitial at
`/Public/Common/GoogleReCaptcha/Index`. **On 2026-09-09 it did not appear** —
the entry URL loaded the search form directly. That matches the widget's own
error on the failed day ("Este sitio supera la cuota gratuita de reCAPTCHA
Enterprise"), i.e. the portal had exhausted its captcha quota.

**Operational consequence:** the gate can reappear. If it does, that is not a
permanent block — retry later. Never solve, bypass or work around it; stop and
report. No account is needed either way: `Page=login` in the entry URL is a
theme/context parameter, not an authentication requirement, and the search
lives under `/Public/`. It can be omitted with no effect.

## Entry point

```
https://community.secop.gov.co/Public/Tendering/ContractNoticeManagement/Index?currentLanguage=es-CO&Country=CO&SkinName=CCE
```

Agencia Nacional de Contratación Pública — Colombia Compra Eficiente (CCE);
platform is VORTAL. Loads the advanced search form directly.

## The three recipe corrections that matter

### 1. The keyword field is `Descripción`, NOT "Datos de proceso"

**This was the single blocking error.** "Datos de proceso" is a *section
heading* in the form, not an input. There *is* an input whose internal id
looks like it (`txtProcedureDataAdvancedSearch`) and it accepts text happily —
but it returns **zero results** for `Plan`.

The keyword field is **`txtDescription`** (labelled `Descripción`). The page
states its own search covers "los campos «Referencia» y «Descripción»".

How this was diagnosed, because the method generalises: searching with the
keyword field *cleared* returned results normally. That isolated the failure
to the field rather than to `Estado` or the date window — a zero-result search
with several filters set tells you nothing until you remove them one at a time.

### 2. There are two `Buscar` buttons — use `btnSearchButton`

| Button | Action | Use |
|---|---|---|
| `btnGoButton` | `QuickSearchAjax` | Quick search at the top. **Ignores the advanced form's filters.** |
| **`btnSearchButton`** | `AdvancedSearchAjax2` | **The advanced search. This is the one.** |

A natural-language `find` for "the Buscar button" returns the *quick search*
one, which appears to do nothing because it discards the filters. Address
`btnSearchButton` by id.

### 3. Date format is `D/MM/YYYY h:mm AM|PM`

Twelve-hour clock with AM/PM, no leading zero on the day — e.g.
`9/06/2026 9:21 AM`. Not `DD/MM/YYYY hh:mm`, and the recipe's
`DD/MM,YYYY hh:mm` comma was indeed a typo.

## Field reference (all observed)

| Field | Id | Notes |
|---|---|---|
| Descripción (keyword) | `txtDescription` | **The keyword field.** One keyword per search |
| Estado | `selRequestStatus` | `Publicado` = **`50`**. Others: 60 en evaluación, 70 adjudicado, 100 cancelado, 210 obsoleto |
| Fecha de publicación desde | `dtmbPublishDateFrom_txt` | **Pre-populated by the portal** with today − 3 months |
| Fecha de publicación hasta | `dtmbPublishDateTo_txt` | Empty by default |
| **Fecha de presentación de ofertas desde** | **`dtmbTendersDeadlineFrom_txt`** | **The deadline floor — see below** |
| Fecha de presentación de ofertas hasta | `dtmbTendersDeadlineTo_txt` | Empty by default |
| Número del proceso | `txtProcedureNumber` | — |
| Región | `txtRegion` | — |
| Tipo de proceso | `selProcedureType` | 19 options (Licitación pública, Concurso de méritos, Mínima cuantía, …) — untested as a filter, but a plausible future narrowing lever |
| Buscar (advanced) | `btnSearchButton` | — |

Setting `selRequestStatus.value` in script and dispatching `change` works —
it is a genuine native `<select>`, unlike Galicia's multiselect. **All filters
survive each `Buscar`**, verified across all 13 keyword passes.

## The deadline floor belongs upstream — this is the important finding

The recipe never mentioned `Fecha de presentación de ofertas **desde**`. It is
a *lower* bound on the submission deadline, which is exactly what A1's
five-working-day floor needs, and it solves three problems at once:

1. **It implements the floor in the query.** No post-filtering.
2. **It collapses the volume.** With `desde = 16/09/2026`, the keyword
   `Estudio` went from **188+ rows to 8**. Across all 13 keywords the whole
   scan came to 120 records instead of the low thousands it was heading for.
3. **It removes the missing-deadline problem.** Measured *before* the filter
   was applied: **206 of 285 rows (72%) had no deadline at all** (`-` in the
   column). A1's rule is that a missing date must be *kept and flagged*, never
   dropped — so post-filtering would have produced an output dominated by
   records with no deadline, which A2 then cannot score. With the floor in the
   query those rows never arrive: **0 of 120 records lacked a deadline.**

So: **set `dtmbTendersDeadlineFrom_txt` to the floor date and leave both
original recipe bounds empty.** Do not set `hasta` to +7 days (it overlapped
the floor by one day) and do not set `publicación desde` to *now* (it would
exclude everything already published).

The portal's own default 3-month publication window is left as it comes; the
page says as much: "la visualización de los procesos de esta sección
corresponde a los últimos 3 meses".

## Results table

Table id ends `grdResultList_tbl` (full id is long and generated). Data rows
are those with ≥ 6 `<td>`. Cell order:

| Index | Column |
|---|---|
| 0 | País (flag, empty text) |
| 1 | Entidad Estatal |
| 2 | Referencia |
| 3 | **Descripción** |
| 4 | Fase actual |
| 5 | Fecha de publicación |
| 6 | **Fecha de presentación de ofertas** — `-` when unset |
| 7 | Cuantía (`COP`, or `Sin documento`) |
| 8 | Estado |
| 9 | `Detalle` link |

Descriptions on the card appear **truncated at ~200 characters** for the
longer ones (consistent with Galicia's defect). The scan matched on the
portal's own search rather than local text matching, so this did not affect
recall here — but it does mean the description written to the output file may
be clipped. Worth revisiting if local matching is ever added.

## Links are not hrefs — reconstruct them

Each `Detalle` anchor is `javascript:void(0)` and calls
`createAndOpenSupportModal`. The process id is in the `onclick` attribute:

```
windowURL: '/Public/Tendering/OpportunityDetail/Index'
  + '?' + 'noticeUID=' + 'CO1.NTC.10863823'
  + '&' + 'isFromPublicArea=' + 'True'
  + '&' + 'isModal=' + 'true' + '&asPopupView=true'
```

Extract the `noticeUID` with `/'(CO1\.NTC\.\d+)'/` and build:

```
https://community.secop.gov.co/Public/Tendering/OpportunityDetail/Index?noticeUID=<UID>&isFromPublicArea=True&isModal=False
```

`isModal=False` so the link opens as a full page rather than a modal fragment.
`noticeUID` is also the right de-duplication key across keyword passes.

## `Ver más` — appends, does not paginate

A plain clickable element whose text is exactly "Ver más". Each click
**appends** rows to the same table. Click until it stops appearing *or* until
the row count stops changing — both terminate; the row-count check is the
safer guard. Allow ~2.5 s per click. Harvest after the appends are done, not
between them.

Observed click counts at floor `16/09/2026`: `Plan` 7 clicks → 43 rows,
`Transporte` 5 → 30, `Estudio` 1 → 8. Without the floor, `Plan` needed 20+
clicks and was still growing at 188 rows.

## CDP timeouts

The 45-second `Runtime.evaluate` limit is easy to hit here because each
`Ver más` click costs ~2.5 s. **Run one keyword per tool call**, and split
search from pagination for the big keywords. As on Chile, the in-page script
usually keeps running after the tool call reports a timeout — check the store
before redoing work. The harvest was accumulated in `localStorage`
(`iimCO0909`) for the same reason.

## Result counts, 2026-09-09 (floor 16/09/2026, Estado=Publicado)

| Keyword | Unique | Keyword | Unique |
|---|---|---|---|
| Plan | 40 | Energía | 5 |
| Estudio | 27 | Asesoría | 1 |
| Transporte | 27 | Apoyo Técnico | 1 |
| Consultoría | 13 | Estacionamiento | 1 |
| Movilidad | 8 | Parqueadero | 1 |
| Proyectos | 6 | Asistencia Técnica | 0 |
| | | Parking | 0 |

**120 unique** after de-duplication; 97 in scope, 23 tripped the exclusion
list.

### Keyword quality notes

- **`Plan` is the worst offender in Colombia.** It fires on **PLANTA** —
  planta de tratamiento, planta eléctrica, plantas ornamentales, planta
  física — and on `PLANEACIÓN` and `PLAN DE MEDIOS`. It contributed 40 of the
  97 in-scope records and most are irrelevant. Consider dropping it for this
  territory.
- **`Transporte`** fires overwhelmingly on **transporte escolar** (school bus
  services), which is operational and out of scope.
- **`Asistencia Técnica` and `Parking` returned zero.** `Parking` is English
  and rare in Colombian notices, as anticipated — it is the cheapest term to
  drop if pass count becomes a problem.
- **`Parqueadero` earned its place**: its single hit would have been missed by
  the Spanish-Spanish `Aparcamiento`.
- The scan's best find came from `Movilidad` — a household mobility survey for
  Bogotá worth 5.8bn COP.

## Untested

- `Tipo de proceso` as a narrowing filter (19 options available)
- `Región` filter
- Whether any results export exists (not looked for; a download would need
  the owner's permission anyway)
- Whether the description on the detail page is fuller than the ~200-char card
  text (would require opening a process, which the skill forbids)
