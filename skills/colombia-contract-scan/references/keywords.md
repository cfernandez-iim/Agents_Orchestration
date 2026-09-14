# Search keywords and exclusion filters

This is the configuration file for the Colombia scan. Edit the lists below
when your business-development focus changes — the skill reads this file on
every run, so changes take effect immediately with no other edits needed.

## Search keywords

**These are typed into the portal, one at a time.** Unlike Madrid, Galicia and
Andalucía — where the full `Servicios` result set is harvested and the
keywords are matched locally — SECOP II's `Datos de proceso` field takes one
keyword per search. Ten keywords means ten searches, each paged out with
`Ver más` until it disappears, then de-duplicated by process id.

That has a practical consequence worth knowing: **a term added here costs a
whole extra search pass**, so this list is more expensive to grow than the
other territories'.

The first six describe the *type of work* (studies, advisory, technical
support). The last four describe the *sector*. A tender only has to match one
of them to be captured.

- Plan
- Estudio
- Consultoría
- Asesoría
- Asistencia Técnica
- Apoyo Técnico
- Energía
- Transporte
- Movilidad
- Proyectos
- Estacionamiento
- Parqueadero
- Parking

### Parking — added 2026-09-09

Car-park concessions are revenue-generating transport infrastructure and
squarely IIM's kind of work — demand and revenue modelling on a charged asset.
A2 treats them as core scope as of the same date.

**`Parqueadero` is the important one.** It is the ordinary Colombian word for
a car park; `Aparcamiento` (Spain) would miss it entirely, and even
`Estacionamiento` is less common in Colombian notices. All three are listed
above because the cost of a miss is higher than the cost of an extra pass:

- `Estacionamiento` — used, though less than `Parqueadero`
- `Parqueadero` — the standard Colombian term
- `Parking` — English, uncommon in official notices, cheap to keep

That takes this list from ten search passes to **thirteen**, since SECOP II
searches one keyword at a time. If run time becomes a problem, `Parking` is
the first to drop.

**Scope boundary, same as every other territory:** the *concession*, the
*feasibility study* and the *demand or revenue study* are in scope. Operating,
maintaining, cleaning or guarding an existing car park is **out** — that is
the `Gestión` exclusion and A2's maintenance rule. Most public-sector car-park
notices are the latter, so expect these three terms to be noisy and let
`PARA REVISAR` absorb the ambiguous ones. Judge the object of the contract,
not the presence of the word.

## Exclusion filters

An opportunity is dropped when any of these terms appears in the
**description** or the **contracting entity**, matched case- and
accent-insensitively.

- Ejecución
- Gestión
- Hospital
- Salud

This is the same four-term list Madrid and Andalucía use — wider than Chile's
two-term list, which deliberately omits `Hospital`/`Salud`.

Why each term is here:

- **Ejecución** — construction and works delivery, not study or advisory work.
  Expect false positives from phrases like `Programa de Ejecución de las
  Obras`, where execution is a *deliverable of the study* rather than the
  object of the contract. Those go to `PARA REVISAR`, not to a drop — this
  exact pattern hid the single best-fit opportunity of the 2026-09-08 run.
- **Gestión** — ongoing operations and facilities management, which is service
  delivery rather than consulting. The exception is a planning study *about*
  management (e.g. a mobility management plan), which is in scope.
- **Hospital** — healthcare-sector construction and services.
- **Salud** — the health sector. Expect it to fire on `seguridad y salud`
  (workplace health and safety), which is not the health sector at all and is
  a `PARA REVISAR`, not a drop. This false positive has appeared on every
  Spanish portal scanned so far.

Colombian-specific terms that may be worth adding once there is a real run to
judge from — **not added yet, because guessing at noise before seeing any is
how keyword lists rot**: `interventoría` (works supervision — the Colombian
equivalent of `dirección de obra`/ITO, which A2 currently treats as a
borderline case rather than a drop), `mantenimiento`, `obra pública`.
