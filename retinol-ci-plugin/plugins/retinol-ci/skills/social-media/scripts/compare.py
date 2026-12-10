"""Compare the new Social_media.xlsx with the previous version (from GitHub).

Usage:
    python3 compare.py PREVIOUS.xlsx NEW.xlsx COMPARISON.xlsx SUMMARY.md

Both workbooks must have cached values (run the xlsx skill's recalc.py on NEW first).
Writes:
  COMPARISON.xlsx  same sheets as NEW; only values that differ, shown as "previous → new"
                   (brand sheets: one row per added / removed / changed post, keyed by URL, column M = change type)
  SUMMARY.md       the chat summary: per-platform differences + top-3 most-liked posts per platform (official and UGC)
"""
import sys, re, copy, datetime as dt, collections
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

BRANDS = ['CeraVe', 'La Roche-Posay', 'Olay', 'RoC', 'The Ordinary']
PLATFORMS = ['TikTok', 'Instagram', 'YouTube', 'Facebook', 'X']
ARROW = ' → '
NAVY = PatternFill('solid', fgColor='1F3864')


# ------------------------------------------------------------------ reading
def posts(wb):
    out = {}
    for b in BRANDS:
        if b not in wb.sheetnames: continue
        ws = wb[b]
        hdr = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if len(r) < 9 or not r[7]: continue
            d = dict(zip(hdr, r)); d['Brand'] = b
            d['Likes'] = d.get('Likes') or 0; d['Comments'] = d.get('Comments') or 0
            out[(b, str(r[7]).strip())] = d
    return out


def inputs(wb):
    """Notes & inputs table: {(platform, brand): {header: value}}, plus period (start, end) and total posts."""
    N = wb['Notes & inputs']
    period = None
    for r in range(1, 15):
        v = N.cell(r, 1).value
        m = re.search(r'\((\d{1,2} \w{3}\w* \d{4}) – (\d{1,2} \w{3}\w* \d{4})\)', str(v or ''))
        if m and period is None:
            period = tuple(dt.datetime.strptime(' '.join([x.split()[0], x.split()[1][:3], x.split()[2]]), '%d %b %Y').date() for x in m.groups())
    hr = next(r for r in range(1, 40) if N.cell(r, 1).value == 'Platform' and N.cell(r, 2).value == 'Brand')
    heads = [N.cell(hr, c).value for c in range(1, N.max_column + 1)]
    tab = {}
    for r in range(hr + 1, hr + 40):
        p, b = N.cell(r, 1).value, N.cell(r, 2).value
        if p not in PLATFORMS: break
        tab[(p, b)] = {h: N.cell(r, c + 1).value for c, h in enumerate(heads) if h}
    return period, hr, heads, tab


def num(v):
    try: return float(str(v).replace(',', ''))
    except Exception: return None


def total_posts(row):
    return sum(num(v) or 0 for h, v in row.items() if h and str(h).startswith('English posts'))


def norm_label(lab):
    lab = re.sub(r' \((to|from) [^)]*\)', '', str(lab))
    m = re.match(r'(.*?)\s*\((\d{4})(–\d{2})?\)$', lab)
    if m: return m.group(1) + ' [period]'
    if not re.search(r'\d{4}', lab) and lab not in ('Followers',): return lab + ' [period]'
    return lab


def summary_cells(wb):
    S = wb['Summary']; out = {}; blk = 'Official'; p = None; layout = []
    for r in range(1, S.max_row + 1):
        a, b = S.cell(r, 1).value, S.cell(r, 2).value
        if isinstance(a, str) and a.upper().startswith('USER'): blk = 'UGC'
        if a in PLATFORMS: p = a
        if b and b != 'Metric' and p:
            k = (blk, p, norm_label(b))
            out[k] = {BRANDS[j]: S.cell(r, 3 + j).value for j in range(5)}
            layout.append((r, k))
    return out, layout


# ------------------------------------------------------------------ formatting
def fmt(v, kind=''):
    if v is None or v == '': return '–'
    if isinstance(v, (dt.datetime, dt.date)): return v.strftime('%Y-%m-%d')
    if isinstance(v, (int, float)):
        if kind == 'pct': return f'{v * 100:.1f}%'
        if abs(v - round(v)) < 1e-9: return f'{int(round(v)):,}'
        return f'{v:,.2f}'
    return str(v)


def same(a, b):
    if a in (None, '', '–') and b in (None, '', '–'): return True
    x, y = num(a), num(b)
    if x is not None and y is not None and not isinstance(a, str) and not isinstance(b, str): return abs(x - y) <= 1e-6 * max(1, abs(x))
    if isinstance(a, (dt.datetime, dt.date)) and isinstance(b, (dt.datetime, dt.date)): return str(a)[:10] == str(b)[:10]
    return str(a).strip() == str(b).strip()


# ------------------------------------------------------------------ metrics for the chat summary
def metrics(P, tab):
    m = {}
    for p in PLATFORMS:
        for src in ('Official', 'UGC'):
            rows = [d for d in P.values() if d['Platform'] == p and d['Source'] == src]
            e = dict(n=len(rows), maxL=max([d['Likes'] for d in rows], default=None), maxC=max([d['Comments'] for d in rows], default=None))
            if src == 'Official':
                tot = sum(total_posts(tab.get((p, b), {})) for b in BRANDS)
                e['share'] = len(rows) / tot if tot else None
            else:
                e['paid'] = sum(d['Organic/Paid'] == 'Paid' for d in rows) / len(rows) if rows else None
                e['gift'] = sum(d['Organic/Paid'] == 'Paid (gifted product)' for d in rows) / len(rows) if rows else None
            m[(p, src)] = e
    return m


def ch(a, b, kind=''):
    if a is None and b is None: return '–'
    s = f'{fmt(a, kind)}{ARROW}{fmt(b, kind)}'
    if a is not None and b is not None:
        if kind == 'pct': s += f' ({(b - a) * 100:+.1f} pp)'
        else: s += f' ({b - a:+,.0f})'
    return s


def top3(P, p, src):
    rows = sorted([d for d in P.values() if d['Platform'] == p and d['Source'] == src], key=lambda d: -(d['Likes'] or 0))[:3]
    out = ['| # | Brand | Creator | Organic/Paid | Topic | Product | Date posted | Likes | URL |', '|---|---|---|---|---|---|---|---|---|']
    for i, d in enumerate(rows, 1):
        prod = d.get('Product') or ''
        if prod in ('Not specified', ''): prod = '–'
        out.append(f"| {i} | {d['Brand']} | {d['Author']} | {d['Organic/Paid']} | {d['Topic']} | {prod} | {fmt(d['Post date'])} | {fmt(d['Likes'])} | {d['URL']} |")
    return out if rows else ['none']


# ------------------------------------------------------------------ main
def main(PREV, NEW, OUT, MD):
    A = openpyxl.load_workbook(PREV, data_only=True); B = openpyxl.load_workbook(NEW, data_only=True)
    Bf = openpyxl.load_workbook(NEW)  # layout source
    PA, PB = posts(A), posts(B)
    perA, _, _, tabA = inputs(A); perB, hrB, headsB, tabB = inputs(B)

    C = openpyxl.Workbook(); C.remove(C.active)
    # Summary
    sa, _ = summary_cells(A); sb, layout = summary_cells(B)
    S0 = Bf['Summary']; S = C.create_sheet('Summary')
    for c in range(1, 8): S.column_dimensions[openpyxl.utils.get_column_letter(c)].width = S0.column_dimensions[openpyxl.utils.get_column_letter(c)].width
    S['A1'] = 'Comparison with previous version: only values that differ ("previous → new"); blank = unchanged'
    S['A1'].font = Font(name='Arial', bold=True)
    for r in range(4, S0.max_row + 1):
        for c in (1, 2):
            v = S0.cell(r, c).value
            if v is not None and not str(v).startswith('='): S.cell(r, c, v).font = Font(name='Arial', bold=(c == 1))
        if S0.cell(r, 2).value == 'Metric':
            for j, b in enumerate(BRANDS): S.cell(r, 3 + j, b).font = Font(name='Arial', bold=True)
    for r, k in layout:
        kind = 'pct' if 'Share' in k[2] else ''
        for j, b in enumerate(BRANDS):
            old = sa.get(k, {}).get(b) if k in sa else None
            new = sb[k][b]
            if k not in sa: S.cell(r, 3 + j, f'(not in previous){ARROW}{fmt(new, kind)}')
            elif not same(old, new): S.cell(r, 3 + j, f'{fmt(old, kind)}{ARROW}{fmt(new, kind)}')
    S.freeze_panes = 'C5'

    # Paid Posts (computed from the brand sheets of both files, so it works whatever the previous layout was)
    PPs = C.create_sheet('Paid Posts')
    hd = ['Period', 'Platform', 'Brand', 'Organic', 'Paid', 'Paid (gifted product)', 'Total', '% Paid', '% Paid (gifted product)']
    for c, h in enumerate(hd, 1):
        x = PPs.cell(3, c, h); x.font = Font(name='Arial', bold=True, color='FFFFFF'); x.fill = NAVY
    PPs['A1'] = 'UGC posts by label – whole period of each file; only differences shown'; PPs['A1'].font = Font(name='Arial', bold=True)
    r = 4
    for p in PLATFORMS:
        for b in BRANDS:
            def cnts(P):
                rows = [d for d in P.values() if d['Brand'] == b and d['Platform'] == p and d['Source'] == 'UGC']
                c = collections.Counter(d['Organic/Paid'] for d in rows); n = len(rows)
                return [c['Organic'], c['Paid'], c['Paid (gifted product)'], n, c['Paid'] / n if n else None, c['Paid (gifted product)'] / n if n else None]
            a, bb = cnts(PA), cnts(PB)
            PPs.cell(r, 1, 'whole period'); PPs.cell(r, 2, p); PPs.cell(r, 3, b)
            for j, (x, y) in enumerate(zip(a, bb)):
                if not same(x, y): PPs.cell(r, 4 + j, f'{fmt(x, "pct" if j >= 4 else "")}{ARROW}{fmt(y, "pct" if j >= 4 else "")}')
            r += 1

    # Brand sheets
    hdr = [c.value for c in Bf[BRANDS[0]][1]][:12]
    changes = collections.Counter()
    for b in BRANDS:
        ws = C.create_sheet(b)
        for c, h in enumerate(hdr + ['Change'], 1):
            x = ws.cell(1, c, h); x.font = Font(name='Arial', bold=True, color='FFFFFF'); x.fill = NAVY
            ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = [12, 11, 16, 44, 20, 40, 36, 58, 10, 13, 11, 16, 12][c - 1]
        r = 2
        ka = {k for k in PA if k[0] == b}; kb = {k for k in PB if k[0] == b}
        for k in sorted(kb - ka, key=lambda k: (PB[k]['Source'], PB[k]['Platform'], str(PB[k]['Post date']))):
            for c, h in enumerate(hdr[:11], 1): ws.cell(r, c, PB[k].get(h))
            ws.cell(r, 1).number_format = 'yyyy-mm-dd'; ws.cell(r, 13, 'Added'); r += 1; changes[(b, 'Added')] += 1
        for k in sorted(ka - kb, key=lambda k: (PA[k]['Source'], PA[k]['Platform'], str(PA[k]['Post date']))):
            for c, h in enumerate(hdr[:11], 1): ws.cell(r, c, PA[k].get(h))
            ws.cell(r, 1).number_format = 'yyyy-mm-dd'; ws.cell(r, 13, 'Removed'); r += 1; changes[(b, 'Removed')] += 1
        for k in sorted(ka & kb):
            diffs = [(c, h) for c, h in enumerate(hdr[:11], 1) if h != 'URL' and not same(PA[k].get(h), PB[k].get(h))]
            if not diffs: continue
            ws.cell(r, 8, k[1]); ws.cell(r, 9, PB[k]['Source']); ws.cell(r, 2, PB[k]['Platform'])
            for c, h in diffs: ws.cell(r, c, f'{fmt(PA[k].get(h))}{ARROW}{fmt(PB[k].get(h))}')
            ws.cell(r, 13, 'Changed'); r += 1; changes[(b, 'Changed')] += 1
        ws.freeze_panes = 'A2'; ws.auto_filter.ref = f'A1:M{max(r - 1, 1)}'

    # Notes & inputs
    Nn = C.create_sheet('Notes & inputs')
    Nn['A1'] = 'Inputs that differ ("previous → new")'; Nn['A1'].font = Font(name='Arial', bold=True)
    Nn['A2'] = f'Period: previous {perA[0] if perA else "?"} – {perA[1] if perA else "?"}; new {perB[0] if perB else "?"} – {perB[1] if perB else "?"}'
    for c, h in enumerate(headsB, 1):
        if h: x = Nn.cell(4, c, h); x.font = Font(name='Arial', bold=True, color='FFFFFF'); x.fill = NAVY
    r = 5
    nh = lambda h: re.sub(r'\s*\([^)]*\)', '', str(h)).strip()
    for p in PLATFORMS:
        for b in BRANDS:
            Nn.cell(r, 1, p); Nn.cell(r, 2, b)
            ra = {nh(h) + ('' if not re.search(r'\d{4}', str(h)) else ' ' + re.search(r'\d{4}', str(h)).group()): v for h, v in tabA.get((p, b), {}).items()}
            for c, h in enumerate(headsB, 1):
                if not h or c <= 2: continue
                key = nh(h) + ('' if not re.search(r'\d{4}', str(h)) else ' ' + re.search(r'\d{4}', str(h)).group())
                new = tabB.get((p, b), {}).get(h)
                old = ra.get(key)
                if key not in ra: Nn.cell(r, c, f'(not in previous){ARROW}{fmt(new)}')
                elif not same(old, new): Nn.cell(r, c, f'{fmt(old)}{ARROW}{fmt(new)}')
            r += 1
    for c in range(1, len(headsB) + 1): Nn.column_dimensions[openpyxl.utils.get_column_letter(c)].width = 18
    for ws in C.worksheets:
        for row in ws.iter_rows():
            for x in row:
                if x.value is not None and not x.font.b: x.font = Font(name='Arial')
    C.save(OUT)

    # ---------------- chat summary
    ma, mb = metrics(PA, tabA), metrics(PB, tabB)
    L = []
    if perA != perB:
        L.append(f'> Periods differ (previous {perA[0]} – {perA[1]}, new {perB[0]} – {perB[1]}): post counts are not like-for-like.\n')
    for p in PLATFORMS:
        a, b = ma[(p, 'Official')], mb[(p, 'Official')]
        L.append(f'**{p}**')
        L.append(f"- official: retinol posts {ch(a['n'], b['n'])}; share of retinol posts {ch(a['share'], b['share'], 'pct')}; "
                 f"max likes {ch(a['maxL'], b['maxL'])}; max comments {ch(a['maxC'], b['maxC'])}")
        a, b = ma[(p, 'UGC')], mb[(p, 'UGC')]
        L.append(f"- ugc: retinol posts {ch(a['n'], b['n'])}; max likes {ch(a['maxL'], b['maxL'])}; max comments {ch(a['maxC'], b['maxC'])}; "
                 f"paid {ch(a['paid'], b['paid'], 'pct')}; gifted {ch(a['gift'], b['gift'], 'pct')}")
    L.append('')
    L.append('rows: ' + '; '.join(f'{b} +{changes[(b, "Added")]} / −{changes[(b, "Removed")]} / ~{changes[(b, "Changed")]}' for b in BRANDS))
    L.append('')
    for p in PLATFORMS:
        for src in ('Official', 'UGC'):
            L.append(f'**top 3 most liked – {p}, {src.lower()}**')
            L += top3(PB, p, src); L.append('')
    open(MD, 'w').write('\n'.join(L))
    print('\n'.join(L))


if __name__ == '__main__':
    main(*sys.argv[1:5])
