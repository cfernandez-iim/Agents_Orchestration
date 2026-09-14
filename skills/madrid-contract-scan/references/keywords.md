# Search keywords and exclusion filters

This is the configuration file for the scan. Edit the lists below when your
business-development focus changes — the skill reads this file on every run, so
changes take effect immediately with no other edits needed.

## Search keywords

Terms matched against the tender title after the full `Servicios` result set has
been harvested. Matching is done locally — accents stripped, lowercased,
substrings allowed — not by typing into the portal's search box.

The first six describe the *type of work* (studies, advisory, technical support).
The last four describe the *sector* (energy, transport, mobility, projects).
A tender only has to match one of them to be captured.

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

Notes on behaviour worth knowing:

- Matching is substring-based, so `Estudio` also catches `Estudios`. Note the
  asymmetry: `Proyectos` will not catch a title that only says `Proyecto`. If that
  starts costing you tenders, shorten the entry here to `Proyecto`.
- `Plan` is deliberately broad. It catches `Plan Director`, `Planificación` and
  `Plan de Movilidad`, and also noise like `Planta` and `imPLANtación`. The
  exclusions and the `PARA REVISAR` section handle the noise.
- Because matching normalises accents, the accented spellings here are safe — no
  need for unaccented duplicates like `Energia`.
- Sector keywords fire on entity names too when the entity appears in the title
  (`Fundación IMDEA Energía`, `Planifica Madrid`), which produces cleaning and
  stand-assembly contracts. Expect a handful of these per run and route them to
  `PARA REVISAR`.

## Exclusion filters

An opportunity is dropped when any of these terms appears in the **contract
description** or the **hiring entity**, matched case- and accent-insensitively.

- Ejecución
- Gestión
- Hospital
- Salud

Why each one is here — this matters, because the reasoning is what tells you when
an exclusion is firing for the wrong reason:

- **Ejecución** — construction and works delivery, not study or advisory work.
- **Gestión** — ongoing operations and facilities management contracts, which are
  service-delivery rather than consulting. The exception is planning studies
  *about* management (`Plan de gestión de la movilidad urbana`), which are in
  scope. Send those to `PARA REVISAR` rather than dropping them.
- **Hospital** / **Salud** — the healthcare sector is outside the practice area.
  These frequently appear in the hiring entity rather than the description, which
  is why exclusions are checked against both fields.
