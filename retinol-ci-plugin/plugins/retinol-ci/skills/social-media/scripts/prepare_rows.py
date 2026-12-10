"""Turn collected posts into workbook rows.

Usage:
    python3 prepare_rows.py DATA_DIR

Reads (written by Claude during collection, one JSON object per line):
    DATA_DIR/run.json                  {"start": "2025-01-01", "end": "2026-12-09", "collected": "2026-12-09", "ugc_target": 100}
    DATA_DIR/official_posts.jsonl      every English post found on the official accounts that mentions retinol
    DATA_DIR/ugc_candidates.jsonl      every UGC search result opened, in search-rank order
Fields of a post line (missing fields may be omitted):
    brand, platform, url, date (YYYY-MM-DD), format, author_name, handle, bio, account (official only: account as in accounts.json),
    caption (caption / title + description / post text), transcript (TikTok captions, if any),
    audio_lang (TikTok original-audio language code, or YouTube original audio track name),
    auto_caption_langs (list of YouTube auto-caption language codes),
    text_lang (X 'lang' field), image_text_non_english (true/false/null),
    platform_paid (true if the platform shows a paid-partnership label), likes, comments,
    rank (search rank, UGC only), query (search used, UGC only), unavailable (true if the post no longer opens)

Writes:
    DATA_DIR/rows.json      rows for build_workbook.py (official + screened UGC, capped at ugc_target per brand x platform)
    DATA_DIR/screen_log.json  {"dropped": [[platform, brand, reason, url], ...], "kept": {...}, "flagged": [...]}
"""
import json, re, sys, collections, datetime as dt, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classify import qualify, products, paid_label, is_english, topic, author, is_brand_handle, is_retinol_post, num

BRANDS = ['CeraVe', 'La Roche-Posay', 'Olay', 'RoC', 'The Ordinary']
PLATFORMS = ['TikTok', 'Instagram', 'YouTube', 'Facebook', 'X']


def load_jsonl(path):
    if not os.path.exists(path): return []
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if line: out.append(json.loads(line))
    return out


def language(p):
    """(ok, reason). English text, English speech, English on-image text."""
    if p.get('image_text_non_english'): return False, 'non-English on-image text'
    cap = p.get('caption') or ''
    al = (p.get('audio_lang') or '').strip()
    if al and not re.match(r'(?i)en|eng|english', al) and not re.search(r'(?i)english', al):
        return False, 'non-English audio'
    acl = [a for a in (p.get('auto_caption_langs') or []) if a]
    if p.get('platform') == 'YouTube' and not al and acl and not any(a.lower().startswith('en') for a in acl) and len(acl) <= 3:
        return False, 'non-English audio (auto-captions ' + ','.join(acl) + ')'
    if p.get('platform') == 'YouTube':
        title, _, desc = cap.partition(' || ')
        if not is_english(title) or (desc.strip() and not is_english(desc)): return False, 'non-English text'
        return True, ''
    if not is_english(cap): return False, 'non-English text'
    return True, ''


def official_author(p):
    """Official rows are always labelled with the official account they were collected from (collabs included)."""
    acc = p.get('account') or ('@' + (p.get('handle') or '').lstrip('@') if p.get('handle') else 'official account')
    return f"Brand: {p['brand']} ({acc})"


def main(D):
    run = json.load(open(os.path.join(D, 'run.json')))
    start, end = dt.date.fromisoformat(run['start']), dt.date.fromisoformat(run['end'])
    target = int(run.get('ugc_target', 100))
    rows, dropped, flagged = [], [], []

    def in_period(p):
        try: d = dt.date.fromisoformat(p['date'][:10])
        except Exception: return False
        return start <= d <= end

    # ---- official: every retinol post (English) -> row, Paid by definition
    seen = set()
    for p in load_jsonl(os.path.join(D, 'official_posts.jsonl')):
        if p['url'] in seen or not in_period(p): continue
        text = (p.get('caption') or '') + ' || ' + (p.get('transcript') or '')
        if not is_retinol_post(text): continue
        ok, why = language(p)
        if not ok: dropped.append([p['platform'], p['brand'], 'official: ' + why, p['url']]); continue
        P = products(p['brand'], text)
        rows.append(dict(b=p['brand'], d=p['date'][:10], p=p['platform'], f=p.get('format', ''),
                         a=official_author(p),
                         pay='Paid', prod='; '.join(P) if P else 'Not specified', topic=topic(text), url=p['url'], src='Official',
                         L=num(p.get('likes')), C=num(p.get('comments'))))
        seen.add(p['url'])

    # ---- UGC: screen candidates in rank order, keep up to target per brand x platform
    cands = load_jsonl(os.path.join(D, 'ugc_candidates.jsonl'))
    cands.sort(key=lambda p: (p['brand'], p['platform'], p.get('rank', 10 ** 6)))
    cnt = collections.Counter()
    for p in cands:
        key = (p['platform'], p['brand'])
        if p['url'] in seen: continue
        seen.add(p['url'])
        h = (p.get('handle') or '').lstrip('@')
        if p.get('unavailable'): dropped.append([*key, 'unavailable', p['url']]); continue
        if is_brand_handle(h): dropped.append([*key, 'brand account', p['url']]); continue
        if not in_period(p): dropped.append([*key, 'outside period', p['url']]); continue
        ok, why = language(p)
        if not ok: dropped.append([*key, why, p['url']]); continue
        text = (p.get('caption') or '') + ' || ' + (p.get('transcript') or '')
        P, reason = qualify(p['brand'], text, h, p.get('caption') or '')
        if not P: dropped.append([*key, reason, p['url']]); continue
        if cnt[key] >= target: continue
        if p.get('platform') == 'YouTube' and not p.get('audio_lang') and not p.get('auto_caption_langs'):
            flagged.append([*key, 'audio language not verified', p['url']])
        rows.append(dict(b=p['brand'], d=p['date'][:10], p=p['platform'], f=p.get('format', ''),
                         a=author(p.get('author_name'), h, p.get('bio')), pay=paid_label(text, bool(p.get('platform_paid'))),
                         prod='; '.join(P), topic=topic(text), url=p['url'], src='UGC', L=num(p.get('likes')), C=num(p.get('comments'))))
        cnt[key] += 1

    json.dump(rows, open(os.path.join(D, 'rows.json'), 'w'), indent=0, ensure_ascii=False)
    kept = {f'{p}|{b}': cnt[(p, b)] for p in PLATFORMS for b in BRANDS}
    json.dump({'dropped': dropped, 'kept': kept, 'flagged': flagged}, open(os.path.join(D, 'screen_log.json'), 'w'), indent=0, ensure_ascii=False)
    oc = collections.Counter((r['p'], r['b']) for r in rows if r['src'] == 'Official')
    print('platform'.ljust(10), 'official retinol posts / UGC kept (CeraVe, LRP, Olay, RoC, TO)')
    for p in PLATFORMS:
        print(p.ljust(10), [oc[(p, b)] for b in BRANDS], [cnt[(p, b)] for b in BRANDS])
    print('UGC dropped by reason:', dict(collections.Counter(d[2].split(' (')[0] for d in dropped)))
    short = [f'{p}/{b}: {cnt[(p, b)]}' for p in PLATFORMS for b in BRANDS if cnt[(p, b)] < target]
    if short: print('Below target (search more candidates or report the shortfall):', '; '.join(short))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data')
