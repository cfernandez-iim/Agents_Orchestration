---
name: pivot-review
description: >
  T&R (Traffic & Revenue) model QA dashboard for express lane / managed lane
  projects. Use this skill whenever a user uploads a pivot Excel file with
  sheets named Year_YYYY (e.g. Year_2025, Year_2032) and asks for any of:
  QA analysis, model review, traffic/revenue check, T&R validation, corridor
  growth analysis, toll profile review, capture rate check, speed profile,
  end-to-end toll, benchmarking, or revenue per lane mile. Also trigger when
  the user mentions "pivot" alongside words like "model", "check", "review",
  "QA", "flag", "corridor", "capture rate", or "toll". The skill produces a
  fully-formatted multi-sheet Excel QA workbook from the pivot in one pipeline.
---

# T&R Pivot Review — QA Dashboard

## Output
A formatted 7-sheet Excel workbook:

| Sheet | Content |
|-------|---------|
| 1_Corridor Growth | Highway PCE by zone + CAGR, 4 bar charts |
| 2_Speed Profiles | ML vs GPL speed line charts, 2×4 grid (year × direction) |
| 3_Toll vs GPL Speed | Dual-axis: toll/mile bars (left) + GPL speed line (right) |
| 4_End-to-End Toll & TT | E2E toll/TT/speed tables + 6 side-by-side charts |
| 5_QA Checks | Automated flags A–J — corridor avg + per-segment detail |
| 6_Benchmarking | Toll/CR vs GPL scatter + rev/lane-mile bar chart |
| 7_Scorecard | One-line PASS/WARN/FAIL per check |

---

## Step 1 — Auto-detect and confirm configuration

Run detect mode on the uploaded pivot:
```bash
pip install openpyxl --break-system-packages -q
python3 scripts/parse_pivot.py --input <pivot.xlsx> --detect
```

This outputs a JSON with everything auto-detected from the file:
- Study years (from sheet names)
- Directions (NB/SB or WB/EB — read from pivot header row)
- Segment IDs and lengths in miles (read from pivot rows 2 and 6)
- Zone map suggestion (equal thirds of segments as starting point)

**After running detect, show the user this confirmation message:**

---
*"I've read your pivot. Here's what I found — please confirm or correct before I run the analysis:*

**Auto-detected ✓**
| | |
|---|---|
| Years | [list from detect output] |
| Directions | [list from detect output] |
| Segments | S1 (X.X mi), S2 (X.X mi), … |
| Total corridor | XX.X miles |

**Please confirm or correct these project settings:**

| Setting | Value | Notes |
|---------|-------|-------|
| Zone map | North: S1–SX, Central: SX–SX, South: SX–SX | Suggested as equal thirds — correct if needed |
| Exclude segments | None | e.g. auxiliary segments like S19 typically excluded from core analysis |
| Hard cap | [from memory if known, else: *please provide $/mile by year*] | CA contract term |
| OUFR (soft cap) | [from memory if known, else: *please provide $/mile by year*] | CA contract term |
| ML lanes | 2 per direction | Change if different |
| Benchmark corridors | NTE ($37k/lane-mi), LBJ ($32.5k), NTE 35W ($36k), I-66 ($24k), SR400 ($24k) | Update if project uses different comparables |

Reply **'looks good'** to run, or tell me what to change."*

---

Wait for the user to confirm. If they request changes, update the config accordingly. When confirmed, proceed to Step 2.

### What requires user input (never auto-assumed)
- **Zone map** — North/Central/South boundaries are a project-specific business decision
- **Segments to exclude** — auxiliary or ramp segments (e.g. S19) may need to be excluded from core analysis
- **Hard caps and OUFRs** — set by the concession agreement, vary per project and year
- **ML lanes** — typically 2 but may differ
- **Benchmarks** — project-specific comparable corridors

### What is always auto-detected (never ask the user)
- Years, directions, segment IDs, segment lengths, periods

---

## Step 2 — Build config.json

From the confirmed settings, build a `config.json` file:
```json
{
  "years": ["2025", "2032", "2040", "2050"],
  "directions": ["NB", "SB"],
  "segments": ["1","2","3","4","5","6","7","8","9","10"],
  "seg_lens": {"1":1.3, "2":1.3, "3":0.6, "4":1.5, "5":2.0,
               "6":3.6, "7":2.9, "8":3.8, "9":3.4, "10":4.5},
  "zone_map": {
    "North":   ["1","2","3","4"],
    "Central": ["5","6","7"],
    "South":   ["8","9","10"]
  },
  "ml_lanes": 2,
  "hard_caps": {"2025":2.08, "2032":3.60, "2040":4.20, "2050":5.15},
  "oufrs":     {"2025":1.04, "2032":1.80, "2040":2.10, "2050":2.58},
  "bench_rev": [
    ["NTE",    5.49, 37000],
    ["LBJ",    4.22, 32500],
    ["NTE 35W",7.92, 36000],
    ["I-66",   3.72, 24000],
    ["SR400*", 4.50, 24000]
  ]
  // bench_rev format: [name, rev_$M_per_lane_mi_year, corridor_PCE_per_GP_lane]
}
```

---

## Step 3 — Parse pivot

```bash
python3 scripts/parse_pivot.py --input <pivot.xlsx> --config config.json --output full_qa_data.json
```

---

## Step 4 — Build QA workbook

Before running, inject the project config into `build_report.py`.
The script reads `full_qa_data.json` but still needs caps and benchmarks
passed at the top. Update these variables in `scripts/build_report.py`:

```python
HARD_CAPS = {yr: val, ...}    # from config.json hard_caps
OUFRS     = {yr: val, ...}    # from config.json oufrs
BENCH_REV = [(...), ...]      # from config.json bench_rev
```

Then run:
```bash
python3 scripts/build_report.py full_qa_data.json
```

Output: `I24_ChoiceLanes_QA_vX.xlsx` — present this to the user.

---

## Pivot block layout (0-indexed rows/cols)

Only change these if the pivot schema changes:
```
Group 1 (label_col=1):  TollLights=4, CaptureRate=18, RevLights=46,
                        RevMedA=60, RevMedB=74, RevHeavyA=88
Group 2 (label_col=25): MLSpeed=60
Group 3 (label_col=50): GPSpeed=60
Group 4 (label_col=75): HighwayPCE=4, HighwayVol=18, DiffTime=74, LVrToll=88
Segment lengths: row index 2, cols 2+ (one per segment in order)
Segment IDs:     row index 6, cols 2+ (each segment appears twice: NB + SB)
Direction labels: row index 5, cols 2+
```

---

## QA rules

| Check | FAIL | WARN | PASS |
|-------|------|------|------|
| A. Toll YoY corridor avg | Toll drops | — | Non-decreasing |
| B. Toll YoY per segment | Any segment drops | — | Non-decreasing |
| C. CR YoY corridor avg | CR drops AND toll flat/down | CR drops while toll rises | CR flat or growing |
| D. CR YoY per segment | CR drops AND toll flat/down | CR drops while toll rises | CR flat or growing |
| E. GPL speed YoY peaks | Speed rises >5% | — | Non-increasing |
| F. GPL speed per segment | Any peak segment rises | — | Non-increasing |
| G. ML speed corridor avg | < 45 mph (CA breach) | < 55 mph target | ≥ 55 mph |
| H. ML speed per segment | < 45 mph | < 55 mph | ≥ 55 mph |
| I. Peak/Shoulder toll | Shoulder > Peak | — | Shoulder ≤ Peak |
| J. Corridor PCE growth | PCE drops YoY | — | Non-decreasing |

**CR rule:** Flat CR = PASS. CR grows slower than toll = PASS. CR drops while toll rises = WARN. CR drops with no toll rise = FAIL.

**Scorecard** derives result from per-segment section D (not corridor averages).

---

## Known openpyxl quirks (handled in build_report.py)
| Issue | Fix |
|-------|-----|
| Scatter axes inverted | `Series(y_ref, x_ref)` — first arg is Y |
| Double X labels on combined chart | `lc2.x_axis = bc.x_axis` before `bc += lc2` |
| Secondary Y axis | Set `axId`, `crossAx`, `crosses='max'` on both axes |
| Merged cell conflicts | Chart headers spaced ≥20 cols apart |

## Reference files
- `scripts/parse_pivot.py` — two-mode parser (--detect and --config/--run)
- `scripts/build_report.py` — QA workbook builder
- `references/example_data.json` — example of the JSON schema from Step 3
