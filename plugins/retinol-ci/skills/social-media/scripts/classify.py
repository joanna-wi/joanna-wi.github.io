"""Screening rules for retinol UGC and official posts (rules v6, 2026-12-09).

Import from the skill's scripts folder:
    from classify import qualify, products, paid_label, is_english, topic, author, is_brand_handle, is_retinol_post

qualify(brand, text, handle, caption) -> (product list, reason); an empty list means the post does not qualify.
"""
import re, unicodedata, html

def _t(t):
    t = (t or '').lower().replace('’', "'")
    return re.sub(r'\s+', ' ', t)

def products(B, text):
    """Return list of listed products (or line-level identifiable names) for brand B found in text."""
    t = _t(text)
    t = re.sub(r'retinal|retinaldehyde|granactive retinoid', ' XRETINALX ', t)  # never count retinal products
    P = []
    if B == 'CeraVe':
        if re.search(r'resurfacing ?retinol|retinol ?resurfacing|#ceraveresurfacing|resurfac\w* ?serum', t): P.append('CeraVe Resurfacing Retinol Serum')
        if re.search(r'renewing ?retinol ?serum|skin ?renewing ?retinol|#ceraveskinrenewingretinol', t): P.append('CeraVe Skin Renewing Retinol Serum')
        if re.search(r'renewing ?day ?cream|skin ?renewing ?day', t): P.append('CeraVe Skin Renewing Day Cream')
    elif B == 'La Roche-Posay':
        if re.search(r'retinol ?b3|b3 ?retinol|retinol ?b ?3\b|#retinolb3|pure ?retinol ?serum', t): P.append('Retinol B3 Pure Retinol Serum')
        t2 = re.sub(r'redermic ?(r ?)?(retinol ?)?(anti-?aging ?)?eye[\w ]{0,25}', ' XEYEX ', t)
        if re.search(r'redermic ?(r\b|\[r\]|retinol)', t2): P.append('Redermic R Retinol Cream')
    elif B == 'Olay':
        eye_prod = re.search(r'eye ?(cream|serum|gel)', t)
        t = re.sub(r'body ?(lotion|wash|cream|care)|wrinkle ?pen|eye ?cream', ' XOTHERX ', t)
        r24 = re.search(r'retinol ?24|retinol ?twenty[- ]?four|retinal ?24|regenerative ?24', t) or re.search(r'(olay|regenerist) ?(regenerist )?retinol ?(night )?(cream|moisturi)', t)
        if r24:
            mx = 'max' in t
            t2 = re.sub(r'eye ?(cream|serum|gel)', ' ', t)
            ser = re.search(r'serum', t2); moi = re.search(r'moisturi[sz]er|night ?cream|cream', t2)
            eye_only = (eye_prod or re.search(r'eye', t)) and not (ser or moi)
            if ser and mx: P.append('Retinol24 MAX Night Smoothing Serum')
            elif ser: P.append('Retinol24 Night Smoothing Serum')
            if moi and mx and 'Retinol24 MAX Night Smoothing Serum' not in P: P.append('Regenerist Retinol24 MAX Night Moisturizer')
            elif moi and not mx: P.append('Regenerist Retinol24 Night Moisturizer')
            if not P and not eye_only: P.append('Retinol24 (product not specified)')
        if re.search(r'retinol ?starter|starter ?lotion', t): P.append('Regenerist Retinol Starter Lotion')
    elif B == 'RoC':
        cx = re.search(r'retinol ?correxion|correxion', t)
        if re.search(r'night ?serum ?capsule|retinol ?capsule|serum ?capsule|line ?smoothing ?capsule|capsules', t) and (cx or 'roc' in t): P.append('Retinol Correxion Line Smoothing Night Serum Capsules')
        if re.search(r'deep ?wrinkle ?(retinol )?serum', t): P.append('Retinol Correxion Deep Wrinkle Serum')
        if re.search(r'deep ?wrinkle ?night ?(cream|moisturi)', t): P.append('Retinol Correxion Deep Wrinkle Night Cream')
        if re.search(r'rich ?cream', t) and cx: P.append('Retinol Correxion Deep Wrinkle Rich Cream')
        if re.search(r'deep ?wrinkle ?filler|wrinkle ?filler', t): P.append('Retinol Correxion Deep Wrinkle Filler')
        if (re.search(r'daily ?moisturi[sz]er|spf ?30', t) and cx) or re.search(r'deep ?wrinkle ?daily ?moisturi', t): P.append('Retinol Correxion Deep Wrinkle Daily Moisturizer SPF 30')
        if re.search(r'max ?(daily )?hydration', t): P.append('Retinol Correxion Line Smoothing Max Hydration Cream')
        if re.search(r'triple ?serum', t): P.append('Retinol Correxion Line Smoothing Triple Serum')
        if re.search(r'firming ?serum ?stick|serum ?stick|derm ?correxion ?firming|derm ?correxion (advanced )?(retinol )?(face |firming )?stick', t): P.append('Derm Correxion Firming Serum Stick')
        if re.search(r'fill ?(\+|and|&|plus)? ?treat', t): P.append('Derm Correxion Fill + Treat Serum')
        if re.search(r'contour ?cream|derm ?correxion ?contour', t): P.append('Derm Correxion Contour Cream')
        eye_only = re.search(r'eye', t) and not P
        if not P and cx and not eye_only: P.append('Retinol Correxion (product not specified)')
    elif B == 'The Ordinary':
        ctx = re.search(r'ordinary|squalane|deciem', t)
        if ctx:
            if re.search(r'retinol ?0?[.,]2 ?%?|0?[.,]2 ?% ?retinol', t): P.append('Retinol 0.2% in Squalane')
            if re.search(r'retinol ?0?[.,]3 ?%?|0?[.,]3 ?% ?(retinol|emulsion)|retinol ?(0?[.,]?3 ?% ?)?emulsion|(nought|naught|not|north|zero) ?point ?three|retinol ?03\b|emulsion ?retinol', t): P.append('Retinol 0.3% Emulsion')
            if re.search(r'retinol ?0?[.,]5 ?%?|0?[.,]5 ?% ?retinol', t): P.append('Retinol 0.5% in Squalane')
            if re.search(r'retinol ?1 ?%|\b1 ?% ?retinol|retinol ?1\b(?![.,]\d)|retinol ?one ?percent|one ?percent ?retinol', t): P.append('Retinol 1% in Squalane')
            if not P and re.search(r'retinol ?(serum )?in ?squalane', t): P.append('Retinol in Squalane (strength not specified)')
    return P

NEG = r"\b(?:not|no|isn't|isnt|wasn't|wasnt|never|non|n't|nothing|zero|without)\b"
PAID = [r'#ad\b', r'#ads\b', r'#sponsored\b', r'#sponsor\b', r'#sponsorship\b', r'#spon\b', r'#sp\b', r'paid ?partnership', r'paid ?partner\b',
        r'#\w+partner\b', r'#partner\b', r'\bpartner(ed|ing) with\b', r'in collaboration with', r'#adv\b', r'#advert\b', r'#werbung\b', r'#collab(oration)?\b', r'in ?partnership ?with', r'\bsponsored ?by\b', r'\bsponsored\b', r'#brandambassador\b', r'#\w*ambassador\b',
        r'\bad\b(?= *[|:\-–]| *$)', r'#paid\b', r'\bpaid ?(post|promotion|collab)']
GIFT = [r'#gifted', r'(for )?sending (this|these|it|me)', r'sent (this|these|it) over', r'free ?product', r'received (this|these|it) from', r'#htcx', r'\bpr ?gift', r'#hometesterclub', r'complimentary', r'\bgift(ed)? me\b', r'sent me (this|these|it)', r'\bgifted\b', r'pr ?package', r'#prpackage', r'#pr\b', r'sent ?(to )?me ?by', r'\bc/o\b', r'#giftedbybrand', r'#productgifted']
NEGTAG = r'#not(?:sponsored|an?ad|ad|paid|gifted|sponsor)\b|#nonsponsored|#unsponsored|\bunsponsored\b'

def _hits(pats, t):
    out = []
    for p in pats:
        for m in re.finditer(p, t):
            pre = t[max(0, m.start() - 30):m.start()]
            if re.search(NEG + r"[\w\s',]{0,25}$", pre):
                continue
            out.append(m.group(0))
    return out

def paid_label(text, platform_flag=False):
    t = _t(text)
    t = re.sub(NEGTAG, ' ', t)
    if platform_flag or _hits(PAID, t):
        return 'Paid'
    if _hits(GIFT, t):
        return 'Paid (gifted product)'
    return 'Organic'

def latin_en(t):
    letters = re.findall(r'[^\W\d_]', t or '')
    if not letters: return True
    lat = sum(1 for c in letters if c.isascii())
    if lat / len(letters) < 0.85: return False
    w = re.findall(r"[a-z']+", re.sub(r'#\w+|@\w+|https?://\S+', '', (t or '').lower()))
    if len(w) < 5: return True
    E = set("the and you your to for with is of this my it in on i a that are be we our skin what how so can if all not just have me its use using get but was".split())
    return sum(x in E for x in w) / len(w) >= 0.12


ALIAS = {
    'CeraVe': r'cera ?ve',
    'La Roche-Posay': r'la ?roche[ -]?posay|laroche ?posay|\blrp\b|la ?roche\b|larocheposay\w*',
    'Olay': r'\bolay\w*',
    'RoC': r'\broc\b|@roc\w*|rocskincare|roc ?skin ?care',
    'The Ordinary': r'the ?ordinary|theordinary\w*|\bdeciem\b|\bt\.?o\.?\b(?= retinol)',
}
OTHER_BRANDS = r"cera ?ve|la ?roche|olay|\broc\b|ordinary|neutrogena|paula'?s ?choice|medik8|differin|good ?molecules|cetaphil|eucerin|avene|av[eè]ne|kiehl|drunk ?elephant|murad|skinceuticals|inkey|beauty ?of ?joseon|geek ?& ?gorgeous|trader ?joe|urban ?skin|first ?aid|peter ?thomas|shani|bioderma|garnier|l'?oreal|retinal|tretinoin|adapalene|e\.?l\.?f|byoma|naturium|versed|dieux|bubble|cosrx|some ?by ?mi|axis-?y|isntree|pixi|kate ?somerville|sunday ?riley|olehenriksen|clinique|estee|shiseido|rodial|dermalogica|zo skin|obagi|revision|alastin|epicutis|kypris|rhode|glow ?recipe|tatcha|summer ?fridays|byrdie"
# non-retinol products of each brand (co-mention markers)
NONRET = {
    'La Roche-Posay': r'cicaplast|effaclar|anthelios|toleriane|lipikar|mela ?b3|melab3|hyalu|vitamin ?c|vit ?c|pure ?vitamin|uvmune|thermal ?water|eau thermale|micellar|\bb5\b|moisturi[sz]er|cleanser|face ?wash|sunscreen|spf|body ?wash|balm|eye ?cream|pore ?pads|tinted|urea|acne ?bundle|retinal',
    'CeraVe': r'moisturi[sz]ing ?cream|\bpm\b|\bam\b|moisturi[sz]er|cleanser|face ?wash|sunscreen|spf|healing ?ointment|ointment|lotion|sa ?cleanser|eye ?cream|vitamin ?c|body|foaming|hydrating',
    'Olay': r'body ?(lotion|wash|cream|care)|cleansing ?melt|micro-?sculpting|vitamin ?c|niacinamide|eye ?cream|super ?serum|retinal|regenerist ?(whip|micro)|collagen ?peptide|body ?wash|lotion|soap',
    'RoC': r'eye ?(cream|stick|serum)|under ?eye|multi ?correxion|peel ?pads|vitamin ?c|lip|hexyl|micellar',
    'The Ordinary': r'niacinamide|glycolic|hyaluronic|azelaic|alpha ?arbutin|caffeine|lactic|salicylic|aha|bha|peeling ?solution|squalane ?cleanser|moisturi[sz]ing ?factors|nmf|vitamin ?c|ascorbyl|multi-?peptide|buffet|marine|granactive|retinal|hair|serum ?foundation|glucoside',
}
NONLIST = {  # brand retinol products NOT on the Products list -> do not count as "<brand> retinol"
    'La Roche-Posay': r'eye|retinal|vitamin ?c\+?|multi-?dose|pro-?retinol|mela',
    'CeraVe': r'eye|super ?boost|body|lotion|cleanser',
    'Olay': r'eye|body|lotion|wash|melt|retinal|micro-?sculpt|wrinkle ?pen|face ?wash|cleanser',
    'RoC': r'eye|peel|pads|line ?smoothing ?eye|retinal',
    'The Ordinary': r'retinal|granactive|eye|\b2 ?% ?emulsion',
}
GROK = re.compile(r'^@?grok$', re.I)

def norm(text):
    t = html.unescape(text or '')
    t = unicodedata.normalize('NFKC', t)
    t = ''.join(c for c in unicodedata.normalize('NFKD', t) if not unicodedata.combining(c))
    return t

def brand_retinol(B, text):
    """Identifiable reference to the brand's own retinol (no SKU). Returns 'strong'|'weak'|None."""
    t = _t(norm(text))
    t = re.sub(r'https?://\S+', ' ', t)
    al = ALIAS[B]
    nl = NONLIST[B]
    # hashtag fusion e.g. #larocheposayretinol / #ceraveretinol / #olayretinol
    tag = {'La Roche-Posay': r'#(larocheposay|lrp)retinol', 'CeraVe': r'#ceraveretinol', 'Olay': r'#olayretinol', 'RoC': r'#rocretinol', 'The Ordinary': r'#(theordinary|ordinary)retinol'}[B]
    if re.search(tag, t): return 'strong'
    # strong: brand within <=3 words before "retinol" (not followed by a non-listed product noun), or "retinol (serum/cream) by/from brand"
    for m in re.finditer(r'(' + al + r')(?:\'s)?((?:\s+[\w\-+%.]+){0,3}?)\s+retinol\b', t):
        mid = m.group(2) or ''; tail = t[m.end():m.end() + 50]
        if re.search(OTHER_BRANDS, mid): continue
        if re.search(r',|\band\b|\+|/|\||\.', mid): continue
        if re.search(nl, mid + ' ' + tail): continue
        if re.search(NONRET[B], mid): continue
        return 'strong'
    if re.search(r'retinol(\s+[\w\-]+){0,2}\s+(by|from)\s+(' + al + ')', t): return 'strong'
    # weak: brand and retinol within 8 tokens, no other brand in between, and the post names no non-retinol product of the brand
    if re.search(NONRET[B], t): return None
    for m in re.finditer(al, t):
        win = t[m.end():m.end() + 70]
        r = re.search(r'retinol', win)
        if r and not re.search(OTHER_BRANDS, win[:r.start()]) and not re.search(nl, win[:r.start() + 30]):
            return 'weak'
        back = t[max(0, m.start() - 70):m.start()]
        r = [x for x in re.finditer(r'retinol', back)]
        if r and not re.search(OTHER_BRANDS, back[r[-1].end():]):
            return 'weak'
    return None

LOCAL = {'La Roche-Posay': (r'concentr\w* anti-?rides|anti-?rides ?(regenerant|resurfa)|serum ?retinol ?b3|retinol ?b3 ?serum|pure ?retinol.{0,60}(vitamin ?)?b3(?!.{0,40}mela)', 'Retinol B3 Pure Retinol Serum')}
def list_rule(B, t):
    # brand named as a retinol option in a list of retinol brands
    return bool(re.search(r'retinol', t) and re.search(r'(brands?|options?)\s+(like|such as|include|to try)|explore brands', t) and re.search(ALIAS[B], t))

def qualify(B, text, author_handle='', cap=None):
    """Return (products, reason). products non-empty => qualifies on the product rule."""
    if GROK.match((author_handle or '').strip().lstrip('@')): return [], 'grok'
    n = norm(text)
    P = products(B, n)
    if P: return P, 'listed'
    if B in LOCAL and re.search(LOCAL[B][0], _t(n)): return [LOCAL[B][1]], 'localised name'
    lvl = brand_retinol(B, n)
    if lvl and cap is not None and cap != text:
        c = _t(norm(cap))
        if not brand_retinol(B, cap) and re.search(NONRET[B], c):
            lvl = None   # brand retinol only in transcript, caption is about another product of the brand
    if lvl: return [f'{B} retinol (unspecified)'], 'brand retinol (' + lvl + ')'
    tt = _t(n)
    others = [m.group(0) for m in re.finditer(OTHER_BRANDS, re.sub(ALIAS[B], ' ', tt))]
    if re.search(ALIAS[B], tt) and not others and re.search(r'retinol (face )?(serum|cream)s?\b', tt) and not re.search(r'retinol (face )?(serum|cream)s?.{0,15}(eye|body)', tt):
        return [f'{B} retinol (unspecified)'], 'single-brand retinol product'
    if list_rule(B, _t(n)): return ['Not specified'], 'brand listed as retinol option'
    return [], 'no brand retinol'

AFF = r"amazon ?associate|\bamazon ?:|% off|list price|earn (a )?(small )?commission|affiliate|commissions? (from|on)|amzn\.to|link\.amazon|urlvue|amazon\.com/dp|tiktok ?shop|#tiktokshop|shop ?(here|now)\b"
BRANDPARTNER = r"paid ?partnership|#\w+partner\b|partner(ed|ing) with|in collaboration with|sponsored by|#sponsored|#brandambassador|#\w*ambassador"
def paid_label(text, platform_flag=False):
    t = _t(norm(text)); t = re.sub(NEGTAG, ' ', t)
    if platform_flag: return 'Paid'
    hits = _hits(PAID, t)
    if hits:
        # affiliate/deal posts: #ad / ad only with affiliate links, no brand-partnership wording -> Organic
        if re.search(AFF, t) and not _hits([BRANDPARTNER], t):
            return 'Organic'
        return 'Paid'
    if _hits(GIFT, t): return 'Paid (gifted product)'
    return 'Organic'

EN_SW = set("the and you your to for with is of this my it in on i a that are be we our skin what how so can if all not just have me its use using get but was at or from these they this it's i'm don't will one more like love best night day face".split())
FOREIGN_SW = set(("de la el los las que y en para con por una uno es muy piel pero como su sus del al lo mas más tu "      # es
                  "da do das dos não nao com um uma pele meu minha você voce é ao "                                    # pt
                  "le les des et du une pour avec sur est pas peau mon ma mes ce cette qui dans au aux vous "          # fr
                  "il di che per con una della pelle sono non mi ho è "                                                  # it
                  "der die das und ist mit für auf nicht ich haut ein eine zu "                                          # de
                  "het een voor met zijn huid niet "                                                                     # nl
                  "yang dan untuk dengan ini itu kulit tidak bisa ada "                                                  # id/ms
                  "ang ng mga sa na at ko mo ito para hindi "                                                            # tl
                  "och att är för med inte jag hud "                                                                     # sv
                  "og er til med ikke jeg hud").split())
def is_english(t):
    """English test for captions/titles: strips hashtags, mentions, URLs; non-Latin script or foreign function words => not English."""
    s = re.sub(r'#\S+|@\S+|https?://\S+', ' ', norm(t or ''))
    letters = re.findall(r'[^\W\d_]', s)
    if not letters: return True
    lat = sum(1 for c in letters if c.isascii())
    if lat / len(letters) < 0.85: return False
    w = re.findall(r"[a-zà-ÿ']+", s.lower())
    en = sum(x in EN_SW for x in w); fo = sum(x in FOREIGN_SW for x in w)
    if fo >= 3 and fo > en: return False
    return True


# ---------------------------------------------------------------- topics
TOP=[('giveaway/promotion',r'giveaway|sweepstake|% off|discount code|promo code|code [a-z0-9]+ for|black friday|prime day|on sale|link in bio to shop|cyber monday'),('before/after results',r'before and after|before & after|before/after|results|week update|weeks? (of|using)|day \d+|transformation'),('product review',r'review|honest|worth it|tried|testing|first impression'),('skincare routine',r'routine|night ?time|\bpm\b|\bam\b|grwm|get ready with me|step \d'),('how-to/tips',r'how to|tips|mistake|beginner|start(ing)? (a |using )?retinol|guide|layer|sandwich|apply|don.t use'),('dermatologist advice',r'dermatologist|\bderm\b|derm says|as a derm'),('comparison/dupe',r'\bdupe|\bvs\.?\b|versus|compar|better than|alternative|instead of'),('anti-ageing/wrinkles',r'wrinkle|fine line|anti.?ag|aging|ageing|crow.?s feet'),('acne/texture/pores',r'acne|texture|pores|breakout|blemish|scar'),('irritation/sensitive skin',r'sensitive|irritat|purg|retinol uglies|peel|flak|dryness'),('eye area',r'under.?eye|eye cream|dark circle'),('body care',r'body (lotion|wash|cream)|\bkp\b|keratosis'),('launch/new product',r'\bnew\b|launch|introducing|just dropped'),('favourites/haul',r'haul|favou?rite|holy grail|must.?have|top \d|empties'),('pregnancy/safety',r'pregnan|breastfeed|safe to use')]
def topic(t):
    t=t.lower(); T=[k for k,r in TOP if re.search(r,t)][:2]
    return '; '.join(T) or 'retinol mention'


# ---------------------------------------------------------------- authors
RET = re.compile(r'shop|store|pharm|mart\b|mart_|boutique|cosmetic|beautybar|beauty_bar|_bd$|\.pk$|\.lk$|\.ng$|\.ke$|\.gh$|\.co$|\.mv$|distribution|official\.|_official|wholesale|supply|deals|finds|\bgifts\b|gifts$|amazon|costco|product|hub|\.com|_com|\.iq|kenya|nepal|pakistan|egy|bazaar|outlet|emporium|essentials', re.I)
BRANDH = re.compile(r'^@?(cerave\w*|larocheposay\w*|olay\w*|rocskincare\w*|roc_?skincare\w*|theordinary\w*|the_ordinary\w*|deciem\w*)$', re.I)

def is_brand_handle(handle):
    """True for the brands' own accounts (official, regional or parent) - never UGC."""
    return bool(BRANDH.match(re.sub(r'\s', '', handle or '')))

def atype(name, handle, bio=''):
    s = ' '.join([name or '', handle or '', bio or ''])
    if re.search(r'dermatolog|\bMD\b|\bDO\b|FAAD|board.?certified|\bdr\.?\s|\bdr\.[a-z]|^dr[._]', s, re.I) and not re.search(r'PA-C|\bNP\b|DNP', s):
        return 'Dermatologist'
    if re.search(r'esthetician|aesthetician|skin therapist|facialist', s, re.I): return 'Esthetician'
    if re.search(r'\bRN\b|nurse|\bNP\b|DNP|PA-C|pharmacist|chemist', s, re.I): return 'Health/science professional'
    if RET.search(s): return 'Retailer/shop'
    return 'Creator'

def author(name, handle, bio=''):
    """'Type: Name (@handle)'. Check a dermatologist label against the profile: a doctor credential is required."""
    t = atype(name, handle, bio)
    if handle and name and name != handle: return f'{t}: {name} (@{handle})'
    if handle: return f'{t}: @{handle}'
    return f'{t}: {name}'

def is_retinol_post(text):
    """Official-account rule: 'retinol' appears (retinal/retinoid-only posts do not count)."""
    return bool(re.search(r'retinol', _t(norm(text))))

def num(x):
    """Parse '1.2K', '3,456', '2M' -> int; blanks -> 0."""
    if x in (None, ''): return 0
    s = str(x).replace(',', '').strip()
    m = re.match(r'([\d.]+)\s*([KkMm]?)', s)
    if not m: return 0
    v = float(m.group(1)) * {'k': 1e3, 'm': 1e6}.get(m.group(2).lower(), 1)
    return int(round(v))

if __name__ == '__main__':
    tests = [('The Ordinary', 'the ordinary retinal 0.2% emulsion', False), ('The Ordinary', 'The Ordinary retinol 1% in squalane', True),
             ('Olay', 'olay retinol24 max serum', True), ('Olay', 'olay retinol 24 eye cream', False), ('La Roche-Posay', 'La Roche-Posay retinol is my favourite', True),
             ('La Roche-Posay', 'CeraVe retinol then La Roche-Posay Cicaplast', False), ('RoC', 'roc retinol correxion deep wrinkle night cream', True)]
    ok = all(bool(qualify(b, s)[0]) == e for b, s, e in tests)
    ok &= paid_label('This is not sponsored, I love Olay Retinol24') == 'Organic' and paid_label('#ad #olaypartner') == 'Paid'
    ok &= paid_label('#ad As an Amazon Associate I earn commission amzn.to/x') == 'Organic' and paid_label('#gifted by @roc') == 'Paid (gifted product)'
    ok &= is_english('Olay retinol at night') and not is_english('Hola! Hoy te presento la reseña de este serum para la piel')
    print('self-test', 'passed' if ok else 'FAILED')
