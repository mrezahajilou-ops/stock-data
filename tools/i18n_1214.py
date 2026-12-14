"""14 Dec 2026: movers of Fri 11 Dec 2026 (GameStop on a filing to issue up to 600 million shares; Frontier, Alaska,
United and Allegiant as oil fell more than 6%; Shopify on JPMorgan's 2027 list; National Beverage after results; Sasol
on the oil fall) in fa, es, tr, ar. No earnings notes this run.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-11'
PX = {'GME': ('17.6', '20.80'), 'ULCC': ('13.9', '9.17'), 'ALK': ('11.5', '39.09'), 'UAL': ('10.8', '113.19'),
      'ALGT': ('10.6', '95.34'), 'SHOP': ('10.3', '161.28'), 'FIZZ': ('11.2', '35.19'), 'SSL': ('10.2', '10.59')}
MOVE = {}
MOVE['GME'] = {
 'fa': ('سهم گیم‌استاپ پس از اعلام احتمال انتشار تا 600 میلیون سهم جدید 17.6٪ سقوط کرد',
        'سهم گیم‌استاپ جمعه 17.6٪ افت کرد و به 20.80 دلار رسید. شرکت در گزارشی به کمیسیون بورس آمریکا اعلام کرد که در نظر دارد تا 600 میلیون سهم جدید منتشر کند؛ یعنی بیش از دو برابر تعداد سهام فعلی. بخشی از این پول می‌تواند صرف پیشنهاد تصاحب ای‌بی شود.'),
 'es': ('GameStop se hunde un 17,6% tras anunciar que podría emitir hasta 600 millones de acciones nuevas',
        'GameStop cayó un 17,6%, hasta 20,80 dólares, el viernes, después de comunicar en un documento regulatorio que estudia emitir hasta 600 millones de acciones nuevas, más del doble de las que tiene en circulación, en parte para financiar su propuesta de compra de eBay.'),
 'tr': ('GameStop, 600 milyona kadar yeni hisse ihraç edebileceğini açıklayınca %17,6 çöktü',
        'GameStop cuma günü %17,6 düşüşle 20,80 dolara geriledi. Şirket, düzenleyiciye sunduğu bildirimde 600 milyona kadar yeni A sınıfı hisse ihraç etmeyi değerlendirdiğini açıkladı; bu, mevcut hisse sayısının iki katından fazlası demek. Gelirin bir kısmı eBay’i satın alma teklifinin finansmanında kullanılabilir.'),
 'ar': ('سهم غيم ستوب يهوي 17.6% بعد إعلانها أنها قد تصدر ما يصل إلى 600 مليون سهم جديد',
        'هبط سهم غيم ستوب 17.6% إلى 20.80 دولار يوم الجمعة، بعد أن أعلنت الشركة في إفصاح رسمي أنها تدرس إصدار ما يصل إلى 600 مليون سهم جديد، أي أكثر من ضعف عدد أسهمها الحالية، لتمويل جزء من مقترح الاستحواذ على إيباي.'),
}
MOVE['ULCC'] = {
 'fa': ('سهم فرانتیر با سقوط بیش از 6 درصدی نفت 13.9٪ جهش کرد',
        'سهم فرانتیر گروپ جمعه 13.9٪ بالا رفت و به 9.17 دلار رسید. نفت خام پس از رأی مجلس نمایندگان آمریکا برای محدود کردن جنگ با ایران و تغییر دولت در اسرائیل بیش از 6٪ افت کرد و به پایین‌ترین سطح از ماه اوت رسید. سوخت از بزرگ‌ترین هزینه‌های شرکت‌های هواپیمایی است.'),
 'es': ('Frontier sube un 13,9% al caer el petróleo más de un 6% por la esperanza de un fin de la guerra con Irán',
        'Frontier Group subió un 13,9%, hasta 9,17 dólares, el viernes, en una jornada de fuertes alzas para las aerolíneas después de que el crudo cayera más de un 6%, a su nivel más bajo desde agosto, tras una votación en la Cámara de Representantes para frenar la guerra con Irán y un cambio de gobierno en Israel.'),
 'tr': ('Frontier, İran savaşının sona ereceği umuduyla petrol %6’dan fazla düşünce %13,9 yükseldi',
        'Frontier Group cuma günü %13,9 artışla 9,17 dolara çıktı. ABD Temsilciler Meclisi’nin İran savaşını sınırlama oylaması ve İsrail’deki hükümet değişikliğinin ardından ham petrol %6’dan fazla düşerek ağustostan bu yana en düşük seviyesine indi; havayolu hisseleri topluca yükseldi.'),
 'ar': ('سهم فرونتير يقفز 13.9% مع تراجع النفط أكثر من 6% على آمال انتهاء حرب إيران',
        'ارتفع سهم فرونتير غروب 13.9% إلى 9.17 دولار يوم الجمعة، مع صعود أسهم شركات الطيران بعد أن تراجع النفط الخام أكثر من 6% إلى أدنى مستوى منذ أغسطس، إثر تصويت مجلس النواب الأمريكي على الحد من الحرب مع إيران وتغيّر الحكومة في إسرائيل.'),
}
MOVE['ALK'] = {
 'fa': ('سهم آلاسکا ایر همراه دیگر هواپیمایی‌ها با افت نفت 11.5٪ بالا رفت',
        'سهم آلاسکا ایر گروپ جمعه 11.5٪ رشد کرد و به 39.09 دلار رسید. نفت خام به امید پایان جنگ ایران بیش از 6٪ افت کرد و به پایین‌ترین سطح از ماه اوت رسید و سهام شرکت‌های هواپیمایی یکجا بالا رفتند. شرکت در این روز خبر جداگانه‌ای منتشر نکرد.'),
 'es': ('Alaska Air sube un 11,5% junto a otras aerolíneas al caer el petróleo a su nivel más bajo desde agosto',
        'Alaska Air Group subió un 11,5%, hasta 39,09 dólares, el viernes, en un alza generalizada de las aerolíneas después de que el crudo cayera más de un 6%, a su nivel más bajo desde agosto, ante la esperanza de que termine la guerra con Irán.'),
 'tr': ('Alaska Air, petrol ağustostan bu yana en düşük seviyeye inince diğer havayollarıyla birlikte %11,5 yükseldi',
        'Alaska Air Group cuma günü %11,5 artışla 39,09 dolara çıktı. İran savaşının sona ereceği umuduyla ham petrol %6’dan fazla düşerek ağustostan bu yana en düşük seviyesine indi ve havayolu hisseleri topluca yükseldi.'),
 'ar': ('سهم ألاسكا إير يرتفع 11.5% مع شركات الطيران الأخرى بعد هبوط النفط إلى أدنى مستوى منذ أغسطس',
        'ارتفع سهم ألاسكا إير غروب 11.5% إلى 39.09 دولار يوم الجمعة، ضمن صعود واسع لأسهم الطيران بعد أن تراجع النفط الخام أكثر من 6% إلى أدنى مستوى منذ أغسطس على آمال انتهاء الحرب مع إيران.'),
}
MOVE['UAL'] = {
 'fa': ('سهم یونایتد ایرلاینز با افت بیش از 6 درصدی نفت 10.8٪ رشد کرد',
        'سهم یونایتد ایرلاینز جمعه 10.8٪ بالا رفت و به 113.19 دلار رسید. نفت خام پس از رأی مجلس نمایندگان آمریکا برای محدود کردن جنگ با ایران و جایگزینی نتانیاهو با گادی آیزنکوت در نخست‌وزیری اسرائیل بیش از 6٪ افت کرد و به پایین‌ترین سطح از ماه اوت رسید.'),
 'es': ('United Airlines sube un 10,8% al caer el crudo más de un 6% por los cambios en Oriente Medio',
        'United Airlines subió un 10,8%, hasta 113,19 dólares, el viernes, después de que el crudo cayera más de un 6%, a su nivel más bajo desde agosto, tras la votación de la Cámara de Representantes para frenar la guerra con Irán y la sustitución de Benjamin Netanyahu como primer ministro de Israel.'),
 'tr': ('United Airlines, Orta Doğu’daki gelişmelerle ham petrol %6’dan fazla düşünce %10,8 yükseldi',
        'United Airlines cuma günü %10,8 artışla 113,19 dolara çıktı. ABD Temsilciler Meclisi’nin İran savaşını sınırlama oylaması ve Benjamin Netanyahu’nun yerine Gadi Eisenkot’un İsrail başbakanı olmasının ardından ham petrol %6’dan fazla düşerek ağustostan bu yana en düşük seviyesine indi.'),
 'ar': ('سهم يونايتد إيرلاينز يرتفع 10.8% مع هبوط النفط أكثر من 6% بعد تطورات الشرق الأوسط',
        'ارتفع سهم يونايتد إيرلاينز 10.8% إلى 113.19 دولار يوم الجمعة، بعد أن تراجع النفط الخام أكثر من 6% إلى أدنى مستوى منذ أغسطس، إثر تصويت مجلس النواب الأمريكي على الحد من الحرب مع إيران وحلول غادي آيزنكوت محل بنيامين نتنياهو في رئاسة الحكومة الإسرائيلية.'),
}
MOVE['ALGT'] = {
 'fa': ('سهم الجیانت با رشد سهام هواپیمایی‌ها پس از افت تند نفت 10.6٪ بالا رفت',
        'سهم الجیانت تراول جمعه 10.6٪ رشد کرد و به 95.34 دلار رسید. نفت خام به امید پایان جنگ ایران بیش از 6٪ افت کرد و به پایین‌ترین سطح از ماه اوت رسید و سهام همهٔ شرکت‌های هواپیمایی بالا رفت. شرکت در این روز خبر جداگانه‌ای نداشت.'),
 'es': ('Allegiant sube un 10,6% con el resto de aerolíneas tras la fuerte caída del petróleo',
        'Allegiant Travel subió un 10,6%, hasta 95,34 dólares, el viernes, en un alza generalizada de las aerolíneas después de que el crudo cayera más de un 6%, a su nivel más bajo desde agosto, ante la esperanza de que termine la guerra con Irán.'),
 'tr': ('Allegiant, petroldeki sert düşüşle yükselen havayolu hisseleriyle birlikte %10,6 arttı',
        'Allegiant Travel cuma günü %10,6 artışla 95,34 dolara çıktı. İran savaşının sona ereceği umuduyla ham petrol %6’dan fazla düşerek ağustostan bu yana en düşük seviyesine indi ve havayolu hisseleri topluca yükseldi.'),
 'ar': ('سهم أليجيانت يرتفع 10.6% مع صعود أسهم الطيران بعد الهبوط الحاد للنفط',
        'ارتفع سهم أليجيانت ترافل 10.6% إلى 95.34 دولار يوم الجمعة، ضمن صعود واسع لأسهم الطيران بعد أن تراجع النفط الخام أكثر من 6% إلى أدنى مستوى منذ أغسطس على آمال انتهاء الحرب مع إيران.'),
}
MOVE['SHOP'] = {
 'fa': ('سهم شاپیفای پس از قرار گرفتن در فهرست ایده‌های برتر جی‌پی مورگان برای 2027، 10.3٪ جهش کرد',
        'سهم شاپیفای جمعه 10.3٪ بالا رفت و به 161.28 دلار رسید که از بزرگ‌ترین رشدهای شاخص نزدک 100 بود. جی‌پی مورگان این شرکت را در میان ایده‌های برتر اینترنتی 2027 نام برد و دستیار خرید هوشمند میوز متا، که پرداخت را از طریق شاپ‌پی انجام می‌دهد، در صدر برنامه‌های آیفون در اتحادیهٔ اروپا قرار گرفت.'),
 'es': ('Shopify sube un 10,3% después de que JPMorgan la incluya entre sus mejores ideas de internet para 2027',
        'Shopify subió un 10,3%, hasta 161,28 dólares, el viernes, una de las mayores subidas del Nasdaq-100, después de que JPMorgan la incluyera entre sus mejores ideas de internet para 2027 y de que Muse, el agente de compras de Meta que paga con Shop Pay, encabezara las descargas de iPhone en la Unión Europea.'),
 'tr': ('Shopify, JPMorgan’ın 2027 için en iyi internet fikirleri arasında saymasıyla %10,3 yükseldi',
        'Shopify cuma günü %10,3 artışla 161,28 dolara çıkarak Nasdaq-100’ün en çok yükselenleri arasında yer aldı. JPMorgan şirketi 2027 için en iyi internet fikirleri arasında saydı; ödemeleri Shop Pay ile tamamlayan Meta’nın Muse alışveriş asistanı ise Avrupa Birliği’nde iPhone uygulama listelerinin zirvesine çıktı.'),
 'ar': ('سهم شوبيفاي يقفز 10.3% بعد أن أدرجه جيه بي مورغان بين أبرز أفكاره في قطاع الإنترنت لعام 2027',
        'ارتفع سهم شوبيفاي 10.3% إلى 161.28 دولار يوم الجمعة، في واحد من أكبر المكاسب على مؤشر ناسداك 100، بعد أن أدرجه جيه بي مورغان بين أبرز أفكاره في قطاع الإنترنت لعام 2027، وبعد أن تصدّر مساعد التسوق الذكي ميوز من ميتا، الذي يُتمّ الطلبات عبر خدمة الدفع لدى شوبيفاي، قوائم تطبيقات آيفون في الاتحاد الأوروبي.'),
}
MOVE['FIZZ'] = {
 'fa': ('سهم نشنال بوریج با کاهش بیش از یک‌چهارم سود فصلی به‌خاطر آلومینیوم و تعرفه‌ها 11.2٪ افت کرد',
        'سهم نشنال بوریج، سازندهٔ نوشیدنی لاکروا، جمعه 11.2٪ افت کرد و به 35.19 دلار رسید. سود هر سهم فصل دوم از 0.49 به 0.36 دلار کاهش یافت، با اینکه فروش خالص 8٪ رشد کرد و به 311 میلیون دلار رسید. شرکت گفت گرانی آلومینیوم و تعرفه‌ها حاشیهٔ سود ناخالص را پایین آورده است.'),
 'es': ('National Beverage cae un 11,2% porque el aluminio y los aranceles recortan su beneficio trimestral en más de una cuarta parte',
        'National Beverage cayó un 11,2%, hasta 35,19 dólares, el viernes, después de que su beneficio por acción del segundo trimestre bajara a 0,36 dólares desde 0,49, aunque las ventas netas crecieron un 8%, hasta 311 millones de dólares, porque el mayor coste del aluminio y los aranceles redujeron su margen bruto.'),
 'tr': ('National Beverage, alüminyum ve gümrük vergileri çeyreklik kârını dörtte birden fazla düşürünce %11,2 geriledi',
        'National Beverage cuma günü %11,2 düşüşle 35,19 dolara geriledi. Net satışlar %8 artışla 311 milyon dolara çıksa da ikinci çeyrek hisse başına kârı 0,49 dolardan 0,36 dolara indi; şirket, alüminyum maliyetleri ve gümrük vergilerinin brüt marjı düşürdüğünü söyledi.'),
 'ar': ('سهم ناشيونال بيفريدج يتراجع 11.2% بعد أن قلّص الألمنيوم والرسوم الجمركية أرباحه الفصلية بأكثر من الربع',
        'تراجع سهم ناشيونال بيفريدج، صانعة مشروب لاكروا، 11.2% إلى 35.19 دولار يوم الجمعة، بعد أن انخفضت ربحية السهم في الربع الثاني إلى 0.36 دولار من 0.49 دولار، رغم نمو صافي المبيعات 8% إلى 311 مليون دولار، إذ ضغطت تكاليف الألمنيوم والرسوم الجمركية على هامش الربح الإجمالي.'),
}
MOVE['SSL'] = {
 'fa': ('سهم ساسول با سقوط بیش از 6 درصدی نفت خام 10.2٪ افت کرد',
        'سهم ساسول جمعه با شکاف قیمتی پایین باز شد و با افت 10.2٪ به 10.59 دلار رسید. نفت خام پس از رأی مجلس نمایندگان آمریکا برای محدود کردن جنگ با ایران و تغییر دولت در اسرائیل بیش از 6٪ افت کرد. سود این گروه سوخت و مواد شیمیایی آفریقای جنوبی به قیمت نفت وابسته است.'),
 'es': ('Sasol cae un 10,2% al desplomarse el crudo más de un 6% por la esperanza de un fin de la guerra con Irán',
        'Sasol cayó un 10,2%, hasta 10,59 dólares, el viernes, tras abrir con una fuerte bajada, después de que el crudo cayera más de un 6%, a su nivel más bajo desde agosto, por la votación de la Cámara de Representantes para frenar la guerra con Irán y el cambio de gobierno en Israel. Los beneficios del grupo sudafricano dependen del precio del petróleo.'),
 'tr': ('Sasol, İran savaşının sona ereceği umuduyla ham petrol %6’dan fazla düşünce %10,2 geriledi',
        'Sasol cuma günü sert düşüşle açıldı ve %10,2 kayıpla 10,59 dolara geriledi. ABD Temsilciler Meclisi’nin İran savaşını sınırlama oylaması ve İsrail’deki hükümet değişikliğinin ardından ham petrol %6’dan fazla düştü; Güney Afrikalı yakıt ve kimya grubunun kârı petrol fiyatına bağlı.'),
 'ar': ('سهم ساسول يتراجع 10.2% مع هبوط النفط الخام أكثر من 6% على آمال انتهاء حرب إيران',
        'تراجع سهم ساسول 10.2% إلى 10.59 دولار يوم الجمعة بعد افتتاح على هبوط حاد، إذ انخفض النفط الخام أكثر من 6% إلى أدنى مستوى منذ أغسطس إثر تصويت مجلس النواب الأمريكي على الحد من الحرب مع إيران وتغيّر الحكومة في إسرائيل. وترتبط أرباح مجموعة الوقود والكيماويات الجنوب أفريقية بسعر النفط.'),
}
EARN = {}

def _price_check():
    for t, (pct, close) in PX.items():
        for lang, (h, sm) in MOVE[t].items():
            txt = h + ' ' + sm
            p, c = (pct, close) if lang in ('fa', 'ar') else (pct.replace('.', ','), close.replace('.', ','))
            assert p in txt and c in txt, (t, lang, p, c)
            assert p in h, ('headline pct', t, lang)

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
            doc.setdefault('move', {})[t] = {'d': D, 'headline': h, 'summary': sm}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
