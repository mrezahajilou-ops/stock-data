"""29 Dec 2026: movers of Mon 28 Dec 2026 in fa, es, tr, ar, each written on its own (BIG CHANGE: no translation between
languages). One mover (USAR); NLST and MAAS left out (see notes_1229.py). No earnings note this run. Farsi uses Latin digits
here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters; Arabic carries no buy/sell words."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'USAR': '2026-12-28'}
PX = {'USAR': ('13.13', '6.90')}
MOVE = {}
MOVE['USAR'] = {
 'fa': ('سهم یو‌اس‌ای رِر ارث پس از قانون‌شدن طرح محدودیت تراشه برای چین 13.13٪ بالا رفت',
        'سهم یو‌اس‌ای رِر ارث، تولیدکننده‌ی آمریکایی عناصر خاکی کمیاب، دوشنبه 13.13٪ رشد کرد و به 6.90 دلار رسید. ترامپ گفته بود طرحی را که دسترسی چین به تراشه‌های پیشرفته‌ی هوش مصنوعی آمریکا را محدود می‌کند امضا نمی‌کند، ولی اجازه می‌دهد بدون امضای او قانون شود. این خبر نگرانی از پاسخ چین با محدود کردن صادرات عناصر کمیاب و آهنربا را زنده کرد و سهام این گروه را بالا برد. خود شرکت خبر تازه‌ای منتشر نکرده بود.'),
 'es': ('USA Rare Earth se dispara un 13,13% con las tierras raras al alza tras dejar Trump pasar la ley de chips',
        'USA Rare Earth ganó un 13,13% el lunes y cerró en 6,90 dólares. Las productoras de tierras raras subieron en bloque después de que Trump anunciara que dejará que se convierta en ley, sin su firma, el proyecto que restringe el acceso de China a los chips avanzados de inteligencia artificial de Estados Unidos. El mercado volvió a temer que Pekín responda limitando sus exportaciones de tierras raras e imanes. La empresa no publicó ninguna novedad propia.'),
 'tr': ('USA Rare Earth %13,13 yükseldi; Trump’ın Çin çip kısıtlaması yasasına izin vermesi nadir toprak hisselerini taşıdı',
        'Nadir toprak elementi üreticisi USA Rare Earth hissesi pazartesi günü %13,13 artışla 6,90 dolara çıktı. Trump, Çin’in ABD’nin gelişmiş yapay zekâ çiplerine erişimini kısıtlayan tasarıyı imzalamayacağını, ancak imzası olmadan yasalaşmasına izin vereceğini söylemişti. Bu adım, Pekin’in nadir toprak ve mıknatıs ihracatını sınırlayarak karşılık verebileceği endişesini yeniden alevlendirdi ve sektör hisselerini yukarı itti. Şirketin kendisinden yeni bir açıklama gelmedi.'),
 'ar': ('سهم يو إس إيه رير إيرث يقفز 13.13% مع صعود أسهم المعادن النادرة بعد تمرير قانون قيود الرقائق على الصين',
        'ارتفع سهم يو إس إيه رير إيرث، المنتجة الأمريكية للمعادن الأرضية النادرة، بنسبة 13.13% إلى 6.90 دولار يوم الاثنين. وجاء الصعود بعد أن قال الرئيس ترامب إنه سيترك مشروع القانون الذي يقيّد وصول الصين إلى رقائق الذكاء الاصطناعي الأمريكية المتقدمة يصبح قانونا دون توقيعه، وهو ما أعاد المخاوف من رد صيني بتقييد صادرات المعادن النادرة والمغانط. ولم تصدر الشركة نفسها أي إعلان جديد.'),
}
EARN = {}
AR_BAN = re.compile(r'بيع|بائع|شراء|يشتري|تشتري|مشتري|المشتريات|مبيعات')


def _price_check():
    for t, (pct, close) in PX.items():
        for lang, (h, sm) in MOVE[t].items():
            txt = h + ' ' + sm
            p, c = (pct, close) if lang in ('fa', 'ar') else (pct.replace('.', ','), close.replace('.', ','))
            assert p in txt and c in txt, (t, lang, p, c)
            assert p in h, ('headline pct', t, lang)
    for t, by in MOVE.items():
        assert not AR_BAN.search(''.join(by['ar'])), ('ar buy/sell word', t)
        assert not re.search('[يك]', ''.join(by['fa'])), ('fa arabic letters', t)
        assert not re.search('[\u067e\u0686\u0698\u06af\u06a9\u06cc]', ''.join(by['ar'])), ('ar persian letters', t)
        assert not re.search('[A-Za-z]', ''.join(by['fa']) + ''.join(by['ar'])), ('latin in fa/ar', t)


if __name__ == '__main__':
    _price_check()
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['fa', 'es', 'tr', 'ar']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, by in MOVE.items():
            h, sm = by[lang]
            if lang == 'fa': h, sm = fa_num(h), fa_num(sm)
            check(lang, h + sm)
            doc.setdefault('move', {})[t] = {'d': DAYS[t], 'headline': h, 'summary': sm}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
