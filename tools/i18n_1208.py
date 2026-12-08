"""8 Dec 2026: movers of 7 Dec 2026 (Tesla ends SpaceX merger talks; Brighthouse terminates the Aquarian merger;
Modexus on a Samsung takeover report; Sandisk in a chip selloff) in fa, es, tr, ar; earnings note SAIC in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-07'
MOVE = {}
MOVE['TSLA'] = {
 'fa': ('سهم تسلا 10.4٪ سقوط کرد؛ مذاکرات ادغام با اسپیس‌ایکس بر سر ارزش‌گذاری به نتیجه نرسید',
        'سهم تسلا دوشنبه 10.4٪ افت کرد و به 368.12 دلار رسید که بدترین روزش از تیر بود. تسلا پیش از شروع معاملات در گزارشی به کمیسیون بورس آمریکا اعلام کرد مذاکرات ادغام با اسپیس‌ایکس بدون توافق بر سر شرایط، از جمله ارزش‌گذاری، پایان یافته است. سهم در دو هفتهٔ قبل با شایعهٔ این معامله حدود 23٪ بالا رفته بود.'),
 'es': ('Tesla cae un 10,4% tras poner fin a las negociaciones de fusión con SpaceX por la valoración',
        'Tesla cayó un 10,4%, hasta 368,12 dólares, el lunes, su peor sesión desde julio, después de comunicar a la SEC antes de la apertura que las conversaciones de fusión con SpaceX terminaron sin acuerdo sobre las condiciones, incluida la valoración. La acción había subido cerca de un 23% en dos semanas por los rumores del acuerdo.'),
 'tr': ('Tesla, SpaceX ile birleşme görüşmelerini değerleme anlaşmazlığıyla bitirince %10,4 düştü',
        'Tesla pazartesi günü %10,4 düşüşle 368,12 dolara indi ve temmuzdan bu yana en kötü gününü yaşadı. Şirket açılıştan önce SEC’e yaptığı bildirimde SpaceX ile birleşme görüşmelerinin değerleme dahil şartlarda anlaşılamadan sona erdiğini açıkladı. Hisse, anlaşma haberleriyle iki haftada yaklaşık %23 yükselmişti.'),
 'ar': ('سهم تسلا يهوي 10.4% بعد إنهاء محادثات الاندماج مع سبيس إكس بسبب الخلاف على التقييم',
        'هبط سهم تسلا 10.4% إلى 368.12 دولار يوم الاثنين، في أسوأ جلسة له منذ يوليو، بعد أن أعلنت الشركة في إفصاح لهيئة الأوراق المالية الأمريكية قبل الافتتاح أن محادثات الاندماج مع سبيس إكس انتهت دون اتفاق على الشروط ومنها التقييم. وكان السهم قد ارتفع نحو 23% خلال أسبوعين مع أنباء الصفقة.'),
}
MOVE['BHF'] = {
 'fa': ('سهم برایت‌هاوس فایننشال 18.3٪ سقوط کرد؛ شرکت قرارداد ادغام 70 دلاری با آکواریان را فسخ کرد',
        'سهم برایت‌هاوس فایننشال دوشنبه 18.3٪ افت کرد و به 35.76 دلار رسید. این شرکت بیمهٔ عمر و مستمری اعلام کرد قرارداد ادغام با وابستهٔ آکواریان کپیتال را فسخ کرده است؛ قراردادی که آبان پارسال بر پایهٔ 70 دلار نقد برای هر سهم، حدود 4.1 میلیارد دلار، امضا شده بود و مجوزهای نهادهای ناظر بیمه تا مهلت 6 دسامبر صادر نشد.'),
 'es': ('Brighthouse Financial se hunde un 18,3% tras rescindir la fusión con Aquarian a 70 dólares por acción',
        'Brighthouse Financial cayó un 18,3%, hasta 35,76 dólares, el lunes después de rescindir el acuerdo de fusión con una filial de Aquarian Capital, que en noviembre de 2025 había pactado comprar la aseguradora por 70 dólares por acción en efectivo, unos 4.100 millones. Las aprobaciones regulatorias de seguros no llegaron antes de la fecha límite del 6 de diciembre.'),
 'tr': ('Brighthouse Financial, hisse başı 70 dolarlık Aquarian birleşmesini feshedince %18,3 düştü',
        'Brighthouse Financial pazartesi günü %18,3 düşüşle 35,76 dolara indi. Hayat ve emeklilik sigortacısı, Kasım 2025’te şirketi hisse başı 70 dolar nakitle, yaklaşık 4,1 milyar dolara almayı kabul eden Aquarian Capital iştirakiyle yaptığı birleşme anlaşmasını feshettiğini açıkladı; sigorta düzenleyicilerinin onayları 6 Aralık son tarihine yetişmemişti.'),
 'ar': ('سهم برايت هاوس فايننشال يهوي 18.3% بعد إنهاء اتفاق الاندماج مع أكواريان بسعر 70 دولاراً للسهم',
        'هبط سهم برايت هاوس فايننشال 18.3% إلى 35.76 دولار يوم الاثنين بعد أن أعلنت شركة تأمين الحياة والمعاشات إنهاء اتفاق الاندماج مع شركة تابعة لأكواريان كابيتال، الذي نص منذ نوفمبر 2025 على الاستحواذ عليها مقابل 70 دولاراً نقداً للسهم، أي نحو 4.1 مليار دولار، بعد أن انقضى الموعد النهائي في 6 ديسمبر دون موافقات الجهات الرقابية على التأمين.'),
}
MOVE['MOD'] = {
 'fa': ('سهم مادکسوس 32.6٪ جهش کرد؛ گزارش شد سامسونگ در حال نهایی کردن خرید 15 میلیارد دلاری آن است',
        'سهم مادکسوس سولوشنز، سازندهٔ سامانه‌های خنک‌کنندهٔ مراکز داده که پیش‌تر مادین نام داشت، دوشنبه 32.6٪ رشد کرد و به 189.06 دلار رسید. بلومبرگ جمعه شب گزارش داد سامسونگ الکترونیکس در حال نهایی کردن خرید این شرکت به ارزش حدود 15 میلیارد دلار است؛ رقمی نزدیک به دو برابر ارزش بازار آن در روز جمعه. هیچ‌یک از دو شرکت معامله را تأیید نکرده‌اند.'),
 'es': ('Modexus se dispara un 32,6% por un informe de que Samsung ultima su compra por 15.000 millones',
        'Modexus Solutions, fabricante de sistemas de refrigeración para centros de datos antes llamado Modine, subió un 32,6%, hasta 189,06 dólares, el lunes después de que Bloomberg informara el viernes por la noche de que Samsung Electronics ultima su compra por unos 15.000 millones de dólares, casi el doble de su valor bursátil del viernes. Ninguna de las dos ha confirmado el acuerdo.'),
 'tr': ('Modexus, Samsung’un 15 milyar dolarlık satın almayı tamamlamak üzere olduğu haberiyle %32,6 sıçradı',
        'Daha önce Modine adını taşıyan veri merkezi soğutma üreticisi Modexus Solutions pazartesi günü %32,6 artışla 189,06 dolara çıktı. Bloomberg cuma akşamı Samsung Electronics’in şirketi yaklaşık 15 milyar dolara, cuma günkü piyasa değerinin neredeyse iki katına satın alma işlemini sonuçlandırmak üzere olduğunu bildirdi. İki şirket de anlaşmayı doğrulamadı.'),
 'ar': ('سهم موديكسوس يقفز 32.6% بعد تقرير عن اقتراب سامسونغ من إتمام صفقة الاستحواذ عليها بنحو 15 مليار دولار',
        'قفز سهم موديكسوس سوليوشنز، صانعة أنظمة تبريد مراكز البيانات التي كانت تُعرف باسم مودين، 32.6% إلى 189.06 دولار يوم الاثنين بعد أن أفادت بلومبرغ مساء الجمعة بأن سامسونغ للإلكترونيات تضع اللمسات الأخيرة على صفقة للاستحواذ عليها بنحو 15 مليار دولار، أي قرابة ضعف قيمتها السوقية يوم الجمعة. ولم تؤكد أي من الشركتين الصفقة.'),
}
MOVE['SNDK'] = {
 'fa': ('سهم سن‌دیسک 11.4٪ افت کرد؛ سهام تراشه همراه با انویدیا در روز ضعیف فناوری فروخته شدند',
        'سهم سن‌دیسک دوشنبه 11.4٪ افت کرد و به 90.83 دلار رسید. سهام سازندگان تراشه پیشتاز افت بازار بودند، انویدیا حدود 5٪ و نزدک بیش از 1٪ پایین آمد. سن‌دیسک خبر تازه‌ای منتشر نکرده بود؛ سهم این سازندهٔ حافظهٔ فلش امسال همچنان رشد زیادی دارد اما در یک ماه گذشته حدود یک‌سوم ارزشش را از دست داده است.'),
 'es': ('Sandisk cae un 11,4% en una jornada de ventas en chips encabezada por Nvidia',
        'Sandisk cayó un 11,4%, hasta 90,83 dólares, el lunes en una jornada de ventas en semiconductores, con Nvidia cediendo cerca de un 5% y el Nasdaq más de un 1%. El fabricante de memoria flash no publicó noticias propias; la acción sigue muy al alza en 2026, pero ha perdido cerca de un tercio en el último mes.'),
 'tr': ('Sandisk, Nvidia öncülüğündeki çip satışlarında %11,4 düştü',
        'Sandisk pazartesi günü %11,4 düşüşle 90,83 dolara indi; yarı iletken hisseleri satış baskısı altında kaldı, Nvidia yaklaşık %5, Nasdaq %1’den fazla geriledi. Flaş bellek üreticisi kendi tarafında bir haber açıklamadı; hisse 2026’da hâlâ güçlü artıda ama son bir ayda değerinin yaklaşık üçte birini kaybetti.'),
 'ar': ('سهم سانديسك يتراجع 11.4% مع موجة هبوط في أسهم الرقائق تقودها إنفيديا',
        'تراجع سهم سانديسك 11.4% إلى 90.83 دولار يوم الاثنين مع هبوط أسهم أشباه الموصلات، إذ انخفض سهم إنفيديا نحو 5% ومؤشر ناسداك أكثر من 1%. ولم تعلن الشركة المصنعة لذاكرة الفلاش أي خبر خاص بها؛ ولا يزال السهم مرتفعاً بقوة منذ بداية 2026 لكنه فقد نحو ثلث قيمته خلال الشهر الماضي.'),
}
ED = '2026-12-03'
EARN = {
'SAIC': {
 'fa': ('درآمد سایک 4٪ رشد کرد و به 1.93 میلیارد دلار رسید؛ سود رقیق‌شدهٔ هر سهم 34٪ بالا رفت و پیش‌بینی سال افزایش یافت',
        'درآمد فصل منتهی به 30 اکتبر 4٪ رشد کرد و به 1,932 میلیون دلار رسید که رشد ارگانیک آن حدود 3٪ بود. سود عملیاتی 20٪ بالا رفت و به 154 میلیون دلار، سود خالص 24٪ و به 97 میلیون دلار و سود رقیق‌شدهٔ هر سهم با کاهش تعداد سهام 34٪ و به 2.27 دلار رسید. شرکت پیش‌بینی درآمد سال را به حدود 7,375 میلیون دلار و سود تعدیل‌شدهٔ هر سهم را به حدود 11.50 دلار بالا برد.'),
 'es': ('Los ingresos de SAIC suben un 4%, hasta 1.930 millones, y el BPA diluido un 34%; eleva su guía anual',
        'Los ingresos del trimestre cerrado el 30 de octubre crecieron un 4%, hasta 1.932 millones de dólares, cerca de un 3% orgánico. El beneficio operativo subió un 20%, hasta 154 millones, el beneficio neto un 24%, hasta 97 millones, y el BPA diluido un 34%, hasta 2,27 dólares, con menos acciones. SAIC elevó su previsión de ingresos del ejercicio 2027 a unos 7.375 millones y la de BPA ajustado a unos 11,50 dólares.'),
 'pt': ('Receita da SAIC sobe 4%, para US$ 1,93 bilhão, e o lucro diluído por ação 34%; projeção anual elevada',
        'A receita do trimestre encerrado em 30 de outubro cresceu 4%, para US$ 1,932 bilhão, cerca de 3% em base orgânica. O lucro operacional subiu 20%, para US$ 154 milhões, o lucro líquido 24%, para US$ 97 milhões, e o lucro diluído por ação 34%, para US$ 2,27, com menos ações. A SAIC elevou a projeção de receita do ano fiscal 2027 para cerca de US$ 7,375 bilhões e a de lucro ajustado por ação para cerca de US$ 11,50.'),
 'de': ('SAIC steigert den Umsatz um 4 % auf 1,93 Mrd. $ und den verwässerten Gewinn je Aktie um 34 %; Jahresprognose angehoben',
        'Der Umsatz im Quartal bis 30. Oktober stieg um 4 % auf 1.932 Mio. $, organisch um etwa 3 %. Das Betriebsergebnis wuchs um 20 % auf 154 Mio. $, der Nettogewinn um 24 % auf 97 Mio. $ und der verwässerte Gewinn je Aktie dank weniger Aktien um 34 % auf 2,27 $. SAIC hob die Umsatzprognose für das Geschäftsjahr 2027 auf rund 7.375 Mio. $ und die Prognose für den bereinigten Gewinn je Aktie auf rund 11,50 $.'),
 'fr': ('SAIC augmente son chiffre d’affaires de 4 %, à 1,93 Md$, et son BPA dilué de 34 % ; prévisions annuelles relevées',
        'Le chiffre d’affaires du trimestre clos le 30 octobre a progressé de 4 %, à 1 932 M$, soit environ 3 % en organique. Le résultat opérationnel a augmenté de 20 %, à 154 M$, le résultat net de 24 %, à 97 M$, et le BPA dilué de 34 %, à 2,27 $, avec moins d’actions. SAIC a relevé sa prévision de chiffre d’affaires pour l’exercice 2027 à environ 7 375 M$ et celle de BPA ajusté à environ 11,50 $.'),
 'it': ('I ricavi di SAIC salgono del 4%, a 1,93 miliardi, e l’utile diluito per azione del 34%; previsioni annue al rialzo',
        'I ricavi del trimestre chiuso il 30 ottobre sono cresciuti del 4%, a 1.932 milioni di dollari, circa il 3% su base organica. L’utile operativo è salito del 20%, a 154 milioni, l’utile netto del 24%, a 97 milioni, e l’utile diluito per azione del 34%, a 2,27 dollari, con meno azioni. SAIC ha alzato la previsione di ricavi per l’esercizio 2027 a circa 7.375 milioni e quella di utile rettificato per azione a circa 11,50 dollari.'),
 'tr': ('SAIC’in geliri %4 artışla 1,93 milyar dolara, seyreltilmiş hisse başına kârı %34 yükseldi; yıllık tahmin artırıldı',
        '30 Ekim’de biten çeyrekte gelir %4 artışla 1.932 milyon dolar oldu, organik büyüme yaklaşık %3. Faaliyet kârı %20 artışla 154 milyon dolara, net kâr %24 artışla 97 milyon dolara, seyreltilmiş hisse başına kâr ise daha az hisse sayısıyla %34 artışla 2,27 dolara çıktı. SAIC 2027 mali yılı gelir tahminini yaklaşık 7.375 milyon dolara, düzeltilmiş hisse başına kâr tahminini yaklaşık 11,50 dolara yükseltti.'),
 'ja': ('SAIC、売上高4%増の19.3億ドル　希薄化後EPSは34%増、通期見通しを上方修正',
        '10月30日までの四半期の売上高は4%増の19.32億ドル、既存事業ベースでは約3%増。営業利益は20%増の1.54億ドル、純利益は24%増の9,700万ドル、希薄化後EPSは株式数の減少もあり34%増の2.27ドル。2027年度の売上高見通しを約73.75億ドル、調整後EPS見通しを約11.50ドルに引き上げた。'),
 'ko': ('SAIC 매출 4% 늘어난 19억 3,000만 달러, 희석 주당순이익 34% 증가… 연간 전망 상향',
        '10월 30일 끝난 분기 매출은 4% 늘어난 19억 3,200만 달러로, 유기적 성장률은 약 3%다. 영업이익은 20% 늘어난 1억 5,400만 달러, 순이익은 24% 늘어난 9,700만 달러, 희석 주당순이익은 주식 수 감소에 힘입어 34% 늘어난 2.27달러였다. SAIC는 2027 회계연도 매출 전망을 약 73억 7,500만 달러로, 조정 주당순이익 전망을 약 11.50달러로 높였다.'),
 'id': ('Pendapatan SAIC naik 4% menjadi 1,93 miliar dolar AS dan laba dilusian per saham naik 34%; proyeksi tahunan dinaikkan',
        'Pendapatan kuartal yang berakhir 30 Oktober naik 4% menjadi 1.932 juta dolar AS, sekitar 3% secara organik. Laba operasi naik 20% menjadi 154 juta dolar AS, laba bersih 24% menjadi 97 juta dolar AS, dan laba dilusian per saham 34% menjadi 2,27 dolar AS dengan jumlah saham yang lebih sedikit. SAIC menaikkan proyeksi pendapatan tahun fiskal 2027 menjadi sekitar 7.375 juta dolar AS dan laba per saham disesuaikan menjadi sekitar 11,50 dolar AS.'),
 'vi': ('Doanh thu SAIC tăng 4% lên 1,93 tỷ USD, EPS pha loãng tăng 34%; nâng dự báo cả năm',
        'Doanh thu quý kết thúc ngày 30/10 tăng 4% lên 1.932 triệu USD, tăng khoảng 3% hữu cơ. Lợi nhuận hoạt động tăng 20% lên 154 triệu USD, lợi nhuận ròng tăng 24% lên 97 triệu USD và EPS pha loãng tăng 34% lên 2,27 USD nhờ số cổ phiếu giảm. SAIC nâng dự báo doanh thu năm tài chính 2027 lên khoảng 7.375 triệu USD và EPS điều chỉnh lên khoảng 11,50 USD.'),
 'ar': ('إيرادات ساك ترتفع 4% إلى 1.93 مليار دولار وربحية السهم المخففة 34% مع رفع توقعات السنة',
        'نمت إيرادات الربع المنتهي في 30 أكتوبر 4% إلى 1,932 مليون دولار، ونحو 3% على أساس عضوي. وارتفع الربح التشغيلي 20% إلى 154 مليون دولار، وصافي الربح 24% إلى 97 مليون دولار، وربحية السهم المخففة 34% إلى 2.27 دولار مع تراجع عدد الأسهم. ورفعت ساك توقع إيرادات السنة المالية 2027 إلى نحو 7,375 مليون دولار والربحية المعدّلة إلى نحو 11.50 دولار للسهم.'),
}}
if __name__ == '__main__':
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['fa', 'es', 'pt', 'de', 'fr', 'it', 'tr', 'ja', 'ko', 'id', 'vi', 'ar']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        if lang in ('fa', 'es', 'tr', 'ar'):
            for t, by in MOVE.items():
                h, sm = by[lang]
                if lang == 'fa': h, sm = fa_num(h), fa_num(sm)
                check(lang, h + sm)
                doc.setdefault('move', {})[t] = {'d': D, 'headline': h, 'summary': sm}
        for t, by in EARN.items():
            h, tk = by[lang]
            if lang == 'fa': h, tk = fa_num(h), fa_num(tk)
            check(lang, h + tk)
            doc['earn'][t] = {'d': ED, 'headline': h, 'takeaway': tk}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
