"""
parse_compare.py — Extract comparison data from multiple T&R pivot files

Usage:
  python3 parse_compare.py --detect pivot1.xlsx pivot2.xlsx ...
  python3 parse_compare.py --config config.json --output compare_data.json

Pivot layout (auto-detected, same family as QA pivot):
  Group 1 label_col=1:  TollLights=4, CaptureRate=18, RevTotal=32
  Group 2 label_col=17: MLSpeed=60
  Group 3 label_col=34: GPSpeed=74
  Analysis sheet cols: Year=5, Seg=7, Dir=8, TOD=9, Toll=10, CR=11, Rev=13
"""

import argparse, json, sys
import openpyxl

PERIODS = ['Night','AM-Early','AM-Peak','AM-Shoulder','MD','PM-Shoulder','PM-Peak','PM-Late']

def detect_pivot(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    year_sheets = [sh for sh in wb.sheetnames if sh.startswith('Year_')]
    years = [sh.replace('Year_', '') for sh in year_sheets]

    ws0 = wb[year_sheets[0]]
    rows = list(ws0.iter_rows(values_only=True))

    dir_row = rows[5]; seg_row = rows[6]; len_row = rows[2]
    segs_ordered = []
    seen = set()
    dirs_seen = set()
    for ci in range(30):
        col = 2 + ci
        if col >= len(dir_row): break
        d = dir_row[col]; s = seg_row[col]
        if d and str(d) not in ('Direction',): dirs_seen.add(str(d))
        if s is not None and str(s) not in ('Segment',):
            seg_id = str(int(float(s))) if isinstance(s,(int,float)) else str(s)
            if seg_id not in seen:
                seen.add(seg_id); segs_ordered.append(seg_id)

    seg_lens = {}
    for i, seg_id in enumerate(segs_ordered):
        col = 2 + i
        l = len_row[col] if col < len(len_row) else None
        if l is not None: seg_lens[seg_id] = float(l)

    total_len = round(sum(seg_lens.values()), 2)
    n = len(segs_ordered)
    third = n // 3; rem = n % 3
    zone_suggestion = {
        'North':   segs_ordered[:third],
        'Central': segs_ordered[third:third*2+rem],
        'South':   segs_ordered[third*2+rem:],
    }
    return {
        'path': path,
        'years': years,
        'directions': sorted(dirs_seen),
        'segments': segs_ordered,
        'seg_lens': seg_lens,
        'total_miles': total_len,
        'zone_suggestion': zone_suggestion,
    }

def extract_block(rows, header_row, label_col, seg_ids, dirs):
    dir_row = rows[header_row+1]; seg_row = rows[header_row+2]
    # Limit to exactly n_segs×n_dirs columns to avoid reading into adjacent groups
    n_cols = len(seg_ids) * len(dirs)
    data = {}
    for p_i in range(8):
        pr = rows[header_row+4+p_i]
        period = pr[label_col]
        if period is None: continue
        data[period] = {}
        for ci in range(n_cols):
            col = label_col + 1 + ci
            if col >= len(dir_row): break
            d = dir_row[col]; s = seg_row[col]
            if d and str(d) not in ('Direction',) and s is not None and str(s) not in ('Segment',):
                seg_id = str(int(float(s))) if isinstance(s,(int,float)) else str(s)
                v = pr[col]
                if seg_id in seg_ids: data[period][(str(d), seg_id)] = v
    return data

def parse_pivot(path, cfg):
    segs = cfg['segments']
    dirs = cfg.get('directions',['NB','SB'])
    seg_lens = {k: float(v) for k, v in cfg['seg_lens'].items()}
    ml_lanes = cfg.get('ml_lanes', 1)

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    year_sheets = [sh for sh in wb.sheetnames if sh.startswith('Year_')]
    years = [sh.replace('Year_','') for sh in year_sheets]

    result = {'years': years, 'by_year': {}}

    for sh in year_sheets:
        yr = sh.replace('Year_','')
        ws = wb[sh]
        rows = list(ws.iter_rows(values_only=True))

        # Auto-detect block row positions by scanning for label text
        # This makes the parser resilient to blocks being added/removed between pivot versions
        def find_block_row(label_col, label_text):
            for i, r in enumerate(rows):
                if i > 200: break
                v = r[label_col] if label_col < len(r) else None
                if v and str(v).strip() == label_text:
                    return i
            return None

        row_toll = find_block_row(1,  'TollLights')
        row_cr   = find_block_row(1,  'CaptureRateLights')
        row_rev  = find_block_row(1,  'Revenue Per Period')
        row_mls  = find_block_row(17, 'ML Speed')
        row_gps  = find_block_row(34, 'GP Speed')

        if None in (row_toll, row_cr, row_rev, row_mls, row_gps):
            missing = [n for n,r in [('TollLights',row_toll),('CaptureRateLights',row_cr),
                       ('Revenue Per Period',row_rev),('ML Speed',row_mls),('GP Speed',row_gps)] if r is None]
            raise ValueError(f'Could not find blocks in {sh}: {missing}')

        toll  = extract_block(rows, row_toll, 1,  segs, dirs)
        cr    = extract_block(rows, row_cr,   1,  segs, dirs)
        rev   = extract_block(rows, row_rev,  1,  segs, dirs)
        mls   = extract_block(rows, row_mls,  17, segs, dirs)
        gps   = extract_block(rows, row_gps,  34, segs, dirs)

        yr_data = {}
        for direction in dirs:
            # Corridor averages per period
            def avg(block, p, d=direction):
                vals = [block.get(p,{}).get((d,s)) for s in segs]
                vals = [v for v in vals if v is not None]
                return round(sum(vals)/len(vals),4) if vals else None

            # Min speed across all periods per segment
            def min_speed(spd_block, d=direction):
                result = {}
                for s in segs:
                    vals = [spd_block.get(p,{}).get((d,s)) for p in PERIODS
                            if spd_block.get(p,{}).get((d,s)) and spd_block.get(p,{}).get((d,s)) > 0]
                    if vals:
                        min_v = min(vals)
                        min_p = min(PERIODS, key=lambda p: spd_block.get(p,{}).get((d,s)) or 999)
                        result[s] = {'speed': round(min_v,1), 'period': min_p}
                    else:
                        result[s] = {'speed': None, 'period': None}
                return result

            yr_data[direction] = {
                'toll':  {p: avg(toll, p) for p in PERIODS},
                'cr':    {p: avg(cr,   p) for p in PERIODS},
                'mls':   {p: avg(mls,  p) for p in PERIODS},
                'gps':   {p: avg(gps,  p) for p in PERIODS},
                'toll_seg': {p: {s: toll.get(p,{}).get((direction,s)) for s in segs} for p in PERIODS},
                'cr_seg':   {p: {s: cr.get(p,{}).get((direction,s))   for s in segs} for p in PERIODS},
                'mls_seg':  {p: {s: mls.get(p,{}).get((direction,s))  for s in segs} for p in PERIODS},
                'gps_seg':  {p: {s: gps.get(p,{}).get((direction,s))  for s in segs} for p in PERIODS},
                'min_mls':  min_speed(mls),
                'min_gps':  min_speed(gps),
                # Daily revenue per segment summed across all periods
                'rev_seg_daily': {
                    s: round(sum(rev.get(p,{}).get((direction,s),0) or 0 for p in PERIODS))
                    for s in segs
                },
            }
            # Corridor total daily revenue
            total_daily = sum(yr_data[direction]['rev_seg_daily'].values())
            total_len   = sum(seg_lens[s] for s in segs)
            yr_data[direction]['total_daily_rev']        = round(total_daily)
            yr_data[direction]['rev_per_lane_mi_daily']  = round(total_daily/(total_len*ml_lanes), 2)

        result['by_year'][yr] = yr_data

    # Annual revenue stream by year (sum NB+SB, annualized)
    ann = cfg.get('rev_days', 296)
    result['annual_rev_M'] = {
        yr: round(sum(
            result['by_year'][yr][d]['total_daily_rev'] for d in dirs
        ) * ann / 1_000_000, 3)
        for yr in years
    }
    result['rev_per_lm_M_opening'] = {
        d: round(
            result['by_year'][years[0]]['NB' if 'NB' in dirs else dirs[0]]['rev_per_lane_mi_daily'] * ann / 1_000_000, 3
        ) for d in dirs
    }
    # Opening year = first Year_ sheet after 2025 base (or first year)
    opening_yr = next((y for y in years if int(y) > 2025), years[0])
    result['opening_year'] = opening_yr
    result['rev_per_lm_M_opening'] = {
        d: round(result['by_year'][opening_yr][d]['rev_per_lane_mi_daily'] * ann / 1_000_000, 3)
        for d in dirs
    }
    result['seg_lens'] = seg_lens
    result['directions'] = dirs
    result['ml_lanes'] = ml_lanes
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--detect', nargs='+', help='Pivot files to detect')
    ap.add_argument('--config', help='config.json path')
    ap.add_argument('--output', default='compare_data.json')
    args = ap.parse_args()

    if args.detect:
        results = [detect_pivot(p) for p in args.detect]
        print(json.dumps(results, indent=2))
    elif args.config:
        with open(args.config) as f:
            cfg = json.load(f)
        cases = cfg['cases']
        rev_days = cfg.get('rev_days', 296)
        ml_lanes_map = {c['name']: c.get('ml_lanes',1) for c in cases}

        all_parsed = {}
        for case in cases:
            c_cfg = {**cfg, 'ml_lanes': case.get('ml_lanes',1), 'rev_days': rev_days, 'directions': cfg.get('directions',['NB','SB'])}
            all_parsed[case['name']] = parse_pivot(case['path'], c_cfg)
            all_parsed[case['name']]['label'] = case['label']
            all_parsed[case['name']]['is_base'] = case.get('is_base', False)
            all_parsed[case['name']]['ml_lanes'] = case.get('ml_lanes', 1)

        out = {
            'cases': list(all_parsed.keys()),
            'base_case': next(c['name'] for c in cases if c.get('is_base')),
            'data': all_parsed,
            'seg_lens': all_parsed[list(all_parsed.keys())[0]]['seg_lens'],
            'directions': all_parsed[list(all_parsed.keys())[0]]['directions'],
            'zone_map': cfg.get('zone_map', {}),
            'rev_days': rev_days,
            'bench_rev': cfg.get('bench_rev', []),
        }
        with open(args.output,'w') as f:
            json.dump(out, f)
        print(f"Saved {args.output}")
        for name, d in all_parsed.items():
            print(f"  {name}: {d['years']} | opening={d['opening_year']} | ann_rev={d['annual_rev_M']}")
    else:
        print("ERROR: --detect or --config required", file=sys.stderr); sys.exit(1)

if __name__ == '__main__':
    main()
