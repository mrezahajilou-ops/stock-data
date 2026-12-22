"""22 Dec 2026: movers of Mon 21 Dec 2026 in fa, es, tr, ar, each written on its own (BIG CHANGE: no translation between
languages). Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters;
Arabic carries no buy/sell words."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'VKTX': '2026-12-21', 'ASTS': '2026-12-21', 'RIVN': '2026-12-21', 'ONDS': '2026-12-21'}
PX = {'VKTX': ('27.72', '28.03'), 'ASTS': ('16.75', '32.83'), 'RIVN': ('10.26', '13.86'), 'ONDS': ('10.04', '5.15')}
MOVE = {}
MOVE['VKTX'] = {
 'fa': ('سهم وایکینگ تراپیوتیکس پس از قرارداد ابوی با رقیب چینی 27.72٪ سقوط کرد',
        'سهم وایکینگ تراپیوتیکس دوشنبه 27.72٪ افت کرد و به 28.03 دلار رسید. ابوی به‌جای خرید وایکینگ، حق یک داروی آزمایشی چاقی را از شرکت چینی رینوونت گرفت؛ 150 میلیون دلار نقد و تا 2.05 میلیارد دلار پرداخت مرحله‌ای. سهم وایکینگ اوایل دسامبر با گمانه‌ی خرید آن توسط ابوی بالا رفته بود و جمعه 38.78 دلار بسته شده بود.'),
 'es': ('Viking Therapeutics se hunde un 27,72% al optar AbbVie por un fármaco rival contra la obesidad',
        'El lunes Viking Therapeutics perdió un 27,72% y cerró en 28,03 dólares. AbbVie, a la que el mercado veía como posible compradora de Viking, licenció en cambio RAY1225, un tratamiento experimental de la china Guangdong Raynovent, con 150 millones de dólares al firmar y hasta 2.050 millones en hitos. Así se esfumó la prima especulativa acumulada en diciembre; el viernes la acción valía 38,78 dólares.'),
 'tr': ('AbbVie rakip obezite ilacını lisansladı, Viking Therapeutics %27,72 çöktü',
        'Pazartesi günü %27,72 değer kaybeden Viking Therapeutics 28,03 dolardan kapandı. Aralık başında AbbVie’nin şirketi satın alabileceği beklentisiyle yükselen hisse, AbbVie’nin Çinli Guangdong Raynovent’ten RAY1225 adlı deneysel obezite ilacının lisansını almasıyla bu primi kaybetti. Anlaşmada 150 milyon dolar peşin ve 2,05 milyar dolara kadar kilometre taşı ödemesi var. Hisse cuma 38,78 dolardı.'),
 'ar': ('سهم فايكنغ ثيرابيوتكس يهوي 27.72% بعد صفقة آبفي مع منافس صيني في أدوية السمنة',
        'هبط سهم فايكنغ ثيرابيوتكس 27.72% إلى 28.03 دولار يوم الاثنين، بعدما حصلت آبفي على حقوق دواء تجريبي للسمنة من شركة رينوفنت الصينية مقابل 150 مليون دولار عند التوقيع وما يصل إلى 2.05 مليار دولار عند تحقيق مراحل محددة. وكان السهم قد ارتفع في أوائل ديسمبر وسط تكهنات بأن آبفي تسعى للاستحواذ على فايكنغ، وأغلق يوم الجمعة عند 38.78 دولار.'),
}
MOVE['ASTS'] = {
 'fa': ('سهم ای‌اس‌تی اسپیس‌موبایل با انتخاب شدن به‌عنوان شریک ماهواره‌ای سه اپراتور بزرگ 16.75٪ جهید',
        'سهم ای‌اس‌تی اسپیس‌موبایل دوشنبه 16.75٪ بالا رفت و به 32.83 دلار رسید. شرکت مشترک ای‌تی‌اند‌تی، تی‌موبایل و وریزون که برای رفع نقاط کور پوشش موبایل در آمریکا ساخته شده، این شرکت را نخستین شریک ماهواره‌ای خود برای اتصال مستقیم به گوشی انتخاب کرد. این توافق هنوز اصولی است و قرارداد نهایی امضا نشده؛ آغاز خدمات برای سال 2027 هدف‌گذاری شده است.'),
 'es': ('AST SpaceMobile sube un 16,75% tras ser elegida socia satelital de AT&T, T-Mobile y Verizon',
        'La empresa conjunta que AT&T, T-Mobile y Verizon crearon para acabar con las zonas sin cobertura móvil en EE. UU. eligió a AST SpaceMobile como su primer socio estratégico de conexión directa satélite-teléfono, y la acción cerró el lunes en 32,83 dólares, un 16,75% más. Se trata de un acuerdo de principio, no exclusivo y aún sin contratos definitivos; el servicio comercial se prevé para 2027.'),
 'tr': ('AT&T, T-Mobile ve Verizon ortaklığı uydu ortağı olarak seçti, AST SpaceMobile %16,75 yükseldi',
        'AST SpaceMobile hissesi pazartesi %16,75 artışla 32,83 dolara çıktı. AT&T, T-Mobile ve Verizon’un ABD’deki kapsama boşluklarını kapatmak için kurduğu ortak girişim, şirketi doğrudan cihaza uydu bağlantısında ilk stratejik ortağı olarak seçti. Anlaşma şimdilik ilke düzeyinde ve münhasır değil; ticari hizmetin 2027’de başlaması hedefleniyor.'),
 'ar': ('سهم إيه إس تي سبيس موبايل يقفز 16.75% بعد اختياره أول شريك فضائي لمشروع كبرى شركات الاتصالات الأمريكية',
        'ارتفع سهم إيه إس تي سبيس موبايل 16.75% إلى 32.83 دولار يوم الاثنين، بعدما اختار المشروع الذي أسسته إيه تي آند تي وتي موبايل وفيرايزون للقضاء على المناطق المحرومة من التغطية في الولايات المتحدة الشركة أول شريك استراتيجي للاتصال المباشر من الأقمار الصناعية بالهواتف. والاتفاق مبدئي وغير حصري ولم توقع عقوده النهائية بعد، ومن المستهدف إطلاق الخدمة التجارية في عام 2027.'),
}
MOVE['RIVN'] = {
 'fa': ('سهم ریویان با رشد سهام خودروسازان پس از پیش‌بینی گلدمن ساکس 10.26٪ بالا رفت',
        'سهم ریویان دوشنبه برای چهارمین روز پیاپی رشد کرد و با افزایش 10.26٪ به 13.86 دلار رسید. سهام خودروسازانی مثل جنرال موتورز و فورد هم پس از آن بالا رفتند که گلدمن ساکس رشد 20 درصدی سود عملیاتی صنعت خودرو در جهان را برای سال 2027 پیش‌بینی کرد. خود ریویان خبری منتشر نکرد و در گزارش گلدمن هم نامی از آن نبود.'),
 'es': ('Rivian avanza un 10,26% en una jornada alcista para los fabricantes de coches',
        'Rivian Automotive encadenó su cuarta subida seguida y cerró el lunes en 13,86 dólares, un 10,26% más. Todo el sector automotor subió después de que Goldman Sachs pronosticara un aumento del 20% en el beneficio operativo mundial de la industria en 2027; General Motors y Ford también ganaron. Rivian no publicó noticias propias y el informe no la mencionaba.'),
 'tr': ('Goldman Sachs’ın sektör görünümüyle otomobil hisseleri yükseldi, Rivian %10,26 arttı',
        'Rivian Automotive pazartesi üst üste dördüncü gün yükselerek %10,26 artışla 13,86 dolardan kapandı. Goldman Sachs’ın küresel otomotiv sektörünün faaliyet kârının 2027’de %20 artacağını öngörmesiyle General Motors ve Ford gibi üreticiler de yükseldi. Rivian’dan bir açıklama gelmedi; Goldman raporu da şirketi öne çıkarmıyordu.'),
 'ar': ('سهم ريفيان يرتفع 10.26% مع صعود أسهم السيارات بعد توقعات غولدمان ساكس',
        'صعد سهم ريفيان أوتوموتيف 10.26% إلى 13.86 دولار يوم الاثنين، في رابع ارتفاع متتال، مع صعود أسهم شركات السيارات مثل جنرال موتورز وفورد بعدما توقع غولدمان ساكس نمو الأرباح التشغيلية لصناعة السيارات في العالم بنسبة 20% في عام 2027. ولم تصدر ريفيان أي إعلان، ولم يذكرها تقرير غولدمان بالاسم.'),
}
MOVE['ONDS'] = {
 'fa': ('سهم اونداس با ادامه‌ی اثر قرارداد ضدپهپاد ارتش آمریکا 10.04٪ رشد کرد',
        'سهم اونداس دوشنبه 10.04٪ بالا رفت و به 5.15 دلار رسید و رشد هفته‌ی گذشته را ادامه داد. واحد دیزاین این شرکت 17 دسامبر قراردادی تا سقف 500 میلیون دلار برای سامانه‌های ضدپهپاد با ارتش آمریکا گرفت که تا دسامبر 2029 اعتبار دارد؛ این رقم سقف قرارداد است و درآمد قطعی نیست. سهم با وجود این رشد، در سال 2026 بیش از 45٪ پایین‌تر است.'),
 'es': ('Ondas gana un 10,04% y prolonga el rebote por su contrato antidrones con el Ejército',
        'La acción de Ondas cerró el lunes en 5,15 dólares tras subir un 10,04%, en una racha que empezó cuando su filial DZYNE Technologies obtuvo el 17 de diciembre un contrato antidrones del Ejército estadounidense de hasta 500 millones de dólares, vigente hasta diciembre de 2029. Esa cifra es un techo, no ingresos garantizados. Pese al rebote, la acción pierde más de un 45% en 2026.'),
 'tr': ('Ordunun karşı-dron sözleşmesi Ondas’ı taşımaya devam ediyor: hisse %10,04 yükseldi',
        'Ondas hissesi pazartesi %10,04 yükselerek 5,15 dolara çıktı. Yükseliş, bağlı şirketi DZYNE Technologies’in 17 Aralık’ta ABD Ordusu’ndan aldığı, Aralık 2029’a kadar geçerli ve 500 milyon dolara kadar değer taşıyan karşı-dron sözleşmesiyle başlamıştı; bu tutar bir tavan, garanti gelir değil. Hisse bu yükselişe rağmen 2026’da %45’ten fazla değer kaybetmiş durumda.'),
 'ar': ('سهم أونداس يرتفع 10.04% مواصلا صعوده بعد عقد الجيش الأمريكي لمكافحة المسيرات',
        'ارتفع سهم أونداس 10.04% إلى 5.15 دولار يوم الاثنين، مواصلا مكاسب بدأت بعدما فازت وحدتها ديزاين تكنولوجيز في السابع عشر من ديسمبر بعقد من الجيش الأمريكي لأنظمة مكافحة الطائرات المسيرة تصل قيمته إلى 500 مليون دولار ويمتد حتى ديسمبر 2029، وهذه القيمة حد أعلى وليست إيرادات مضمونة. ورغم الصعود لا يزال السهم منخفضا بأكثر من 45% منذ بداية 2026.'),
}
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
