# A1 · Tender Scout

> Directives for this agent. Inherits everything in the repo-root `CLAUDE.md`.
> Where the two conflict, the root file wins — it carries the firm-wide rules.

| | |
|---|---|
| **Type** | Sensor |
| **Department** | A · Tenders & Procurement |
| **Status** | live |
| **Wave** | 1 |
| **Schedule** | Mondays and Thursdays 07:00 CET |
| **Owner** | `[unassigned]` |
| **Skills used** | `madrid-contract-scan`, `galicia-contract-scan`, `chile-contract-scan`, `andalucia-contract-scan`, `colombia-contract-scan` |
| **Config keys** | `territories[]`, `keywords.Spanish`, `keywords.English` |

---

## Setup

`madrid-contract-scan`, `galicia-contract-scan`, `chile-contract-scan`, `andalucia-contract-scan` and `colombia-contract-scan` all drive their portal directly and need a live browser, not just fetches. Before scanning any of them, connect Claude in Chrome with `@browser:new_tab`, then load the Chrome tool set via `ToolSearch` as the skill's own "Before you start" section describes. Skip this step for any territory that runs off an open-data feed or API instead of browser automation.

---

## Directive

Scan every enabled contracting portal for live service tenders matching the keyword list, and report what it finds. A1 gathers. It does not score, rank, filter on judgement, or recommend.

## Definition of done

A complete list of live opportunities from every enabled territory, each with title, authority, link and deadline, with no opinion attached.

---

## Inputs

- `config/iim-agent-config.json` → `territories[]` where `on: true`
- `config/iim-agent-config.json` → `keywords`

## Outputs

- Raw opportunity list → A2
- Archive copy → `M:Project Opportunities/[Country]/`

---

## Must

- Read the enabled territory list from config at every run — never hardcode a portal
- Search Spanish keywords against Spanish-language portals and English against English — a Spanish portal will not match an English term
- Report the deadline in both the portal's date format and working days remaining — Galicia is a scoped exception, see Notes
- **Apply the deadline floor: exclude anything closing in fewer than 5 working days** (one working week), and anything already expired. See "The deadline floor" below for the exact rule, the exceptions, and how to report it
- Report per-territory: how many notices were scanned and how many matched
- Report a territory that returned zero results as zero, distinctly from a territory that failed to load

## Must never

- Discard an opportunity because it looks unpromising — that is A2's job. **The deadline floor is the one sanctioned exception**: it is a mechanical, objective cutoff on a single field, not a judgement about whether an opportunity is worth pursuing, so it does not put A1 in the business of deciding
- Score, rank or recommend
- Drop an opportunity because its deadline is *missing* — a blank date is not a short deadline. Keep it, flagged. See below
- Deduplicate across territories silently. Flag suspected duplicates and keep both — Valencia and Andalucía syndicate to PCSP, so the same tender legitimately appears more than once

---

## The deadline floor

**Rule (set 2026-09-08):** an opportunity closing in **fewer than 5 working
days** — counted Monday–Friday from the day after the run — does not reach the
output. Nor does anything already expired. Rationale: a tender that closes
inside a working week cannot realistically be assessed by A2 and turned into
an offer, so carrying it forward wastes the reader's attention.

Working days are counted the way A1 already reports them: Monday to Friday,
counting from the day after the run, without deducting public holidays. A
holiday-aware count would be more correct and is worth adding once there is a
calendar to read; until then the count is deliberately slightly generous.

**Apply it upstream where the portal allows.** Madrid takes a submission-date
floor as a query parameter (`fin_presentacion`) and Andalucía's search is
GET-driven, so set the floor in the query rather than harvesting and then
discarding — fewer rows fetched, same result. Chile's search box has no date
filter, so there the floor is applied after harvesting.

**Three cases where it must not be applied blindly:**

| Case | What to do |
|---|---|
| **Galicia** — the list exposes no submission deadline at all, only a publication date (standing documented exception) | **The floor cannot be applied.** Do not substitute the publication date for a deadline to make the rule fit — that would silently drop live opportunities. Pass Galicia's matches through unfiltered and state plainly in the output that the floor could not be applied to this territory and why |
| **A blank or missing closing date** — Andalucía's 2026-09-07 scan had 31 of 178 such records; Chile's had 6 | Keep the opportunity, flagged as `sin fecha de cierre`. Missing data is not a short deadline |
| **Already expired** | Exclude, and count it separately from the under-5-days group — an expired notice appearing in an "open tenders" list is a portal data-quality signal worth seeing |

**Always report the count.** Excluded-by-deadline is a number in the output,
never a silent removal — the same standard as reporting a zero-result
territory as a zero. If a territory loses most of its matches to the floor,
that is worth a human knowing.

---

## Escalate to a human when

- A portal's structure has changed and the scan cannot complete
- A territory marked `verified: false` in config is enabled — confirm the endpoint before trusting output
- The deadline floor removes **more than half** of a territory's matches — either the scan is running too infrequently to catch tenders in time, or that portal publishes with unusually short windows. Both are worth knowing rather than absorbing silently
- A territory reports a non-trivial number of **already-expired** notices in a list filtered to open tenders — that is a portal data-quality problem, not a scan problem

---

## Output format

```
TENDER SCAN · [date]
TERRITORIES: [n] enabled · [n] completed · [n] failed
DEADLINE FLOOR: 5 working days — [n] excluded ([n] under floor, [n] expired)

[TERRITORY]  scanned [n], matched [n], reported [n]
             excluded by deadline floor [n] ([n] under floor, [n] expired)
  · [title]
    [authority] · deadline [date] ([n] working days) · [est. value]
    [url]
    matched on: [keyword]

  · [title]
    [authority] · deadline SIN FECHA — floor not applicable · [est. value]
    [url]
    matched on: [keyword]

DEADLINE FLOOR NOT APPLICABLE
  · [territory] — [why, e.g. Galicia: list exposes no submission deadline]

DUPLICATES SUSPECTED
  · [title] appears in [territory] and [territory]

FAILED
  · [territory] — [what went wrong]
```

`matched` is what the keywords found; `reported` is what survives the
deadline floor. Both are stated so the gap between them is always visible.

---

## Notes

Currently depends on browser automation for the Madrid portal, which makes unattended runs fragile. Moving to the PCSP open-data feed and the TED API removes that dependency and widens coverage in one step. Track this as the highest-value change to A1.

**Galicia truncation — read this before trusting any Galicia match count.** Confirmed 2026-08-24: the results list serves the `Objeto` column truncated for display at ~200 characters (21 of 58 rows on that run). Matching keywords against the visible cell text found 16 matches; matching against the full text found **20** — four genuine opportunities silently missed, because the matching keyword often sits past the cut and nothing on screen indicates the loss. The full text is available client-side in the table's own internal data, so no detail page needs opening and the list-only rule stands. Always match against the full string, and treat a harvested description ending in `...` as proof you are matching truncated text. The 2026-08-17 run saw the truncation but treated it as cosmetic, so its match counts should be assumed low rather than authoritative.

`galicia-contract-scan` was added and live-tested 2026-08-17; its `references/portal-mechanics.md` reflects a confirmed run, not a transcription. One deliberate gap: the Galicia portal only exposes the submission deadline on each opportunity's own detail page, not on the results list, and the decision (2026-08-17) was to keep the scan strictly list-only rather than open every result to fetch it. Galicia's output therefore reports a publication date in place of a deadline, clearly labeled as such — a standing, documented exception to the Must above, not an oversight.

`andalucia-contract-scan` was live-tested 2026-08-19 and is now fully verified — the GET-driven URL hypothesis held (`tiposContratoTM=SERV` set the filter directly, no dropdown click needed), and a full scan ran end to end: 200 notices scanned, 13 en alcance, 12 para revisar (mostly entity-name keyword collisions and "seguridad y salud" firing as a false Salud positive, the same pattern seen on Madrid and Galicia), 4 genuinely excluded. One data-quality find worth knowing about: one result had no closing date and a placeholder-looking expediente id (`000000000011`) despite passing the "open" filter — flagged in the output rather than treated as a normal opportunity. Its pagination turned out to be Angular/PrimeNG-driven (no href/onclick on the page buttons, same non-native-widget pattern as Galicia) — a raw `find`-and-click on "SIGUIENTE" silently failed more than once; what worked reliably was setting the "Mostrar" page-size selector to 100 (a genuine native `<select>`, confirmed via `document.querySelectorAll('select')`) to cut 20 pages down to 2. A "Descargar CSV" export also exists but was deliberately not used — triggering an actual file download needs the user's explicit permission first, and there was no reliable way to confirm the click hadn't silently saved a file, so the safer page-size route was used instead.

**Correction (2026-08-24):** this note previously claimed Andalucía's `references/portal-mechanics.md` "now reflects this confirmed run". It did not — the file was still the unverified DRAFT, because the 2026-08-19 session updated this note but never actually rewrote the file. The 2026-08-24 scan caught the discrepancy. The file has now genuinely been rewritten from the two live runs. Lesson worth keeping: a claim here that a reference file was updated is not evidence that it was; check the file.

**Andalucía pagination is broken (confirmed 2026-08-24)** — a more serious finding than the "SIGUIENTE is unreliable" note above. Paging does not change the rows at all: walking all 20 pages returned the same first 10 records (200 collected, 10 unique), and a `page=N` URL parameter is ignored. The page-size selector (`Mostrar` → 100) reliably yields the first 100; everything beyond that must be reached by partitioning the result set through GET filters (`provinciasTM` across the 9 provinces, then presentation form and amount bands) and de-duplicating. That recovered 190 of 191 records; the last one has no province and no amount so it escapes every partition — a known ~0.5% residual gap that must be reported explicitly, not papered over. Also note the verification trap: navigation wipes `window` variables, so a "did the rows change?" check gives a false positive unless it stores state in `localStorage`.

`chile-contract-scan` — **status changed 2026-08-26.** The search now works. Entry point is `https://www.mercadopublico.cl/Home/BusquedaLicitacion` directly, using that page's own "¿Qué deseas buscar?" box, with the query built from `config/iim-agent-config.json` → `keywords.Spanish`: every term double-quoted, joined by an unquoted `or`. Verified live — the full 16-term query returned **865 results**, and phrase matching was proven genuine rather than merely non-zero (same two tokens reordered give different counts: `"servicio de"` 1,986 vs `"de servicio"` 291, which a token-OR cannot produce).

This **reverses** the 2026-08-19 conclusion that quoted-OR was "confirmed broken". That measurement was taken against the *Home page* box, whose `redireccionABusquedaElasticSearch` strips quotes and re-wraps the whole input as one literal phrase. The results-page box submits via `$.Busqueda.iniciarBusqueda()` and has no such defect. On this portal, which box you type into changes the query semantics — worth remembering before trusting any past search finding here.

One operational point that still stands: **the `or` is load-bearing** — a single quoted phrase with no `or` in the string returns zero, so never "simplify" the query to one phrase to test it or you'll get a false negative.

**Scale rule changed 2026-09-07 — never stop for volume.** The Chile-specific nine-term query (see `skills/chile-contract-scan/references/keywords.md`) returns several hundred results and is growing over time (866 on 2026-08-26, 917 on 2026-09-07). Earlier guidance here said to stop and report rather than harvest a set that large. **That is reversed, permanently, by explicit user instruction: harvest and print the full result set every time, regardless of size.** The 2026-09-07 run that stopped at the scale check and reported 917 without harvesting was the last run to do so — it followed the skill's then-current documented default, not an error, but that default no longer applies. Do not stop a Chile scan because of how many results it returns; only the operational failures below are valid reasons to stop.

**Chile keyword list narrowed 2026-09-08 to IIM's practice.** The nine-term list produced 920 results on 2026-09-07, of which 904 fell into "en alcance" and only ~2% were removable by the two-term exclusion list — a dump in which the genuinely relevant items (a Dirección General de Concesiones concession study, the Gran Concepción transport plan, route and road-safety engineering studies) were buried among lab supplies, school transport and hospital equipment. The six generic terms responsible for nearly all of that volume (`energía`, `plan`, `transporte`, `infraestructura`, `asesoría`, `consultoría`) have been removed and replaced with phrases describing what IIM sells: highway/tolling/T&R work, energy generation and transmission, feasibility, concession structuring and demand modelling. See `skills/chile-contract-scan/references/keywords.md` for the list and the full reasoning. Two things to keep straight: the new list is **projected** to return low tens to low hundreds but is **unmeasured** — record the real count on the first run; and this narrowing does **not** re-authorise stopping a harvest early. The 2026-09-07 no-stop-for-volume rule stands unchanged — narrowing the query and abandoning a harvest are different things.

**`colombia-contract-scan` — VERIFIED 2026-09-09.** Added from the owner's recipe and confirmed live the same day: a full 13-keyword scan returned **120 unique records** (97 in scope, 23 tripping the exclusion list). Config flipped to `verified: true`. Three recipe corrections were needed, all of which silently return nothing if got wrong: the keyword field is **`Descripción`** (`txtDescription`), not "Datos de proceso" — which is a section heading whose look-alike input returns zero; there are **two `Buscar` buttons** and the advanced one is **`btnSearchButton`** (`btnGoButton` is the quick search and ignores the form's filters); and the date format is **`D/MM/YYYY h:mm AM|PM`**, not the recipe's `DD/MM,YYYY hh:mm`.

The 2026-09-08 reCAPTCHA block was **transient** — the portal had exhausted its reCAPTCHA Enterprise quota. On 09-09 the form loaded directly. `Page=login` turned out to be a theme parameter, not authentication: **no account is needed.** If the gate returns, retry later; never solve or bypass it, and never enter credentials.

**The date-window conflict is resolved, and better than by choosing one of the three options.** The portal has a field the recipe never mentioned — **`Fecha de presentación de ofertas DESDE`** (`dtmbTendersDeadlineFrom_txt`), a *lower* bound on the deadline, which is precisely what this agent's floor is. Setting it to the floor date applies the floor **upstream in the query** and does three things at once: `Estudio` dropped from 188+ rows to 8 (whole scan 120 instead of low thousands); the floor is enforced by the portal rather than by post-filtering; and the missing-deadline problem vanishes — **72% of rows (206 of 285) had no deadline at all** before the filter, and A1's own rule requires keeping those rather than dropping them, so post-filtering would have produced an output mostly unscoreable by A2. After the filter, 0 of 120 lacked a deadline. Both original recipe bounds are left empty; `Fecha de publicación desde` stays at the portal's pre-filled 3-month default. **This is worth checking on the other territories** — an upstream deadline-floor field may exist elsewhere too.

Keyword quality note for Colombia: **`Plan` is the worst term on this portal** — it fires on `PLANTA` (planta de tratamiento, planta eléctrica, plantas ornamentales, planta física), `PLANEACIÓN` and `PLAN DE MEDIOS`, contributing 40 of the 97 in-scope records with most irrelevant. `Transporte` fires overwhelmingly on `transporte escolar`. `Asistencia Técnica` and `Parking` returned zero. `Parqueadero` earned its place — its one hit would have been missed by the Spanish `Aparcamiento`. Because SECOP II searches one keyword per pass, each term costs a whole pass, so pruning `Plan` and `Parking` is cheap and probably worthwhile.

**Parking added to the other four territories 2026-09-09.** `Aparcamiento`/`Estacionamiento`/`Parking` for Madrid and Andalucía, plus the Galician `Aparcamento`/`Estacionamento` (the Spanish forms do not catch these under substring matching), and `estacionamiento`/`estacionamientos`/`concesión de estacionamientos` for Chile, which uses `estacionamiento` rather than `aparcamiento`. Colombia was initially left out on a literal reading, then **added on the owner's confirmation the same day** — `Estacionamiento`, `Parqueadero` (the standard Colombian term; the Spanish `Aparcamiento` would miss it entirely) and `Parking`. That takes Colombia from ten search passes to thirteen, since SECOP II searches one keyword at a time.

**Colombia's date window was overridden for the first run (2026-09-09).** The recipe's two date bounds are left **empty** instead: `Estado = Publicado` already restricts to live processes and A1's deadline floor already removes anything closing too soon, so the bounds were doing no work the pipeline does not already do — while cancelling the floor out. If the form requires values, the fallback is `desde` = today − 60 days and `hasta` = today + 90 days, and the output must say which route was used. **This is a deliberate, documented deviation from the recipe, reversible in one line** — `skills/colombia-contract-scan/SKILL.md` sets out the three options for the owner to choose between.

Still true, and still the reason Chile can't match the other territories' output quality: **the portal matches line-item and description text invisible on the result card** (`aforo` returned laboratory volumetric glassware; `autopista` returned "Libros Digitales"). Phrase search cuts the noise but does not reveal *why* something matched, so `matched on:` will often have to read `(no visible en el listado)`. Never invent an attribution.

The 2026-08-26 and 2026-09-07 runs both stopped deliberately at the scale check and harvested nothing through the standard skill path (2026-08-26 did get a full manual harvest, but only via a one-off human override of that run's stop rule — see `knowledge/licitaciones-chile-2026-08-26.txt`). With the scale rule now permanently reversed, the next run should complete a full harvest through the ordinary skill path and, if it does, Chile's `verified: false` should be revisited. Until a full harvest completes end to end via the documented steps, treat output as provisional and confirm the endpoint. The old "empty shell on direct load" caveat did not reproduce. Detailed mechanics, traps (stale result counts, in-page state wipes, the results app living inside `#form-iframe`, session degradation) and per-term counts are in `references/portal-mechanics.md`.

---

## Change log

| Date | Change | By |
|---|---|---|
| 2026-09-09 | Colombia VERIFIED: full 13-keyword scan, 120 unique records, `verified: true`. Corrected three recipe errors (keyword field is `Descripción` not "Datos de proceso"; advanced search is `btnSearchButton` not `btnGoButton`; date format `D/MM/YYYY h:mm AM/PM`). Resolved the date-window conflict via `Fecha de presentación de ofertas DESDE`, applying the deadline floor upstream — which also eliminated the 72% of rows that carry no deadline | — |
| 2026-09-09 | Added `colombia-contract-scan` (SECOP II) from the owner's recipe; enabled `colombia` in config and corrected its stale entry (`Portal / open data` → `Browser scrape`, portal → `community.secop.gov.co`) | — |
| 2026-09-09 | Added parking keywords to all five territories — Madrid, Andalucía (`Aparcamiento`/`Estacionamiento`/`Parking`), Galicia (plus Galician `Aparcamento`/`Estacionamento`), Chile (`estacionamiento`) and Colombia (`Estacionamiento`/`Parqueadero`/`Parking`). A2 updated in step so parking is core scope there rather than auto-dropped, with an own-vs-operate boundary | — |
| 2026-09-09 | Colombia: overrode the recipe's date bounds for the first run — both left empty, since `Estado = Publicado` plus the deadline floor already do that work and the recipe's one-week `hasta` cancelled the floor out (one-day overlap). Documented as a reversible deviation with three options for the owner | — |
| 2026-09-08 | Added the deadline floor: anything closing in under 5 working days, or already expired, is excluded from the output in every territory — with Galicia documented as unable to apply it (no deadline on its list), missing dates kept-and-flagged rather than dropped, and the excluded count always reported. Carved this out explicitly in Must never so it does not contradict "never discard an opportunity" | — |
| 2026-09-08 | Chile: narrowed the keyword list to IIM's practice (removed the six generic terms behind ~900 of the 920 results; added highway/T&R, energy generation/transmission, feasibility and concession-structuring phrases). Projected low tens to low hundreds, unmeasured — no-stop-for-volume rule unchanged | — |
| 2026-09-07 | Chile: permanently reversed the scale-stop rule across `SKILL.md` and `references/keywords.md` — the scan must now harvest and print the full result set regardless of size, never stopping because of volume. Applies to every future run, not a one-off | — |
| 2026-08-26 | Chile: keyword list set to a Chile-specific nine terms in `skills/chile-contract-scan/references/keywords.md` (NOT config's shared `keywords.Spanish`, which the Spanish territories also read). Retains the six generic terms, so expect several hundred results | — |
| 2026-08-26 | Chile: changed entry point to `/Home/BusquedaLicitacion` + its own search box, query now built from config `keywords.Spanish` quoted and joined by `or`. Verified live — syntax works (865 results, phrase matching proven), reversing the 2026-08-19 "confirmed broken" finding, which had been measured against the wrong search box. Harvest stopped at the scale check; Chile still `verified: false` | — |
| 2026-08-24 | Scan run (Madrid + Galicia + Andalucía, 348 scanned / 31 in scope). Found Galicia's `Objeto` is truncated at ~200 chars and was corrupting keyword matching (16 vs 20 matches); found Andalucía's pagination returns identical rows on every page; rewrote Andalucía's mechanics file, which was still the DRAFT despite a note here claiming otherwise | — |
| 2026-08-19 | Chile: solved and documented the portal mechanics, but confirmed a list-only scan cannot work there (invisible-content matching, no phrase search, no contract-type filter); recorded the export as the recommended next step | — |
| 2026-08-19 | Live-tested `andalucia-contract-scan` (fully verified) and `chile-contract-scan` (stopped at an unresolved scale problem); flipped Andalucía to `verified: true`, reverted Chile's `on` to `false` | — |
| 2026-08-19 | Confirmed `andalucia-contract-scan`'s portal URL; discovered it's GET-driven like Madrid, updated mechanics accordingly | — |
| 2026-08-19 | Added `andalucia-contract-scan` (untested, browser tools unavailable) | — |
| 2026-08-19 | Added `chile-contract-scan` (untested, browser tools unavailable); corrected config's stale Chile API entry to match | — |
| 2026-08-17 | Live-tested `galicia-contract-scan`; documented the no-deadline exception for Galicia in Must and Notes | — |
| 2026-08-17 | Added `galicia-contract-scan` to Skills used; extended Setup and Notes to cover it | — |
| 2026-08-17 | Added Setup step: connect Claude in Chrome (`@browser:new_tab`) before a Madrid scan | — |
| 2026-08-17 | Initial directive | — |
