"""24 Dec 2026: movers of Wed 23 Dec 2026 in fa, es, tr, ar, each written on its own (BIG CHANGE: no translation between
languages). No earnings note this run (no company in our coverage reported on 22-23 Dec). Farsi uses Latin digits here and
is converted to Persian digits on save; Farsi and Arabic carry no Latin letters; Arabic carries no buy/sell words."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {t: '2026-12-23' for t in ('SA', 'ALM')}
PX = {'SA': ('14.54', '24.65'), 'ALM': ('10.30', '9.21')}
MOVE = {}
MOVE['SA'] = {
 'fa': ('سهم سیبریج گلد پس از تأیید دوباره‌ی آغاز پروژه‌ی کی‌اس‌ام در بریتیش کلمبیا 14.54٪ جهش کرد',
        'سهم سیبریج گلد چهارشنبه 14.54٪ بالا رفت و به 24.65 دلار رسید. اداره‌ی ارزیابی محیط‌زیستی استان بریتیش کلمبیای کانادا برای دومین بار اعلام کرد پروژه‌ی طلا و مس کی‌اس‌ام «به‌طور اساسی آغاز شده» است؛ این تصمیم مجوز محیط‌زیستی پروژه را برای تمام عمر معدن معتبر نگه می‌دارد. شرکت گفت این تصمیم اطمینان لازم را برای ادامه‌ی مذاکره با شریک احتمالی توسعه‌ی پروژه فراهم می‌کند.'),
 'es': ('Seabridge Gold sube un 14,54% después de que Columbia Británica vuelva a dar por iniciado su proyecto KSM',
        'Seabridge Gold subió un 14,54% el miércoles, hasta 24,65 dólares. La Oficina de Evaluación Ambiental de Columbia Británica volvió a considerar «sustancialmente iniciado» el proyecto de oro y cobre KSM, lo que mantiene vigente su certificado ambiental durante toda la vida de la mina. La compañía, que negocia una empresa conjunta para desarrollarlo, dijo que la decisión le da la certeza regulatoria que necesita para seguir con esas conversaciones.'),
 'tr': ('Seabridge Gold, KSM projesinin yeniden “büyük ölçüde başlamış” sayılmasıyla %14,54 yükseldi',
        'Seabridge Gold hissesi çarşamba günü %14,54 artışla 24,65 dolara çıktı. Kanada’nın British Columbia eyaletindeki Çevresel Değerlendirme Ofisi, şirketin altın-bakır projesi KSM’yi ikinci kez “büyük ölçüde başlamış” proje olarak tanıdı; bu karar projenin çevre izninin madenin ömrü boyunca geçerli kalmasını sağlıyor. Şirket, kararın ortak girişim görüşmelerini sürdürmek için gereken düzenleyici kesinliği verdiğini açıkladı.'),
 'ar': ('سهم سيبريدج غولد يقفز 14.54% بعد تأكيد جديد لبدء مشروع كيه إس إم في كولومبيا البريطانية',
        'ارتفع سهم سيبريدج غولد 14.54% إلى 24.65 دولار يوم الأربعاء، بعد أن صنّف مكتب التقييم البيئي في مقاطعة كولومبيا البريطانية الكندية مشروع كيه إس إم للذهب والنحاس للمرة الثانية مشروعا «بدأ فعليا»، وهو قرار يُبقي شهادة التقييم البيئي للمشروع سارية طوال عمر المنجم. وقالت الشركة إن القرار يمنحها اليقين التنظيمي اللازم لمواصلة محادثات الشراكة لتطوير المشروع.'),
}
MOVE['ALM'] = {
 'fa': ('سهم آلمونتی با رسیدن کارخانه‌ی تنگستن سانگدونگ به تولید پایدار 10.30٪ بالا رفت',
        'سهم آلمونتی ایندستریز چهارشنبه برای سومین روز پیاپی رشد کرد و با 10.30٪ افزایش به 9.21 دلار رسید. شرکت اعلام کرده بود کارخانه‌ی فرآوری معدن تنگستن سانگدونگ در کره‌ی جنوبی تا 18 دسامبر هفت روز پیاپی و شبانه‌روزی کار کرده و به مرحله‌ی تولید پایدار رسیده است. سانگدونگ از بزرگ‌ترین منابع تنگستن بیرون از چین است و آمریکا از سال 2027 استفاده از تنگستن چینی را در تأمین تجهیزات دفاعی ممنوع می‌کند.'),
 'es': ('Almonty Industries sube un 10,30% y encadena tres alzas al alcanzar Sangdong una operación estable',
        'Almonty Industries ganó un 10,30% el miércoles, hasta 9,21 dólares, su tercera subida consecutiva. La empresa informó de que la planta de procesamiento de su mina de tungsteno de Sangdong, en Corea del Sur, funcionó sin interrupción durante siete días seguidos hasta el 18 de diciembre y alcanzó una operación estable, con un concentrado de alrededor del 58% de trióxido de tungsteno frente a un objetivo del 60%.'),
 'tr': ('Almonty Industries %10,30 yükseldi; Sangdong tungsten tesisi istikrarlı üretime geçti',
        'Almonty Industries hissesi çarşamba günü üst üste üçüncü kez yükselerek %10,30 artışla 9,21 dolara çıktı. Şirket, Güney Kore’deki Sangdong tungsten madeninin işleme tesisinin 18 Aralık’a kadar yedi gün kesintisiz çalıştığını ve istikrarlı üretime ulaştığını açıklamıştı. ABD 2027’den itibaren savunma tedarikinde Çin menşeli tungsteni yasaklıyor; Sangdong ise Çin dışındaki en büyük tungsten yataklarından biri.'),
 'ar': ('سهم ألمونتي إندستريز يرتفع 10.30% مع بلوغ مصنع التنغستن في سانغدونغ التشغيل المستقر',
        'ارتفع سهم ألمونتي إندستريز 10.30% إلى 9.21 دولار يوم الأربعاء، في ثالث مكسب على التوالي، بعد أن أعلنت الشركة أن مصنع المعالجة في منجم سانغدونغ للتنغستن في كوريا الجنوبية عمل على مدار الساعة سبعة أيام متتالية حتى 18 ديسمبر وبلغ مرحلة التشغيل المستقر. ويُعد سانغدونغ من أكبر مكامن التنغستن خارج الصين، فيما تمنع الولايات المتحدة استخدام التنغستن الصيني في عقودها الدفاعية اعتبارا من 2027.'),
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
