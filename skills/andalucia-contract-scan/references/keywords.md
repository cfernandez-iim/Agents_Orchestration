# Search keywords and exclusion filters

This is the configuration file for the Andalucía scan. Edit the lists below
when your business-development focus changes — the skill reads this file on
every run, so changes take effect immediately with no other edits needed.
It's identical in content to
`../../madrid-contract-scan/references/keywords.md` at the time this skill
was built, but lives in its own file so it can be tuned independently later.

## Search keywords

Matched against the tender title (and, if the local-harvest approach is
used — see `../SKILL.md` — the entity name too) after the result set has
been narrowed to `Servicios`. Matching is accent-insensitive, lowercased,
substrings allowed.

The first six describe the *type of work* (studies, advisory, technical
support). The last four describe the *sector* (energy, transport, mobility,
projects). A tender only has to match one of them to be captured.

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

**Parking — added 2026-09-09.** Car-park concessions are revenue-generating
transport infrastructure and squarely IIM's kind of work: demand and revenue
modelling on a tolled/charged asset. Substring matching means the singular
forms below also catch the plurals.

- Aparcamiento
- Estacionamiento
- Parking

Expect noise, and let `PARA REVISAR` absorb it: most public-sector car-park
notices are **operation, maintenance, cleaning or security** of an existing
car park, which is out of scope, rather than a **concession, feasibility study
or demand/revenue study**, which is in scope. The distinction is in the object
of the contract, not the presence of the word — so read the object before
judging. `Estacionamiento` also appears in traffic-regulation and
signage contexts (`prohibido el estacionamiento`, `zona de estacionamiento
regulado`), which is a genuine false positive.


Notes on behaviour worth knowing (carried over from Madrid, since the
matching logic is the same):

- Matching is substring-based, so `Estudio` also catches `Estudios`. Note the
  asymmetry: `Proyectos` will not catch a title that only says `Proyecto`.
- `Plan` is deliberately broad — it also catches noise like `Planta` or
  `implantación`. The exclusions and the `PARA REVISAR` section handle that
  noise; don't try to make the keyword itself smarter.
- Sector keywords can fire on entity names too, not just the contract's real
  subject — route those to `PARA REVISAR` rather than dropping or silently
  keeping them, the same pattern Madrid's `Fundación IMDEA Energía` and
  `Planifica Madrid` produce.

## Exclusion filters

An opportunity is dropped when any of these terms appears in the **contract
description** or the **hiring entity**, matched case- and
accent-insensitively.

- Ejecución
- Gestión
- Hospital
- Salud

Why each one is here — this matters, because the reasoning is what tells you
when an exclusion is firing for the wrong reason:

- **Ejecución** — construction and works delivery, not study or advisory
  work.
- **Gestión** — ongoing operations and facilities management contracts,
  which are service-delivery rather than consulting. The exception is
  planning studies *about* management (`Plan de gestión de la movilidad`),
  which are in scope — send those to `PARA REVISAR` rather than dropping
  them.
- **Hospital** / **Salud** — the healthcare sector is outside the practice
  area. These frequently appear in the hiring entity rather than the
  description, which is why exclusions are checked against both fields.
