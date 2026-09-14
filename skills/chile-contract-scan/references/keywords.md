# Search keywords and exclusion filters

This is the configuration file for the Chile scan. Edit the lists below when
your business-development focus changes — the skill reads this file on every
run, so changes take effect immediately with no other edits needed. It
started out identical to `../../madrid-contract-scan/references/keywords.md`
and `../../galicia-contract-scan/references/keywords.md`, but lives in its
own file so it can be tuned independently.

## Search keywords — narrowed to IIM's practice, set 2026-09-08

Each term is wrapped in double quotes and the terms are joined by an unquoted
`or` when the query is built — see `../SKILL.md`. Quoted phrase matching works
on this portal and is genuinely narrower than bare words, which is what makes
this list possible.

**Highway, tolling, traffic & revenue — IIM's core:**

- estudio de tráfico
- tráfico y demanda
- estudio de demanda
- modelación de tráfico
- peaje
- aforo
- autopista
- concesión vial
- concesiones viales

**Energy:**

- generación eléctrica
- transmisión eléctrica

**Parking — added 2026-09-09:**

- estacionamiento
- estacionamientos
- concesión de estacionamientos

**Advisory, structuring, modelling:**

- estudio de factibilidad
- estudio de viabilidad
- modelo de demanda
- estimación de demanda
- asociación público privada
- concesión

### Why this list changed — and what it costs

The previous nine-term list (2026-08-26) kept six deliberately generic terms:
`energía`, `plan`, `transporte`, `infraestructura`, `asesoría`,
`consultoría`. Those six were measured as the cause of essentially all the
volume — 920 results on 2026-09-07, of which **904 landed in "en alcance"
after the exclusion list and only ~2% were removable by it**. Bare-word counts
behind that: `transporte` 356, `proyecto` 455, `energía` 138,
`consultoría` 131, `plan` 108, `asesoría` 89. The resulting file was a
920-entry dump in which the genuinely relevant items — a concession study for
the Dirección General de Concesiones, a Gran Concepción transport plan
update, road-safety and route engineering studies — were buried among lab
supplies, school transport and hospital equipment.

All six generic terms are now **removed**, and replaced by specific phrases
that describe what IIM actually sells: equity-side advisory on highway and
energy assets, traffic-and-revenue and demand work, mathematical modelling and
revenue estimation, feasibility and concession structuring.

**Two honest caveats:**

1. **This is a precision-for-recall trade, made on purpose.** A narrower list
   will miss some genuine opportunities whose wording does not contain any of
   these phrases — that is the cost of not having to read 900 rows. It is
   fully reversible: re-add a term here and the next run picks it up.
2. **Dropping bare `energía` loses breadth in a sector IIM does work in.**
   Bare `energía` returned 138 results, overwhelmingly electrical maintenance
   and installation work (out of scope per A2), so it was removed rather than
   kept. `generación eléctrica` and `transmisión eléctrica` are intended to
   preserve the intent at far lower noise, but **they are unmeasured** — see
   below.

### Expected scale — estimated, NOT measured

**No run has yet used this list.** Extrapolating from the single-word counts
measured on 2026-08-26/09-07 (`concesion` 38, `trafico` 40, `peaje` 6,
`aforo` 1, `autopista` 1) and from the fact that quoted phrases return
strictly fewer results than the bare words inside them, this query should
return in the **low tens to low hundreds** — not the ~920 of the previous
list. Treat that as a projection and record the real number on the first run.

**The no-stop rule still stands and is unchanged.** Narrowing the keyword list
and stopping mid-harvest are different things: the 2026-09-07 instruction to
**harvest and print the full result set regardless of size, never stopping
because of volume**, remains in force. Do not read this narrowing as
permission to stop early if the count still comes back large.

**This list is deliberately Chile-only and lives here, not in
`config/iim-agent-config.json`,** whose `keywords.Spanish` array is the
language-wide list that Madrid, Galicia and Andalucía also read. Edit this
file to change what Chile searches for. (If you would rather the Agent Console
own it, the clean move is a dedicated `keywords.Chile` key in config and a
one-line change to `../SKILL.md`.)

Matching is accent-insensitive (`trafico` and `tráfico` return the same set).

### Note on the parking terms and on bare `concesión`

Chile uses **`estacionamiento`**, not the Spanish-Spanish `aparcamiento` —
which is why the terms here differ from Madrid's, Galicia's and Andalucía's.
`parqueadero` is Colombian, not Chilean, and is deliberately absent. Because
this portal does phrase matching rather than substring matching, singular and
plural are listed separately; if a first run shows one form strictly dominates,
drop the other.

These three terms are **unmeasured**. Add them to the count on the next run.

**This also revises a finding reported on 2026-09-08.** That run flagged bare
`concesión` as the cause of 34 of Chile's 42 results, "almost all municipal
service concessions", and recommended removing it. Car parks were part of that
noise — and car-park concessions are now **in scope**, so the term is less
harmful than reported. The genuinely out-of-scope part of that 34 was
cafeterias, waste collection and similar service concessions. Before removing
`concesión`, check what share of it is now wanted rather than acting on the
2026-09-08 recommendation as written.

## Exclusion filters

An opportunity is dropped when either of these terms appears in the
**contract name**, **description**, or **hiring entity**, matched case- and
accent-insensitively.

- Ejecución
- Gestión

**This list is shorter than Madrid's and Galicia's on purpose — as
specified.** Those two also exclude `Hospital` and `Salud`; this one doesn't.
That was the explicit instruction when this skill was built (2026-08-19), not
an oversight, but it hasn't been tested against real Mercado Público results
yet. If a first real run turns up a lot of healthcare-sector noise (a
realistic risk, since Chile's portal has no contract-type filter to help
narrow things upstream — see `../SKILL.md`), extending this list to match
Madrid's is a one-line edit here, not a directive change.

Why each term is here:

- **Ejecución** — construction and works delivery, not study or advisory
  work.
- **Gestión** — ongoing operations and facilities management contracts,
  which are service-delivery rather than consulting. The exception is
  planning studies *about* management (e.g. a mobility management plan),
  which are in scope — send those to `PARA REVISAR` rather than dropping
  them.
