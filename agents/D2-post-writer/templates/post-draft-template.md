---
# D2 draft → D3 (Confidentiality Gate) → Design handoff.
# Every field D3 needs to check mechanically lives here. Prose beats live in the body below.

slot: YYYY-MM-DD               # calendar slot this draft fills
language: en                   # en | es — es is a full rewrite, never machine-translated
layout: A                      # A | B | C | D — must match visual_brief.layout below
status: draft                  # draft | reviewed | cleared_by_human
case_summary: ""                # path/id of the cleared case summary this draws from, or "" if none

# One entry per number that appears in the caption. D3 rejects the draft if any
# iim_model_output is true, or if a listed number has no source_url.
facts:
  - value: ""
    label: ""                  # what the number means — a number without a stated meaning does not ship
    source_name: ""
    source_url: ""
    iim_model_output: false    # true = drawn from an IIM model figure → hard fail, never ships in any form

# D3's confidentiality checklist. Empty arrays and null cleared_by are the safe default.
confidentiality:
  clients_named: []            # any client/counterparty named in the caption
  deals_named: []               # any deal or mandate named
  cleared_by: null              # engagement lead name + date — required if clients_named/deals_named is non-empty
  anonymization_level: regional # regional | none (none only if cleared_by is set)
  codenames_used: []            # must always be empty — project codenames never appear externally

# Read directly by the Design step — no re-parsing the caption.
visual_brief:
  layout: A                    # A Project Spotlight | B Insight | C Event | D By the Numbers
  ground: navy                 # navy | cream
  image_source: ""              # real project photo path, or "none" for layout B/D
  metrics:                     # required for layout A (max 3) and D (exactly 1, ≤6 chars)
    - number: ""
      label: ""
---

## Hook
<!-- Stands alone as a headline — a question or a number. Never a greeting. -->

## Context
<!-- What happened, named precisely. -->

## Takeaway
<!-- Why it matters — the analyst's read, not an adjective. -->

## Call to action
<!-- Exactly one ask: an invitation to reply, or an instruction to act. Never both. -->

## Hashtags
<!-- Exactly six, from the standing set, in this order, swap at most two:
#Infrastructure #ProjectFinance #TollRoads #ExpressLanes #DueDiligence #StrategicAdvisory -->
