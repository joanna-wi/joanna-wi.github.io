#!/usr/bin/env python3
"""Build Retinol_Marketing_Activity.xlsx from three JSON files.

Usage:
    python3 build_workbook.py <run_dir> <output.xlsx>

Prints "OK" on success. Exits with code 1 and a list of errors if the input
is inconsistent (unknown or unused sources, empty cells, duplicates, etc.).

-------------------------------------------------------------------------------
<run_dir>/items.json  -- a list, ONE ITEM PER ACTIVITY (not per cell)
-------------------------------------------------------------------------------
[
  {
    "key": "olay-hcp-2026-aad",                 # unique
    "brand": "Olay",                            # one of BRANDS
    "section": "HCP / dermatologist channel",   # one of SECTIONS
    "year": 2026,                               # within start_year..end_year
    "date": "2026-03-27",                       # ISO; "2026-03" for month precision; "" if undated
    "date_precision": "exact",                  # exact | approx | month | undated
    "text": "AAD 2026 (Denver, 2026-03-27): Olay presented ... (retinol one of several products)",
    "sources": ["olay-aad-release", "olay-aad-trade"],   # keys from sources.json
    "flags": ["not a listed product"],          # optional; rendered as [FLAG: ...]
    "uncertainty": "Medium"                     # Low | Medium | High
  },
  {                                             # cross-reference item
    "key": "olay-camp-2025-xref-jar",
    "brand": "Olay", "section": "Campaigns", "year": 2025,
    "date": "2025-12", "date_precision": "month",
    "text": "Retinol24 new-jar roll-out (Dec 2025)",
    "sources": ["people-dec-2025"],
    "xref": {"section": "Earned media / PR"}    # rendered as ": see Earned media / PR"
  }
]
Cross-reference items need no "uncertainty" and do not set the cell colour.
At most 5 items per cell.

-------------------------------------------------------------------------------
<run_dir>/sources.json  -- a list, one row per source (order = S## numbering)
-------------------------------------------------------------------------------
[
  {
    "key": "olay-aad-release",
    "brand": "Olay",                            # or "All brands"
    "section": "HCP / dermatologist channel",   # or "All sections", or several joined by "; "
    "period": "2026",
    "source": "Press release: ...",             # title; search-log rows start "SEARCH LOG – ...",
                                                # the access-log row starts "ACCESS LOG – ..."
    "publisher": "P&G Beauty (PR Newswire)",
    "date": "2026-03-27",                       # publication or collection date
    "data_period": "2026-03-27",
    "url": "https://...",                       # "n/a" for search/access logs
    "tier": "Tier 2 (company press release)",   # or "Search log"
    "paywalled": "N",                           # Y/N
    "second_hand": "N",                         # Y/N
    "retinol_evidence": "Names Regenerist Retinol24 Night Moisturizer"
  }
]

-------------------------------------------------------------------------------
<run_dir>/config.json
-------------------------------------------------------------------------------
{
  "start_year": 2025,
  "end_year": 2026,
  "collection_date": "2026-12-02",
  "fixed": {
    "CeraVe|Campaigns|2025": {"value": "No activity found", "sources": ["cerave-log-2025"]},
    "RoC|Collaborations|2026": {"value": "Not assessed – access blocked", "sources": ["access-log"]}
  },
  "legend": [
    "Fill colours: green C6EFCE = Low uncertainty ...",
    "Source IDs: [S##] refer to rows in the 'Sources' sheet ... Access issues are logged in {access-log}."
  ],
  "legend_sources": ["access-log"],             # keys cited only in the legend
  "change_log_reason": "Initial collection"     # optional
}
A "fixed" value may use "source" (one key) instead of "sources".
Every cell (brand x section x year) needs either items or a fixed value, not both.
In legend lines, {key} placeholders are replaced by [S##].
"""

import json
import math
import os
import re
import sys
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

BRANDS = ["CeraVe", "La Roche-Posay", "Olay", "RoC", "The Ordinary"]
SECTIONS = [
    "Campaigns",
    "Influencer & creator partnerships",
    "Collaborations",
    "HCP / dermatologist channel",
    "Earned media / PR",
]
UNCERTAINTY = ["Low", "Medium", "High"]
FILLS = {"Low": "C6EFCE", "Medium": "FFE699", "High": "F8CBAD", "fixed": "D9D9D9"}
FIXED_VALUES = ["No activity found", "Not assessed – access blocked"]
PRECISIONS = ["exact", "approx", "month", "undated"]
SOURCE_FIELDS = [
    ("key", None), ("brand", "Brand"), ("section", "Section"), ("period", "Period"),
    ("source", "Source"), ("publisher", "Publisher"),
    ("date", "Publication or collection date"), ("data_period", "Data period covered"),
    ("url", "URL"), ("tier", "Tier"), ("paywalled", "Paywalled (Y/N)"),
    ("second_hand", "Second-hand (Y/N)"),
    ("retinol_evidence", "Retinol evidence (product or term named)"),
]
MAX_ITEMS_PER_CELL = 5

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
THIN = Side(style="thin", color="A6A6A6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def load(run_dir, name):
    path = os.path.join(run_dir, name)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"ERROR: missing {path}")
    except json.JSONDecodeError as e:
        sys.exit(f"ERROR: {path} is not valid JSON: {e}")


def source_ids(sources):
    width = max(2, len(str(len(sources))))
    return {s["key"]: f"S{i:0{width}d}" for i, s in enumerate(sources, 1)}


def period_label(year, collection_date):
    if year == collection_date.year:
        return f"{year} – partial year ({year}-01-01 to {collection_date.isoformat()})"
    return f"{year} ({year}-01-01 to {year}-12-31)"


def render_item(item, ids):
    text = item["text"].strip().rstrip(".") if item.get("xref") else item["text"].strip()
    if item.get("xref"):
        text = f"{text}: see {item['xref']['section']}"
    refs = " ".join(f"[{ids[k]}]" for k in item.get("sources", []))
    flags = " ".join(
        f if f.startswith("[FLAG") else f"[FLAG: {f}]" for f in item.get("flags", []) or []
    )
    return "• " + " ".join(p for p in (text, refs, flags) if p)


def sort_key(item):
    d = item.get("date") or "9999"
    return (1 if item.get("xref") else 0, d)


def est_height(text, chars_per_line, line_pt=12.0):
    lines = 0
    for line in str(text).split("\n"):
        lines += max(1, math.ceil(len(line) / chars_per_line))
    return max(15.0, lines * line_pt + 4)


def validate(items, sources, config):
    errors, warnings = [], []
    try:
        start, end = int(config["start_year"]), int(config["end_year"])
        cdate = date.fromisoformat(config["collection_date"])
    except (KeyError, ValueError) as e:
        return [f"config.json: start_year, end_year and collection_date (ISO) are required ({e})"], [], None
    if start > end:
        errors.append("config.json: start_year is after end_year")
    years = list(range(start, end + 1))

    src_keys = [s.get("key") for s in sources]
    for i, s in enumerate(sources):
        if not s.get("key"):
            errors.append(f"sources.json row {i + 1}: missing key")
    dup = {k for k in src_keys if src_keys.count(k) > 1}
    if dup:
        errors.append(f"sources.json: duplicate keys {sorted(dup)}")
    known = set(src_keys)
    used = set()

    item_keys = [it.get("key") for it in items]
    dup = {k for k in item_keys if item_keys.count(k) > 1}
    if dup:
        errors.append(f"items.json: duplicate keys {sorted(dup)}")

    cells = {}
    for it in items:
        k = it.get("key", "?")
        for field in ("key", "brand", "section", "year", "text", "sources"):
            if field not in it or it[field] in (None, ""):
                errors.append(f"item {k}: missing {field}")
        if it.get("brand") not in BRANDS:
            errors.append(f"item {k}: unknown brand {it.get('brand')!r}")
        if it.get("section") not in SECTIONS:
            errors.append(f"item {k}: unknown section {it.get('section')!r}")
        if it.get("year") not in years:
            errors.append(f"item {k}: year {it.get('year')!r} outside {start}-{end}")
        if it.get("date_precision", "undated") not in PRECISIONS:
            errors.append(f"item {k}: date_precision must be one of {PRECISIONS}")
        if not it.get("sources"):
            errors.append(f"item {k}: no sources")
        for s in it.get("sources", []):
            if s not in known:
                errors.append(f"item {k}: unknown source {s!r}")
            used.add(s)
        if it.get("xref"):
            if it["xref"].get("section") not in SECTIONS:
                errors.append(f"item {k}: xref section {it['xref'].get('section')!r} unknown")
            elif it["xref"]["section"] == it.get("section"):
                errors.append(f"item {k}: xref points to its own section")
        elif it.get("uncertainty") not in UNCERTAINTY:
            errors.append(f"item {k}: uncertainty must be Low, Medium or High")
        if re.search(r"\[S\d+\]", it.get("text", "")):
            errors.append(f"item {k}: text contains source IDs; use the sources field")
        if len(it.get("text", "").split()) > 60:
            warnings.append(f"item {k}: text has {len(it['text'].split())} words (target ≤ ~40)")
        cells.setdefault((it.get("brand"), it.get("section"), it.get("year")), []).append(it)

    fixed = {}
    for cell_key, spec in (config.get("fixed") or {}).items():
        parts = cell_key.split("|")
        if len(parts) != 3:
            errors.append(f"config fixed {cell_key!r}: use 'Brand|Section|Year'")
            continue
        b, s, y = parts[0], parts[1], int(parts[2]) if parts[2].isdigit() else parts[2]
        if b not in BRANDS or s not in SECTIONS or y not in years:
            errors.append(f"config fixed {cell_key!r}: unknown brand, section or year")
            continue
        value = spec.get("value")
        if value not in FIXED_VALUES:
            errors.append(f"config fixed {cell_key!r}: value must be one of {FIXED_VALUES}")
        srcs = spec.get("sources") or ([spec["source"]] if spec.get("source") else [])
        if not srcs:
            errors.append(f"config fixed {cell_key!r}: needs a search-log source")
        for sk in srcs:
            if sk not in known:
                errors.append(f"config fixed {cell_key!r}: unknown source {sk!r}")
            used.add(sk)
        fixed[(b, s, y)] = (value, srcs)

    legend_text = " ".join(config.get("legend") or [])
    for sk in re.findall(r"\{([^{}]+)\}", legend_text):
        if sk not in known:
            errors.append(f"legend: unknown source placeholder {{{sk}}}")
        used.add(sk)
    for sk in config.get("legend_sources") or []:
        if sk not in known:
            errors.append(f"legend_sources: unknown source {sk!r}")
        used.add(sk)
    if not config.get("legend"):
        errors.append("config.json: legend is empty")

    unused = [k for k in src_keys if k and k not in used]
    if unused:
        errors.append(f"unused sources: {unused}")

    for b in BRANDS:
        for s in SECTIONS:
            for y in years:
                has_items = bool(cells.get((b, s, y)))
                has_fixed = (b, s, y) in fixed
                if not has_items and not has_fixed:
                    errors.append(f"cell {b} | {s} | {y}: neither items nor a fixed value")
                if has_items and has_fixed:
                    errors.append(f"cell {b} | {s} | {y}: has both items and a fixed value")
                n = len(cells.get((b, s, y), []))
                if n > MAX_ITEMS_PER_CELL:
                    errors.append(f"cell {b} | {s} | {y}: {n} items (max {MAX_ITEMS_PER_CELL}); merge minor items")
                if has_items and all(i.get("xref") for i in cells[(b, s, y)]):
                    warnings.append(f"cell {b} | {s} | {y}: only cross-references; colour taken as grey")

    # cross-reference targets should hold a real item
    for (b, s, y), its in cells.items():
        for it in its:
            if it.get("xref"):
                target = cells.get((b, it["xref"].get("section"), y), [])
                if not any(not t.get("xref") for t in target):
                    warnings.append(f"item {it.get('key')}: xref target {b} | {it['xref'].get('section')} | {y} has no item")

    return errors, warnings, {"years": years, "cdate": cdate, "cells": cells, "fixed": fixed}


def build(items, sources, config, ctx, out_path):
    ids = source_ids(sources)
    years, cdate, cells, fixed = ctx["years"], ctx["cdate"], ctx["cells"], ctx["fixed"]
    reason = config.get("change_log_reason", "Collection")
    log = []

    wb = Workbook()
    ws = wb.active
    ws.title = "Marketing_Activity"
    headers = ["Section", "Period"] + BRANDS
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    widths = {"A": 24, "B": 18, "C": 52, "D": 52, "E": 52, "F": 52, "G": 52}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    row = 2
    for s in SECTIONS:
        first = row
        for y in years:
            ws.cell(row=row, column=1, value=s)
            pc = ws.cell(row=row, column=2, value=period_label(y, cdate))
            pc.font = Font(name="Arial", size=9)
            pc.alignment = Alignment(vertical="top", wrap_text=True)
            pc.border = BORDER
            max_h = 30.0
            for bi, b in enumerate(BRANDS):
                col = 3 + bi
                cell = ws.cell(row=row, column=col)
                if (b, s, y) in fixed:
                    value, srcs = fixed[(b, s, y)]
                    cell.value = value + " " + " ".join(f"[{ids[k]}]" for k in srcs)
                    fill = FILLS["fixed"]
                    desc = "fixed value"
                else:
                    its = sorted(cells[(b, s, y)], key=sort_key)
                    lines = [render_item(it, ids) for it in its]
                    levels = [UNCERTAINTY.index(it["uncertainty"]) for it in its if not it.get("xref")]
                    if levels:
                        level = UNCERTAINTY[max(levels)]
                        lines.append(f"Uncertainty: {level}")
                        fill = FILLS[level]
                        desc = f"bullets, uncertainty {level}"
                    else:
                        fill = FILLS["fixed"]
                        desc = "cross-references only"
                    cell.value = "\n".join(lines)
                cell.fill = PatternFill("solid", fgColor=fill)
                cell.font = Font(name="Arial", size=9)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = BORDER
                max_h = max(max_h, est_height(cell.value, 62))
                log.append((cdate.isoformat(), "Marketing_Activity", cell.coordinate,
                            f"Added {b} – {s} – {y}: {desc}", reason))
            ws.row_dimensions[row].height = min(max_h, 409)
            row += 1
        last = row - 1
        if last > first:
            ws.merge_cells(start_row=first, start_column=1, end_row=last, end_column=1)
        for r in range(first, last + 1):
            ws.cell(row=r, column=1).border = BORDER
        sc = ws.cell(row=first, column=1)
        sc.font = Font(name="Arial", bold=True, size=10)
        sc.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    legend_start = row + 2
    lc = ws.cell(row=legend_start, column=1, value="LEGEND")
    lc.font = Font(name="Arial", bold=True, size=11)
    ws.merge_cells(start_row=legend_start, start_column=1, end_row=legend_start, end_column=7)
    r = legend_start + 1
    for line in config["legend"]:
        text = re.sub(r"\{([^{}]+)\}", lambda m: f"[{ids[m.group(1)]}]", line)
        c = ws.cell(row=r, column=1, value=text)
        c.font = Font(name="Arial", size=10)
        c.alignment = Alignment(vertical="top", wrap_text=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
        ws.row_dimensions[r].height = est_height(text, 300, 13)
        r += 1
    log.append((cdate.isoformat(), "Marketing_Activity", f"A{legend_start}:G{r - 1}", "Added legend", reason))
    ws.freeze_panes = "C2"

    ss = wb.create_sheet("Sources")
    s_headers = ["ID"] + [h for _, h in SOURCE_FIELDS[1:]]
    for c, h in enumerate(s_headers, 1):
        cell = ss.cell(row=1, column=c, value=h)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for i, s in enumerate(sources, 2):
        vals = [ids[s["key"]]] + [s.get(f, "") for f, _ in SOURCE_FIELDS[1:]]
        for c, v in enumerate(vals, 1):
            cell = ss.cell(row=i, column=c, value=v)
            cell.font = Font(name="Arial", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
    for col, w in zip("ABCDEFGHIJKLM", [6, 14, 22, 9, 60, 30, 24, 22, 50, 24, 10, 10, 45]):
        ss.column_dimensions[col].width = w
    ss.freeze_panes = "A2"
    ss.auto_filter.ref = f"A1:M{len(sources) + 1}"
    n_logs = sum(1 for s in sources if str(s.get("source", "")).upper().startswith(("SEARCH LOG", "ACCESS LOG")))
    log.append((cdate.isoformat(), "Sources", f"A2:M{len(sources) + 1}",
                f"Added {len(sources)} source rows incl. {n_logs} search/access logs", "Citation requirement"))

    cl = wb.create_sheet("Change_Log")
    for c, h in enumerate(["Date", "Sheet", "Cell", "Change", "Reason"], 1):
        cell = cl.cell(row=1, column=c, value=h)
        cell.fill, cell.font, cell.border = HEADER_FILL, HEADER_FONT, BORDER
    log.insert(0, (cdate.isoformat(), "(workbook)", "—",
                   "Created Retinol_Marketing_Activity.xlsx with sheets Marketing_Activity, Sources, Change_Log",
                   reason))
    for i, entry in enumerate(log, 2):
        for c, v in enumerate(entry, 1):
            cell = cl.cell(row=i, column=c, value=v)
            cell.font = Font(name="Arial", size=9)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for col, w in zip("ABCDE", [12, 20, 12, 80, 45]):
        cl.column_dimensions[col].width = w
    cl.freeze_panes = "A2"

    wb.save(out_path)


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 build_workbook.py <run_dir> <output.xlsx>")
    run_dir, out_path = sys.argv[1], sys.argv[2]
    items = load(run_dir, "items.json")
    sources = load(run_dir, "sources.json")
    config = load(run_dir, "config.json")
    errors, warnings, ctx = validate(items, sources, config)
    for w in warnings:
        print("WARNING:", w)
    if errors:
        print(f"FAILED – {len(errors)} error(s):")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    build(items, sources, config, ctx, out_path)
    n_cells = len(BRANDS) * len(SECTIONS) * len(ctx["years"])
    print(f"OK – {out_path}: {len(items)} items, {len(sources)} sources, {n_cells} cells "
          f"({len(ctx['fixed'])} fixed)")


if __name__ == "__main__":
    main()
