"""
parse_pivot.py — Two-mode T&R pivot parser

MODE 1 (detect): python3 parse_pivot.py --input pivot.xlsx --detect
  Auto-detects segments, lengths, directions, years.
  Prints a JSON summary for Claude to show the user for confirmation.

MODE 2 (run): python3 parse_pivot.py --input pivot.xlsx --config config.json --output full_qa_data.json
  Runs full extraction using confirmed config.
  config.json produced by Claude after user confirms settings.
"""

import argparse, json, sys
import openpyxl

PERIODS = ['Night','AM-Early','AM-Peak','AM-Shoulder','MD',
           'PM-Shoulder','PM-Peak','PM-Late']

# ── Extraction helpers ─────────────────────────────────────────────────
def extract_block(rows, header_row, label_col):
    dir_row = rows[header_row + 1]
    seg_row = rows[header_row + 2]
    data = {}
    for p_i in range(8):
        pr = rows[header_row + 4 + p_i]
        period = pr[label_col]
        if period is None:
            continue
        data[period] = {}
        for ci in range(22):
            col = label_col + 1 + ci
            if col >= len(dir_row):
                break
            d = dir_row[col]
            s = str(int(seg_row[col])) if (seg_row[col] is not None and
                    isinstance(seg_row[col], (int, float))) else (
                    str(seg_row[col]) if seg_row[col] is not None else None)
            v = pr[col]
            if d and s:
                data[period][(d, s)] = v
    return data

def parse_sheet(ws):
    rows = list(ws.iter_rows(values_only=True))
    return {
        'TollLights':  extract_block(rows, 4,   1),
        'CaptureRate': extract_block(rows, 18,  1),
        'RevLights':   extract_block(rows, 46,  1),
        'RevMedA':     extract_block(rows, 60,  1),
        'RevMedB':     extract_block(rows, 74,  1),
        'RevHeavyA':   extract_block(rows, 88,  1),
        'MLSpeed':     extract_block(rows, 60,  25),
        'GPSpeed':     extract_block(rows, 60,  50),
        'DiffTime':    extract_block(rows, 74,  75),
        'LVrToll':     extract_block(rows, 88,  75),
        'HighwayPCE':  extract_block(rows, 4,   75),
        'HighwayVol':  extract_block(rows, 18,  75),
    }

# ── MODE 1: detect ─────────────────────────────────────────────────────
def detect(pivot_path):
    wb = openpyxl.load_workbook(pivot_path, read_only=True, data_only=True)
    years = [sh.replace('Year_', '') for sh in wb.sheetnames if sh.startswith('Year_')]

    # Use first year sheet to detect segments, lengths and directions
    ws0 = wb[[sh for sh in wb.sheetnames if sh.startswith('Year_')][0]]
    rows = list(ws0.iter_rows(values_only=True))

    # Row index 2: col1='Length', cols 2+ = one length per segment in order
    # Row index 5: Direction row (NB,SB,NB,SB... paired per segment)
    # Row index 6: Segment IDs (1,1,2,2,3,3... each segment appears twice for NB+SB)
    dir_row = rows[5]
    seg_row = rows[6]
    len_row = rows[2]

    # Step 1: collect unique segment IDs in the order they first appear
    segs_ordered = []
    seen_segs = set()
    directions_seen = set()
    for ci in range(22):
        col = 2 + ci
        if col >= len(seg_row): break
        d = dir_row[col]
        s = seg_row[col]
        if d: directions_seen.add(str(d))
        if s is not None and isinstance(s, (int, float)):
            seg_id = str(int(s))
            if seg_id not in seen_segs:
                seen_segs.add(seg_id)
                segs_ordered.append(seg_id)

    # Step 2: lengths are in len_row at cols 2, 3, 4... one per unique segment (in order)
    seg_lens = {}
    for i, seg_id in enumerate(segs_ordered):
        col = 2 + i
        l = len_row[col] if col < len(len_row) else None
        if l is not None:
            seg_lens[seg_id] = float(l)

    seg_ids    = list(seg_lens.keys())
    directions = sorted(directions_seen)

    # Suggest zone map: equal thirds
    n = len(seg_ids)
    third = n // 3
    remainder = n % 3
    # distribute remainder into middle zone
    north_end   = third
    central_end = third * 2 + remainder
    zone_map_suggestion = {
        'North':   seg_ids[:north_end],
        'Central': seg_ids[north_end:central_end],
        'South':   seg_ids[central_end:],
    }

    total_len = round(sum(seg_lens.values()), 2)

    out = {
        'years':       years,
        'directions':  directions,
        'segments':    seg_ids,
        'seg_lens':    seg_lens,
        'total_miles': total_len,
        'zone_map_suggestion': zone_map_suggestion,
        'periods':     PERIODS,
    }
    print(json.dumps(out, indent=2))

# ── MODE 2: run full extraction ────────────────────────────────────────
def run(pivot_path, config_path, output_path):
    with open(config_path) as f:
        cfg = json.load(f)

    CORE_SEGS = cfg['segments']
    SEG_LENS  = {k: float(v) for k, v in cfg['seg_lens'].items()}
    ZONE_MAP  = cfg['zone_map']
    ML_LANES  = cfg.get('ml_lanes', 2)

    wb = openpyxl.load_workbook(pivot_path, read_only=True, data_only=True)
    YEARS = [sh.replace('Year_', '') for sh in wb.sheetnames if sh.startswith('Year_')]
    raw = {yr: parse_sheet(wb[f'Year_{yr}']) for yr in YEARS}

    yr_pairs    = [(YEARS[i], YEARS[i+1]) for i in range(len(YEARS)-1)]
    cagr_labels = [f"{y1[-2:]}–{y2[-2:]}'" for y1, y2 in yr_pairs]

    def seg_mean(block, period, direction, segs):
        vals = [block.get(period,{}).get((direction,s)) for s in segs]
        vals = [v for v in vals if v is not None]
        return round(sum(vals)/len(vals), 4) if vals else None

    def seg_sum(block, period, direction, segs):
        return sum(v for v in [block.get(period,{}).get((direction,s)) for s in segs] if v)

    def cagr(v1, v2, y1, y2):
        if not v1 or not v2 or v1 <= 0: return None
        return round((v2/v1)**(1/int(y2)-int(y1)) - 1, 5) if False else \
               round((v2/v1)**(1/(int(y2)-int(y1))) - 1, 5)

    DIRS = cfg.get('directions', ['NB','SB'])

    data = {}
    for yr in YEARS:
        yd = raw[yr]; data[yr] = {}
        for direction in DIRS:
            data[yr][direction] = {
                'toll':     {p: seg_mean(yd['TollLights'],  p, direction, CORE_SEGS) for p in PERIODS},
                'cr':       {p: seg_mean(yd['CaptureRate'],  p, direction, CORE_SEGS) for p in PERIODS},
                'gps':      {p: seg_mean(yd['GPSpeed'],      p, direction, CORE_SEGS) for p in PERIODS},
                'mls':      {p: seg_mean(yd['MLSpeed'],      p, direction, CORE_SEGS) for p in PERIODS},
                'toll_seg': {p: {s: yd['TollLights'].get(p,{}).get((direction,s)) for s in CORE_SEGS} for p in PERIODS},
                'cr_seg':   {p: {s: yd['CaptureRate'].get(p,{}).get((direction,s)) for s in CORE_SEGS} for p in PERIODS},
                'gps_seg':  {p: {s: yd['GPSpeed'].get(p,{}).get((direction,s)) for s in CORE_SEGS} for p in PERIODS},
                'mls_seg':  {p: {s: yd['MLSpeed'].get(p,{}).get((direction,s)) for s in CORE_SEGS} for p in PERIODS},
                'zone_pce': {
                    zone: round(sum(seg_sum(yd['HighwayPCE'], p, direction, segs) for p in PERIODS))
                    for zone, segs in ZONE_MAP.items()
                },
            }

    zone_cagr = {zone: {d: {} for d in DIRS} for zone in ZONE_MAP}
    for zone in ZONE_MAP:
        for direction in DIRS:
            for (y1,y2), lbl in zip(yr_pairs, cagr_labels):
                v1 = data[y1][direction]['zone_pce'].get(zone)
                v2 = data[y2][direction]['zone_pce'].get(zone)
                zone_cagr[zone][direction][lbl] = cagr(v1, v2, y1, y2)

    rev_seg = {}
    for yr in YEARS:
        yd = raw[yr]; rev_seg[yr] = {}
        for direction in DIRS:
            rev_seg[yr][direction] = {}
            for s in CORE_SEGS:
                total = sum(
                    (yd[cls].get(p,{}).get((direction,s)) or 0)
                    for cls in ['RevLights','RevMedA','RevMedB','RevHeavyA']
                    for p in PERIODS
                )
                rev_seg[yr][direction][s] = round(total)

    rev_corridor = {}
    for yr in YEARS:
        rev_corridor[yr] = {}
        for direction in DIRS:
            total_rev = sum(rev_seg[yr][direction][s] for s in CORE_SEGS)
            total_len = sum(SEG_LENS[s] for s in CORE_SEGS)
            rev_corridor[yr][direction] = {
                'total_rev': round(total_rev),
                'rev_per_lane_mile': round(total_rev / (total_len * ML_LANES), 2),
            }

    hpce_seg = {
        yr: {
            direction: {
                p: {s: raw[yr]['HighwayPCE'].get(p,{}).get((direction,s)) for s in CORE_SEGS}
                for p in PERIODS
            }
            for direction in DIRS
        }
        for yr in YEARS
    }

    out = {
        'years': YEARS, 'year_pairs': yr_pairs, 'cagr_labels': cagr_labels,
        'data': data, 'zone_cagr': zone_cagr,
        'zone_map': ZONE_MAP, 'seg_lens': SEG_LENS,
        'hpce_seg': hpce_seg, 'rev_seg': rev_seg, 'rev_corridor': rev_corridor,
        'directions': DIRS,
    }
    with open(output_path, 'w') as f:
        json.dump(out, f)
    print(f"Saved {output_path}  ({len(YEARS)} years: {YEARS}, {len(CORE_SEGS)} segments, dirs: {DIRS})")

# ── Entry point ────────────────────────────────────────────────────────
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--input',   required=True,  help='Path to pivot.xlsx')
    ap.add_argument('--detect',  action='store_true', help='Auto-detect mode — prints JSON summary')
    ap.add_argument('--config',  help='Path to confirmed config.json (run mode)')
    ap.add_argument('--output',  default='full_qa_data.json', help='Output JSON path (run mode)')
    args = ap.parse_args()

    if args.detect:
        detect(args.input)
    elif args.config:
        run(args.input, args.config, args.output)
    else:
        print("ERROR: provide either --detect or --config <path>", file=sys.stderr)
        sys.exit(1)
