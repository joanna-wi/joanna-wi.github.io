#!/usr/bin/env python3
"""Compare a new Retinol_Marketing_Activity.xlsx with the previous version.

Usage:
    python3 compare.py match <previous.xlsx> <new.xlsx> <run/match.json>
    python3 compare.py build <new.xlsx> <run/match.json> <comparison.xlsx>

match
    Pairs every new item with the same activity in the previous file, cell by
    cell (brand x section x year). New items are read from items.json in the
    same folder as match.json (preferred, as it holds dates and keys); if that
    file is missing, bullets are parsed from new.xlsx.
    Status of each new item:
      MATCHED                 same activity in the previous file (score >= 0.50)
      REVIEW                  possible match (score 0.25-0.50, or a match in another year)
      NEW                     unmatched, dated after the previous collection date
      COVERAGE                unmatched, dated on or before the previous collection date
      UNDATED                 unmatched, no usable date (or month = previous collection month)
      PERIOD_NOT_IN_PREVIOUS  the year is not in the previous file
      XREF                    cross-reference item; not compared
    Unmatched previous bullets are listed under "not_refound".

    Edit match.json: set "decision" on every REVIEW item ("matched", "new" or
    "coverage") and on every UNDATED item ("new" or "coverage").

build
    Writes the comparison workbook: sheet Comparison (same grid; [NEW] bullets
    in green; "No change"; blank; full cells for years not in the previous
    file), sheet Coverage_Notes, and a copy of the new file's Sources sheet.
    Fails if a REVIEW or UNDATED item has no decision.
    Prints a summary for the chat.
"""

import json
import os
import re
import sys
from datetime import date
from difflib import SequenceMatcher

from openpyxl import Workbook, load_workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

BRANDS = ["CeraVe", "La Roche-Posay", "Olay", "RoC", "The Ordinary"]
SECTIONS = [
    "Campaigns",
    "Influencer & creator partnerships",
    "Collaborations",
    "HCP / dermatologist channel",
    "Earned media / PR",
]
SECTION_ALIASES = {
    "campaigns": "Campaigns",
    "influencer": "Influencer & creator partnerships",
    "collaborations": "Collaborations",
    "hcp": "HCP / dermatologist channel",
    "earned": "Earned media / PR",
}
MATCH_T, REVIEW_T = 0.50, 0.25
STOP = set("""a an and or the of in on at to for with by from as is are was were be been this that
these those it its into via per not no incl including also one two three new see us""".split())
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
THIN = Side(style="thin", color="A6A6A6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
GREEN = "C6EFCE"
GREY = "D9D9D9"


# ---------------------------------------------------------------- parsing ---

def strip_refs(text):
    text = re.sub(r"\[S\d+\]", " ", text)
    text = re.sub(r"\[FLAG:[^\]]*\]", " ", text)
    return re.sub(r"\s+", " ", text).strip(" •;")


def is_xref(text):
    t = strip_refs(text)
    return bool(re.match(r"^[^;]*:\s*see (campaigns|influencer|collaborations|hcp|earned)[^;.]*\.?$",
                         t, re.I)) or t.lower().startswith("see ")


def parse_year(label):
    m = re.match(r"\s*(\d{4})", str(label or ""))
    return int(m.group(1)) if m else None


def parse_date(text):
    """Return (iso_date_or_month, precision) from bullet text."""
    m = re.search(r"(~)?(\d{4}-\d{2}-\d{2})", text)
    if m:
        return m.group(2), "approx" if m.group(1) else "exact"
    m = re.search(r"\b(\d{4})-(\d{2})\b", text)
    if m:
        return f"{m.group(1)}-{m.group(2)}", "month"
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{4})\b", text, re.I)
    if m:
        return f"{m.group(2)}-{MONTHS[m.group(1).lower()[:3]]:02d}", "month"
    return "", "undated"


def read_grid(path):
    """Read the Marketing_Activity sheet into {(brand, section, year): cell dict}."""
    wb = load_workbook(path)
    if "Marketing_Activity" not in wb.sheetnames:
        sys.exit(f"ERROR: {path} has no 'Marketing_Activity' sheet")
    ws = wb["Marketing_Activity"]
    header = [c.value for c in ws[1]]
    col_of = {b: header.index(b) + 1 for b in BRANDS if b in header}
    missing = [b for b in BRANDS if b not in col_of]
    if missing:
        sys.exit(f"ERROR: {path}: brand columns missing {missing}")
    grid, labels, section = {}, {}, None
    for r in range(2, ws.max_row + 1):
        a = ws.cell(row=r, column=1).value
        if a and str(a).strip().upper() == "LEGEND":
            break
        if a:
            section = str(a).strip()
        label = ws.cell(row=r, column=2).value
        year = parse_year(label)
        if section not in SECTIONS or year is None:
            continue
        labels[year] = str(label)
        for b, c in col_of.items():
            cell = ws.cell(row=r, column=c)
            value = str(cell.value or "")
            bullets = [ln.strip()[1:].strip() for ln in value.split("\n") if ln.strip().startswith("•")]
            unc = re.search(r"Uncertainty:\s*(Low|Medium|High)", value)
            fill = cell.fill.fgColor.rgb if cell.fill and cell.fill.fill_type else None
            grid[(b, section, year)] = {
                "value": value, "bullets": bullets, "fixed": not bullets,
                "uncertainty": unc.group(1) if unc else None,
                "fill": fill[-6:] if isinstance(fill, str) else None,
            }
    return wb, grid, labels


def collection_date(wb, labels):
    """Previous collection date: end of the partial-year label, else latest Change_Log date."""
    cands = []
    for lab in labels.values():
        m = re.search(r"partial year.*?to (\d{4}-\d{2}-\d{2})", lab)
        if m:
            cands.append(m.group(1))
    if not cands and "Change_Log" in wb.sheetnames:
        for row in wb["Change_Log"].iter_rows(min_row=2, max_col=1, values_only=True):
            if row[0] and re.match(r"\d{4}-\d{2}-\d{2}", str(row[0])):
                cands.append(str(row[0])[:10])
    if not cands:
        for lab in labels.values():
            m = re.search(r"to (\d{4}-\d{2}-\d{2})\)", lab)
            if m:
                cands.append(m.group(1))
    return max(cands) if cands else None


# ------------------------------------------------------------- similarity ---

def tokens(text):
    raw = strip_refs(text)
    out = {}
    for m in re.finditer(r"[@#]?[A-Za-z0-9][A-Za-z0-9%.+'’-]*", raw):
        tok = m.group(0).strip(".'’-")
        low = tok.lower()
        if not low or low in STOP or len(low) < 2:
            continue
        distinctive = tok[0] in "@#" or tok[0].isupper() or any(ch.isdigit() for ch in tok)
        out[low] = max(out.get(low, 0), 2.0 if distinctive else 1.0)
    return out


def similarity(a, b):
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    inter = sum(min(ta[k], tb[k]) for k in ta.keys() & tb.keys())
    dice = 2 * inter / (sum(ta.values()) + sum(tb.values()))
    seq = SequenceMatcher(None, strip_refs(a).lower(), strip_refs(b).lower()).ratio()
    return round(max(dice, 0.7 * dice + 0.3 * seq), 3)


# ------------------------------------------------------------------ match ---

def load_new_items(new_path, match_path, new_grid):
    items_path = os.path.join(os.path.dirname(os.path.abspath(match_path)), "items.json")
    if os.path.exists(items_path):
        with open(items_path, encoding="utf-8") as f:
            items = json.load(f)
        return [{
            "key": it["key"], "brand": it["brand"], "section": it["section"], "year": int(it["year"]),
            "date": it.get("date", ""), "date_precision": it.get("date_precision") or ("exact" if it.get("date") else "undated"),
            "text": it["text"], "xref": bool(it.get("xref")),
        } for it in items], "items.json"
    out = []
    for (b, s, y), cell in sorted(new_grid.items(), key=lambda kv: (BRANDS.index(kv[0][0]), SECTIONS.index(kv[0][1]), kv[0][2])):
        for i, bullet in enumerate(cell["bullets"], 1):
            d, p = parse_date(bullet)
            out.append({"key": f"{b}|{s}|{y}|{i}", "brand": b, "section": s, "year": y,
                        "date": d, "date_precision": p, "text": strip_refs(bullet), "xref": is_xref(bullet)})
    return out, os.path.basename(new_path)


def date_status(item, prev_cd):
    d, p = item.get("date") or "", item.get("date_precision") or "undated"
    if not d or p == "undated":
        return "UNDATED"
    if len(d) == 7 or p == "month":
        if d[:7] == prev_cd[:7]:
            return "UNDATED"
        return "NEW" if d[:7] > prev_cd[:7] else "COVERAGE"
    return "NEW" if d[:10] > prev_cd else "COVERAGE"


def cmd_match(prev_path, new_path, match_path):
    prev_wb, prev_grid, prev_labels = read_grid(prev_path)
    new_wb, new_grid, new_labels = read_grid(new_path)
    prev_cd = collection_date(prev_wb, prev_labels)
    new_cd = collection_date(new_wb, new_labels)
    if not prev_cd:
        sys.exit("ERROR: could not find the previous collection date")
    prev_years = sorted(prev_labels)
    items, origin = load_new_items(new_path, match_path, new_grid)

    # previous bullets per cell
    prev_bullets = {}
    for key, cell in prev_grid.items():
        prev_bullets[key] = [{"text": strip_refs(b), "raw": b, "xref": is_xref(b), "used": False}
                            for b in cell["bullets"]]

    results = []
    by_cell = {}
    for it in items:
        by_cell.setdefault((it["brand"], it["section"], it["year"]), []).append(it)

    for cell_key, its in by_cell.items():
        cands = prev_bullets.get(cell_key, [])
        pairs = []
        for i, it in enumerate(its):
            if it["xref"]:
                continue
            for j, pb in enumerate(cands):
                if pb["xref"]:
                    continue
                pairs.append((similarity(it["text"], pb["text"]), i, j))
        pairs.sort(reverse=True)
        assigned, taken = {}, set()
        for score, i, j in pairs:
            if score < REVIEW_T or i in assigned or j in taken:
                continue
            assigned[i] = (score, j)
            taken.add(j)
        for i, it in enumerate(its):
            rec = {k: it[k] for k in ("key", "brand", "section", "year", "date", "date_precision", "text")}
            rec.update({"status": None, "score": None, "previous_text": None, "note": "", "decision": None})
            if it["xref"]:
                rec["status"] = "XREF"
            elif it["year"] not in prev_years:
                rec["status"] = "PERIOD_NOT_IN_PREVIOUS"
            elif i in assigned:
                score, j = assigned[i]
                cands[j]["used"] = True
                rec["score"] = score
                rec["previous_text"] = cands[j]["text"]
                rec["status"] = "MATCHED" if score >= MATCH_T else "REVIEW"
            else:
                rec["status"] = date_status(it, prev_cd)
            results.append(rec)

    # second pass: unmatched items vs unused previous bullets in other years (same brand+section)
    for rec in results:
        if rec["status"] not in ("NEW", "COVERAGE", "UNDATED"):
            continue
        best = (0.0, None, None)
        for (b, s, y), cands in prev_bullets.items():
            if b != rec["brand"] or s != rec["section"] or y == rec["year"]:
                continue
            for pb in cands:
                if pb["xref"] or pb["used"]:
                    continue
                sc = similarity(rec["text"], pb["text"])
                if sc > best[0]:
                    best = (sc, pb, y)
        if best[0] >= MATCH_T:
            best[1]["used"] = True
            rec.update({"status": "REVIEW", "score": best[0], "previous_text": best[1]["text"],
                        "note": f"matches a previous item recorded under {best[2]}"})

    not_refound = []
    for (b, s, y), cands in sorted(prev_bullets.items(), key=lambda kv: (BRANDS.index(kv[0][0]), SECTIONS.index(kv[0][1]), kv[0][2])):
        for pb in cands:
            if not pb["used"] and not pb["xref"]:
                not_refound.append({"brand": b, "section": s, "year": y, "previous_text": pb["text"]})

    order = {"REVIEW": 0, "UNDATED": 1, "NEW": 2, "COVERAGE": 3, "PERIOD_NOT_IN_PREVIOUS": 4, "MATCHED": 5, "XREF": 6}
    results.sort(key=lambda r: (order[r["status"]], BRANDS.index(r["brand"]), SECTIONS.index(r["section"]), r["year"]))
    out = {
        "previous_file": os.path.basename(prev_path),
        "new_file": os.path.basename(new_path),
        "new_items_from": origin,
        "previous_collection_date": prev_cd,
        "new_collection_date": new_cd,
        "previous_years": prev_years,
        "instructions": "Set 'decision' on every REVIEW item (matched | new | coverage) and every UNDATED item (new | coverage).",
        "items": results,
        "not_refound": not_refound,
    }
    os.makedirs(os.path.dirname(os.path.abspath(match_path)), exist_ok=True)
    with open(match_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"OK – previous collection date {prev_cd}; new items from {origin}")
    for st in order:
        if st in counts:
            print(f"  {st}: {counts[st]}")
    print(f"  NOT_REFOUND (previous): {len(not_refound)}")
    if counts.get("REVIEW") or counts.get("UNDATED"):
        print(f"Next: set 'decision' for REVIEW/UNDATED items in {match_path}, then run build.")


# ------------------------------------------------------------------ build ---

def final_status(rec):
    st, dec = rec["status"], (rec.get("decision") or "").strip().lower()
    if st == "REVIEW":
        return {"matched": "MATCHED", "new": "NEW", "coverage": "COVERAGE"}.get(dec)
    if st == "UNDATED":
        return {"new": "NEW", "coverage": "COVERAGE"}.get(dec)
    return st


def cmd_build(new_path, match_path, out_path):
    with open(match_path, encoding="utf-8") as f:
        m = json.load(f)
    undecided = [r for r in m["items"] if final_status(r) is None]
    if undecided:
        print(f"FAILED – {len(undecided)} item(s) need a decision in {match_path}:")
        for r in undecided:
            allowed = "matched | new | coverage" if r["status"] == "REVIEW" else "new | coverage"
            print(f" - {r['key']} ({r['status']}; {allowed}): {r['text'][:90]}")
        sys.exit(1)

    new_wb, new_grid, new_labels = read_grid(new_path)
    prev_years = set(m["previous_years"])
    years = sorted(new_labels)
    prev_cd = m["previous_collection_date"]

    # need previous grid emptiness: approximate from match.json (previous bullets seen)
    prev_has_items = set()
    for r in m["items"]:
        if r.get("previous_text"):
            prev_has_items.add((r["brand"], r["section"], r["year"]))
    for r in m["not_refound"]:
        prev_has_items.add((r["brand"], r["section"], r["year"]))

    new_items = {}
    for r in m["items"]:
        new_items.setdefault((r["brand"], r["section"], r["year"]), []).append(r)

    # map item text back to the rendered bullet (with [S##]) in the new file
    def rendered(r):
        cell = new_grid.get((r["brand"], r["section"], r["year"]))
        if not cell:
            return "• " + r["text"]
        best, best_sc = None, 0
        for b in cell["bullets"]:
            sc = similarity(r["text"], b)
            if sc > best_sc:
                best, best_sc = b, sc
        return "• " + (best if best and best_sc >= 0.6 else r["text"])

    wb = Workbook()
    ws = wb.active
    ws.title = "Comparison"
    headers = ["Section", "Period"] + BRANDS
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for col, w in zip("ABCDEFG", [24, 18, 52, 52, 52, 52, 52]):
        ws.column_dimensions[col].width = w

    green_font = InlineFont(rFont="Arial", sz=9, color="006100", b=True)
    plain_font = InlineFont(rFont="Arial", sz=9)
    row = 2
    n_new = 0
    for s in SECTIONS:
        first = row
        for y in years:
            ws.cell(row=row, column=1, value=s)
            pc = ws.cell(row=row, column=2, value=new_labels[y])
            pc.font = Font(name="Arial", size=9)
            pc.alignment = Alignment(vertical="top", wrap_text=True)
            pc.border = BORDER
            height = 30
            for bi, b in enumerate(BRANDS):
                cell = ws.cell(row=row, column=3 + bi)
                ncell = new_grid.get((b, s, y), {"value": "", "bullets": [], "fixed": True, "fill": None})
                if y not in prev_years:
                    cell.value = ncell["value"]
                    if ncell.get("fill"):
                        cell.fill = PatternFill("solid", fgColor=ncell["fill"])
                    cell.font = Font(name="Arial", size=9)
                else:
                    news = [r for r in new_items.get((b, s, y), []) if final_status(r) == "NEW"]
                    if news:
                        n_new += len(news)
                        rt = CellRichText()
                        for k, r in enumerate(news):
                            if k:
                                rt.append(TextBlock(plain_font, "\n"))
                            rt.append(TextBlock(green_font, "[NEW] "))
                            rt.append(TextBlock(plain_font, rendered(r)))
                        cell.value = rt
                        cell.fill = PatternFill("solid", fgColor=GREEN)
                    elif ncell["bullets"] or (b, s, y) in prev_has_items:
                        cell.value = "No change"
                        cell.font = Font(name="Arial", size=9, color="595959")
                    else:
                        cell.value = None
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = BORDER
                text = str(cell.value) if cell.value is not None else ""
                height = max(height, min(409, 12 * sum(max(1, len(l) // 62 + 1) for l in text.split("\n")) + 4))
            ws.row_dimensions[row].height = height
            row += 1
        if row - 1 > first:
            ws.merge_cells(start_row=first, start_column=1, end_row=row - 1, end_column=1)
        for r_ in range(first, row):
            ws.cell(row=r_, column=1).border = BORDER
        sc = ws.cell(row=first, column=1)
        sc.font = Font(name="Arial", bold=True, size=10)
        sc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    legend = [
        f"Comparison of {m['new_file']} (collected {m.get('new_collection_date') or 'n/a'}) with {m['previous_file']} (collected {prev_cd}).",
        "Green [NEW] bullet = activity not in the previous file and dated after the previous collection date (or judged new on review). [S##] refer to the 'Sources' sheet of this workbook (= new file).",
        "'No change' = the cell has items in either version, but no new activity. Blank = no items in either version.",
        "Years not in the previous file show the full new cell, with its original uncertainty colour.",
        "Coverage differences (items found now but dated before the previous collection) and previous items not re-found are listed in 'Coverage_Notes'; they are not flagged as new.",
    ]
    r_ = row + 2
    ws.cell(row=r_, column=1, value="LEGEND").font = Font(name="Arial", bold=True, size=11)
    for line in legend:
        r_ += 1
        c = ws.cell(row=r_, column=1, value=line)
        c.font = Font(name="Arial", size=10)
        c.alignment = Alignment(vertical="top", wrap_text=True)
        ws.merge_cells(start_row=r_, start_column=1, end_row=r_, end_column=7)
        ws.row_dimensions[r_].height = 26
    ws.freeze_panes = "C2"

    # Coverage_Notes
    cn = wb.create_sheet("Coverage_Notes")
    cols = ["Type", "Brand", "Section", "Year", "Item (new file)", "Item date", "Previous item", "Note"]
    for c, h in enumerate(cols, 1):
        cell = cn.cell(row=1, column=c, value=h)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
    rows = []
    for r in m["items"]:
        fs = final_status(r)
        if fs == "COVERAGE":
            typ = "Coverage difference (reviewed)" if r["status"] in ("REVIEW", "UNDATED") else "Coverage difference"
            rows.append((typ, r["brand"], r["section"], r["year"], r["text"], r.get("date") or "undated",
                         r.get("previous_text") or "", r.get("note") or f"Dated on or before {prev_cd}; not in previous file"))
        elif r["status"] == "REVIEW" and fs == "MATCHED" and r.get("note"):
            rows.append(("Matched across years", r["brand"], r["section"], r["year"], r["text"],
                         r.get("date") or "", r.get("previous_text") or "", r["note"]))
    for r in m["not_refound"]:
        rows.append(("Not re-found", r["brand"], r["section"], r["year"], "", "", r["previous_text"],
                     "In previous file; no matching item in new file"))
    for i, vals in enumerate(rows, 2):
        for c, v in enumerate(vals, 1):
            cell = cn.cell(row=i, column=c, value=v)
            cell.font = Font(name="Arial", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for col, w in zip("ABCDEFGH", [26, 14, 26, 7, 60, 12, 60, 40]):
        cn.column_dimensions[col].width = w
    cn.freeze_panes = "A2"
    if rows:
        cn.auto_filter.ref = f"A1:H{len(rows) + 1}"

    # Sources (copy from new file)
    if "Sources" in new_wb.sheetnames:
        src = new_wb["Sources"]
        dst = wb.create_sheet("Sources")
        for rr in src.iter_rows():
            for c in rr:
                d = dst.cell(row=c.row, column=c.column, value=c.value)
                if c.row == 1:
                    d.fill, d.font = HEADER_FILL, HEADER_FONT
                else:
                    d.font = Font(name="Arial", size=9)
                d.alignment = Alignment(vertical="top", wrap_text=True)
        for k, v in src.column_dimensions.items():
            dst.column_dimensions[k].width = v.width
        dst.freeze_panes = "A2"

    wb.save(out_path)

    # chat summary
    cov = sum(1 for r in m["items"] if final_status(r) == "COVERAGE")
    full_years = [y for y in years if y not in prev_years]
    print(f"OK – {out_path}")
    print(f"NEW since {prev_cd}: {n_new}")
    for r in m["items"]:
        if final_status(r) == "NEW" and r["year"] in prev_years:
            print(f"  - {r['brand']} – {r['section']} – {r['text'][:110]} ({r.get('date') or 'undated'})")
    if full_years:
        print(f"Years not in previous file (full cells): {full_years}")
    print(f"Coverage differences: {cov}; not re-found: {len(m['not_refound'])} (see Coverage_Notes)")


def main():
    if len(sys.argv) == 5 and sys.argv[1] == "match":
        cmd_match(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) == 5 and sys.argv[1] == "build":
        cmd_build(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
