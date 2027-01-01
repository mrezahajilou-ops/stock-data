"""1 Jan 2027: movers of Thu 31 Dec 2026 in Farsi only (Reza's 30 Dec yes to focus on sahamanaliz, stockanaliz and
raumritter: no new daily work for the es, tr and ar sites). Three movers (FCX, HBM, TGB), all tied to the US tariff on
refined copper imports (see notes_0101.py). No earnings note this run. Farsi is written on its own (BIG CHANGE), uses
Latin digits here and is converted to Persian digits on save, and carries no Latin letters."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'FCX': '2026-12-31', 'HBM': '2026-12-31', 'TGB': '2026-12-31'}
PX = {'FCX': ('12.53', '56.30'), 'HBM': ('13.05', '20.44'), 'TGB': ('24.18', '7.19')}
MOVE = {}
MOVE['FCX'] = {
 'fa': ('فری‌پورت مک‌موران با تعرفه‌ی 15 درصدی آمریکا بر واردات مس تصفیه‌شده 12.53٪ جهش کرد',
        'سهم فری‌پورت مک‌موران پنجشنبه، آخرین روز معاملاتی سال 2026، با 12.53٪ رشد به 56.30 دلار رسید. ترامپ چهارشنبه پس از بسته شدن بازار فرمانی امضا کرد که از 1 ژانویه‌ی 2027 بر واردات مس تصفیه‌شده تعرفه‌ی 15 درصدی می‌گذارد و آن را از 1 ژانویه‌ی 2028 به 30 درصد می‌رساند؛ سنگ معدن، کنسانتره و قراضه‌ی مس از آن معاف‌اند. فری‌پورت در آریزونا معدن‌های مس دارد و یکی از دو ذوب‌خانه‌ی فعال مس آمریکا هم متعلق به اوست، پس مسی که در خود آمریکا تولید می‌کند مشمول این عوارض نمی‌شود. این رشد حدود 9 میلیارد دلار به ارزش بازار شرکت اضافه کرد، ولی سهم سال را هنوز حدود 30 درصد پایین‌تر از رکورد 79.91 دلاری ماه اوت به پایان برد.'),
}
MOVE['HBM'] = {
 'fa': ('هادبی مینرالز در روز خیزش سهام مس 13.05٪ بالا رفت',
        'سهم هادبی مینرالز پنجشنبه 13.05٪ رشد کرد و به 20.44 دلار رسید. تعرفه‌ی تازه‌ی آمریکا بر واردات مس تصفیه‌شده که از اول ژانویه اجرا می‌شود، سهام معدن‌کاران مس را بالا برد، در حالی که شاخص اس‌اندپی 500 روز را با 0.90٪ افت بست. هادبی در پرو، مانیتوبا و بریتیش کلمبیا مس و طلا استخراج می‌کند و در آریزونا پروژه‌ی کاپر ورلد را با شریک ژاپنی‌اش میتسوبیشی می‌سازد که قرار است نیمه‌ی دوم 2029 به تولید برسد؛ این پروژه برای تولید کنسانتره طراحی شده و ساخت کارخانه‌ی کاتد در آن هنوز در حال بررسی است.'),
}
MOVE['TGB'] = {
 'fa': ('ترکور متالز با تعرفه‌ی تازه‌ی مس آمریکا 24.18٪ جهش کرد',
        'سهم ترکور متالز که پیش‌تر تاسکو ماینز نام داشت، پنجشنبه 24.18٪ بالا رفت و به 7.19 دلار رسید. معدن فلورانس این شرکت در آریزونا همین حالا کاتد مس می‌سازد، یعنی همان مس تصفیه‌شده‌ای که تعرفه‌ی تازه‌ی 15 درصدی آمریکا از 1 ژانویه‌ی 2027 در برابر واردات از آن حمایت می‌کند. فلورانس در سه‌ماهه‌ی سوم 7 میلیون پوند مس تولید کرد و شرکت انتظار دارد اوایل 2027 به ظرفیت کامل برسد؛ بخش بزرگ‌تر تولید هنوز از معدن جیبرالتار در بریتیش کلمبیا می‌آید که در همان سه‌ماهه 34 میلیون پوند مس داد.'),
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
