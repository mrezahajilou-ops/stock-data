"""31 Dec 2026: movers of Wed 30 Dec 2026 in Farsi only (Reza's 30 Dec yes to focus on sahamanaliz, stockanaliz and
raumritter: no new daily work for the es, tr and ar sites). Three movers (RBRK, BB, AVPT); RGC and SIM left out (see
notes_1231.py). No earnings note this run. Farsi is written on its own (BIG CHANGE), uses Latin digits here and is
converted to Persian digits on save, and carries no Latin letters."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'RBRK': '2026-12-30', 'BB': '2026-12-30', 'AVPT': '2026-12-30'}
PX = {'RBRK': ('10.17', '164.62'), 'BB': ('11.66', '14.46'), 'AVPT': ('13.49', '22.04')}
MOVE = {}
MOVE['RBRK'] = {
 'fa': ('سهم روبریک پس از سرقت کد مدل‌های جمنای گوگل با موج خرید سهام امنیت سایبری 10.17٪ بالا رفت',
        'سهم روبریک چهارشنبه 10.17٪ رشد کرد و به 164.62 دلار رسید که رکورد تازه‌ی این سهم است. گوگل یک روز قبل گفته بود هکری در تعطیلات کریسمس کد دو مدل هوش مصنوعی جمنای را دزدیده است، و سرمایه‌گذاران به شرکت‌هایی رو آوردند که از داده محافظت می‌کنند و سیستم‌ها را بعد از حمله بازمی‌گردانند. خود روبریک خبر تازه‌ای منتشر نکرد.'),
}
MOVE['BB'] = {
 'fa': ('بلک‌بری در روز رونق سهام امنیت سایبری 11.66٪ گران شد',
        'سهم بلک‌بری چهارشنبه 11.66٪ بالا رفت، به 14.46 دلار رسید و از سقف 52 هفته‌ی قبلی‌اش گذشت. پس از خبر سرقت کد دو مدل جمنای گوگل، خریداران سراغ سهام امنیت سایبری رفتند؛ نمایشگاه فناوری لاس‌وگاس در 6 تا 9 ژانویه هم پیش روست که بلک‌بری نرم‌افزار خودروی خود را آنجا نشان می‌دهد. درآمد این بخش در سه‌ماهه‌ی منتهی به نوامبر 35 درصد رشد کرد و به رکورد 92.7 میلیون دلار رسید.'),
}
MOVE['AVPT'] = {
 'fa': ('ای‌وی‌پوینت همراه با سهام امنیت داده 13.49٪ رشد کرد',
        'سهم ای‌وی‌پوینت چهارشنبه 13.49٪ بالا رفت و به 22.04 دلار رسید. این شرکت که نرم‌افزار مدیریت و حفاظت از داده و عامل‌های هوش مصنوعی می‌سازد خبر خاصی نداشت؛ سهمش همراه با روبریک، بلک‌بری و دیگر شرکت‌های امنیت سایبری بالا رفت، در روزی که شاخص اس‌اندپی ۵۰۰ پس از انتشار صورت‌جلسه‌ی فدرال رزرو 0.84٪ افت کرد.'),
}
EARN = {}


def _price_check():
    for t, (pct, close) in PX.items():
        for lang, (h, sm) in MOVE[t].items():
            txt = h + ' ' + sm
            assert pct in txt and close in txt, (t, lang, pct, close)
            assert pct in h, ('headline pct', t, lang)
    for t, by in MOVE.items():
        assert not re.search('[يك]', ''.join(by['fa'])), ('fa arabic letters', t)
        assert not re.search('[A-Za-z]', ''.join(by['fa'])), ('latin in fa', t)


if __name__ == '__main__':
    _price_check()
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['fa']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, by in MOVE.items():
            h, sm = by[lang]
            h, sm = fa_num(h), fa_num(sm)
            check(lang, h + sm)
            assert not re.search(r'[0-9]', h + sm), t
            doc.setdefault('move', {})[t] = {'d': DAYS[t], 'headline': h, 'summary': sm}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
