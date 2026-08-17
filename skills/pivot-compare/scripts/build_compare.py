"""
build_compare.py — Case comparison workbook builder
Usage: python3 build_compare.py [compare_data.json]
"""

import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, Reference, Series

DATA_PATH = sys.argv[1] if len(sys.argv) > 1 else 'compare_data.json'
with open(DATA_PATH) as f:
    D = json.load(f)

CASES     = D['cases']
BASE      = D['base_case']
DATA      = D['data']
SEG_LENS  = D['seg_lens']
DIRS      = D['directions']
SEGS      = list(D['seg_lens'].keys())
ZONE_MAP  = D['zone_map']
REV_DAYS  = D['rev_days']
BENCH_REV = D['bench_rev']
PERIODS   = ['Night','AM-Early','AM-Peak','AM-Shoulder','MD','PM-Shoulder','PM-Peak','PM-Late']
PLABS     = ['N','AM-E','AM-P','AM-Sh','MD','PM-Sh','PM-P','PM-L']
YEARS     = DATA[BASE]['years']
OPENING   = DATA[BASE]['opening_year']

# ── Palette ────────────────────────────────────────────────────────────
C = {
    'dark':'1A3C2A','mid':'2D6A4F','light':'52B788','pale':'D8F3DC',
    'row':'F0FAF4','white':'FFFFFF',
    'red':'FDECEA','amber':'FFF3CD','green':'EBF9EB',
    'grn_txt':'006100','amb_txt':'7D4E00','red_txt':'9C0006',
    'base_bar':'1A3C2A',
}
# Case colours — cycle through greens/blues for up to 4 cases
CASE_COLORS = ['1A3C2A','2E75B6','ED7D31','70AD47','7030A0']
CASE_COL = {c: CASE_COLORS[i % len(CASE_COLORS)] for i, c in enumerate(CASES)}

def hf(col): return PatternFill('solid', start_color=col, end_color=col)
def bd():
    s = Side(style='thin', color='CCCCCC'); return Border(left=s,right=s,top=s,bottom=s)
def al(h='center', wrap=False): return Alignment(horizontal=h, vertical='center', wrap_text=wrap)
def ft(bold=False, sz=10, color='000000', italic=False):
    return Font(name='Arial', bold=bold, size=sz, color=color, italic=italic)

def hdr(ws, r, c, txt, bg=None, fg='FFFFFF', sz=10, bold=True, h='center', cs=1, rs=1):
    cell = ws.cell(row=r, column=c, value=txt)
    cell.font = Font(name='Arial', bold=bold, size=sz, color=fg)
    cell.fill = hf(bg or C['dark']); cell.alignment = al(h, wrap=True); cell.border = bd()
    if cs > 1 or rs > 1:
        ws.merge_cells(start_row=r, start_column=c, end_row=r+rs-1, end_column=c+cs-1)
    return cell

def wv(ws, r, c, v, fmt=None, bg=None, bold=False, color='000000', h='center', italic=False):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = Font(name='Arial', bold=bold, size=10, color=color, italic=italic)
    cell.alignment = al(h); cell.border = bd()
    if bg:  cell.fill = hf(bg)
    if fmt: cell.number_format = fmt
    return cell

def sec_title(ws, r, c, txt, nc=20, sub=None):
    ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c+nc-1)
    cell = ws.cell(row=r, column=c, value=txt)
    cell.font = Font(name='Arial', bold=True, size=13, color='FFFFFF')
    cell.fill = hf(C['dark']); cell.alignment = al('left'); ws.row_dimensions[r].height = 22
    if sub:
        ws.merge_cells(start_row=r+1, start_column=c, end_row=r+1, end_column=c+nc-1)
        sc = ws.cell(row=r+1, column=c, value=sub)
        sc.font = Font(name='Arial', bold=True, size=10, color=C['mid'])
        sc.fill = hf(C['row']); sc.alignment = al('left', wrap=True); ws.row_dimensions[r+1].height = 28

def chart_hdr(ws, r, c, txt, nc=10):
    ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c+nc-1)
    cell = ws.cell(row=r, column=c, value=txt)
    cell.font = Font(name='Arial', bold=True, size=10, color='FFFFFF')
    cell.fill = hf(C['mid']); cell.alignment = al('center'); ws.row_dimensions[r].height = 16

def make_bar_chart(title, data_rows, cat_rows, colors, w=18, h=11, y_title=None,
                   y_fmt=None, y_min=None, show_labels=False):
    """data_rows: list of (ws_ref_obj, series_title)"""
    bc = BarChart(); bc.type = 'col'; bc.grouping = 'clustered'; bc.style = 2
    bc.gapWidth = 60; bc.title = None; bc.legend.position = 'b'
    bc.width = w; bc.height = h
    if y_title: bc.y_axis.title = y_title
    if y_fmt:   bc.y_axis.numFmt = y_fmt
    if y_min is not None: bc.y_axis.scaling.min = y_min
    for (ref, label), col in zip(data_rows, colors):
        s = Series(ref, title=label)
        s.graphicalProperties.solidFill = col
        s.graphicalProperties.line.noFill = True
        bc.append(s)
    bc.set_categories(cat_rows)
    return bc

wb = Workbook(); wb.remove(wb.active)

# ═══════════════════════════════════════════════════════════════════════
# SHEET 1 — GPL SPEED BY CASE
# ═══════════════════════════════════════════════════════════════════════
ws1 = wb.create_sheet('1_GPL Speed')
ws1.sheet_view.showGridLines = False
ws1.column_dimensions['A'].width = 2
for i in range(2, 100): ws1.column_dimensions[get_column_letter(i)].width = 10

sec_title(ws1, 1, 2, 'GPL Speed Comparison by Case & Year', nc=40,
    sub=f'Corridor average GPL speed (mph) across all segments. Base case: {BASE}.')

# One data table + chart per year × direction
# Layout: years across columns, NB top / SB bottom
ROW_OFFSETS_D = {'NB': 4, 'SB': 30}
COL_OFFSETS_Y = {yr: 2 + yi * 14 for yi, yr in enumerate(YEARS)}

for direction in DIRS:
    for yr in YEARS:
        db = ROW_OFFSETS_D[direction]
        col_s = COL_OFFSETS_Y[yr]

        chart_hdr(ws1, db-1, col_s, f'{yr} – {direction} GPL Speed by Case', nc=12)
        hdr(ws1, db, col_s, 'Period', bg=C['dark'])
        for ci, case in enumerate(CASES):
            hdr(ws1, db, col_s+1+ci, DATA[case]['label'], bg=C['dark'])

        for pi, p in enumerate(PERIODS):
            r = db + 1 + pi; ws1.row_dimensions[r].height = 14
            wv(ws1, r, col_s, PLABS[pi], h='left')
            for ci, case in enumerate(CASES):
                v = DATA[case]['by_year'].get(yr, {}).get(direction, {}).get('gps', {}).get(p)
                bg = C['row'] if pi % 2 == 0 else C['white']
                wv(ws1, r, col_s+1+ci, round(v, 1) if v else None, fmt='0.0', bg=bg)

        # Chart
        bc = BarChart(); bc.type = 'col'; bc.grouping = 'clustered'; bc.style = 2
        bc.gapWidth = 60; bc.title = None; bc.legend.position = 'b'
        bc.width = 18; bc.height = 11; bc.y_axis.title = 'GPL Speed (mph)'
        bc.y_axis.scaling.min = 0

        for ci, case in enumerate(CASES):
            ref = Reference(ws1, min_col=col_s+1+ci, max_col=col_s+1+ci,
                            min_row=db+1, max_row=db+8)
            s = Series(ref, title=DATA[case]['label'])
            s.graphicalProperties.solidFill = CASE_COL[case]
            s.graphicalProperties.line.noFill = True
            bc.append(s)
        bc.set_categories(Reference(ws1, min_col=col_s, max_col=col_s, min_row=db+1, max_row=db+8))
        ws1.add_chart(bc, f'{get_column_letter(col_s+len(CASES)+2)}{db}')

# ═══════════════════════════════════════════════════════════════════════
# SHEET 2 — ML SPEED BY CASE
# ═══════════════════════════════════════════════════════════════════════
ws2 = wb.create_sheet('2_ML Speed')
ws2.sheet_view.showGridLines = False
ws2.column_dimensions['A'].width = 2
for i in range(2, 100): ws2.column_dimensions[get_column_letter(i)].width = 10

sec_title(ws2, 1, 2, 'ML Speed Comparison by Case & Year', nc=40,
    sub=f'Corridor average ML speed (mph). Base: {BASE}. Target ≥55 mph (amber), Min 45 mph (red).')

for direction in DIRS:
    for yr in YEARS:
        db = ROW_OFFSETS_D[direction]; col_s = COL_OFFSETS_Y[yr]
        chart_hdr(ws2, db-1, col_s, f'{yr} – {direction} ML Speed by Case', nc=12)
        hdr(ws2, db, col_s, 'Period', bg=C['dark'])
        for ci, case in enumerate(CASES):
            hdr(ws2, db, col_s+1+ci, DATA[case]['label'], bg=C['dark'])
        for pi, p in enumerate(PERIODS):
            r = db + 1 + pi; ws2.row_dimensions[r].height = 14
            wv(ws2, r, col_s, PLABS[pi], h='left')
            for ci, case in enumerate(CASES):
                v = DATA[case]['by_year'].get(yr, {}).get(direction, {}).get('mls', {}).get(p)
                bg = C['red'] if (v and v < 45) else (C['amber'] if (v and v < 55) else
                     (C['row'] if pi % 2 == 0 else C['white']))
                wv(ws2, r, col_s+1+ci, round(v, 1) if v else None, fmt='0.0', bg=bg)
        bc = BarChart(); bc.type = 'col'; bc.grouping = 'clustered'; bc.style = 2
        bc.gapWidth = 60; bc.title = None; bc.legend.position = 'b'
        bc.width = 18; bc.height = 11; bc.y_axis.title = 'ML Speed (mph)'
        bc.y_axis.scaling.min = 0
        for ci, case in enumerate(CASES):
            ref = Reference(ws2, min_col=col_s+1+ci, max_col=col_s+1+ci, min_row=db+1, max_row=db+8)
            s = Series(ref, title=DATA[case]['label'])
            s.graphicalProperties.solidFill = CASE_COL[case]
            s.graphicalProperties.line.noFill = True; bc.append(s)
        bc.set_categories(Reference(ws2, min_col=col_s, max_col=col_s, min_row=db+1, max_row=db+8))
        ws2.add_chart(bc, f'{get_column_letter(col_s+len(CASES)+2)}{db}')

# ═══════════════════════════════════════════════════════════════════════
# SHEET 3 — SPEED DIFFERENTIAL (vs base case)
# ═══════════════════════════════════════════════════════════════════════
ws3 = wb.create_sheet('3_Speed Differential')
ws3.sheet_view.showGridLines = False
ws3.column_dimensions['A'].width = 2
for i in range(2, 100): ws3.column_dimensions[get_column_letter(i)].width = 10

NON_BASE = [c for c in CASES if c != BASE]

sec_title(ws3, 1, 2, f'Speed Differential vs Base Case ({BASE})', nc=50,
    sub='Δ mph = Case X minus Base Case. Positive = faster. NB ML / SB ML / NB GPL / SB GPL.')

# One data table + chart per year × comparison case
for ci_nb, comp in enumerate(NON_BASE):
    for yi, yr in enumerate(YEARS):
        db = 4 + ci_nb * 32 + yi * 0  # stacked vertically by comp case, years side by side
        col_s = 2 + yi * 16

        chart_hdr(ws3, db-1, col_s, f'{yr} – Δ Speed: {DATA[comp]["label"]} vs {DATA[BASE]["label"]}', nc=14)
        hdr(ws3, db, col_s, 'Period', bg=C['dark'])
        for metric, label in [('NB ML','NB ML'),('SB ML','SB ML'),('NB GPL','NB GPL'),('SB GPL','SB GPL')]:
            col_idx = col_s + 1 + ['NB ML','SB ML','NB GPL','SB GPL'].index(metric)
            hdr(ws3, db, col_idx, label, bg=C['dark'])

        for pi, p in enumerate(PERIODS):
            r = db + 1 + pi; ws3.row_dimensions[r].height = 14
            wv(ws3, r, col_s, PLABS[pi], h='left')
            for mi, (dir_, metric) in enumerate([('NB','mls'),('SB','mls'),('NB','gps'),('SB','gps')]):
                v_base = DATA[BASE]['by_year'].get(yr,{}).get(dir_,{}).get(metric,{}).get(p)
                v_comp = DATA[comp]['by_year'].get(yr,{}).get(dir_,{}).get(metric,{}).get(p)
                diff = round(v_comp - v_base, 2) if (v_base and v_comp) else None
                bg = (C['green'] if diff and diff > 0.5 else
                      C['red']   if diff and diff < -0.5 else C['white'])
                wv(ws3, r, col_s+1+mi, diff, fmt='0.0', bg=bg)

        # Differential bar chart: 4 series (NB ML, SB ML, NB GPL, SB GPL)
        bc = BarChart(); bc.type = 'col'; bc.grouping = 'clustered'; bc.style = 2
        bc.gapWidth = 60; bc.title = None; bc.legend.position = 'b'
        bc.width = 20; bc.height = 12; bc.y_axis.title = 'Δ mph'
        diff_colors = [C['dark'], C['mid'], C['light'], '95D5B2']
        for mi, label in enumerate(['NB ML','SB ML','NB GPL','SB GPL']):
            ref = Reference(ws3, min_col=col_s+1+mi, max_col=col_s+1+mi, min_row=db+1, max_row=db+8)
            s = Series(ref, title=label)
            s.graphicalProperties.solidFill = diff_colors[mi]
            s.graphicalProperties.line.noFill = True; bc.append(s)
        bc.set_categories(Reference(ws3, min_col=col_s, max_col=col_s, min_row=db+1, max_row=db+8))
        ws3.add_chart(bc, f'{get_column_letter(col_s+7)}{db}')

    if len(NON_BASE) > 1:
        # Offset rows for next comp case
        pass  # handled by ci_nb * 32 above

# ═══════════════════════════════════════════════════════════════════════
# SHEET 4 — REVENUE COMPARISON
# ═══════════════════════════════════════════════════════════════════════
ws4 = wb.create_sheet('4_Revenue Comparison')
ws4.sheet_view.showGridLines = False
ws4.column_dimensions['A'].width = 2
for i in range(2, 60): ws4.column_dimensions[get_column_letter(i)].width = 12

sec_title(ws4, 1, 2, 'Revenue Comparison by Case', nc=30,
    sub=f'Annual revenue ($M, {REV_DAYS} revenue days). Revenue per lane-mile at opening year ({OPENING}).')

# Annual revenue stream table
r = 4
hdr(ws4, r, 2, 'Annual Revenue Stream ($M/year)', bg=C['mid'], cs=len(YEARS)+2)
hdr(ws4, r+1, 2, 'Case'); hdr(ws4, r+1, 3, 'Lanes')
for yi, yr in enumerate(YEARS): hdr(ws4, r+1, 4+yi, yr)
hdr(ws4, r+1, 4+len(YEARS), 'CAGR')
r += 2; REV_TAB_START = r

for ci, case in enumerate(CASES):
    ws4.row_dimensions[r].height = 15
    wv(ws4, r, 2, DATA[case]['label'], bold=True, h='left',
       bg=C['row'] if ci % 2 == 0 else C['white'])
    wv(ws4, r, 3, DATA[case].get('ml_lanes', 1),
       bg=C['row'] if ci % 2 == 0 else C['white'])
    ann_revs = DATA[case]['annual_rev_M']
    for yi, yr in enumerate(YEARS):
        wv(ws4, r, 4+yi, ann_revs.get(yr), fmt='$#,##0.000',
           bg=C['row'] if ci % 2 == 0 else C['white'])
    # CAGR first to last year
    v0 = ann_revs.get(YEARS[0]); v1 = ann_revs.get(YEARS[-1])
    n  = int(YEARS[-1]) - int(YEARS[0])
    cagr = round((v1/v0)**(1/n)-1, 4) if v0 and v1 and n > 0 else None
    wv(ws4, r, 4+len(YEARS), cagr, fmt='0.0%',
       bg=C['row'] if ci % 2 == 0 else C['white'])
    r += 1
REV_TAB_END = r - 1

# Revenue differential vs base
r += 1
hdr(ws4, r, 2, f'Revenue Differential vs {BASE} ($M/year)', bg=C['mid'], cs=len(YEARS)+1)
hdr(ws4, r+1, 2, 'Case')
for yi, yr in enumerate(YEARS): hdr(ws4, r+1, 3+yi, yr)
r += 2; DIFF_TAB_START = r

for ci, case in enumerate(NON_BASE):
    ws4.row_dimensions[r].height = 15
    wv(ws4, r, 2, DATA[case]['label'], bold=True, h='left')
    for yi, yr in enumerate(YEARS):
        base_rev = DATA[BASE]['annual_rev_M'].get(yr, 0)
        comp_rev = DATA[case]['annual_rev_M'].get(yr, 0)
        diff = round(comp_rev - base_rev, 3) if base_rev else None
        pct  = round((comp_rev - base_rev) / base_rev * 100, 1) if base_rev else None
        bg = C['green'] if (diff and diff > 0) else C['red']
        cell = wv(ws4, r, 3+yi, diff, fmt='"+$"#,##0.000;"-$"#,##0.000', bg=bg)
    r += 1

# Revenue per lane-mile at opening year
r += 2
hdr(ws4, r, 2, f'Revenue per Lane-Mile at Opening Year {OPENING} ($M/lane-mi/year)', bg=C['mid'], cs=4)
hdr(ws4, r+1, 2, 'Case'); hdr(ws4, r+1, 3, 'NB ($M)'); hdr(ws4, r+1, 4, 'SB ($M)')
r += 2; RPL_START = r

for ci, case in enumerate(CASES):
    ws4.row_dimensions[r].height = 15
    wv(ws4, r, 2, DATA[case]['label'], bold=True, h='left',
       bg=C['row'] if ci % 2 == 0 else C['white'])
    for di, d in enumerate(DIRS):
        daily = DATA[case]['by_year'].get(OPENING, {}).get(d, {}).get('rev_per_lane_mi_daily', 0)
        ann_m = round(daily * REV_DAYS / 1_000_000, 3) if daily else None
        wv(ws4, r, 3+di, ann_m, fmt='$0.000', bg=C['row'] if ci % 2 == 0 else C['white'])
    r += 1
RPL_END = r - 1

# Add benchmark rows
hdr(ws4, r, 2, 'Benchmark Comparables (2024, $M/lane-mi/year)', bg=C['mid'], cs=3)
r += 1
for bname, brev, bvol in BENCH_REV:
    ws4.row_dimensions[r].height = 14
    wv(ws4, r, 2, bname, italic=True, h='left', bg=C['pale'])
    wv(ws4, r, 3, brev, fmt='$0.000', bg=C['pale'])
    wv(ws4, r, 4, '—', bg=C['pale']); r += 1
BENCH_END = r - 1; BENCH_START = RPL_END + 2

# ── Charts ─────────────────────────────────────────────────────────────
# Revenue stream line chart
chart_hdr(ws4, 4, 4+len(YEARS)+3, 'Annual Revenue Stream by Case ($M/year)', nc=12)
lc_rev = LineChart(); lc_rev.style = 2; lc_rev.title = None
lc_rev.legend.position = 'b'; lc_rev.width = 20; lc_rev.height = 13
lc_rev.y_axis.title = '$M/year'; lc_rev.y_axis.scaling.min = 0
for ci, case in enumerate(CASES):
    ref = Reference(ws4, min_col=4, max_col=3+len(YEARS),
                    min_row=REV_TAB_START+ci, max_row=REV_TAB_START+ci)
    s = Series(ref, title=DATA[case]['label'])
    s.graphicalProperties.line.solidFill = CASE_COL[case]
    s.graphicalProperties.line.width = 22000; s.marker.symbol = 'circle'; s.marker.size = 6
    lc_rev.append(s)
lc_rev.set_categories(Reference(ws4, min_col=4, max_col=3+len(YEARS),
                                 min_row=REV_TAB_START-1, max_row=REV_TAB_START-1))
ws4.add_chart(lc_rev, f'{get_column_letter(4+len(YEARS)+3)}5')

# Rev per lane-mile opening year bar chart (cases + benchmarks)
chart_hdr(ws4, RPL_END+10, 2, f'Rev/Lane-Mile at Opening {OPENING} ($M/yr) vs Benchmarks', nc=14)
bc_rpl = BarChart(); bc_rpl.type = 'col'; bc_rpl.grouping = 'clustered'; bc_rpl.style = 2
bc_rpl.gapWidth = 50; bc_rpl.title = None; bc_rpl.legend.position = 'b'
bc_rpl.width = 24; bc_rpl.height = 14; bc_rpl.y_axis.numFmt = '$0.000'
bc_rpl.y_axis.title = '$M/lane-mi/year'; bc_rpl.y_axis.scaling.min = 0

# Data for this chart: write a combined summary table
chart_dat_row = r + 4   # safely below all preceding content
hdr(ws4, chart_dat_row, 2, 'Chart Data — Rev/Lane-Mi', bg=C['dark'], cs=3)
hdr(ws4, chart_dat_row+1, 2, 'Label'); hdr(ws4, chart_dat_row+1, 3, '$M/yr (NB+SB avg)')
chart_dat_row += 2; CDR_START = chart_dat_row

for case in CASES:
    nb = DATA[case]['by_year'].get(OPENING,{}).get('NB',{}).get('rev_per_lane_mi_daily',0) or 0
    sb = DATA[case]['by_year'].get(OPENING,{}).get('SB',{}).get('rev_per_lane_mi_daily',0) or 0
    avg = round((nb + sb) / 2 * REV_DAYS / 1_000_000, 3)
    wv(ws4, chart_dat_row, 2, DATA[case]['label'], h='left')
    wv(ws4, chart_dat_row, 3, avg, fmt='$0.000'); chart_dat_row += 1
I24_CDR_END = chart_dat_row - 1
I24_CDR_START = CDR_START

for bname, brev, bvol in BENCH_REV:
    wv(ws4, chart_dat_row, 2, bname, h='left', italic=True, bg=C['pale'])
    wv(ws4, chart_dat_row, 3, brev, fmt='$0.000', bg=C['pale']); chart_dat_row += 1
BENCH_CDR_END = chart_dat_row - 1
BENCH_CDR_START = I24_CDR_END + 1

ref_i24 = Reference(ws4, min_col=3, max_col=3, min_row=I24_CDR_START, max_row=I24_CDR_END)
si24 = Series(ref_i24, title='I-24 Cases')
si24.graphicalProperties.solidFill = C['mid']; si24.graphicalProperties.line.noFill = True
bc_rpl.append(si24)

ref_bench = Reference(ws4, min_col=3, max_col=3, min_row=BENCH_CDR_START, max_row=BENCH_CDR_END)
sbench = Series(ref_bench, title='Benchmarks (2024)')
sbench.graphicalProperties.solidFill = 'ED7D31'; sbench.graphicalProperties.line.noFill = True
bc_rpl.append(sbench)
bc_rpl.set_categories(Reference(ws4, min_col=2, max_col=2, min_row=CDR_START, max_row=BENCH_CDR_END))
ws4.add_chart(bc_rpl, f'B{RPL_END+11}')

# ═══════════════════════════════════════════════════════════════════════
# SHEET 5 — TOLL & CAPTURE RATE COMPARISON
# ═══════════════════════════════════════════════════════════════════════
ws5 = wb.create_sheet('5_Toll & CR Comparison')
ws5.sheet_view.showGridLines = False
ws5.column_dimensions['A'].width = 2
for i in range(2, 100): ws5.column_dimensions[get_column_letter(i)].width = 10

sec_title(ws5, 1, 2, 'Toll/Mile & Capture Rate Comparison by Case & Year', nc=40,
    sub=f'Corridor average. Base case: {BASE}.')

for direction in DIRS:
    for yr in YEARS:
        db = ROW_OFFSETS_D[direction]; col_s = COL_OFFSETS_Y[yr]

        chart_hdr(ws5, db-1, col_s, f'{yr} – {direction} Toll/Mile by Case', nc=12)
        hdr(ws5, db, col_s, 'Period', bg=C['dark'])
        for ci, case in enumerate(CASES):
            hdr(ws5, db, col_s+1+ci, DATA[case]['label'], bg=C['dark'])
        for pi, p in enumerate(PERIODS):
            r = db + 1 + pi; ws5.row_dimensions[r].height = 14
            wv(ws5, r, col_s, PLABS[pi], h='left')
            for ci, case in enumerate(CASES):
                v = DATA[case]['by_year'].get(yr,{}).get(direction,{}).get('toll',{}).get(p)
                bg = C['row'] if pi % 2 == 0 else C['white']
                wv(ws5, r, col_s+1+ci, round(v,2) if v else None, fmt='"$"0.00', bg=bg)
        bc = BarChart(); bc.type = 'col'; bc.grouping = 'clustered'; bc.style = 2
        bc.gapWidth = 60; bc.title = None; bc.legend.position = 'b'
        bc.width = 18; bc.height = 11; bc.y_axis.title = 'Toll/mile ($)'
        bc.y_axis.scaling.min = 0
        for ci, case in enumerate(CASES):
            ref = Reference(ws5, min_col=col_s+1+ci, max_col=col_s+1+ci, min_row=db+1, max_row=db+8)
            s = Series(ref, title=DATA[case]['label'])
            s.graphicalProperties.solidFill = CASE_COL[case]
            s.graphicalProperties.line.noFill = True; bc.append(s)
        bc.set_categories(Reference(ws5, min_col=col_s, max_col=col_s, min_row=db+1, max_row=db+8))
        ws5.add_chart(bc, f'{get_column_letter(col_s+len(CASES)+2)}{db}')

# ═══════════════════════════════════════════════════════════════════════
# SHEET 6 — SUMMARY SCORECARD
# ═══════════════════════════════════════════════════════════════════════
ws6 = wb.create_sheet('6_Summary Scorecard')
ws6.sheet_view.showGridLines = False
ws6.column_dimensions['A'].width = 2
ws6.column_dimensions['B'].width = 30
ws6.column_dimensions['C'].width = 8
for i in range(4, 4+len(CASES)): ws6.column_dimensions[get_column_letter(i)].width = 14
ws6.column_dimensions[get_column_letter(4+len(CASES))].width = 16
ws6.column_dimensions[get_column_letter(5+len(CASES))].width = 40

sec_title(ws6, 1, 2, 'Case Comparison Scorecard', nc=4+len(CASES),
    sub=f'Key metrics by case. Base: {BASE}. ↑ = better than base, ↓ = worse, = same.')

r6 = 4
hdr(ws6, r6, 2, 'Metric'); hdr(ws6, r6, 3, 'Year / Dir')
for ci, case in enumerate(CASES):
    hdr(ws6, r6, 4+ci, DATA[case]['label'],
        bg=C['dark'] if case==BASE else C['mid'])
hdr(ws6, r6, 4+len(CASES), 'Best case', bg=C['dark'])
hdr(ws6, r6, 5+len(CASES), 'Notes', bg=C['dark'])
r6 += 1

def score_row(ws, r, metric, year_dir, vals, fmt, higher_is_better=True, base_case=BASE):
    """vals: list aligned to CASES"""
    ws.row_dimensions[r].height = 16
    wv(ws, r, 2, metric, h='left')
    wv(ws, r, 3, year_dir)
    base_val = vals[CASES.index(base_case)] if base_case in CASES else None
    best_val = max((v for v in vals if v), default=None) if higher_is_better else \
               min((v for v in vals if v), default=None)
    best_case = None
    for ci, (case, v) in enumerate(zip(CASES, vals)):
        bg = C['white']
        if v is None:
            wv(ws, r, 4+ci, '—'); continue
        if base_val and case != base_case:
            pct = (v - base_val) / abs(base_val) if base_val != 0 else 0
            if (higher_is_better and pct > 0.01) or (not higher_is_better and pct < -0.01):
                bg = C['green']
            elif (higher_is_better and pct < -0.01) or (not higher_is_better and pct > 0.01):
                bg = C['red']
        if v == best_val: best_case = DATA[case]['label']
        wv(ws, r, 4+ci, v, fmt=fmt, bg=bg)
    wv(ws, r, 4+len(CASES), best_case or '—', bold=True, color=C['grn_txt'])
    wv(ws, r, 5+len(CASES), '', h='left')

# Annual revenue by year
for yr in YEARS:
    vals = [DATA[c]['annual_rev_M'].get(yr) for c in CASES]
    score_row(ws6, r6, f'Annual Revenue ($M)', yr, vals, '$0.000'); r6 += 1

# Rev per lane-mile at opening
for d in DIRS:
    vals = [round(DATA[c]['by_year'].get(OPENING,{}).get(d,{}).get('rev_per_lane_mi_daily',0)*REV_DAYS/1_000_000,3)
            for c in CASES]
    score_row(ws6, r6, f'Rev/Lane-Mi {d} ($M/yr)', OPENING, vals, '$0.000'); r6 += 1

# Peak GPL speeds
for yr in [OPENING, YEARS[-1]]:
    for d in DIRS:
        vals = [DATA[c]['by_year'].get(yr,{}).get(d,{}).get('gps',{}).get('AM-Peak') for c in CASES]
        vals = [round(v,1) if v else None for v in vals]
        score_row(ws6, r6, f'GPL AM-Peak Speed (mph)', f'{yr} {d}', vals, '0.0', higher_is_better=True)
        r6 += 1

# Peak ML speeds
for yr in [OPENING, YEARS[-1]]:
    for d in DIRS:
        vals = [DATA[c]['by_year'].get(yr,{}).get(d,{}).get('mls',{}).get('AM-Peak') for c in CASES]
        vals = [round(v,1) if v else None for v in vals]
        score_row(ws6, r6, f'ML AM-Peak Speed (mph)', f'{yr} {d}', vals, '0.0'); r6 += 1

# Peak toll
for yr in [OPENING, YEARS[-1]]:
    for d in DIRS:
        vals = [DATA[c]['by_year'].get(yr,{}).get(d,{}).get('toll',{}).get('AM-Peak') for c in CASES]
        vals = [round(v,2) if v else None for v in vals]
        score_row(ws6, r6, f'AM-Peak Toll/Mile ($)', f'{yr} {d}', vals, '"$"0.00', higher_is_better=True)
        r6 += 1

# Peak capture rate
for yr in [OPENING, YEARS[-1]]:
    for d in DIRS:
        vals = [DATA[c]['by_year'].get(yr,{}).get(d,{}).get('cr',{}).get('AM-Peak') for c in CASES]
        vals = [round(v*100,1) if v else None for v in vals]
        score_row(ws6, r6, f'AM-Peak Capture Rate (%)', f'{yr} {d}', vals, '0.0%', higher_is_better=True)
        r6 += 1

# Revenue CAGR
for c in CASES:
    ann = DATA[c]['annual_rev_M']
    v0 = ann.get(YEARS[0]); v1 = ann.get(YEARS[-1])
    n  = int(YEARS[-1]) - int(YEARS[0])
    cagr = round((v1/v0)**(1/n)-1,4) if v0 and v1 and n > 0 else None
    # done in table above

# ═══════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════
# SHEET 7 — MIN SPEED BY SEGMENT × YEAR (ML and GPL, per case)
# Matches the heat-map table style: rows=years, cols=segment×direction
# Green ≥ 55 | Amber 45–55 | Red < 45 (ML) / different thresholds for GPL
# ═══════════════════════════════════════════════════════════════════════
for case in CASES:
    ws7 = wb.create_sheet(f'7_MinSpeed_{case}')
    ws7.sheet_view.showGridLines = False
    ws7.column_dimensions['A'].width = 2
    ws7.column_dimensions['B'].width = 7   # Year
    for i in range(3, 3 + len(DIRS)*len(SEGS)*2 + 4):
        ws7.column_dimensions[get_column_letter(i)].width = 8

    sec_title(ws7, 1, 2,
        f'Minimum Speed by Segment — {DATA[case]["label"]}', nc=4+len(DIRS)*len(SEGS),
        sub='Min speed across all 8 periods per segment × direction × year. '
            'ML: Green ≥55 mph | Amber 45–55 | Red <45. GPL: Amber <45 | Red <30.')

    def write_min_speed_table(ws, start_r, speed_key, title, thresholds):
        """thresholds = (warn_mph, fail_mph)"""
        warn_t, fail_t = thresholds
        r = start_r

        # Table header: Direction row
        hdr(ws, r, 2, 'Year', bg=C['dark'])
        col = 3
        for d in DIRS:
            hdr(ws, r, col, d, bg=C['mid'],
                cs=len(SEGS))
            col += len(SEGS)
        r += 1

        # Segment sub-header
        ws.row_dimensions[r].height = 14
        wv(ws, r, 2, '', bg=C['dark'])
        col = 3
        for d in DIRS:
            for s in SEGS:
                cell = ws.cell(row=r, column=col, value=f'S{s}')
                cell.font = Font(name='Arial', bold=True, size=9, color='FFFFFF')
                cell.fill = hf(C['dark']); cell.border = bd()
                cell.alignment = al('center')
                col += 1
        r += 1

        # Data rows: one per year
        for yr in DATA[case]['years']:
            ws.row_dimensions[r].height = 16
            wv(ws, r, 2, int(yr), bold=True, bg=C['row'])
            col = 3
            for d in DIRS:
                for s in SEGS:
                    entry = DATA[case]['by_year'].get(yr,{}).get(d,{}).get(speed_key,{}).get(s,{})
                    v = entry.get('speed') if isinstance(entry, dict) else None
                    p = entry.get('period','') if isinstance(entry, dict) else ''

                    # Colour
                    if v is None:
                        bg_c = C['white']
                    elif v < fail_t:
                        bg_c = 'C00000'   # deep red
                    elif v < warn_t:
                        bg_c = 'FF0000'   # bright red (45-55 zone)
                    elif v < 60:
                        bg_c = 'FFC000'   # amber (55-60)
                    else:
                        bg_c = '00B050'   # green ≥ 60

                    fg_c = 'FFFFFF' if bg_c in ('C00000','FF0000','00B050') else '000000'
                    cell = ws.cell(row=r, column=col,
                                   value=round(v) if v else '—')
                    cell.font = Font(name='Arial', bold=True, size=9, color=fg_c)
                    cell.fill = hf(bg_c); cell.border = bd()
                    cell.alignment = al('center')
                    col += 1
            r += 1

        # Legend row
        r += 1
        ws.merge_cells(start_row=r, start_column=2,
                       end_row=r, end_column=2+len(DIRS)*len(SEGS))
        leg = ws.cell(row=r, column=2,
                      value=f'Legend: Green ≥60 | Amber 55–60 | Red {fail_t}–55 | Dark Red <{fail_t} mph')
        leg.font = Font(name='Arial', italic=True, size=9, color='444444')
        leg.border = bd()
        return r + 2

    # Write ML min speed table
    chart_hdr(ws7, 3, 2, f'ML — Minimum Speed per Segment (mph)', nc=2+len(DIRS)*len(SEGS))
    r7 = write_min_speed_table(ws7, 4, 'min_mls', 'ML Min Speed', (55, 45))

    # Write GPL min speed table
    chart_hdr(ws7, r7, 2, f'GPL — Minimum Speed per Segment (mph)', nc=2+len(DIRS)*len(SEGS))
    write_min_speed_table(ws7, r7+1, 'min_gps', 'GPL Min Speed', (45, 30))


out = 'Case_Comparison.xlsx'
wb.save(out)
print(f"Saved: {out}")
