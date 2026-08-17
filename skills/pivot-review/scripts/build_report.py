import openpyxl, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, ScatterChart, Reference, Series

import sys as _sys
_json_path = _sys.argv[1] if len(_sys.argv) > 1 else 'full_qa_data.json'
with open(_json_path) as f:
    D = json.load(f)

YEARS       = D['years']
DATA        = D['data']
ZCAGR       = D['zone_cagr']
YR_PAIRS    = [tuple(p) for p in D['year_pairs']]
CAGR_LABELS = D['cagr_labels']
PERIODS     = ['Night','AM-Early','AM-Peak','AM-Shoulder','MD','PM-Shoulder','PM-Peak','PM-Late']
PLABS       = ['N','AM-E','AM-P','AM-Sh','MD','PM-Sh','PM-P','PM-L']
ZONES       = ['North','Central','South']
DIRS        = ['NB','SB']
CORE_SEGS   = ['1','2','3','4','5','6','7','8','9','10']
SEG_LENS    = D['seg_lens']
ZONE_MAP    = D['zone_map']
HPCE        = D['hpce_seg']
REV_SEG     = D['rev_seg']
REV_COR     = D['rev_corridor']
ML_LANES    = 2
REV_DAYS    = 296   # annual revenue days (NTE/I-66/I-495/I-95 composite)
PEAK_P      = {'AM-Peak','AM-Shoulder','PM-Peak','PM-Shoulder'}
ZONE_ORDER  = [('North',['1','2','3','4']),('Central',['5','6','7']),('South',['8','9','10'])]

SR400 = [
    (2030,'NB','AM1',72,0.18,1.0),(2030,'NB','AM2',66.9,0.22,1.2),(2030,'NB','AM3',66.9,0.22,1.3),
    (2030,'NB','AM4',66.9,0.21,1.0),(2030,'NB','MD',66.9,0.23,1.5),(2030,'NB','PM1',62.4,0.25,1.5),
    (2030,'NB','PM2',37.4,0.23,2.9),(2030,'NB','PM3',37.4,0.24,2.9),(2030,'NB','PM4',58.5,0.21,1.7),
    (2030,'NB','NT',72.0,0.16,0.4),(2030,'SB','AM1',58.5,0.18,1.7),(2030,'SB','AM2',36.0,0.26,3.3),
    (2030,'SB','AM3',37.4,0.25,3.0),(2030,'SB','AM4',49.3,0.24,1.8),(2030,'SB','MD',62.4,0.24,1.4),
    (2030,'SB','PM1',58.5,0.19,1.1),(2030,'SB','PM2',55.1,0.19,1.6),(2030,'SB','PM3',52.0,0.21,1.6),
    (2030,'SB','PM4',58.5,0.17,1.0),(2030,'SB','NT',72.0,0.14,0.4),
    (2040,'NB','AM1',66.9,0.17,1.3),(2040,'NB','AM2',58.5,0.19,1.9),(2040,'NB','AM3',55.1,0.20,2.0),
    (2040,'NB','AM4',58.5,0.16,1.5),(2040,'NB','MD',62.4,0.22,1.8),(2040,'NB','PM1',42.5,0.22,2.6),
    (2040,'NB','PM2',26.0,0.26,4.7),(2040,'NB','PM3',28.4,0.27,4.7),(2040,'NB','PM4',42.5,0.21,2.8),
    (2040,'NB','NT',66.9,0.18,0.4),(2040,'SB','AM1',52.0,0.24,1.9),(2040,'SB','AM2',23.4,0.24,6.2),
    (2040,'SB','AM3',26.0,0.24,5.7),(2040,'SB','AM4',39.0,0.24,2.9),(2040,'SB','MD',58.5,0.23,1.8),
    (2040,'SB','PM1',49.3,0.23,1.4),(2040,'SB','PM2',44.6,0.22,2.4),(2040,'SB','PM3',39.0,0.22,2.9),
    (2040,'SB','PM4',52.0,0.21,1.3),(2040,'SB','NT',66.9,0.15,0.4),
    (2050,'NB','AM1',66.9,0.19,1.3),(2050,'NB','AM2',46.8,0.19,3.0),(2050,'NB','AM3',44.6,0.20,3.1),
    (2050,'NB','AM4',52.0,0.19,1.7),(2050,'NB','MD',62.4,0.23,2.1),(2050,'NB','PM1',29.3,0.26,3.9),
    (2050,'NB','PM2',19.1,0.29,7.2),(2050,'NB','PM3',18.7,0.30,7.2),(2050,'NB','PM4',31.2,0.27,3.7),
    (2050,'NB','NT',66.9,0.21,0.5),(2050,'SB','AM1',46.8,0.28,2.4),(2050,'SB','AM2',17.3,0.29,8.5),
    (2050,'SB','AM3',18.0,0.28,8.5),(2050,'SB','AM4',29.3,0.28,4.2),(2050,'SB','MD',55.1,0.26,2.2),
    (2050,'SB','PM1',37.4,0.22,2.3),(2050,'SB','PM2',33.4,0.22,4.1),(2050,'SB','PM3',32.3,0.25,4.0),
    (2050,'SB','PM4',44.6,0.21,1.9),(2050,'SB','NT',66.9,0.16,0.5),
]
# (name, rev_M_per_lane_mi_year, corridor_pce) — revenue in $M/lane-mi/year
BENCH_REV = [('NTE',5.49,37000),('LBJ',4.22,32500),('NTE 35W',7.92,36000),('I-66',3.72,24000),('SR400*',4.50,24000)]

# ── Style helpers ─────────────────────────────────────────────────────
C = {
    'dark':'1A3C2A','mid':'2D6A4F','light':'52B788','pale':'D8F3DC',
    'row':'F0FAF4','white':'FFFFFF',
    'yr2025':'1A3C2A','yr2032':'2D6A4F','yr2040':'52B788','yr2050':'95D5B2',
    'cagr0':'1A3C2A','cagr1':'2D6A4F','cagr2':'52B788',
    'red':'FDECEA','amber':'FFF3CD','green':'EBF9EB',
    'red_txt':'9C0006','amb_txt':'7D4E00','grn_txt':'006100',
    'toll_bar':'52B788','gps_ln':'1A3C2A',
    'sr400':'C55A11','i24_pts':'2D6A4F','bench_bar':'1F4E79',
}
YC = {'2025':C['yr2025'],'2032':C['yr2032'],'2040':C['yr2040'],'2050':C['yr2050']}

def hf(c): return PatternFill('solid',start_color=c,end_color=c)
def bd():
    s=Side(style='thin',color='CCCCCC'); return Border(left=s,right=s,top=s,bottom=s)
def al(h='center',wrap=False): return Alignment(horizontal=h,vertical='center',wrap_text=wrap)

def hdr(ws,r,c,txt,bg=None,fg='FFFFFF',sz=10,bold=True,h='center',cs=1,rs=1):
    cell=ws.cell(row=r,column=c,value=txt)
    cell.font=Font(name='Arial',bold=bold,size=sz,color=fg)
    cell.fill=hf(bg or C['dark']); cell.alignment=al(h,wrap=True); cell.border=bd()
    if cs>1 or rs>1:
        ws.merge_cells(start_row=r,start_column=c,end_row=r+rs-1,end_column=c+cs-1)
    return cell

def wv(ws,r,c,v,fmt=None,bg=None,bold=False,color='000000',h='center',italic=False):
    cell=ws.cell(row=r,column=c,value=v)
    cell.font=Font(name='Arial',bold=bold,size=10,color=color,italic=italic)
    cell.alignment=al(h); cell.border=bd()
    if bg: cell.fill=hf(bg)
    if fmt: cell.number_format=fmt
    return cell

def sec_title(ws,r,c,txt,nc=20,sub=None):
    ws.merge_cells(start_row=r,start_column=c,end_row=r,end_column=c+nc-1)
    cell=ws.cell(row=r,column=c,value=txt)
    cell.font=Font(name='Arial',bold=True,size=13,color='FFFFFF')
    cell.fill=hf(C['dark']); cell.alignment=al('left'); ws.row_dimensions[r].height=22
    if sub:
        ws.merge_cells(start_row=r+1,start_column=c,end_row=r+1,end_column=c+nc-1)
        sc=ws.cell(row=r+1,column=c,value=sub)
        sc.font=Font(name='Arial',bold=True,size=10,color=C['mid'])
        sc.fill=hf(C['row']); sc.alignment=al('left',wrap=True); ws.row_dimensions[r+1].height=32

def chart_hdr(ws,r,c,txt,nc=8):
    ws.merge_cells(start_row=r,start_column=c,end_row=r,end_column=c+nc-1)
    cell=ws.cell(row=r,column=c,value=txt)
    cell.font=Font(name='Arial',bold=True,size=10,color='FFFFFF')
    cell.fill=hf(C['mid']); cell.alignment=al('center'); ws.row_dimensions[r].height=16

wb = Workbook(); wb.remove(wb.active)
ROW_OFFSETS={'NB':4,'SB':22}
COL_OFFSETS={yr:2+yi*12 for yi,yr in enumerate(YEARS)}

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 1 — CORRIDOR GROWTH  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════
ws1=wb.create_sheet('1_Corridor Growth')
ws1.sheet_view.showGridLines=False
for i in range(2,60): ws1.column_dimensions[get_column_letter(i)].width=11
ws1.column_dimensions['A'].width=2
sec_title(ws1,1,2,'Corridor Growth',nc=22,
    sub='Traffic Growth defined by segment composition and OD patterns. CAGR includes Induced, Diverted and Suppressed Demand.')
R_NB_PCE=4;R_SB_PCE=11;R_NB_CAGR=18;R_SB_CAGR=25
for lbl,R,direction in [('NB',R_NB_PCE,'NB'),('SB',R_SB_PCE,'SB')]:
    hdr(ws1,R,2,f'Highway PCE – {direction} Direction',bg=C['mid'],cs=len(YEARS)+2)
    hdr(ws1,R+1,2,'Zone'); hdr(ws1,R+1,3,'Segments')
    for yi,yr in enumerate(YEARS): hdr(ws1,R+1,4+yi,yr)
    for zi,zone in enumerate(ZONES):
        r=R+2+zi; ws1.row_dimensions[r].height=15
        wv(ws1,r,2,zone,bold=True,h='left'); segs=ZONE_MAP[zone]; wv(ws1,r,3,f"S{segs[0]}–S{segs[-1]}")
        for yi,yr in enumerate(YEARS):
            wv(ws1,r,4+yi,DATA[yr][direction]['zone_pce'].get(zone,0),fmt='#,##0',bg=C['row'] if zi%2==0 else C['white'])
for lbl,R,direction in [('NB',R_NB_CAGR,'NB'),('SB',R_SB_CAGR,'SB')]:
    hdr(ws1,R,2,f'Highway CAGR – {direction} Direction',bg=C['mid'],cs=len(CAGR_LABELS)+2)
    hdr(ws1,R+1,2,'Zone'); hdr(ws1,R+1,3,'Segments')
    for ci,lbl2 in enumerate(CAGR_LABELS): hdr(ws1,R+1,4+ci,lbl2)
    for zi,zone in enumerate(ZONES):
        r=R+2+zi; ws1.row_dimensions[r].height=15
        wv(ws1,r,2,zone,bold=True,h='left'); segs=ZONE_MAP[zone]; wv(ws1,r,3,f"S{segs[0]}–S{segs[-1]}")
        for ci,lbl2 in enumerate(CAGR_LABELS):
            wv(ws1,r,4+ci,ZCAGR[zone][direction].get(lbl2),fmt='0.0%',bg=C['row'] if zi%2==0 else C['white'])
cagr_cols=[C['cagr0'],C['cagr1'],C['cagr2']]
for title,Rdata,anchor,labels,colors,is_pce in [
    ('Highway PCE – NB',R_NB_PCE,'J4',YEARS,YC,True),
    ('Highway PCE – SB',R_SB_PCE,'U4',YEARS,YC,True),
    ('Highway CAGR – NB',R_NB_CAGR,'AF4',CAGR_LABELS,{l:cagr_cols[i] for i,l in enumerate(CAGR_LABELS)},False),
    ('Highway CAGR – SB',R_SB_CAGR,'AP4',CAGR_LABELS,{l:cagr_cols[i] for i,l in enumerate(CAGR_LABELS)},False)]:
    col_num={'J4':10,'U4':21,'AF4':32,'AP4':43}[anchor]
    chart_hdr(ws1,3,col_num,title,nc=10)
    bc=BarChart(); bc.type='col'; bc.grouping='clustered'; bc.style=2
    bc.gapWidth=70; bc.title=None; bc.legend.position='b'; bc.width=13; bc.height=9
    if not is_pce: bc.y_axis.numFmt='0.0%'
    for li,lbl2 in enumerate(labels):
        ref=Reference(ws1,min_col=4+li,max_col=4+li,min_row=Rdata+2,max_row=Rdata+4)
        s=Series(ref,title=lbl2); s.graphicalProperties.solidFill=colors[lbl2]
        s.graphicalProperties.line.noFill=True; bc.append(s)
    bc.set_categories(Reference(ws1,min_col=2,max_col=2,min_row=Rdata+2,max_row=Rdata+4))
    ws1.add_chart(bc,anchor)

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 2 — SPEED PROFILES  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════
ws2=wb.create_sheet('2_Speed Profiles')
ws2.sheet_view.showGridLines=False
ws2.column_dimensions['A'].width=2
for i in range(2,80): ws2.column_dimensions[get_column_letter(i)].width=9
sec_title(ws2,1,2,'Avg. ML and GPL Speed Profile',nc=50,sub='ML ≥ 55 mph target (amber) | 45 mph absolute minimum (red).')
for direction in DIRS:
    for yr in YEARS:
        db=ROW_OFFSETS[direction]; col_s=COL_OFFSETS[yr]
        chart_hdr(ws2,db-1,col_s,f'{yr} – {direction} ML and GPL Speed',nc=10)
        hdr(ws2,db,col_s,'Period',bg=C['dark']); hdr(ws2,db,col_s+1,'GPL Speed',bg=C['dark']); hdr(ws2,db,col_s+2,'ML Speed',bg=C['dark'])
        for pi,p in enumerate(PERIODS):
            r=db+1+pi; ws2.row_dimensions[r].height=14
            gps=DATA[yr][direction]['gps'].get(p); mls=DATA[yr][direction]['mls'].get(p)
            bg=C['row'] if pi%2==0 else C['white']
            if mls is not None:
                if mls<45: bg=C['red']
                elif mls<55: bg=C['amber']
            wv(ws2,r,col_s,PLABS[pi],h='left'); wv(ws2,r,col_s+1,gps,fmt='0.0',bg=bg); wv(ws2,r,col_s+2,mls,fmt='0.0',bg=bg)
        lc=LineChart(); lc.style=2; lc.title=None; lc.legend.position='b'; lc.width=14; lc.height=9
        lc.y_axis.scaling.min=0; lc.y_axis.scaling.max=90
        for co,ttl,col_hex in [(1,'GP Speed',C['dark']),(2,'ML Speed',C['light'])]:
            ref=Reference(ws2,min_col=col_s+co,max_col=col_s+co,min_row=db+1,max_row=db+8)
            s=Series(ref,title=ttl); s.graphicalProperties.line.solidFill=col_hex
            s.graphicalProperties.line.width=20000; s.marker.symbol='circle'; s.marker.size=5; lc.append(s)
        lc.set_categories(Reference(ws2,min_col=col_s,max_col=col_s,min_row=db+1,max_row=db+8))
        ws2.add_chart(lc,f'{get_column_letter(col_s+3)}{db}')

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 3 — TOLL PER MILE vs GPL SPEED  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════
ws3=wb.create_sheet('3_Toll vs GPL Speed')
ws3.sheet_view.showGridLines=False
ws3.column_dimensions['A'].width=2
for i in range(2,80): ws3.column_dimensions[get_column_letter(i)].width=9
sec_title(ws3,1,2,'Corridor Congestion Impact on Toll per Mile',nc=50,
    sub='Bars = toll/mile (left axis) | Line = GPL speed (right axis). Peak ≥ Shoulder required.')
for direction in DIRS:
    for yr in YEARS:
        db=ROW_OFFSETS[direction]; col_s=COL_OFFSETS[yr]
        chart_hdr(ws3,db-1,col_s,f'{yr} {direction} – Toll/mi vs GP Speed',nc=10)
        hdr(ws3,db,col_s,'Period',bg=C['dark']); hdr(ws3,db,col_s+1,'Toll/mi',bg=C['dark']); hdr(ws3,db,col_s+2,'GPL Speed',bg=C['dark'])
        for pi,p in enumerate(PERIODS):
            r=db+1+pi; ws3.row_dimensions[r].height=14
            toll=DATA[yr][direction]['toll'].get(p); gps=DATA[yr][direction]['gps'].get(p)
            bg=C['row'] if pi%2==0 else C['white']
            if p=='AM-Shoulder':
                pk=DATA[yr][direction]['toll'].get('AM-Peak')
                if toll and pk and toll>pk: bg=C['red']
            if p=='PM-Shoulder':
                pk=DATA[yr][direction]['toll'].get('PM-Peak')
                if toll and pk and toll>pk: bg=C['red']
            wv(ws3,r,col_s,PLABS[pi],h='left'); wv(ws3,r,col_s+1,toll,fmt='"$"0.0',bg=bg); wv(ws3,r,col_s+2,gps,fmt='0.0',bg=bg)
        bc=BarChart(); bc.type='col'; bc.grouping='clustered'; bc.style=2
        bc.gapWidth=60; bc.title=None; bc.legend.position='b'; bc.width=14; bc.height=9
        tr=Reference(ws3,min_col=col_s+1,max_col=col_s+1,min_row=db+1,max_row=db+8)
        ts=Series(tr,title='Toll/mile ($)'); ts.graphicalProperties.solidFill=C['toll_bar']; ts.graphicalProperties.line.noFill=True; bc.append(ts)
        bc.y_axis.axId = 100
        bc.y_axis.crossAx = 200
        lc2=LineChart()
        gr=Reference(ws3,min_col=col_s+2,max_col=col_s+2,min_row=db+1,max_row=db+8)
        gs2=Series(gr,title='GP Speed (mph)'); gs2.graphicalProperties.line.solidFill=C['gps_ln']
        gs2.graphicalProperties.line.width=20000; gs2.marker.symbol='circle'; gs2.marker.size=4; lc2.append(gs2)
        lc2.y_axis.axId = 200
        lc2.y_axis.title = 'GPL Speed (mph)'
        lc2.y_axis.crosses = 'max'
        lc2.y_axis.crossAx = 100
        # Share x-axis so merged chart only renders one set of period labels
        lc2.x_axis = bc.x_axis
        bc+=lc2
        bc.set_categories(Reference(ws3,min_col=col_s,max_col=col_s,min_row=db+1,max_row=db+8))
        ws3.add_chart(bc,f'{get_column_letter(col_s+3)}{db}')

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 4 — END-TO-END TOLL & TRAVEL TIME  (fixed: add SB chart)
# ═══════════════════════════════════════════════════════════════════════════
ws_e2e=wb.create_sheet('4_End-to-End Toll & TT')
ws_e2e.sheet_view.showGridLines=False
ws_e2e.column_dimensions['A'].width=2; ws_e2e.column_dimensions['B'].width=14; ws_e2e.column_dimensions['C'].width=8
for i in range(4,4+len(PERIODS)+2): ws_e2e.column_dimensions[get_column_letter(i)].width=10
ws_e2e.column_dimensions[get_column_letter(4+len(PERIODS))].width=12
sec_title(ws_e2e,1,2,'End-to-End Toll & Travel Time per Direction',nc=14,
    sub='E2E Toll = Σ(toll/mi × seg length). Travel Time = Σ(length / ML speed × 60 min). Zone sub-totals shown.')

def e2e_block(ws,start_r,yr,direction,metric,fmt):
    r=start_r
    hdr(ws,r,2,f'{yr} {direction} — {metric}',bg=C['mid'],cs=2+len(PERIODS)+1); ws.row_dimensions[r].height=16; r+=1
    hdr(ws,r,2,'Zone',bg=C['dark']); hdr(ws,r,3,'Seg',bg=C['dark'])
    for pi,p in enumerate(PERIODS): hdr(ws,r,4+pi,PLABS[pi],bg=C['dark'])
    hdr(ws,r,4+len(PERIODS),'Length',bg=C['dark']); r+=1
    for zone,segs in ZONE_ORDER:
        for si,s in enumerate(segs):
            slen=float(SEG_LENS[s]); ws.row_dimensions[r].height=14
            wv(ws,r,2,zone if si==0 else '',bold=(si==0),h='left',bg=C['row'] if si%2==0 else C['white'])
            wv(ws,r,3,f'S{s}',bg=C['row'] if si%2==0 else C['white'])
            for pi,p in enumerate(PERIODS):
                bg=C['row'] if si%2==0 else C['white']
                if metric=='End-to-End Toll ($)':
                    tm=DATA[yr][direction]['toll_seg'].get(p,{}).get(s)
                    v=round(tm*slen,2) if tm else None
                    if p in('AM-Shoulder','PM-Shoulder'):
                        pkp='AM-Peak' if p=='AM-Shoulder' else 'PM-Peak'
                        pk_tm=DATA[yr][direction]['toll_seg'].get(pkp,{}).get(s)
                        if v and pk_tm and v>pk_tm*slen: bg=C['red']
                else:
                    mls=DATA[yr][direction]['mls_seg'].get(p,{}).get(s)
                    v=round(slen/mls*60,2) if mls and mls>0 else None
                wv(ws,r,4+pi,v,fmt=fmt,bg=bg)
            wv(ws,r,4+len(PERIODS),f'{slen:.1f} mi',italic=True,color='888888',h='left'); r+=1
        # zone subtotal
        ws.row_dimensions[r].height=14
        wv(ws,r,2,f'{zone} Σ',bold=True,bg=C['pale'],h='left'); wv(ws,r,3,'—',bold=True,bg=C['pale'])
        for pi,p in enumerate(PERIODS):
            tot=0
            for s in segs:
                sl=float(SEG_LENS[s])
                if metric=='End-to-End Toll ($)':
                    tm=DATA[yr][direction]['toll_seg'].get(p,{}).get(s)
                    if tm: tot+=tm*sl
                else:
                    mls=DATA[yr][direction]['mls_seg'].get(p,{}).get(s)
                    if mls and mls>0: tot+=sl/mls*60
            wv(ws,r,4+pi,round(tot,2),fmt=fmt,bold=True,bg=C['pale'])
        zl=sum(float(SEG_LENS[s]) for s in segs)
        wv(ws,r,4+len(PERIODS),f'{zl:.1f} mi',bold=True,bg=C['pale'],italic=True,color='444444',h='left'); r+=1
    # corridor total
    ws.row_dimensions[r].height=16
    wv(ws,r,2,'CORRIDOR TOTAL',bold=True,bg=C['dark'],color='FFFFFF',h='left')
    wv(ws,r,3,'Σ',bold=True,bg=C['dark'],color='FFFFFF')
    for pi,p in enumerate(PERIODS):
        tot=0
        for s in CORE_SEGS:
            sl=float(SEG_LENS[s])
            if metric=='End-to-End Toll ($)':
                tm=DATA[yr][direction]['toll_seg'].get(p,{}).get(s)
                if tm: tot+=tm*sl
            else:
                mls=DATA[yr][direction]['mls_seg'].get(p,{}).get(s)
                if mls and mls>0: tot+=sl/mls*60
        wv(ws,r,4+pi,round(tot,2),fmt=fmt,bold=True,bg=C['dark'],color='FFFFFF')
    tl=sum(float(SEG_LENS[s]) for s in CORE_SEGS)
    wv(ws,r,4+len(PERIODS),f'{tl:.1f} mi',bold=True,bg=C['dark'],color='FFFFFF',italic=True,h='left')
    r+=2
    return r

cur_r=4
# Write all tables: toll first, then travel time
for yr in YEARS:
    for direction in DIRS:
        cur_r=e2e_block(ws_e2e,cur_r,yr,direction,'End-to-End Toll ($)','"$"0.00')
for yr in YEARS:
    for direction in DIRS:
        cur_r=e2e_block(ws_e2e,cur_r,yr,direction,'Travel Time ML (min)','0.0')

# ── Summary chart data: 2×3 grid layout ──────────────────────────────
r_cd = cur_r + 1

# ---- NB E2E Toll ----
hdr(ws_e2e,r_cd,2,'Chart Data — NB E2E Corridor Toll ($/trip)',bg=C['mid'],cs=len(PERIODS)+2)
hdr(ws_e2e,r_cd+1,2,'Year')
for pi,p in enumerate(PERIODS): hdr(ws_e2e,r_cd+1,3+pi,PLABS[pi])
for yi,yr in enumerate(YEARS):
    r=r_cd+2+yi; ws_e2e.row_dimensions[r].height=14
    wv(ws_e2e,r,2,yr,bold=True)
    for pi,p in enumerate(PERIODS):
        tot=sum((DATA[yr]['NB']['toll_seg'].get(p,{}).get(s,0) or 0)*float(SEG_LENS[s]) for s in CORE_SEGS)
        wv(ws_e2e,r,3+pi,round(tot,2),fmt='"$"0.0')
NB_CD_START=r_cd+2; NB_CD_END=r_cd+1+len(YEARS); NB_HDR_ROW=r_cd+1

# ---- SB E2E Toll ----
r_cd2 = NB_CD_END + 3
hdr(ws_e2e,r_cd2,2,'Chart Data — SB E2E Corridor Toll ($/trip)',bg=C['mid'],cs=len(PERIODS)+2)
hdr(ws_e2e,r_cd2+1,2,'Year')
for pi,p in enumerate(PERIODS): hdr(ws_e2e,r_cd2+1,3+pi,PLABS[pi])
for yi,yr in enumerate(YEARS):
    r=r_cd2+2+yi; ws_e2e.row_dimensions[r].height=14
    wv(ws_e2e,r,2,yr,bold=True)
    for pi,p in enumerate(PERIODS):
        tot=sum((DATA[yr]['SB']['toll_seg'].get(p,{}).get(s,0) or 0)*float(SEG_LENS[s]) for s in CORE_SEGS)
        wv(ws_e2e,r,3+pi,round(tot,2),fmt='"$"0.0')
SB_CD_START=r_cd2+2; SB_CD_END=r_cd2+1+len(YEARS); SB_HDR_ROW=r_cd2+1

# ---- NB Travel Time ----
r_cd3 = SB_CD_END + 3
hdr(ws_e2e,r_cd3,2,'Chart Data — NB Corridor Travel Time ML (min)',bg=C['mid'],cs=len(PERIODS)+2)
hdr(ws_e2e,r_cd3+1,2,'Year')
for pi,p in enumerate(PERIODS): hdr(ws_e2e,r_cd3+1,3+pi,PLABS[pi])
for yi,yr in enumerate(YEARS):
    r=r_cd3+2+yi; ws_e2e.row_dimensions[r].height=14
    wv(ws_e2e,r,2,yr,bold=True)
    for pi,p in enumerate(PERIODS):
        tot=sum((float(SEG_LENS[s])/(DATA[yr]['NB']['mls_seg'].get(p,{}).get(s) or 999))*60
                for s in CORE_SEGS if DATA[yr]['NB']['mls_seg'].get(p,{}).get(s))
        wv(ws_e2e,r,3+pi,round(tot,2),fmt='0.0')
NB_TT_START=r_cd3+2; NB_TT_END=r_cd3+1+len(YEARS); NB_TT_HDR=r_cd3+1

# ---- SB Travel Time ----
r_cd4 = NB_TT_END + 3
hdr(ws_e2e,r_cd4,2,'Chart Data — SB Corridor Travel Time ML (min)',bg=C['mid'],cs=len(PERIODS)+2)
hdr(ws_e2e,r_cd4+1,2,'Year')
for pi,p in enumerate(PERIODS): hdr(ws_e2e,r_cd4+1,3+pi,PLABS[pi])
for yi,yr in enumerate(YEARS):
    r=r_cd4+2+yi; ws_e2e.row_dimensions[r].height=14
    wv(ws_e2e,r,2,yr,bold=True)
    for pi,p in enumerate(PERIODS):
        tot=sum((float(SEG_LENS[s])/(DATA[yr]['SB']['mls_seg'].get(p,{}).get(s) or 999))*60
                for s in CORE_SEGS if DATA[yr]['SB']['mls_seg'].get(p,{}).get(s))
        wv(ws_e2e,r,3+pi,round(tot,2),fmt='0.0')
SB_TT_START=r_cd4+2; SB_TT_END=r_cd4+1+len(YEARS); SB_TT_HDR=r_cd4+1

# ---- NB E2E Speed ----
r_cd5 = SB_TT_END + 3
hdr(ws_e2e,r_cd5,2,'Chart Data — NB Corridor Avg E2E Speed (mph)',bg=C['mid'],cs=len(PERIODS)+2)
hdr(ws_e2e,r_cd5+1,2,'Year')
total_len_val = sum(float(SEG_LENS[s]) for s in CORE_SEGS)
for pi,p in enumerate(PERIODS): hdr(ws_e2e,r_cd5+1,3+pi,PLABS[pi])
for yi,yr in enumerate(YEARS):
    r=r_cd5+2+yi; ws_e2e.row_dimensions[r].height=14
    wv(ws_e2e,r,2,yr,bold=True)
    for pi,p in enumerate(PERIODS):
        tt=sum((float(SEG_LENS[s])/(DATA[yr]['NB']['mls_seg'].get(p,{}).get(s) or 999))*60
               for s in CORE_SEGS if DATA[yr]['NB']['mls_seg'].get(p,{}).get(s))
        spd=round(total_len_val/tt*60,1) if tt>0 else None
        wv(ws_e2e,r,3+pi,spd,fmt='0.0')
NB_SPD_START=r_cd5+2; NB_SPD_END=r_cd5+1+len(YEARS); NB_SPD_HDR=r_cd5+1

# ---- SB E2E Speed ----
r_cd6 = NB_SPD_END + 3
hdr(ws_e2e,r_cd6,2,'Chart Data — SB Corridor Avg E2E Speed (mph)',bg=C['mid'],cs=len(PERIODS)+2)
hdr(ws_e2e,r_cd6+1,2,'Year')
for pi,p in enumerate(PERIODS): hdr(ws_e2e,r_cd6+1,3+pi,PLABS[pi])
for yi,yr in enumerate(YEARS):
    r=r_cd6+2+yi; ws_e2e.row_dimensions[r].height=14
    wv(ws_e2e,r,2,yr,bold=True)
    for pi,p in enumerate(PERIODS):
        tt=sum((float(SEG_LENS[s])/(DATA[yr]['SB']['mls_seg'].get(p,{}).get(s) or 999))*60
               for s in CORE_SEGS if DATA[yr]['SB']['mls_seg'].get(p,{}).get(s))
        spd=round(total_len_val/tt*60,1) if tt>0 else None
        wv(ws_e2e,r,3+pi,spd,fmt='0.0')
SB_SPD_START=r_cd6+2; SB_SPD_END=r_cd6+1+len(YEARS); SB_SPD_HDR=r_cd6+1

# ── Chart helpers ─────────────────────────────────────────────────────
def make_bar_e2e(ws, cd_start, hdr_row, title, anchor, y_title, y_fmt=None):
    """Clustered bar chart — one series per year, X=periods"""
    bc=BarChart(); bc.type='col'; bc.grouping='clustered'; bc.style=2
    bc.gapWidth=60; bc.title=None; bc.legend.position='b'
    bc.width=22; bc.height=12
    bc.y_axis.title=y_title
    bc.y_axis.scaling.min=0
    if y_fmt: bc.y_axis.numFmt=y_fmt
    for yi,yr in enumerate(YEARS):
        ref=Reference(ws,min_col=3,max_col=3+len(PERIODS)-1,
                      min_row=cd_start+yi,max_row=cd_start+yi)
        s=Series(ref,title=yr); s.graphicalProperties.solidFill=YC[yr]
        s.graphicalProperties.line.noFill=True; bc.append(s)
    bc.set_categories(Reference(ws,min_col=3,max_col=3+len(PERIODS)-1,
                                min_row=hdr_row,max_row=hdr_row))
    ws.add_chart(bc,anchor)

def make_line_e2e(ws, cd_start, hdr_row, title, anchor, y_title):
    """Line chart — one series per year"""
    lc=LineChart(); lc.style=2; lc.title=None
    lc.legend.position='b'; lc.width=22; lc.height=12
    lc.y_axis.title=y_title
    lc.y_axis.scaling.min=0
    for yi,yr in enumerate(YEARS):
        ref=Reference(ws,min_col=3,max_col=3+len(PERIODS)-1,
                      min_row=cd_start+yi,max_row=cd_start+yi)
        s=Series(ref,title=yr); s.graphicalProperties.line.solidFill=YC[yr]
        s.graphicalProperties.line.width=22000; s.marker.symbol='circle'; s.marker.size=5
        lc.append(s)
    lc.set_categories(Reference(ws,min_col=3,max_col=3+len(PERIODS)-1,
                                min_row=hdr_row,max_row=hdr_row))
    ws.add_chart(lc,anchor)

# ── Chart headers (written into the sheet above chart anchors) ────────
# Row layout: title banners at r_cd-1 area, charts in 3 rows × 2 cols
# Use fixed rows near top of chart data so titles sit above the charts
CHART_BASE_ROW = r_cd  # charts start here visually

# Row 1: NB toll (col N=14) | SB toll (col AE=31)
# Row 2: NB TT  (col N=14) | SB TT  (col AE=31)  — 18 rows below row 1
# Row 3: NB spd (col N=14) | SB spd (col AE=31)

# 6 charts in a single row — each 18 cols wide, spaced every 20 cols
# Cols: 14(N), 34(AH), 54(BB), 74(BV), 94(CP), 114(DJ)
R1 = r_cd
CHART_COLS = [14, 34, 54, 74, 94, 114]
def col_letter(n):
    from openpyxl.utils import get_column_letter as gcl
    return gcl(n)

chart_hdr(ws_e2e, R1-1, CHART_COLS[0], 'NB E2E Toll ($/trip)',    nc=18)
chart_hdr(ws_e2e, R1-1, CHART_COLS[1], 'SB E2E Toll ($/trip)',    nc=18)
chart_hdr(ws_e2e, R1-1, CHART_COLS[2], 'NB Travel Time (min)',    nc=18)
chart_hdr(ws_e2e, R1-1, CHART_COLS[3], 'SB Travel Time (min)',    nc=18)
chart_hdr(ws_e2e, R1-1, CHART_COLS[4], 'NB Avg E2E Speed (mph)',  nc=18)
chart_hdr(ws_e2e, R1-1, CHART_COLS[5], 'SB Avg E2E Speed (mph)',  nc=18)

make_line_e2e(ws_e2e, NB_CD_START, NB_HDR_ROW, '', f'{col_letter(CHART_COLS[0])}{R1}', '$/trip')
make_line_e2e(ws_e2e, SB_CD_START, SB_HDR_ROW, '', f'{col_letter(CHART_COLS[1])}{R1}', '$/trip')
make_bar_e2e( ws_e2e, NB_TT_START, NB_TT_HDR,  '', f'{col_letter(CHART_COLS[2])}{R1}', 'Minutes')
make_bar_e2e( ws_e2e, SB_TT_START, SB_TT_HDR,  '', f'{col_letter(CHART_COLS[3])}{R1}', 'Minutes')
make_bar_e2e( ws_e2e, NB_SPD_START,NB_SPD_HDR, '', f'{col_letter(CHART_COLS[4])}{R1}', 'mph')
make_bar_e2e( ws_e2e, SB_SPD_START,SB_SPD_HDR, '', f'{col_letter(CHART_COLS[5])}{R1}', 'mph')

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 5 — QA CHECKS (same logic as v3)
# ═══════════════════════════════════════════════════════════════════════════
ws4=wb.create_sheet('5_QA Checks')
ws4.sheet_view.showGridLines=False
ws4.column_dimensions['A'].width=2; ws4.column_dimensions['B'].width=6
ws4.column_dimensions['C'].width=13; ws4.column_dimensions['D'].width=7
for yi in range(len(YEARS)): ws4.column_dimensions[get_column_letter(5+yi)].width=11
NY=len(YEARS); TREND_COL=5+NY; NOTE_COL=6+NY
ws4.column_dimensions[get_column_letter(TREND_COL)].width=10
ws4.column_dimensions[get_column_letter(NOTE_COL)].width=52
sec_title(ws4,1,2,'QA Checks — YoY Trend, Peak/Shoulder Logic, ML Speed, Corridor Growth',
    nc=NOTE_COL+1,sub='Red=fail | Amber=warning | Green=pass.')

def sec_banner(ws,r,txt):
    ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=NOTE_COL)
    c=ws.cell(row=r,column=2,value=txt); c.font=Font(name='Arial',bold=True,size=11,color='FFFFFF')
    c.fill=hf(C['mid']); c.alignment=al('left'); ws.row_dimensions[r].height=18

def col_hdrs_yoy(ws,r):
    hdr(ws4,r,2,'Dir'); hdr(ws4,r,3,'Period'); hdr(ws4,r,4,'Seg')
    for yi,yr in enumerate(YEARS): hdr(ws4,r,5+yi,yr)
    hdr(ws4,r,TREND_COL,'Trend?'); hdr(ws4,r,NOTE_COL,'Notes')

def status_cell(ws,r,col,result):
    cfg={'PASS':('✓',C['green'],C['grn_txt']),'WARN':('⚠',C['amber'],C['amb_txt']),'FAIL':('✗',C['red'],C['red_txt'])}
    txt,bg,fg=cfg.get(result,('?','FFFFFF','000000'))
    wv(ws,r,col,txt,bold=True,bg=bg,color=fg)

def yoy_row(ws,r,direction,period,seg,vals,fmt,increasing=True,tol=0.0):
    ws.row_dimensions[r].height=14
    wv(ws,r,2,direction,bold=True,bg=C['row']); wv(ws,r,3,period,h='left'); wv(ws,r,4,seg)
    fails=[]
    for yi,yr in enumerate(YEARS):
        v=vals[yi]; wv(ws,r,5+yi,v,fmt=fmt,bg=C['row'] if yi%2==0 else C['white'])
        if yi<len(YEARS)-1:
            v2=vals[yi+1]
            if v is not None and v2 is not None:
                if increasing and v2<v*(1-tol): fails.append(f"{YEARS[yi][-2:]}→{YEARS[yi+1][-2:]}")
                elif not increasing and v2>v*(1+tol): fails.append(f"{YEARS[yi][-2:]}→{YEARS[yi+1][-2:]}")
    ok=len(fails)==0; status_cell(ws,r,TREND_COL,'PASS' if ok else 'FAIL')
    wv(ws,r,NOTE_COL,'; '.join(fails) if fails else '—',h='left',italic=True,color='444444')
    return not ok

def pass_row(ws,r,msg):
    ws.merge_cells(start_row=r,start_column=2,end_row=r,end_column=NOTE_COL)
    c=ws.cell(row=r,column=2,value=f'✓ {msg}')
    c.font=Font(name='Arial',italic=True,size=10,color=C['grn_txt'])
    c.fill=hf(C['green']); c.border=bd(); ws.row_dimensions[r].height=14

r4=4
sec_banner(ws4,r4,'A. Toll/Mile YoY Trend — Corridor Average'); r4+=1; col_hdrs_yoy(ws4,r4); r4+=1
for direction in DIRS:
    for p in PERIODS:
        yoy_row(ws4,r4,direction,p,'AVG',[DATA[yr][direction]['toll'].get(p) for yr in YEARS],'"$"0.0'); r4+=1
r4+=1

sec_banner(ws4,r4,'B. Toll/Mile YoY Trend — Per Segment × Period (failures only)'); r4+=1; col_hdrs_yoy(ws4,r4); r4+=1
any_fail=False
for direction in DIRS:
    for p in PERIODS:
        for s in CORE_SEGS:
            vals=[DATA[yr][direction]['toll_seg'].get(p,{}).get(s) for yr in YEARS]
            if any(v is None for v in vals): continue
            if yoy_row(ws4,r4,direction,p,f'S{s}',vals,'"$"0.0'): r4+=1; any_fail=True
if not any_fail: pass_row(ws4,r4,'No segment-level toll trend failures'); r4+=1
r4+=1

sec_banner(ws4,r4,'C. Capture Rate YoY Trend — Corridor Average (FAIL: CR drops with no toll increase | WARN: CR drops while toll rises)'); r4+=1
hdr(ws4,r4,2,'Dir'); hdr(ws4,r4,3,'Period'); hdr(ws4,r4,4,'Seg')
for yi,yr in enumerate(YEARS): hdr(ws4,r4,5+yi,yr)
hdr(ws4,r4,TREND_COL,'Status'); hdr(ws4,r4,NOTE_COL,'Notes'); r4+=1
for direction in DIRS:
    for p in PERIODS:
        cr_v=[DATA[yr][direction]['cr'].get(p) for yr in YEARS]
        t_v=[DATA[yr][direction]['toll'].get(p) for yr in YEARS]
        ws4.row_dimensions[r4].height=14
        wv(ws4,r4,2,direction,bold=True,bg=C['row']); wv(ws4,r4,3,p,h='left'); wv(ws4,r4,4,'AVG')
        notes=[]; worst='PASS'
        for yi in range(len(YEARS)-1):
            cr1,cr2=cr_v[yi],cr_v[yi+1]; t1,t2=t_v[yi],t_v[yi+1]
            if cr1 and cr2 and t1 and t2:
                pct_cr=(cr2-cr1)/cr1; pct_t=(t2-t1)/t1 if t1!=0 else 0
                lbl=f"{YEARS[yi][-2:]}→{YEARS[yi+1][-2:]}"
                if pct_cr < 0:
                    if pct_t > 0:
                        if worst=='PASS': worst='WARN'
                        notes.append(f"{lbl}:CR↓{abs(pct_cr)*100:.1f}% (toll↑{pct_t*100:.1f}%)")
                    else:
                        worst='FAIL'
                        notes.append(f"{lbl}:CR↓{abs(pct_cr)*100:.1f}% with no toll increase")
        for yi,yr in enumerate(YEARS): wv(ws4,r4,5+yi,cr_v[yi],fmt='0.0%',bg=C['row'] if yi%2==0 else C['white'])
        status_cell(ws4,r4,TREND_COL,worst)
        wv(ws4,r4,NOTE_COL,'; '.join(notes) if notes else '—',h='left',italic=True,color='444444'); r4+=1
r4+=1

sec_banner(ws4,r4,'D. Capture Rate — Per Segment (FAIL: CR drops with no toll increase | WARN: CR drops while toll rises — showing only flagged combos)'); r4+=1
hdr(ws4,r4,2,'Dir'); hdr(ws4,r4,3,'Period'); hdr(ws4,r4,4,'Seg')
for yi,yr in enumerate(YEARS): hdr(ws4,r4,5+yi,yr)
hdr(ws4,r4,TREND_COL,'Status'); hdr(ws4,r4,NOTE_COL,'Notes'); r4+=1
any_cr=False
for direction in DIRS:
    for p in PERIODS:
        for s in CORE_SEGS:
            cr_v=[DATA[yr][direction]['cr_seg'].get(p,{}).get(s) for yr in YEARS]
            t_v=[DATA[yr][direction]['toll_seg'].get(p,{}).get(s) for yr in YEARS]
            if any(v is None for v in cr_v): continue
            notes=[]; worst='PASS'
            for yi in range(len(YEARS)-1):
                cr1,cr2=cr_v[yi],cr_v[yi+1]; t1,t2=t_v[yi],t_v[yi+1]
                if cr1 and cr2:
                    pct_cr=(cr2-cr1)/cr1
                    pct_t=(t2-t1)/t1 if (t1 and t2 and t1!=0) else 0
                    lbl2=f"{YEARS[yi][-2:]}→{YEARS[yi+1][-2:]}"
                    if pct_cr < 0:
                        if pct_t > 0:
                            if worst=='PASS': worst='WARN'
                            notes.append(f"{lbl2}:CR↓{abs(pct_cr)*100:.1f}% (toll↑{pct_t*100:.1f}%)")
                        else:
                            worst='FAIL'
                            notes.append(f"{lbl2}:CR↓{abs(pct_cr)*100:.1f}% with no toll increase")
            if worst=='PASS': continue
            any_cr=True
            ws4.row_dimensions[r4].height=14
            wv(ws4,r4,2,direction,bold=True,bg=C['row']); wv(ws4,r4,3,p,h='left'); wv(ws4,r4,4,f'S{s}')
            for yi,yr in enumerate(YEARS): wv(ws4,r4,5+yi,cr_v[yi],fmt='0.0%',bg=C['row'] if yi%2==0 else C['white'])
            status_cell(ws4,r4,TREND_COL,worst)
            wv(ws4,r4,NOTE_COL,'; '.join(notes),h='left',italic=True,color='444444'); r4+=1
if not any_cr: pass_row(ws4,r4,'No segment-level CR failures or toll/CR ratio warnings'); r4+=1
r4+=1

sec_banner(ws4,r4,'E. GPL Speed YoY Trend — Peak Periods (non-increasing, 5% tol)'); r4+=1; col_hdrs_yoy(ws4,r4); r4+=1
for direction in DIRS:
    for p in PERIODS:
        if p not in PEAK_P: continue
        yoy_row(ws4,r4,direction,p,'AVG',[DATA[yr][direction]['gps'].get(p) for yr in YEARS],'0.0',increasing=False,tol=0.05); r4+=1
r4+=1

sec_banner(ws4,r4,'F. GPL Speed — Per Segment, Peak Periods (failures only)'); r4+=1; col_hdrs_yoy(ws4,r4); r4+=1
any_fail=False
for direction in DIRS:
    for p in PEAK_P:
        for s in CORE_SEGS:
            vals=[DATA[yr][direction]['gps_seg'].get(p,{}).get(s) for yr in YEARS]
            if any(v is None for v in vals): continue
            if yoy_row(ws4,r4,direction,p,f'S{s}',vals,'0.0',increasing=False,tol=0.05): r4+=1; any_fail=True
if not any_fail: pass_row(ws4,r4,'No segment-level GPL speed trend failures in peak periods'); r4+=1
r4+=1

sec_banner(ws4,r4,'G. ML Speed — Corridor Average (target ≥ 55 mph | abs min 45 mph)'); r4+=1
hdr(ws4,r4,2,'Dir'); hdr(ws4,r4,3,'Period'); hdr(ws4,r4,4,'Seg')
for yi,yr in enumerate(YEARS): hdr(ws4,r4,5+yi,yr)
hdr(ws4,r4,TREND_COL,'Status'); hdr(ws4,r4,NOTE_COL,'Notes'); r4+=1
for direction in DIRS:
    for p in PERIODS:
        vals=[DATA[yr][direction]['mls'].get(p) for yr in YEARS]
        mn=min((v for v in vals if v),default=999)
        if mn>=55: continue
        ws4.row_dimensions[r4].height=14
        wv(ws4,r4,2,direction,bold=True,bg=C['row']); wv(ws4,r4,3,p,h='left'); wv(ws4,r4,4,'AVG')
        for yi,yr in enumerate(YEARS):
            v=vals[yi]; bg=C['red'] if (v and v<45) else (C['amber'] if (v and v<55) else C['white'])
            wv(ws4,r4,5+yi,v,fmt='0.0',bg=bg)
        status_cell(ws4,r4,TREND_COL,'FAIL' if mn<45 else 'WARN')
        wv(ws4,r4,NOTE_COL,'CA breach <45 mph' if mn<45 else 'Below 55 mph target',h='left',italic=True,color='444444'); r4+=1
r4+=1

sec_banner(ws4,r4,'H. ML Speed — Per Segment × Period (below 55 mph only)'); r4+=1
hdr(ws4,r4,2,'Dir'); hdr(ws4,r4,3,'Period'); hdr(ws4,r4,4,'Seg')
for yi,yr in enumerate(YEARS): hdr(ws4,r4,5+yi,yr)
hdr(ws4,r4,TREND_COL,'Status'); hdr(ws4,r4,NOTE_COL,'Notes'); r4+=1
any_mls=False
for direction in DIRS:
    for p in PERIODS:
        for s in CORE_SEGS:
            vals=[DATA[yr][direction]['mls_seg'].get(p,{}).get(s) for yr in YEARS]
            if all(v is None for v in vals): continue
            mn=min((v for v in vals if v),default=999)
            if mn>=55: continue
            any_mls=True; ws4.row_dimensions[r4].height=14
            wv(ws4,r4,2,direction,bold=True,bg=C['row']); wv(ws4,r4,3,p,h='left'); wv(ws4,r4,4,f'S{s}')
            for yi,yr in enumerate(YEARS):
                v=vals[yi]; bg=C['red'] if (v and v<45) else (C['amber'] if (v and v<55) else C['white'])
                wv(ws4,r4,5+yi,v,fmt='0.0',bg=bg)
            status_cell(ws4,r4,TREND_COL,'FAIL' if mn<45 else 'WARN')
            wv(ws4,r4,NOTE_COL,f'Min={mn:.1f} mph',h='left',italic=True,color='444444'); r4+=1
if not any_mls: pass_row(ws4,r4,'All segments ≥ 55 mph across all years'); r4+=1
r4+=1

sec_banner(ws4,r4,'I. Peak/Shoulder Logic — AM-Sh ≤ AM-Pk and PM-Sh ≤ PM-Pk'); r4+=1
hdr(ws4,r4,2,'Dir'); hdr(ws4,r4,3,'Year'); hdr(ws4,r4,4,'—')
hdr(ws4,r4,5,'AM-Pk'); hdr(ws4,r4,6,'AM-Sh'); hdr(ws4,r4,7,'PM-Pk'); hdr(ws4,r4,8,'PM-Sh')
hdr(ws4,r4,9,'Status'); hdr(ws4,r4,10,'Notes'); r4+=1
for direction in DIRS:
    for yr in YEARS:
        t=DATA[yr][direction]['toll']
        amp,ams=t.get('AM-Peak',0),t.get('AM-Shoulder',0)
        pmp,pms=t.get('PM-Peak',0),t.get('PM-Shoulder',0)
        fail_am=ams and amp and ams>amp; fail_pm=pms and pmp and pms>pmp
        issues=[]
        if fail_am: issues.append(f'AM-Sh(${ams:.1f})>AM-Pk(${amp:.1f})')
        if fail_pm: issues.append(f'PM-Sh(${pms:.1f})>PM-Pk(${pmp:.1f})')
        ok=len(issues)==0; ws4.row_dimensions[r4].height=14
        wv(ws4,r4,2,direction,bold=True,bg=C['row']); wv(ws4,r4,3,yr); wv(ws4,r4,4,'—')
        wv(ws4,r4,5,amp,fmt='"$"0.0',bg=C['red'] if fail_am else C['white'])
        wv(ws4,r4,6,ams,fmt='"$"0.0',bg=C['red'] if fail_am else C['white'])
        wv(ws4,r4,7,pmp,fmt='"$"0.0',bg=C['red'] if fail_pm else C['white'])
        wv(ws4,r4,8,pms,fmt='"$"0.0',bg=C['red'] if fail_pm else C['white'])
        status_cell(ws4,r4,9,'PASS' if ok else 'FAIL')
        wv(ws4,r4,10,'; '.join(issues) if issues else '—',h='left',italic=True,color='444444'); r4+=1
r4+=1

sec_banner(ws4,r4,'J. Corridor Growth YoY — Per Segment × Period (HighwayPCE, failures only)'); r4+=1
col_hdrs_yoy(ws4,r4); r4+=1
any_hpce=False
for direction in DIRS:
    for p in PERIODS:
        for s in CORE_SEGS:
            vals=[HPCE[yr][direction][p].get(s) for yr in YEARS]
            if any(v is None for v in vals): continue
            if yoy_row(ws4,r4,direction,p,f'S{s}',vals,'#,##0'): r4+=1; any_hpce=True
if not any_hpce: pass_row(ws4,r4,'No segment-level corridor growth failures'); r4+=1

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 6 — BENCHMARKING  (fixed: X=GPL speed for scatters; rev/lane-mi range chart)
# ═══════════════════════════════════════════════════════════════════════════
wsb=wb.create_sheet('6_Benchmarking')
wsb.sheet_view.showGridLines=False
wsb.column_dimensions['A'].width=2
for i in range(2,12): wsb.column_dimensions[get_column_letter(i)].width=13

sec_title(wsb,1,2,'Benchmarking — Toll/Mile & CR vs GPL Speed | Revenue per Lane Mile',
    nc=22,sub='I-24 vs SR400 (scatter: X=GPL Speed) and US managed lane comparables (rev/lane-mile range).')

# ── Data tables ────────────────────────────────────────────────────────
r_dat=4
# I-24 data: GPL Speed (col5), Toll/mi (col6), CR (col7)
hdr(wsb,r_dat,2,'I-24 Model Data',bg=C['mid'],cs=6)
hdr(wsb,r_dat+1,2,'Year'); hdr(wsb,r_dat+1,3,'Dir'); hdr(wsb,r_dat+1,4,'Period')
hdr(wsb,r_dat+1,5,'Toll/mi ($)'); hdr(wsb,r_dat+1,6,'CR (%)'); hdr(wsb,r_dat+1,7,'GPL Speed (mph)')
r_dat+=2; I24_START=r_dat
for yr in YEARS:
    for direction in DIRS:
        for p in PERIODS:
            gps=DATA[yr][direction]['gps'].get(p)
            toll=DATA[yr][direction]['toll'].get(p)
            cr=DATA[yr][direction]['cr'].get(p)
            if gps is None: continue
            wsb.row_dimensions[r_dat].height=13
            wv(wsb,r_dat,2,yr); wv(wsb,r_dat,3,direction); wv(wsb,r_dat,4,p,h='left')
            wv(wsb,r_dat,5,round(toll,3) if toll else None,fmt='"$"0.00')
            wv(wsb,r_dat,6,round(cr,4) if cr else None,fmt='0.0%')
            wv(wsb,r_dat,7,round(gps,1),fmt='0.0')
            r_dat+=1
I24_END=r_dat-1

r_dat+=1
# SR400: GPL Speed (col5), Toll/mi (col6), CR (col7)
hdr(wsb,r_dat,2,'SR400 Benchmark',bg=C['mid'],cs=5)
hdr(wsb,r_dat+1,2,'Year'); hdr(wsb,r_dat+1,3,'Dir'); hdr(wsb,r_dat+1,4,'TOD')
hdr(wsb,r_dat+1,5,'Toll/mi ($)'); hdr(wsb,r_dat+1,6,'CR (%)'); hdr(wsb,r_dat+1,7,'GPL Speed (mph)')
r_dat+=2; SR_START=r_dat
for yr,direction,tod,gps,cr,toll_mi in SR400:
    wsb.row_dimensions[r_dat].height=13
    wv(wsb,r_dat,2,yr); wv(wsb,r_dat,3,direction); wv(wsb,r_dat,4,tod,h='left')
    wv(wsb,r_dat,5,toll_mi,fmt='"$"0.00'); wv(wsb,r_dat,6,cr,fmt='0.0%'); wv(wsb,r_dat,7,gps,fmt='0.0')
    r_dat+=1
SR_END=r_dat-1

# ── Scatter 1: GPL Speed (X) vs Toll/mi (Y) ───────────────────────────
chart_hdr(wsb,3,10,'Toll/Mile vs GPL Speed',nc=10)
sc1=ScatterChart(); sc1.style=2; sc1.title=None; sc1.legend.position='b'
sc1.x_axis.title='GPL Speed (mph)'; sc1.y_axis.title='Toll/mile ($)'
sc1.width=20; sc1.height=14

# I-24: X=col7 (GPL speed), Y=col5 (Toll/mi)
xr1=Reference(wsb,min_col=7,max_col=7,min_row=I24_START,max_row=I24_END)
yr1=Reference(wsb,min_col=5,max_col=5,min_row=I24_START,max_row=I24_END)
si24=Series(yr1,xr1,title='I-24 (all years)')
si24.marker.symbol='circle'; si24.marker.size=5
si24.graphicalProperties.line.noFill=True
si24.marker.graphicalProperties.solidFill=C['i24_pts']
si24.marker.graphicalProperties.line.solidFill=C['i24_pts']
sc1.append(si24)

# SR400: X=col7 (GPL speed), Y=col5 (Toll/mi)
xs4=Reference(wsb,min_col=7,max_col=7,min_row=SR_START,max_row=SR_END)
ys4=Reference(wsb,min_col=5,max_col=5,min_row=SR_START,max_row=SR_END)
ssr=Series(ys4,xs4,title='SR400')
ssr.marker.symbol='diamond'; ssr.marker.size=6
ssr.graphicalProperties.line.noFill=True
ssr.marker.graphicalProperties.solidFill=C['sr400']
ssr.marker.graphicalProperties.line.solidFill=C['sr400']
sc1.append(ssr)
wsb.add_chart(sc1,'J4')

# ── Scatter 2: GPL Speed (X) vs CR (Y) ────────────────────────────────
chart_hdr(wsb,3,22,'Capture Rate vs GPL Speed',nc=10)
sc2=ScatterChart(); sc2.style=2; sc2.title=None; sc2.legend.position='b'
sc2.x_axis.title='GPL Speed (mph)'; sc2.y_axis.title='Capture Rate (%)'
sc2.width=20; sc2.height=14

# I-24: X=col7 (GPL speed), Y=col6 (CR)
xr2=Reference(wsb,min_col=7,max_col=7,min_row=I24_START,max_row=I24_END)
yr2=Reference(wsb,min_col=6,max_col=6,min_row=I24_START,max_row=I24_END)
si24b=Series(yr2,xr2,title='I-24 (all years)')
si24b.marker.symbol='circle'; si24b.marker.size=5
si24b.graphicalProperties.line.noFill=True
si24b.marker.graphicalProperties.solidFill=C['i24_pts']
si24b.marker.graphicalProperties.line.solidFill=C['i24_pts']
sc2.append(si24b)

# SR400: X=col7 (GPL speed), Y=col6 (CR)
xs4b=Reference(wsb,min_col=7,max_col=7,min_row=SR_START,max_row=SR_END)
ys4b=Reference(wsb,min_col=6,max_col=6,min_row=SR_START,max_row=SR_END)
ssrb=Series(ys4b,xs4b,title='SR400')
ssrb.marker.symbol='diamond'; ssrb.marker.size=6
ssrb.graphicalProperties.line.noFill=True
ssrb.marker.graphicalProperties.solidFill=C['sr400']
ssrb.marker.graphicalProperties.line.solidFill=C['sr400']
sc2.append(ssrb)
wsb.add_chart(sc2,'V4')

# ── Revenue per Lane Mile: range scatter (all I-24 NB+SB + benchmarks) ─
# Data table for chart: one row per data point (label, rev/lane-mi)
r_rev=SR_END+3
hdr(wsb,r_rev,2,'Rev/Lane-Mile Chart Data ($M/lane-mi/year, 2024$)',bg=C['mid'],cs=3)
hdr(wsb,r_rev+1,2,'Label'); hdr(wsb,r_rev+1,3,'Rev/Lane-Mi ($M/yr)'); hdr(wsb,r_rev+1,4,'Category')
r_rev+=2; REV_START=r_rev

# Benchmark rows
for name,rev,toll in BENCH_REV:
    wsb.row_dimensions[r_rev].height=13
    wv(wsb,r_rev,2,name,h='left'); wv(wsb,r_rev,3,rev,fmt='0.00'); wv(wsb,r_rev,4,'Benchmark')
    r_rev+=1
BENCH_END_ROW=r_rev-1

# I-24 rows: every year × direction separately so chart shows the spread
for yr in YEARS:
    for direction in DIRS:
        wsb.row_dimensions[r_rev].height=13
        wv(wsb,r_rev,2,f'I-24 {yr} {direction}',h='left')
        wv(wsb,r_rev,3,round(REV_COR[yr][direction]['rev_per_lane_mile']*REV_DAYS/1_000_000,2),fmt='0.00')
        wv(wsb,r_rev,4,'I-24'); r_rev+=1
I24_REV_END=r_rev-1
I24_REV_START=BENCH_END_ROW+1

# Bar chart — benchmarks (orange) side by side with I-24 by year+dir (green)
chart_hdr(wsb,r_rev+1,2,'Express Lane Revenue per Lane-Mile ($M/year, 2024$)',nc=14)
bc_rev=BarChart(); bc_rev.type='col'; bc_rev.grouping='clustered'; bc_rev.style=2
bc_rev.gapWidth=50; bc_rev.title=None; bc_rev.legend.position='b'
bc_rev.width=28; bc_rev.height=14; bc_rev.y_axis.numFmt='0.00'
bc_rev.y_axis.title='Revenue per Lane-Mile ($M/year)'

# Benchmark series
rb=Reference(wsb,min_col=3,max_col=3,min_row=REV_START,max_row=BENCH_END_ROW)
sb_bench=Series(rb,title='Benchmark comparables')
sb_bench.graphicalProperties.solidFill=C['sr400']; sb_bench.graphicalProperties.line.noFill=True
bc_rev.append(sb_bench)

# I-24 series
ri24=Reference(wsb,min_col=3,max_col=3,min_row=I24_REV_START,max_row=I24_REV_END)
si24_rev=Series(ri24,title='I-24 SE Choice Lanes')
si24_rev.graphicalProperties.solidFill=C['i24_pts']; si24_rev.graphicalProperties.line.noFill=True
bc_rev.append(si24_rev)
bc_rev.set_categories(Reference(wsb,min_col=2,max_col=2,min_row=REV_START,max_row=I24_REV_END))
wsb.add_chart(bc_rev,f'B{r_rev+2}')

# ═══════════════════════════════════════════════════════════════════════════
# SHEET 7 — SCORECARD
# ═══════════════════════════════════════════════════════════════════════════
ws5=wb.create_sheet('7_Scorecard')
ws5.sheet_view.showGridLines=False
ws5.column_dimensions['A'].width=2; ws5.column_dimensions['B'].width=40
ws5.column_dimensions['C'].width=8; ws5.column_dimensions['D'].width=8
ws5.column_dimensions['E'].width=12; ws5.column_dimensions['F'].width=52
sec_title(ws5,1,2,'Model QA Scorecard — I-24 SE Choice Lanes',nc=5,
    sub='One-line status. Red=fail | Amber=warning | Green=pass.')
hdr(ws5,4,2,'Check'); hdr(ws5,4,3,'Dir'); hdr(ws5,4,4,'Year'); hdr(ws5,4,5,'Result'); hdr(ws5,4,6,'Detail')
r5=5
def sc_row(r,check,direction,year,result,detail):
    bg=C['green'] if result=='PASS' else (C['amber'] if result=='WARN' else C['red'])
    fg={C['green']:C['grn_txt'],C['amber']:C['amb_txt'],C['red']:C['red_txt']}[bg]
    ws5.row_dimensions[r].height=16
    wv(ws5,r,2,check,h='left'); wv(ws5,r,3,direction); wv(ws5,r,4,year)
    wv(ws5,r,5,result,bold=True,bg=bg,color=fg); wv(ws5,r,6,detail,h='left',italic=True,color='444444')
for direction in DIRS:
    for yr in YEARS:
        t=DATA[yr][direction]['toll']; g=DATA[yr][direction]['gps']
        ml=DATA[yr][direction]['mls']; cr=DATA[yr][direction]['cr']
        amp,ams=t.get('AM-Peak',0),t.get('AM-Shoulder',0)
        pmp,pms=t.get('PM-Peak',0),t.get('PM-Shoulder',0)
        fail_ps=(ams and amp and ams>amp) or (pms and pmp and pms>pmp)
        sc_row(r5,'Peak ≥ Shoulder toll',direction,yr,'FAIL' if fail_ps else 'PASS',
               f'AM Pk${amp:.1f} Sh${ams:.1f} | PM Pk${pmp:.1f} Sh${pms:.1f}'); r5+=1
        fail_g=((g.get('AM-Peak',0) or 0)>(g.get('AM-Shoulder',0) or 0) or
                (g.get('PM-Peak',0) or 0)>(g.get('PM-Shoulder',0) or 0))
        sc_row(r5,'GPL peak speed < shoulder speed',direction,yr,'FAIL' if fail_g else 'PASS',
               f"AM Pk{g.get('AM-Peak',0):.1f} Sh{g.get('AM-Shoulder',0):.1f} | "
               f"PM Pk{g.get('PM-Peak',0):.1f} Sh{g.get('PM-Shoulder',0):.1f}"); r5+=1
        ml_v={p:v for p,v in ml.items() if v}; min_ml=min(ml_v.values()) if ml_v else 999
        min_p=min(ml_v,key=ml_v.get) if ml_v else '—'
        sc_row(r5,'ML speed ≥ 55 mph (target)',direction,yr,
               'FAIL' if min_ml<45 else ('WARN' if min_ml<55 else 'PASS'),
               f'Min={min_ml:.1f} mph @ {min_p}'); r5+=1
        cr_v=[v for v in cr.values() if v]; mn,mx=min(cr_v)*100 if cr_v else 0,max(cr_v)*100 if cr_v else 0
        sc_row(r5,'CR in [10%, 37%] all periods',direction,yr,'PASS' if mn>=10 and mx<=37 else 'WARN',
               f'Min={mn:.1f}%  Max={mx:.1f}%'); r5+=1
    for p in ['AM-Peak','PM-Peak','AM-Shoulder','PM-Shoulder']:
        vals=[DATA[yr][direction]['toll'].get(p) for yr in YEARS]
        drops=[(YEARS[i],YEARS[i+1]) for i in range(len(YEARS)-1)
               if vals[i] and vals[i+1] and vals[i+1]<vals[i]]
        sc_row(r5,f'YoY toll trend — {p}',direction,'→'.join([y[-2:] for y in YEARS]),
               'PASS' if not drops else 'FAIL',
               'OK' if not drops else f'Drops: {",".join(f"{a[-2:]}→{b[-2:]}" for a,b in drops)}'); r5+=1
    # CR status derived from per-segment analysis (same logic as section D)
    cr_fail=cr_warn=False
    for p in PERIODS:
        for s in CORE_SEGS:
            cr_v=[DATA[yr][direction]['cr_seg'].get(p,{}).get(s) for yr in YEARS]
            t_v=[DATA[yr][direction]['toll_seg'].get(p,{}).get(s) for yr in YEARS]
            if any(v is None for v in cr_v): continue
            for i in range(len(YEARS)-1):
                cr1,cr2=cr_v[i],cr_v[i+1]; t1,t2=t_v[i],t_v[i+1]
                if cr1 and cr2:
                    pct_cr=(cr2-cr1)/cr1
                    pct_t=(t2-t1)/t1 if (t1 and t2 and t1!=0) else 0
                    if pct_cr < 0:
                        if pct_t > 0: cr_warn=True   # CR drops, toll rose — warn
                        else: cr_fail=True            # CR drops, no toll rise — fail
    sc_row(r5,'CR demand check (FAIL: drops with no toll rise | WARN: drops while toll rises)',direction,'→'.join([y[-2:] for y in YEARS]),
           'FAIL' if cr_fail else ('WARN' if cr_warn else 'PASS'),
           'See QA sheet D for detail'); r5+=1
    r5+=1

out='QA_Dashboard.xlsx'
wb.save(out); print(f'Saved: {out}')
