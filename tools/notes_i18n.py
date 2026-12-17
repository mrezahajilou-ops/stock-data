"""Earnings analyses and big-move explanations in fa/es/tr/ar: the translated headline and takeaway (summary for moves)
live in content/i18n_notes/<lang>.json as {"earn": {T: {d, headline, takeaway}}, "move": {T: {d, headline, summary}}};
this writes data/earnings_notes/<lang>/ and data/movers/<lang>/ in the same shape as the English files, keeping the
date, quarter, move size and source links from the English record. The full sections are optional per entry:
earn: results / mgmt / view / watch (lists of paragraphs); move: why / context. When present they are published, so
every language reaches the depth of the English analysis; without them the page shows the headline and takeaway."""
import glob, io, json, os, re
SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_WORD = {'fa': 'منبع', 'es': 'Fuente', 'tr': 'Kaynak', 'ar': 'المصدر', 'pt': 'Fonte', 'de': 'Quelle', 'fr': 'Source',
            'it': 'Fonte', 'ja': '出典', 'ko': '출처', 'id': 'Sumber', 'vi': 'Nguồn'}   # source titles are English: a local label instead


# The pt/de/fr/it/id/vi sites run numloc after the build: it reads every number in the page as US-formatted
# (1,234.5) and rewrites it into the local style, so native text (12,115 bilhões / 7.500 Kunden) would be turned
# into nonsense, and 3-decimal values are ambiguous either way. These analyses are already written in the local
# style, so a word joiner (U+2060, invisible) is put before each separator inside a number: numloc then sees no
# formatted number and leaves the text exactly as written.
NUMLOC_LANGS = {'pt', 'de', 'fr', 'it', 'id', 'vi'}
_SEP = re.compile(r'(\d)([.,])(?=\d)')


def _us(v):
    if isinstance(v, list):
        return [_us(x) for x in v]
    if not isinstance(v, str):
        return v
    return _SEP.sub('\\1\u2060\\2', v)


def _keep(fp, key, new, cap):
    """The entries already published for this company plus the new one, newest first (17 Dec 2026). The translations
    file keeps only the latest move and the latest report per company, so writing [new] alone replaced the older
    article: ORKA's 14 Dec move page left bolsacondor.com when its 16 Dec move was translated, and 44 older move pages
    in fa/es/tr/ar had gone the same way since November."""
    try:
        old = json.load(io.open(fp, encoding='utf-8')).get(key) or []
    except Exception:
        old = []
    same = lambda o: o.get('d') == new.get('d') or (key == 'notes' and o.get('q') == new.get('q'))
    return sorted([new] + [o for o in old if not same(o)], key=lambda z: z.get('d') or '', reverse=True)[:cap]


def build():
    for lang in SRC_WORD:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        if not os.path.exists(p):
            continue
        tr = json.load(io.open(p, encoding='utf-8'))
        od = os.path.join(SD, 'data', 'earnings_notes', lang); os.makedirs(od, exist_ok=True)
        idx = {}
        for t, x in (tr.get('earn') or {}).items():
            f = os.path.join(SD, 'content', 'earnings_en', t, x['d'] + '.json')
            if not os.path.exists(f):
                continue
            en = json.load(io.open(f, encoding='utf-8'))
            n = dict(t=t, d=en['d'], q=en.get('qk') or en['q'],   # sites match notes to their results article by the 'Mon/YYYY' key
                      headline=x['headline'], takeaway=x['takeaway'], src=en.get('src'))
            for k in ('results', 'mgmt', 'view', 'watch'):
                if x.get(k):
                    n[k] = x[k]
            if lang in NUMLOC_LANGS:
                for k in ('headline', 'takeaway', 'results', 'mgmt', 'view', 'watch'):
                    if n.get(k):
                        n[k] = _us(n[k])
            fp = os.path.join(od, t + '.json')
            keep = _keep(fp, 'notes', n, 8)   # read before the file is opened for writing (that truncates it)
            io.open(fp, 'w', encoding='utf-8').write(json.dumps({'t': t, 'notes': keep}, ensure_ascii=False))
            idx[t] = {'d': n['d'], 'q': n['q'], 'headline': n['headline']}
        io.open(os.path.join(od, 'index.json'), 'w', encoding='utf-8').write(json.dumps(idx, ensure_ascii=False))
        md = os.path.join(SD, 'data', 'movers', lang); os.makedirs(md, exist_ok=True)
        latest = {}
        for t, x in (tr.get('move') or {}).items():
            f = os.path.join(SD, 'content', 'movers_en', x['d'], t + '.json')
            if not os.path.exists(f):
                continue
            en = json.load(io.open(f, encoding='utf-8'))
            m = dict(t=t, d=en['d'], pct=en['pct'], close=en['close'], prev=en['prev'], kind=en['kind'],
                     headline=x['headline'], summary=x['summary'], why=x.get('why') or [], context=x.get('context') or [],
                     src=[{'title': '%s %d' % (SRC_WORD[lang], i + 1), 'url': z['url']} for i, z in enumerate(en.get('src') or [])])
            fp = os.path.join(md, t + '.json')
            keep = _keep(fp, 'moves', m, 12)
            io.open(fp, 'w', encoding='utf-8').write(json.dumps({'t': t, 'moves': keep}, ensure_ascii=False, separators=(',', ':')))
            latest[t] = {'d': m['d'], 'pct': m['pct'], 'headline': m['headline']}
        io.open(os.path.join(md, 'index.json'), 'w', encoding='utf-8').write(json.dumps({'latest': latest}, ensure_ascii=False, separators=(',', ':')))
        print(lang, 'notes', len(idx), 'moves', len(latest))


if __name__ == '__main__':
    build()
