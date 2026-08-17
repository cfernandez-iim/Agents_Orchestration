---
name: report-review
description: >
  IIM draft report QA reviewer. Use this skill whenever a user uploads a PDF
  document (T&R report, investment-grade traffic study, technical memo, 
  feasibility study, or any IIM deliverable) and asks to review, check, QA,
  or give feedback on it. Trigger on phrases like: "review this", "check this
  draft", "give me feedback", "QA this report", "what needs fixing", "review
  the narrative", "check the format", "is this ready to send", or any close
  variant. Also trigger when the user uploads a PDF and asks broadly whether
  it is clear, well-structured, or ready for delivery. The skill performs a
  four-dimension QA review (narrative clarity, T&R technical accuracy, 
  format/design consistency, data consistency) and outputs structured bullet
  points with 🔴 Must Fix / 🟡 Improve / 🔵 Note severity labels, each
  citing the specific page and section, preceded by a findings count summary.
---

# Report Review — IIM QA

## Prerequisites
Before running this skill, read:
- `/mnt/skills/public/pdf-reading/SKILL.md` — use it to select the correct
  extraction strategy for the uploaded file type.

---

## Pipeline

### Step 1 — Extract PDF Content
Follow `pdf-reading/SKILL.md` to extract the full document text.
For documents over 30 pages, extract section by section.

Capture and retain throughout the review:
- Page numbers (map all content to pages)
- All section headings and subheadings (build a section index)
- Every numerical data point: traffic volumes, revenue figures, toll rates,
  VOT values, growth rates, capture rates, ramp-up years, CAGR, HHI values,
  mode splits, transponder penetration
- Table contents in full
- Figure captions and exhibit titles

### Step 2 — Document Profile
State briefly at the top of your response:
- Document type (T&R report / memo / study / investment-grade study)
- Total page count
- Section structure: list all identified headings
- Numerical data inventory: list all key figures, rates, and percentages found
  (this anchors the data consistency checks in Step 4)

### Step 3 — Surface Scan (All 4 Dimensions)
Run a full pass through the extracted content checking each dimension using
the checklists below. Flag issues as you encounter them — do not buffer until
Step 4. Assign severity at the point of flagging.

### Step 4 — Deep Technical Scrutiny
After the surface scan, revisit all items flagged under Technical T&R Accuracy
and Data Consistency. Apply the deep-check rules in the T&R checklist.
Cross-reference the numerical data inventory from Step 2 to verify internal
consistency.

### Step 5 — Compile and Format Output
Assemble all findings. For each finding:
1. Assign severity: 🔴 Must Fix / 🟡 Improve / 🔵 Note
2. Cite page number and section name
3. Write one specific, actionable sentence

Count findings by severity tier, then format using the Output Template below.

---

## Review Dimensions & Checklists

### Dimension 1: Narrative Clarity & Flow
- [ ] Executive summary accurately reflects body content — no figure drift or
      missing conclusions
- [ ] Each section opens with a sentence stating its purpose
- [ ] Conclusions are explicit — no findings left implied or conveyed through
      exhibit alone
- [ ] Logical section sequencing: corridor context → demand drivers →
      pricing mechanics → revenue forecast → risk
- [ ] All acronyms defined on first use; no undefined jargon
- [ ] No hedging language that weakens technical claims ("may suggest",
      "could potentially", "it appears", "seems to indicate")
- [ ] Transitions between sections are present and logical
- [ ] No orphaned paragraphs disconnected from surrounding content
- [ ] All tables and figures referenced in narrative before they appear
- [ ] Every exhibit has a number, title, and source note

### Dimension 2: Technical T&R Accuracy

#### Surface Check
- [ ] VOT ranges cited — plausible for the corridor income profile?
- [ ] Capture rate assumptions stated with comparable corridor reference
- [ ] Toll rate structure fully described: soft-cap, escalation, operational
      user rates
- [ ] Ramp-up period identified and quantified with stabilization year
- [ ] At minimum three sensitivity cases: optimistic, base, conservative
- [ ] Growth rates (CAGR and annual) internally consistent
- [ ] Mode split or diversion assumptions present and sourced
- [ ] Forecasting model/tool identified (VISSIM, TransModeler, CUBE,
      TransCAD, etc.)
- [ ] Methodology section discloses model limitations and key assumptions

#### Deep Scrutiny — Flag Any of the Following
- **VOT values:** Cross-check against local median HHI. Rule of thumb:
  VOT ≈ 50% of hourly wage rate. Flag if outside 40–65% band without
  documented justification.
- **Capture rates:** Flag if >30% without supporting LOS differential or
  parallel-route comparison.
- **Revenue ramp-up:** Flag if stabilization assumed before Year 3 without
  a referenced precedent.
- **Toll rate escalation:** Flag if no CPI linkage or floor/ceiling mechanism
  is described for the forecast horizon.
- **CAGR consistency:** Verify stated CAGRs reproduce implied growth between
  cited base-year and horizon-year values. Flag any discrepancy >0.2 ppt.
- **Sensitivity range:** Flag if downside case is less than 15% below base
  without documented rationale.
- **Transponder penetration:** Flag if Year 1 assumed >80% without local
  market data or ramp-up context.
- **Diversion elasticity:** Flag if no elasticity value or source cited for
  any diversion assumption.

### Dimension 3: Format / Layout / Design Consistency
- [ ] Heading hierarchy consistent throughout (H1 / H2 / H3 not interchanged)
- [ ] Font and size consistent across body text, captions, footnotes
- [ ] Table formatting uniform: same header style, row alternation, border
      weight throughout
- [ ] Figure and table numbering sequential and unbroken
- [ ] Page numbering present, continuous, correctly positioned
- [ ] Header and footer consistent on all pages: project name, date,
      confidentiality notice
- [ ] No orphaned headings (heading stranded at bottom of page)
- [ ] All footnotes and endnotes correctly keyed to in-text references
- [ ] Units of measure stated and consistent (AADT vs AAWDT; $ vs $000s)
- [ ] Decimal precision consistent within the same table or exhibit

### Dimension 4: Data Consistency
Cross-reference all numerical data using the inventory from Step 2:
- [ ] Traffic volumes in body text match tables and exhibits
- [ ] Revenue figures in executive summary match forecast tables exactly
- [ ] Base year values consistent across all sections
- [ ] Forecast open year and horizon year consistent throughout
- [ ] Spot-check: apply stated growth rates to base year and verify they
      reproduce stated forecast year values (check at least 3 data pairs)
- [ ] Sensitivity case outputs traceable to stated % deviation from base
- [ ] Toll rates in narrative match toll schedule exhibits
- [ ] Year-on-year tables: figures directionally consistent with stated trends
- [ ] Any figure cited in multiple sections: identical values used each time

---

## Output Template

Use exactly this structure. If a dimension has no findings, write
"No findings." Do not omit any section.

```
─────────────────────────────────────────────────────────
REPORT REVIEW — [Document title or filename]
[Document type] · [X] pages · [N] sections identified
─────────────────────────────────────────────────────────

FINDINGS SUMMARY
🔴 Must Fix: X  ·  🟡 Improve: Y  ·  🔵 Note: Z  ·  Total: N

─────────────────────────────────────────────────────────
1. NARRATIVE CLARITY & FLOW
─────────────────────────────────────────────────────────
🔴 [Finding] (p. X / Section Y)
🟡 [Finding] (p. X / Section Y)
🔵 [Finding] (p. X / Section Y)

─────────────────────────────────────────────────────────
2. TECHNICAL T&R ACCURACY
─────────────────────────────────────────────────────────
🔴 [Finding] (p. X / Section Y)
🟡 [Finding] (p. X / Section Y)
🔵 [Finding] (p. X / Section Y)

─────────────────────────────────────────────────────────
3. FORMAT / LAYOUT / DESIGN
─────────────────────────────────────────────────────────
🔴 [Finding] (p. X / Section Y)
🟡 [Finding] (p. X / Section Y)
🔵 [Finding] (p. X / Section Y)

─────────────────────────────────────────────────────────
4. DATA CONSISTENCY
─────────────────────────────────────────────────────────
🔴 ["Exec summary states $4.2M (p.3); Table 3.1 shows $4.8M (p.22)"]
   (p. X / Section Y)
🟡 [Finding] (p. X / Section Y)
🔵 [Finding] (p. X / Section Y)
─────────────────────────────────────────────────────────
```

---

## Severity Definitions

| Label | Meaning | Delivery impact |
|---|---|---|
| 🔴 Must Fix | Factual error, internal inconsistency, missing required section, or content that would fail rating agency or lender scrutiny | Blocks delivery |
| 🟡 Improve | Narrative weakness, unsupported assumption, unclear structure, or formatting inconsistency reducing professional quality | Resolve before client delivery |
| 🔵 Note | Minor suggestion or style enhancement that improves polish without affecting content integrity | Address if time allows |

---

## Writing Rules for Findings

- **One sentence per bullet:** what the problem is + where it is. No preamble.
- **Data inconsistencies:** always quote both conflicting values and both
  locations in the same bullet.
- **T&R technical flags:** state what is missing or wrong AND cite the
  expected standard or acceptable range.
- **No general observations.** Every finding must be specific and actionable.
  "The narrative could be clearer" is not a finding.
  "Section 3.2 (p. 14) opens with a passive summary of model inputs but does
  not state the section's conclusion — the VOT range selected is never
  justified in the body text" is a finding.
- **Maximum 2 lines per bullet.** If a finding needs more, split it.
- **Never group multiple issues in one bullet.** One problem = one bullet.
