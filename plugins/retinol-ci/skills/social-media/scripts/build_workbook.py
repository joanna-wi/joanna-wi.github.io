"""Build Social_media.xlsx from DATA_DIR/rows.json + accounts.json + run.json.

Usage:
    python3 build_workbook.py DATA_DIR OUTPUT.xlsx

DATA_DIR/accounts.json: list of
    {"platform": "TikTok", "brand": "CeraVe", "account": "@cerave", "followers": 2100349,
     "precision": "exact" | "as displayed", "posts": {"2025": 167, "2026": 247},   # all English posts per calendar year inside the period
     "ugc_reviewed": 100, "note": ""}
DATA_DIR/notes.json (optional): list of extra method / limitation notes for this run (strings).

Sheets: Summary, Paid Posts, one sheet per brand, Notes & inputs. All summary values are formulas on the brand sheets.
Run the xlsx skill's recalc.py on the output afterwards.
"""
import json, sys, os, datetime as dt
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter as L

BRANDS = ['CeraVe', 'La Roche-Posay', 'Olay', 'RoC', 'The Ordinary']
PLATFORMS = ['TikTok', 'Instagram', 'YouTube', 'Facebook', 'X']
HDR = ['Post date', 'Platform', 'Format', 'Author', 'Organic/Paid', 'Product', 'Topic', 'URL', 'Source', 'Likes', 'Comments',
       'First post by author on platform (1/0)']
WIDTHS = [12, 11, 16, 44, 20, 40, 36, 58, 10, 13, 11, 16]
NAVY, LIGHT, WHITE = '1F3864', 'D9E1F2', 'FFFFFF'
F = 'Arial'
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def dlabel(d): return f'{d.day} {MON[d.month - 1]} {d.year}'


def periods(start, end):
    """[(label, y0, y1, days)], first = whole period."""
    years = list(range(start.year, end.year + 1))
    out = [(f'({years[0]}–{str(years[-1])[2:]})' if len(years) > 1 else f'({years[0]})', start, end, (end - start).days + 1)]
    if len(years) > 1:
        for y in years:
            a, b = max(start, dt.date(y, 1, 1)), min(end, dt.date(y, 12, 31))
            lab = str(y)
            if a != dt.date(y, 1, 1): lab += f' (from {a.day} {MON[a.month - 1]})'
            if b != dt.date(y, 12, 31): lab += f' (to {b.day} {MON[b.month - 1]})'
            out.append((lab, a, b, (b - a).days + 1))
    return out


def q(s): return f"'{s}'" if ' ' in s or '-' in s else s


def main(D, OUT):
    run = json.load(open(os.path.join(D, 'run.json')))
    start, end = dt.date.fromisoformat(run['start']), dt.date.fromisoformat(run['end'])
    coll = run.get('collected', end.isoformat())
    rows = json.load(open(os.path.join(D, 'rows.json')))
    accts = {(a['platform'], a['brand']): a for a in json.load(open(os.path.join(D, 'accounts.json')))}
    extra = json.load(open(os.path.join(D, 'notes.json'))) if os.path.exists(os.path.join(D, 'notes.json')) else []
    PER = periods(start, end)
    years = [str(y) for y in range(start.year, end.year + 1)]

    wb = openpyxl.Workbook()
    S = wb.active; S.title = 'Summary'
    PP = wb.create_sheet('Paid Posts')
    last = {}
    hfont, hfill = Font(name=F, bold=True, color=WHITE), PatternFill('solid', fgColor=NAVY)

    # ---------------- brand sheets
    for b in BRANDS:
        ws = wb.create_sheet(b)
        for c, h in enumerate(HDR, 1):
            x = ws.cell(1, c, h); x.font = hfont; x.fill = hfill; x.alignment = Alignment(wrap_text=True, vertical='center')
            ws.column_dimensions[L(c)].width = WIDTHS[c - 1]
        br = [r for r in rows if r['b'] == b]
        key = lambda r: (0 if r['src'] == 'Official' else 1, PLATFORMS.index(r['p']), -int(r['d'].replace('-', '')))
        br.sort(key=key)
        for i, r in enumerate(br, 2):
            vals = [dt.datetime.fromisoformat(r['d']), r['p'], r['f'], r['a'], r['pay'], r['prod'], r['topic'], r['url'], r['src'],
                    int(r['L'] or 0), int(r['C'] or 0),
                    f'=IF(SUMPRODUCT(($B$2:B{i}=B{i})*($I$2:I{i}=I{i})*($D$2:D{i}=D{i}))=1,1,0)']
            for c, v in enumerate(vals, 1):
                x = ws.cell(i, c, v); x.font = Font(name=F)
            ws.cell(i, 1).number_format = 'yyyy-mm-dd'
            ws.cell(i, 10).number_format = '#,##0'; ws.cell(i, 11).number_format = '#,##0'
            ws.cell(i, 8).hyperlink = r['url']; ws.cell(i, 8).font = Font(name=F, color='0563C1', underline='single')
        n = max(len(br) + 1, 2); last[b] = n
        ws.freeze_panes = 'A2'; ws.auto_filter.ref = f'A1:L{n}'

    # ---------------- Notes & inputs
    N = wb.create_sheet('Notes & inputs')
    N.column_dimensions['A'].width = 44
    for c, w in zip('BCDEFGHIJKL', [16, 30, 16, 22, 14, 14, 14, 14, 18, 40]): N.column_dimensions[c].width = w
    N['A1'] = 'Inputs (collected counts) and method notes'; N['A1'].font = Font(name=F, bold=True, size=13)
    wk = {}
    r = 3
    for i, (lab, a, b2, days) in enumerate(PER):
        if i == 0:
            N.cell(r, 1, f'Weeks in period ({dlabel(a)} – {dlabel(b2)})')
            N.cell(r, 3, f'{days} days ÷ 7; collected {coll}')
        else:
            N.cell(r, 1, f'Weeks in {lab}')
            N.cell(r, 3, f'{days} days ÷ 7')
        N.cell(r, 2, f'={days}/7').number_format = '0.00'
        wk[lab] = f"'Notes & inputs'!$B${r}"; r += 1
    r += 1
    hdr_row = r
    ycols = [f'English posts {lab}' for lab, *_ in PER[1:]] if len(PER) > 1 else [f'English posts {PER[0][0].strip("()")}']
    head = ['Platform', 'Brand', 'Official account used', f'Followers ({coll})', 'Follower count precision'] + ycols + \
           [f'UGC posts reviewed (English, {PER[0][0].strip("()")})', 'Note']
    for c, h in enumerate(head, 1):
        x = N.cell(r, c, h); x.font = hfont; x.fill = hfill; x.alignment = Alignment(wrap_text=True)
    inp = {}
    r += 1
    ylist = years if len(PER) > 1 else [years[0]]
    for p in PLATFORMS:
        for b in BRANDS:
            a = accts.get((p, b), {})
            vals = [p, b, a.get('account', 'not found'), a.get('followers'), a.get('precision', '')] + \
                   [(a.get('posts') or {}).get(y) for y in ylist] + [a.get('ugc_reviewed'), a.get('note', '')]
            for c, v in enumerate(vals, 1):
                N.cell(r, c, v).font = Font(name=F)
            inp[(p, b)] = r; r += 1
    fcol = 'D'; ycol = [L(6 + i) for i in range(len(ylist))]
    r += 1
    N.cell(r, 1, 'Method notes').font = Font(name=F, bold=True); r += 1
    notes = [
        f'Period: posts published {dlabel(start)} – {dlabel(end)}. English-language posts only: caption/title, speech (TikTok original-audio language; '
        'YouTube original audio track, or auto-caption language where none is marked) and text shown on the image or video cover must be English. '
        'X and Facebook: text only.',
        'Retinol rule (official accounts): a post counts if "retinol" appears in its caption, hashtags, on-screen text, TikTok captions or YouTube '
        'title/description; posts mentioning only retinal, retinoids, retinyl esters or tretinoin are excluded.',
        'UGC rule: the post must refer to the brand\'s own retinol product - an exact product name from the product list, a retailer/localised name, '
        'an identifiable reference such as "La Roche-Posay retinol" (recorded as "<Brand> retinol (unspecified)"), or the brand named as a retinol '
        'option in a list of retinol brands. Excluded: brand named only for a non-retinol product while "retinol" refers to another brand or to '
        'retinol in general; products not on the list (eye creams, body products, retinal products, Granactive Retinoid, Vitamin C+); posts by @grok; '
        'the brands\' own accounts.',
        'Official accounts: all English posts from the account in the period (TikTok, Instagram, YouTube videos + Shorts, Facebook feed, X Posts tab '
        'excluding reposts). Columns "English posts" above are the totals used for posts/week and share of retinol posts.',
        f'UGC: top search results per brand and platform, screened in rank order until {run.get("ugc_target", 100)} qualifying posts (or the end of '
        'the results). Search results are relevance-ranked samples, not a census, so post volume and share are not reported for UGC.',
        'UGC creators = distinct authors among UGC retinol posts for the brand and platform (column L of the brand sheet for the whole period).',
        'Followers: TikTok and Instagram exact counts; YouTube, Facebook and X as displayed by the platform (rounded).',
        'Organic/Paid: official brand posts = "Paid" (owned brand content). UGC "Paid" = platform paid-partnership label (TikTok: visible "Paid '
        'partnership" label only; TikTok Shop affiliate links are not paid) or brand-partnership tags (#ad, #sponsored, #partner, #<brand>partner, '
        '"paid partnership"); negated mentions ("not sponsored") do not count; affiliate-only disclosures (Amazon Associate, commission links, '
        'TikTok Shop, #ad on price-deal posts) are Organic. "Paid (gifted product)" = #gifted / PR package / "sent to me by <brand>".',
        'Author type, Product and Topic are keyword-based (Dermatologist requires a doctor/dermatology credential: Dr, MD, DO, FAAD; PA-C, NP, '
        'pharmacist and nurse = Health/science professional). Treat as indicative.',
        'Likes = likes/hearts (TikTok, Instagram, YouTube, X) or all reactions (Facebook). Counts not shown by the platform are recorded as 0. '
        f'Engagement is a snapshot taken during collection ({coll}).',
    ] + list(extra)
    for t in notes:
        x = N.cell(r, 1, t); x.alignment = Alignment(wrap_text=True, vertical='top'); x.font = Font(name=F)
        N.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(head))
        N.row_dimensions[r].height = 15 * (1 + len(t) // 160); r += 1
    N.freeze_panes = f'A{hdr_row + 1}'

    # ---------------- Summary
    S.column_dimensions['A'].width = 12; S.column_dimensions['B'].width = 40
    for c in range(3, 8): S.column_dimensions[L(c)].width = 16
    S['A1'] = f'Retinol content on social media — official accounts and UGC, {PER[0][0].strip("()")} (English only)'
    S['A1'].font = Font(name=F, bold=True, size=13)
    S['A2'] = 'Brand-level detail and links in sheets CeraVe … The Ordinary; inputs and method in "Notes & inputs".'
    S['A2'].font = Font(name=F, italic=True)

    def rng(b, col): return f'{q(b)}!${col}$2:${col}${last[b]}'

    def conds(b, p, src, per):
        c = f'{rng(b, "B")},"{p}",{rng(b, "I")},"{src}"'
        if per is not PER[0] or len(PER) == 1:
            _, a, e, _ = per
            c += f',{rng(b, "A")},">="&DATE({a.year},{a.month},{a.day}),{rng(b, "A")},"<="&DATE({e.year},{e.month},{e.day})'
        return c

    def arrcond(b, p, src, per, col):
        c = f'({rng(b, "B")}="{p}")*({rng(b, "I")}="{src}")*({rng(b, col)}<>"")'
        if per is not PER[0] or len(PER) == 1:
            _, a, e, _ = per
            c += f'*({rng(b, "A")}>=DATE({a.year},{a.month},{a.day}))*({rng(b, "A")}<=DATE({e.year},{e.month},{e.day}))'
        return c

    def stat(b, p, src, per, col, fn):
        cnt = f'COUNTIFS({conds(b, p, src, per)},{rng(b, col)},"<>")'
        if fn == 'median':
            return f'=IF({cnt}=0,"–",MEDIAN(IF({arrcond(b, p, src, per, col)},{rng(b, col)})))', True
        f = {'min': '_xlfn.MINIFS', 'max': '_xlfn.MAXIFS', 'mean': 'AVERAGEIFS'}[fn]
        return f'=IF({cnt}=0,"–",{f}({rng(b, col)},{conds(b, p, src, per)}))', False

    def hdr(r):
        for c, h in enumerate(['Platform', 'Metric'] + BRANDS, 1):
            x = S.cell(r, c, h); x.font = hfont; x.fill = hfill

    def section(r, t):
        x = S.cell(r, 1, t); x.font = Font(name=F, bold=True)
        for c in range(1, 8): S.cell(r, c).fill = PatternFill('solid', fgColor=LIGHT)

    def put(r, lab, fn, fmt):
        S.cell(r, 2, lab).font = Font(name=F)
        for j, b in enumerate(BRANDS):
            v, arr = fn(b)
            ref = f'{L(3 + j)}{r}'
            S.cell(r, 3 + j).value = ArrayFormula(ref, v) if arr else v
            S.cell(r, 3 + j).number_format = fmt; S.cell(r, 3 + j).font = Font(name=F)

    r = 4; hdr(r); t1 = r; r += 1
    section(r, 'OFFICIAL BRAND ACCOUNTS'); r += 1
    rowof = {}
    for p in PLATFORMS:
        S.cell(r, 1, p).font = Font(name=F, bold=True)
        put(r, 'Followers', lambda b: (f"='Notes & inputs'!{fcol}{inp[(p, b)]}", False), '#,##0'); r += 1
        for i, per in enumerate(PER):
            lab = per[0]
            if i == 0:
                f = (lambda b: ('=' + '+'.join(f"N('Notes & inputs'!{c}{inp[(p, b)]})" for c in ycol), False))
            else:
                f = (lambda b, c=ycol[i - 1]: (f"=N('Notes & inputs'!{c}{inp[(p, b)]})", False))
            put(r, f'Posts {lab}', f, '#,##0'); rowof[(p, 'posts', i)] = r; r += 1
        for i, per in enumerate(PER):
            pr = rowof[(p, 'posts', i)]
            put(r, f'Posts/week {per[0]}', lambda b, pr=pr, w=wk[per[0]]: (f'={L(3 + BRANDS.index(b))}{pr}/{w}', False), '0.00'); r += 1
        for i, per in enumerate(PER):
            put(r, f'Retinol posts {per[0]}', lambda b, per=per: (f'=COUNTIFS({conds(b, p, "Official", per)})', False), '#,##0')
            rowof[(p, 'ret', i)] = r; r += 1
        for i, per in enumerate(PER):
            rr, pr = rowof[(p, 'ret', i)], rowof[(p, 'posts', i)]
            put(r, f'Share of retinol posts (%) {per[0]}',
                lambda b, rr=rr, pr=pr: (f'=IFERROR({L(3 + BRANDS.index(b))}{rr}/{L(3 + BRANDS.index(b))}{pr},"–")', False), '0.0%'); r += 1
        for col, nm in (('J', 'Likes'), ('K', 'Comments')):
            for fn in ('min', 'max', 'mean', 'median'):
                for per in PER:
                    put(r, f'{nm} {fn} {per[0]}', lambda b, per=per, fn=fn, col=col: stat(b, p, 'Official', per, col, fn),
                        '#,##0' if fn in ('min', 'max') else '#,##0.0'); r += 1
    t1end = r - 1
    r += 1
    section(r, 'USER-GENERATED CONTENT (top search results per brand and platform)'); r += 1
    hdr(r); t2 = r; r += 1
    for p in PLATFORMS:
        S.cell(r, 1, p).font = Font(name=F, bold=True); r += 1
        for per in PER:
            put(r, f'Retinol posts {per[0]}', lambda b, per=per: (f'=COUNTIFS({conds(b, p, "UGC", per)})', False), '#,##0'); r += 1
        for i, per in enumerate(PER):
            if i == 0:
                put(r, f'Creators (distinct authors) {per[0]}',
                    lambda b: (f'=SUMIFS({rng(b, "L")},{rng(b, "B")},"{p}",{rng(b, "I")},"UGC")', False), '#,##0')
            else:
                _, a, e, _ = per

                def cr(b, a=a, e=e):
                    c = f'({rng(b, "B")}="{p}")*({rng(b, "I")}="UGC")*({rng(b, "A")}>=DATE({a.year},{a.month},{a.day}))*({rng(b, "A")}<=DATE({e.year},{e.month},{e.day}))'
                    esc = f'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({rng(b, "D")},"~","~~"),"*","~*"),"?","~?")'
                    return (f'=SUMPRODUCT({c}/(COUNTIFS({rng(b, "B")},{rng(b, "B")},{rng(b, "I")},{rng(b, "I")},{rng(b, "D")},{esc},'
                            f'{rng(b, "A")},">="&DATE({a.year},{a.month},{a.day}),{rng(b, "A")},"<="&DATE({e.year},{e.month},{e.day}))+(1-{c})))', False)
                put(r, f'Creators (distinct authors) {per[0]}', cr, '0')
            r += 1
        for col, nm in (('J', 'Likes'), ('K', 'Comments')):
            for fn in ('min', 'max', 'mean', 'median'):
                for per in PER:
                    put(r, f'{nm} {fn} {per[0]}', lambda b, per=per, fn=fn, col=col: stat(b, p, 'UGC', per, col, fn),
                        '#,##0' if fn in ('min', 'max') else '#,##0.0'); r += 1
    t2end = r - 1
    S.freeze_panes = 'C5'
    for name, a, e in (('Table1', t1, t1end), ('Table2', t2, t2end)):
        t = Table(displayName=name, ref=f'A{a}:G{e}')
        t.tableStyleInfo = TableStyleInfo(name='TableStyleLight1', showRowStripes=False)
        S.add_table(t)

    # ---------------- Paid Posts (formula table; UGC only)
    PP['A1'] = 'UGC posts by Organic/Paid label (counts from the brand sheets)'; PP['A1'].font = Font(name=F, bold=True, size=13)
    ph = ['Period', 'Platform', 'Brand', 'Organic', 'Paid', 'Paid (gifted product)', 'Total', '% Paid', '% Paid (gifted product)']
    for c, h in enumerate(ph, 1):
        x = PP.cell(3, c, h); x.font = hfont; x.fill = hfill
        PP.column_dimensions[L(c)].width = [26, 11, 16, 10, 10, 20, 10, 10, 22][c - 1]
    r = 4
    for per in PER:
        for p in PLATFORMS:
            for b in BRANDS:
                PP.cell(r, 1, per[0].strip('()')); PP.cell(r, 2, p); PP.cell(r, 3, b)
                for j, lab in enumerate(['Organic', 'Paid', 'Paid (gifted product)']):
                    PP.cell(r, 4 + j, f'=COUNTIFS({conds(b, p, "UGC", per)},{rng(b, "E")},"{lab}")')
                PP.cell(r, 7, f'=SUM(D{r}:F{r})')
                PP.cell(r, 8, f'=IFERROR(E{r}/G{r},"–")').number_format = '0.0%'
                PP.cell(r, 9, f'=IFERROR(F{r}/G{r},"–")').number_format = '0.0%'
                for c in range(1, 10): PP.cell(r, c).font = Font(name=F)
                r += 1
    PP.freeze_panes = 'A4'; PP.auto_filter.ref = f'A3:I{r - 1}'

    wb.save(OUT)
    print('saved', OUT, {b: last[b] - 1 for b in BRANDS}, 'rows per brand sheet')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
