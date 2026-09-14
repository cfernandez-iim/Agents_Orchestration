# Search keywords and exclusion filters

This is the configuration file for the Galicia scan. Edit the lists below when
your business-development focus changes — the skill reads this file on every
run, so changes take effect immediately with no other edits needed. It's kept
separate from Madrid's `../../madrid-contract-scan/references/keywords.md` so
the two scans can be tuned independently later, even though they start out
identical.

## Search keywords

Terms matched against the contract description after the full `Servizos`
result set has been harvested. Matching is done locally — accents stripped,
lowercased, substrings allowed — not by typing into the portal's search box.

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
- Proyecto

**Parking — added 2026-09-09.** Car-park concessions are revenue-generating
transport infrastructure and squarely IIM's kind of work: demand and revenue
modelling on a charged asset.

- Aparcamiento
- Estacionamiento
- Parking

Galician spellings for these are in the table below — `Aparcamento` and
`Estacionamento` (no `i`), which the Spanish forms above would **not** catch,
since matching is substring-based and `aparcamiento` is not a substring of
`aparcamento`. Both spellings are needed.

Expect noise, and let `PARA REVISAR` absorb it: most public-sector car-park
notices are **operation, maintenance, cleaning or security** of an existing
car park — out of scope — rather than a **concession, feasibility study or
demand/revenue study**, which is in scope. The distinction is the object of the
contract, not the presence of the word.

**Galician spellings — match these too.** The portal's results are in
Galician, not Spanish, so matching only the forms above will miss most real
hits:

| Spanish | Galician |
|---|---|
| Estudio | Estudo |
| Consultoría | Consultoría |
| Asesoría | Asesoría |
| Asistencia Técnica | Asistencia Técnica |
| Apoyo Técnico | Apoio Técnico |
| Energía | Enerxía |
| Transporte | Transporte |
| Movilidad | Mobilidade |
| Proyecto | Proxecto |
| Aparcamiento | Aparcamento |
| Estacionamiento | Estacionamento |
| Parking | Parking |

Notes on behaviour worth knowing:

- Matching is substring-based, so `Estudio`/`Estudo` also catches
  `Estudios`/`Estudos`, and — since 2026-08-19 — `Proyecto`/`Proxecto` (singular)
  catches the plural `Proyectos`/`Proxectos` too, for free. This entry used to
  be the plural form only, which missed any description using the singular
  (confirmed live on 2026-08-19: expediente AXI-2026-0029, a road-design
  contract, used "proxecto" and was silently missed for at least one prior
  scan before this fix). Singular strictly dominates plural under
  substring matching, so there's no coverage lost by making this change.
- `Plan` is deliberately broad. It catches `Plan Director`, `Planificación`
  and `Plan de Movilidade`, and also noise like `Planta` and
  `imPLANtación`/`imPLANtación`. The exclusions and the `PARA REVISAR` section
  handle the noise — see `madrid-contract-scan`'s equivalent notes for the
  exact pattern this produces.
- Because matching normalises accents, the accented spellings here are safe —
  no need for unaccented duplicates like `Energia`/`Enerxia`.
- Sector keywords fire on entity names too when the entity appears in the
  description (the same effect Madrid's scan sees with `Fundación IMDEA
  Energía`, `Planifica Madrid`) — route those to `PARA REVISAR` rather than
  dropping or silently keeping them.

## Exclusion filters

An opportunity is dropped when any of these terms appears in the **contract
description** or the **hiring entity**, matched case- and accent-insensitively.
Match the Galician form alongside the Spanish one for the same reason as the
keywords above.

| Spanish | Galician |
|---|---|
| Ejecución | Execución |
| Gestión | Xestión |
| Hospital | Hospital |
| Salud | Saúde |
| Sanidad | Sanidade |

Why each one is here — this matters, because the reasoning is what tells you
when an exclusion is firing for the wrong reason:

- **Ejecución / Execución** — construction and works delivery, not study or
  advisory work.
- **Gestión / Xestión** — ongoing operations and facilities management
  contracts, which are service-delivery rather than consulting. The exception
  is planning studies *about* management (e.g. a mobility management plan),
  which are in scope. Send those to `PARA REVISAR` rather than dropping them.
- **Hospital** / **Salud / Saúde** — the healthcare sector is outside the
  practice area. These frequently appear in the hiring entity rather than the
  description, which is why exclusions are checked against both fields.
- **Sanidad / Sanidade** — added 2026-08-19. The institutional/adjectival form
  used by health-service entities themselves (`Consellería de Sanidade`,
  `SERGAS`) — distinct from `Salud`/`Saúde` and not caught by it. Confirmed
  live: a SERGAS staff-transport contract matched on `Transporte` and slipped
  past every existing exclusion because none of them literally match
  "Sanidade" or "SERGAS".
