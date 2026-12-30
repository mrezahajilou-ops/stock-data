"""30 Dec 2026: movers of Tue 29 Dec 2026 in fa, es, tr, ar, each written on its own (BIG CHANGE: no translation between
languages). One mover (NGL); MAAS, PLBL and IEP left out (see notes_1230.py). No earnings note this run. Farsi uses Latin
digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters; Arabic carries no buy/sell
words."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'NGL': '2026-12-29'}
PX = {'NGL': ('12.35', '17.29')}
MOVE = {}
MOVE['NGL'] = {
 'fa': ('واحدهای ان‌جی‌ال انرژی پارتنرز پس از واگذاری خط لوله‌ی گرند مسا 12.35٪ بالا رفت',
        'واحدهای ان‌جی‌ال انرژی پارتنرز سه‌شنبه 12.35٪ رشد کردند و به 17.29 دلار رسیدند. شرکت پیش از گشایش بازار اعلام کرد سهم حدود 34 درصدی خود در خط لوله‌ی نفت خام گرند مسا را، که 550 مایل از کلرادو تا کاشینگ در اوکلاهما امتداد دارد، به خریداری راهبردی که نامش را نگفت واگذار می‌کند. این یکی از چهار معامله‌ای است که روی هم حدود 500 میلیون دلار به شرکت می‌رساند و تقریباً کل بخش لجستیک نفت خام را از آن جدا می‌کند. شرکت با این پول حدود 60 درصد از واحدهای ممتاز سری دی را بازمی‌خرد، بدهی خط اعتباری‌اش را به‌طور چشمگیر کم می‌کند و از این پس فقط روی خدمات آب تمرکز می‌کند.'),
 'es': ('NGL Energy Partners sube un 12,35% tras vender su participación en el oleoducto Grand Mesa y dejar el crudo',
        'Las unidades de NGL Energy Partners avanzaron un 12,35% el martes, hasta 17,29 dólares. Antes de la apertura, la sociedad anunció un acuerdo definitivo para traspasar a un comprador estratégico, cuyo nombre no reveló, cerca del 34% del oleoducto de crudo Grand Mesa, de 550 millas entre Colorado y Cushing (Oklahoma). Junto con otras tres operaciones, que incluyen dos terminales en la costa del golfo de México, ingresará unos 500 millones de dólares y abandonará casi por completo la logística de crudo para quedarse solo con el negocio del agua. Con ese dinero recomprará alrededor del 60% de sus participaciones preferentes de clase D y recortará de forma sustancial su deuda bancaria.'),
 'tr': ('NGL Energy Partners, Grand Mesa boru hattındaki payını satma anlaşmasıyla %12,35 yükseldi',
        'NGL Energy Partners birimleri salı günü %12,35 değer kazanarak 17,29 dolara çıktı. Şirket, borsa açılmadan önce Colorado’dan Oklahoma’daki Cushing’e uzanan 550 millik Grand Mesa ham petrol boru hattındaki yaklaşık %34’lük payını, adını açıklamadığı stratejik bir alıcıya devretmek için kesin anlaşma imzaladığını duyurdu. Meksika Körfezi kıyısındaki iki terminali de kapsayan üç ayrı işlemle birlikte toplam gelir yaklaşık 500 milyon dolara ulaşacak ve şirket ham petrol lojistiğinden neredeyse tamamen çekilip yalnızca su hizmetlerine odaklanacak. Elde edilen parayla D sınıfı imtiyazlı birimlerin yaklaşık %60’ı geri alınacak, banka kredisi borcu da büyük ölçüde azaltılacak.'),
 'ar': ('وحدات إن جي إل إنرجي بارتنرز ترتفع 12.35% بعد التنازل عن حصتها في خط أنابيب غراند ميسا',
        'صعدت وحدات إن جي إل إنرجي بارتنرز بنسبة 12.35% إلى 17.29 دولار يوم الثلاثاء، بعد أن أعلنت الشراكة قبل افتتاح السوق اتفاقا نهائيا تتنازل بموجبه لجهة استراتيجية لم تسمها عن حصة تقارب 34% في خط أنابيب غراند ميسا للنفط الخام، الممتد 550 ميلا من ولاية كولورادو إلى كاشينغ في أوكلاهوما. ومع ثلاث صفقات أخرى تشمل محطتين على ساحل خليج المكسيك، تجمع الشراكة نحو 500 مليون دولار وتخرج تقريبا بالكامل من أعمال نقل النفط الخام لتتفرغ لخدمات المياه في حقول النفط والغاز. وقالت إنها ستوجه الحصيلة إلى استرداد نحو 60% من وحداتها الممتازة من الفئة د وإلى خفض كبير لديونها المصرفية.'),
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
