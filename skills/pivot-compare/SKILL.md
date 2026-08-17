---
name: pivot-compare
description: >
  Multi-case T&R model comparison for express lane / managed lane projects.
  Use this skill whenever a user uploads multiple pivot Excel files (one per
  model case/scenario) and asks to compare them, see differences in performance,
  analyse speed or revenue by case, or run a case comparison. Triggers include:
  "compare cases", "compare pivots", "case comparison", "1+1 vs 2+2", "base vs
  alternative", "speed by case", "revenue comparison", "differential analysis",
  or any mention of comparing multiple model runs. Each case has its own pivot
  Excel with Year_YYYY sheets. Produces a formatted 6-sheet comparison workbook.
---

# T&R Pivot Case Comparison Skill

## Output — 6-sheet Excel workbook

| Sheet | Content |
|-------|---------|
| 1_GPL Speed | GPL speed by case × year × direction, bar charts per year |
| 2_ML Speed | ML speed by case, same format, flagged below 55/45 mph |
| 3_Speed Differential | Δ mph vs base case: NB ML, SB ML, NB GPL, SB GPL per year |
| 4_Revenue Comparison | Annual revenue stream, differential vs base, rev/lane-mi at opening |
| 5_Toll & CR Comparison | Toll/mile and capture rate by case × year × direction |
| 6_Summary Scorecard | All key metrics in one table, green = better than base, red = worse |
| 7_MinSpeed_{case} | Heat-map table: min speed per segment × direction × year for each case |

**Data integrity note:** Extra content added by analysts in the Analysis sheet or beyond the pivot's 4 structured column groups is automatically ignored — the parser reads only the exact `n_segs × n_dirs` columns per block, so adjacent data cannot bleed in.

---

## Step 1 — Detect pivots and confirm configuration

```bash
pip install openpyxl --break-system-packages -q
python3 scripts/parse_compare.py --detect pivot1.xlsx pivot2.xlsx ...
```

Show the user this confirmation message:

---
*"I've read your pivots. Here's what I found — please confirm before running:*

**Auto-detected ✓**
| | |
|---|---|
| Years | [from sheets] |
| Directions | NB, SB (or WB/EB) |
| Segments | S1–S7, total XX.X miles |

**Please confirm these settings:**

| Setting | Value |
|---------|-------|
| Base case | [ask user — which file/case is the base?] |
| Case labels | e.g. "1+1 (Base)", "2+2 (Alt)" |
| ML lanes per case | e.g. 1+1 = 1 lane, 2+2 = 2 lanes |
| Zone map | North: S1–S2, Central: S3–S5, South: S6–S7 (equal thirds suggestion) |
| Annualization factor | 296 revenue days (confirm or provide) |
| Revenue benchmarks | NTE $5.49M, LBJ $4.22M, NTE 35W $7.92M, I-66 $3.72M, SR400 $4.50M |

Reply **'looks good'** to run, or correct anything."*

---

### Known bugs fixed in this version
1. **Column bleed-across** — `extract_block` used `range(30)`, reading past the end of a block into the next group. Fixed to `range(n_segs × n_dirs)`.

2. **Hardcoded block row positions** — the parser used fixed row numbers (e.g. row 74 for GP Speed). Different pivot versions can have blocks at different rows depending on which optional blocks are included. Fixed to **auto-detect block row positions by scanning for the label text** (e.g. scanning for `'GP Speed'` in label_col=34). This makes the parser resilient to any block being added or removed between pivot runs.

### What to always ask the user
- **Which case is the base** — never assume; always ask explicitly
- **ML lanes per case** — needed for rev/lane-mile calculation
- **Case labels** — user-friendly names for charts (e.g. "1+1 Base", "2+2 Alternative")
- **Annualization factor** — if not in pivot, confirm 296 or ask

### What is auto-detected
- Years, directions, segments, lengths from pivot structure

---

## Step 2 — Write config.json

```json
{
  "segments":   ["1","2","3","4","5","6","7"],
  "seg_lens":   {"1":3.0, "2":2.2, "3":3.4, "4":4.4, "5":3.0, "6":4.4, "7":5.6},
  "directions": ["NB","SB"],
  "zone_map":   {"North":["1","2"],"Central":["3","4","5"],"South":["6","7"]},
  "rev_days":   296,
  "bench_rev":  [["NTE",5.49,37000],["LBJ",4.22,32500],["NTE 35W",7.92,36000],
                 ["I-66",3.72,24000],["SR400*",4.50,24000]],
  "cases": [
    {"name":"1+1","label":"1+1 (Base)","path":"pivot1.xlsx","ml_lanes":1,"is_base":true},
    {"name":"2+2","label":"2+2 (Alt)","path":"pivot2.xlsx","ml_lanes":2,"is_base":false}
  ]
}
```

`bench_rev` format: `[name, $M/lane-mi/year, corridor_PCE_per_GP_lane]`

---

## Step 3 — Parse all pivots

```bash
python3 scripts/parse_compare.py --config config.json --output compare_data.json
```

---

## Step 4 — Build comparison workbook

```bash
python3 scripts/build_compare.py compare_data.json
# Output: Case_Comparison.xlsx
```

---

## Pivot block layout (these pivots use different column groups than QA pivot)

```
Group 1 (label_col=1):  TollLights=4, CaptureRate=18, RevTotal=32
Group 2 (label_col=17): MLSpeed=60
Group 3 (label_col=34): GPSpeed=74
Segment lengths: row index 2, cols 2+ (one per segment in order)
Segment IDs:     row index 6, cols 2+ (NB+SB paired, each appears twice)
Direction labels: row index 5
```

This layout differs from the QA pivot (which uses label_col=1,25,50,75).
The parser auto-detects segments and lengths from the file.

---

## Case colour scheme

Up to 4 cases supported. Colors assigned in order:
1. `1A3C2A` — dark green (typically base)
2. `2E75B6` — blue
3. `ED7D31` — orange
4. `70AD47` — light green

---

## Revenue units
- Annual revenue: $M/year (daily workday rev × rev_days / 1,000,000)
- Rev per lane-mile: $M/lane-mi/year
- Opening year = first Year sheet after 2025 base year
