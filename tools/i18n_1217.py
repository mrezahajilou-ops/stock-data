"""17 Dec 2026: movers of Wed 16 Dec 2026 (Xenon on its Phase 3 depression data; Oruka on the day of its upsized $800 million share
sale) and of Tue 15 Dec 2026 (GRAIL, FDA approval with a price cut and a lower outlook) in fa, es, tr, ar, and the Lennar fiscal Q4
2026 earnings note in 12 languages. Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry
no Latin letters; Arabic carries no buy/sell words (إيرادات for sales)."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'XENE': '2026-12-16', 'ORKA': '2026-12-16', 'GRAL': '2026-12-15'}
PX = {'XENE': ('24.9', '52.86'), 'ORKA': ('15.6', '121.75'), 'GRAL': ('11.2', '87.00')}
MOVE = {}
MOVE['XENE'] = {
 'fa': ('سهم زنون فارماسوتیکالز پس از رسیدن داروی افسردگی‌اش به هدف اصلی آزمایش فاز سه 24.9٪ جهش کرد',
        'سهم زنون فارماسوتیکالز چهارشنبه 24.9٪ بالا رفت و به 52.86 دلار رسید. شرکت پیش از گشایش بازار اعلام کرد قرص ازتوکالنر در آزمایش فاز سه به هدف اصلی رسیده و نمره‌ی افسردگی بیماران را در هفته‌ی ششم 3.94 واحد بیشتر از دارونما کاهش داده است. زنون قصد دارد در سه‌ماهه‌ی نخست 2027 با سازمان غذا و داروی آمریکا دیدار کند.'),
 'es': ('Xenon Pharmaceuticals se dispara un 24,9% después de que su fármaco contra la depresión cumpla el objetivo principal de un ensayo de fase 3',
        'Xenon Pharmaceuticals subió un 24,9%, hasta 52,86 dólares, el miércoles, después de anunciar antes de la apertura que su píldora azetukalner cumplió el objetivo principal del ensayo de fase 3 X-NOVA2 en depresión mayor, con una reducción de la puntuación de depresión 3,94 puntos mayor que la del placebo en la sexta semana.'),
 'tr': ('Xenon Pharmaceuticals, depresyon ilacı faz 3 çalışmasında ana hedefe ulaşınca %24,9 yükseldi',
        'Xenon Pharmaceuticals çarşamba günü %24,9 artışla 52,86 dolara çıktı. Şirket açılıştan önce, azetukalner hapının majör depresyonda yürütülen faz 3 X-NOVA2 çalışmasında ana hedefe ulaştığını ve altıncı haftada depresyon puanını plaseboya göre 3,94 puan daha fazla düşürdüğünü açıkladı.'),
 'ar': ('سهم زينون فارماسوتيكالز يقفز 24.9% بعد أن حقق دواؤه للاكتئاب الهدف الرئيسي في تجربة من المرحلة الثالثة',
        'ارتفع سهم زينون فارماسوتيكالز 24.9% إلى 52.86 دولار يوم الأربعاء، بعد أن أعلنت الشركة قبل افتتاح السوق أن قرص أزيتوكالنر حقق الهدف الرئيسي في تجربة المرحلة الثالثة لعلاج الاكتئاب الشديد، إذ خفض درجة الاكتئاب بمقدار 3.94 نقطة أكثر من الدواء الوهمي في الأسبوع السادس.'),
}
MOVE['ORKA'] = {
 'fa': ('سهم اوروکا تراپیوتیکس هم‌زمان با قیمت‌گذاری عرضه‌ی 800 میلیون دلاری سهام 15.6٪ بالا رفت',
        'سهم اوروکا تراپیوتیکس چهارشنبه 15.6٪ بالا رفت و به 121.75 دلار رسید؛ همان روزی که شرکت عرضه‌ی 8 میلیون سهم به قیمت هر سهم 100 دلار را قیمت‌گذاری کرد و مبلغ آن را از 500 میلیون دلار پیش‌بینی‌شده به 800 میلیون دلار رساند. دو روز پیش‌تر نتایج یک‌ساله‌ی داروی پسوریازیس این شرکت منتشر شده بود.'),
 'es': ('Oruka Therapeutics sube un 15,6% el día en que fija el precio de una venta de acciones ampliada a 800 millones de dólares',
        'Oruka Therapeutics subió un 15,6%, hasta 121,75 dólares, el miércoles, el día en que fijó el precio de una venta de 8 millones de acciones a 100 dólares cada una, ampliada a 800 millones de dólares desde los 500 millones previstos, dos días después de publicar datos a un año de su anticuerpo contra la psoriasis ORKA-001.'),
 'tr': ('Oruka Therapeutics, 800 milyon dolara büyütülen hisse satışını fiyatladığı gün %15,6 yükseldi',
        'Oruka Therapeutics çarşamba günü %15,6 artışla 121,75 dolara çıktı. Şirket aynı gün, 500 milyon dolar olarak planlanan hisse satışını 800 milyon dolara büyüterek hisse başına 100 dolardan 8 milyon hisseyi fiyatladı; bu, sedef hastalığı ilacı ORKA-001’in bir yıllık verilerinin açıklanmasından iki gün sonra geldi.'),
 'ar': ('سهم أوروكا ثيرابيوتكس يرتفع 15.6% في يوم تسعير طرح أسهم موسع إلى 800 مليون دولار',
        'ارتفع سهم أوروكا ثيرابيوتكس 15.6% إلى 121.75 دولار يوم الأربعاء، وهو اليوم الذي سعرت فيه الشركة طرح 8 ملايين سهم بسعر 100 دولار للسهم، بعد توسيع الطرح إلى 800 مليون دولار من 500 مليون دولار كانت مقررة، وذلك بعد يومين من نشر نتائج عام كامل لعلاجها للصدفية.'),
}
MOVE['GRAL'] = {
 'fa': ('سهم گریل پس از تأیید آزمایش گالری همراه با کاهش قیمت و پیش‌بینی رشد ضعیف‌تر 11.2٪ افت کرد',
        'سهم گریل سه‌شنبه 11.2٪ افت کرد و به 87.00 دلار رسید. شرکت در میانه‌ی جلسه‌ی معاملاتی اعلام کرد سازمان غذا و داروی آمریکا آزمایش خون گالری برای تشخیص چند نوع سرطان را تأیید کرده است، اما هم‌زمان قیمت آن را از 949 دلار به 799 دلار کاهش داد و پیش‌بینی رشد درآمد 2026 را به دست‌کم 15٪ پایین آورد.'),
 'es': ('GRAIL cae un 11,2% porque la aprobación de Galleri por la FDA llega con una rebaja de precio y una previsión de crecimiento menor',
        'GRAIL cayó un 11,2%, hasta 87,00 dólares, el martes, después de anunciar durante la sesión que la FDA había aprobado su análisis de sangre Galleri para detectar varios tipos de cáncer, y de rebajar a la vez su precio de 949 a 799 dólares y su previsión de crecimiento de los ingresos de 2026 a al menos un 15%.'),
 'tr': ('GRAIL, Galleri’ye FDA onayı fiyat indirimi ve daha düşük büyüme beklentisiyle gelince %11,2 düştü',
        'GRAIL salı günü %11,2 düşüşle 87,00 dolara geriledi. Şirket seans sırasında FDA’nın çoklu kanser tarama kan testi Galleri’yi onayladığını açıkladı; ancak aynı anda testin fiyatını 949 dolardan 799 dolara indirdi ve 2026 gelir büyümesi beklentisini en az %15’e düşürdü.'),
 'ar': ('سهم غريل يتراجع 11.2% بعد أن جاءت موافقة إدارة الغذاء والدواء على اختبار غاليري مع خفض للسعر وتوقعات نمو أضعف',
        'تراجع سهم غريل 11.2% إلى 87.00 دولار يوم الثلاثاء، بعد أن أعلنت الشركة خلال الجلسة أن إدارة الغذاء والدواء الأمريكية وافقت على اختبار الدم غاليري للكشف عن أنواع متعددة من السرطان، لكنها خفضت في الوقت نفسه سعره من 949 إلى 799 دولارا، وخفضت توقعاتها لنمو إيرادات 2026 إلى 15% على الأقل.'),
}

EARN = {}
EARN['LEN'] = ('2026-12-16', {
 'fa': ('سود فصلی لنار با افت 16 درصدی تحویل خانه‌ها به 14 میلیون دلار رسید و حاشیه‌ی سود فروش خانه به 12.2٪ کاهش یافت',
        'سود خالص لنار در فصل منتهی به 30 نوامبر از 490 میلیون دلار سال قبل به 14 میلیون دلار، یعنی 0.06 دلار برای هر سهم، رسید و بدون احتساب کاهش ارزش موجودی زمین و خانه‌ها و زیان سرمایه‌گذاری‌های فناوری 0.79 دلار برای هر سهم بود. تحویل خانه‌ها 16٪ و سفارش‌های تازه 20٪ کاهش یافت، حاشیه‌ی سود ناخالص فروش خانه 12.2٪ بود و شرکت برای فصل نخست سال مالی 2027 حدود 11٪ انتظار دارد.'),
 'es': ('El beneficio trimestral de Lennar cae a 14 millones de dólares con un 16% menos de entregas y un margen en la venta de viviendas del 12,2%',
        'El beneficio neto de Lennar cayó a 14 millones de dólares, 0,06 dólares por acción, en el cuarto trimestre fiscal cerrado el 30 de noviembre, desde 490 millones un año antes; sin deterioros de inventario ni pérdidas en inversiones tecnológicas, fue de 0,79 dólares por acción. Las entregas cayeron un 16% y los pedidos un 20%, el margen bruto en la venta de viviendas fue del 12,2% y Lennar espera alrededor del 11% en el primer trimestre del ejercicio 2027.'),
 'pt': ('Lucro trimestral da Lennar cai para US$ 14 milhões, com entregas 16% menores e margem na venda de casas de 12,2%',
        'O lucro líquido da Lennar caiu para US$ 14 milhões, ou US$ 0,06 por ação, no quarto trimestre fiscal encerrado em 30 de novembro, ante US$ 490 milhões um ano antes; sem as baixas contábeis de estoques e as perdas com investimentos em tecnologia, foi de US$ 0,79 por ação. As entregas caíram 16% e os novos pedidos 20%, a margem bruta na venda de casas foi de 12,2% e a Lennar espera cerca de 11% no primeiro trimestre do ano fiscal de 2027.'),
 'de': ('Lennars Quartalsgewinn sinkt auf 14 Mio. Dollar – Auslieferungen minus 16 %, Marge im Hausverkauf nur noch 12,2 %',
        'Lennars Nettogewinn fiel im vierten Geschäftsquartal bis 30. November auf 14 Mio. Dollar oder 0,06 Dollar je Aktie, nach 490 Mio. Dollar ein Jahr zuvor; ohne Abschreibungen auf Grundstücke und Häuser sowie Verluste aus Technologiebeteiligungen waren es 0,79 Dollar je Aktie. Die Auslieferungen sanken um 16 %, die Neuaufträge um 20 %, die Bruttomarge im Hausverkauf lag bei 12,2 %, und für das erste Quartal des Geschäftsjahres 2027 erwartet Lennar rund 11 %.'),
 'fr': ('Le bénéfice trimestriel de Lennar tombe à 14 millions de dollars, avec des livraisons en baisse de 16 % et une marge de 12,2 % sur les maisons',
        'Le bénéfice net de Lennar est tombé à 14 millions de dollars, soit 0,06 dollar par action, au quatrième trimestre de son exercice clos le 30 novembre, contre 490 millions un an plus tôt ; hors dépréciations de stocks et pertes sur des investissements technologiques, il ressort à 0,79 dollar par action. Les livraisons ont reculé de 16 % et les nouvelles commandes de 20 %, la marge brute sur les ventes de maisons a été de 12,2 %, et Lennar attend environ 11 % au premier trimestre de l’exercice 2027.'),
 'it': ('L’utile trimestrale di Lennar scende a 14 milioni di dollari, con consegne in calo del 16% e un margine sulle case del 12,2%',
        'L’utile netto di Lennar è sceso a 14 milioni di dollari, pari a 0,06 dollari per azione, nel quarto trimestre fiscale chiuso il 30 novembre, da 490 milioni un anno prima; escludendo le svalutazioni delle rimanenze e le perdite sugli investimenti tecnologici è stato di 0,79 dollari per azione. Le consegne sono calate del 16% e i nuovi ordini del 20%, il margine lordo sulle vendite di case è stato del 12,2% e Lennar prevede circa l’11% nel primo trimestre dell’esercizio 2027.'),
 'tr': ('Lennar’ın çeyreklik kârı teslimatlar %16 düşerken 14 milyon dolara indi, konut satış marjı %12,2’ye geriledi',
        'Lennar’ın 30 Kasım’da biten mali dördüncü çeyrekte net kârı bir yıl önceki 490 milyon dolardan 14 milyon dolara, yani hisse başına 0,06 dolara düştü; stok değer düşüklükleri ve teknoloji yatırımlarındaki zararlar hariç hisse başına kâr 0,79 dolar oldu. Teslimatlar %16, yeni siparişler %20 azaldı, konut satışlarında brüt marj %12,2 oldu ve Lennar 2027 mali yılının ilk çeyreğinde yaklaşık %11 bekliyor.'),
 'ja': ('レナー、四半期純利益が1400万ドルに急減　引き渡しは16％減、住宅販売の粗利益率は12.2％',
        'レナーの11月30日までの第4四半期（会計年度ベース）の純利益は、前年同期の4億9000万ドルから1400万ドル（1株当たり0.06ドル）に減りました。棚卸資産の評価損とテクノロジー投資の損失を除くと1株当たり0.79ドルでした。引き渡しは16％、新規受注は20％減り、住宅販売の粗利益率は12.2％で、2027年度第1四半期は約11％を見込んでいます。'),
 'ko': ('레나 분기 순이익 1,400만 달러로 급감, 주택 인계 16% 감소·주택 판매 총이익률 12.2%',
        '레나의 11월 30일 마감 회계연도 4분기 순이익은 1년 전 4억 9,000만 달러에서 1,400만 달러(주당 0.06달러)로 줄었습니다. 재고 자산 손상과 기술 투자 손실을 빼면 주당 0.79달러였습니다. 주택 인계는 16%, 신규 주문은 20% 줄었고, 주택 판매 총이익률은 12.2%였으며, 2027 회계연도 1분기에는 약 11%를 예상합니다.'),
 'id': ('Laba kuartalan Lennar anjlok menjadi US$14 juta, serah terima rumah turun 16% dan margin penjualan rumah 12,2%',
        'Laba bersih Lennar pada kuartal keempat tahun fiskal yang berakhir 30 November turun menjadi US$14 juta, atau US$0,06 per saham, dari US$490 juta setahun sebelumnya; tanpa penurunan nilai persediaan dan kerugian investasi teknologi, laba per saham mencapai US$0,79. Serah terima rumah turun 16% dan pesanan baru turun 20%, margin kotor penjualan rumah 12,2%, dan Lennar memperkirakan sekitar 11% pada kuartal pertama tahun fiskal 2027.'),
 'vi': ('Lợi nhuận quý của Lennar giảm còn 14 triệu USD khi số nhà bàn giao giảm 16%, biên lợi nhuận bán nhà còn 12,2%',
        'Lợi nhuận ròng của Lennar trong quý IV năm tài chính kết thúc ngày 30/11 giảm xuống 14 triệu USD, tức 0,06 USD mỗi cổ phiếu, từ 490 triệu USD một năm trước; nếu loại trừ khoản giảm giá trị hàng tồn kho và lỗ từ các khoản đầu tư công nghệ, lợi nhuận đạt 0,79 USD mỗi cổ phiếu. Số nhà bàn giao giảm 16% và đơn hàng mới giảm 20%, biên lợi nhuận gộp từ bán nhà là 12,2%, và Lennar dự kiến khoảng 11% trong quý I năm tài chính 2027.'),
 'ar': ('أرباح لينار الفصلية تهبط إلى 14 مليون دولار مع تراجع تسليم المنازل 16% وانخفاض هامش إيرادات المنازل إلى 12.2%',
        'هبط صافي أرباح لينار إلى 14 مليون دولار، أو 0.06 دولار للسهم، في الربع الرابع من سنتها المالية المنتهي في 30 نوفمبر، من 490 مليون دولار قبل عام، وبلغ 0.79 دولار للسهم باستثناء خسائر انخفاض قيمة المخزون وخسائر استثمارات التقنية. وتراجع تسليم المنازل 16% والطلبات الجديدة 20%، وبلغ الهامش الإجمالي لإيرادات المنازل 12.2%، وتتوقع الشركة نحو 11% في الربع الأول من السنة المالية 2027.'),
})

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
    for t, (ed, by) in EARN.items():
        assert not AR_BAN.search(''.join(by['ar'])), ('ar buy/sell word', t)
        assert not re.search('[\uac00-\ud7a3]', ''.join(by['ja'])) and not re.search('[\u3040-\u30ff\u4e00-\u9fff]', ''.join(by['ko'])), t
        assert '%' not in ''.join(by['ja']) and '％' not in ''.join(by['ko']) and '인도' not in ''.join(by['ko']), t


if __name__ == '__main__':
    _price_check()
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['fa', 'es', 'pt', 'de', 'fr', 'it', 'tr', 'ja', 'ko', 'id', 'vi', 'ar']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        if lang in ('fa', 'es', 'tr', 'ar'):
            for t, by in MOVE.items():
                h, sm = by[lang]
                if lang == 'fa': h, sm = fa_num(h), fa_num(sm)
                check(lang, h + sm)
                doc.setdefault('move', {})[t] = {'d': DAYS[t], 'headline': h, 'summary': sm}
        for t, (ed, by) in EARN.items():
            h, tk = by[lang]
            if lang == 'fa': h, tk = fa_num(h), fa_num(tk)
            check(lang, h + tk)
            doc['earn'][t] = {'d': ed, 'headline': h, 'takeaway': tk}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
