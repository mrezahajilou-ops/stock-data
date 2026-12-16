"""16 Dec 2026: movers of Tue 15 Dec 2026 (Relay Therapeutics on vascular-anomaly data and an FDA accelerated-approval path;
Cloudflare on its seven-year AI computing deal) in fa, es, tr, ar, and the HEICO fiscal Q4 2026 earnings note in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-15'
PX = {'RLAY': ('16.5', '22.81'), 'NET': ('10.3', '343.54')}
MOVE = {}
MOVE['RLAY'] = {
 'fa': ('سهم رلی تراپیوتیکس پس از داده‌های تازه‌ی درمان ناهنجاری‌های عروقی و مسیر احتمالی تأیید سریع 16.5٪ جهش کرد',
        'سهم رلی تراپیوتیکس سه‌شنبه 16.5٪ بالا رفت و به 22.81 دلار رسید. داده‌هایی که دوشنبه پس از بسته شدن بازار در همایش انجمن خون‌شناسی آمریکا ارائه شد نشان داد قرص زووگالیسیب ضایعه‌ها را در 75٪ بیماران مبتلا به ناهنجاری‌های عروقی کوچک کرده است. شرکت گفت دیدار با سازمان غذا و داروی آمریکا امکان مسیر تأیید سریع را تأیید کرده است.'),
 'es': ('Relay Therapeutics se dispara un 16,5% tras nuevos datos en anomalías vasculares y una vía hacia la aprobación acelerada',
        'Relay Therapeutics subió un 16,5%, hasta 22,81 dólares, el martes, después de que los datos presentados el lunes tras el cierre en el congreso de la ASH mostraran que su píldora zovegalisib redujo las lesiones en el 75% de los pacientes con anomalías vasculares, y de que la empresa dijera que la FDA confirmó una posible vía de aprobación acelerada.'),
 'tr': ('Relay Therapeutics, damar anomalilerinde yeni veriler ve olası hızlandırılmış onay yolunun ardından %16,5 yükseldi',
        'Relay Therapeutics salı günü %16,5 artışla 22,81 dolara çıktı. Pazartesi kapanıştan sonra ASH toplantısında sunulan veriler, zovegalisib hapının damar anomalisi olan hastaların %75’inde lezyonları küçülttüğünü gösterdi; şirket, FDA ile yapılan görüşmenin olası bir hızlandırılmış onay yolunu doğruladığını açıkladı.'),
 'ar': ('سهم ريلاي ثيرابيوتكس يقفز 16.5% بعد بيانات جديدة لعلاج التشوهات الوعائية ومسار محتمل للموافقة المعجلة',
        'ارتفع سهم ريلاي ثيرابيوتكس 16.5% إلى 22.81 دولار يوم الثلاثاء، بعد أن أظهرت بيانات عرضت مساء الاثنين بعد إغلاق السوق في مؤتمر الجمعية الأمريكية لأمراض الدم أن قرص زوفيغاليسيب قلص الآفات لدى 75% من مرضى التشوهات الوعائية، وقالت الشركة إن اجتماعا مع إدارة الغذاء والدواء الأمريكية أكد أهليته المحتملة لمسار الموافقة المعجلة.'),
}
MOVE['NET'] = {
 'fa': ('سهم کلادفلر پس از قرارداد هفت‌ساله‌ی هوش مصنوعی به ارزش بیش از 8.6 میلیارد دلار 10.3٪ جهش کرد',
        'سهم کلادفلر سه‌شنبه 10.3٪ بالا رفت و به 343.54 دلار رسید؛ نخستین جلسه‌ی معاملاتی پس از آنکه شرکت دوشنبه شب از قراردادی هفت‌ساله به ارزش بیش از 8.6 میلیارد دلار با یک شرکت پیشرو آمریکایی در هوش مصنوعی خبر داد و پیش‌بینی درآمد 2026 خود را بالا برد. میانگین ارزش سالانه‌ی این قرارداد بیش از 1.2 میلیارد دلار است.'),
 'es': ('Cloudflare se dispara un 10,3% tras un acuerdo de computación de IA a siete años por más de 8.600 millones de dólares',
        'Cloudflare subió un 10,3%, hasta 343,54 dólares, el martes, la primera sesión después de anunciar el lunes por la tarde un acuerdo a siete años de más de 8.600 millones de dólares con una empresa estadounidense líder en inteligencia artificial, de más de 1.200 millones al año de media, y de elevar su previsión de ingresos para 2026.'),
 'tr': ('Cloudflare, 8,6 milyar doları aşan yedi yıllık yapay zekâ anlaşmasının ardından %10,3 yükseldi',
        'Cloudflare salı günü %10,3 artışla 343,54 dolara çıktı. Şirket pazartesi akşamı, önde gelen bir ABD yapay zekâ şirketiyle yıllık ortalama 1,2 milyar doları aşan, toplamda 8,6 milyar doları aşkın yedi yıllık bir anlaşma imzaladığını duyurmuş ve 2026 gelir beklentisini yükseltmişti.'),
 'ar': ('سهم كلاود فلير يقفز 10.3% بعد صفقة حوسبة للذكاء الاصطناعي لسبع سنوات تتجاوز 8.6 مليار دولار',
        'ارتفع سهم كلاود فلير 10.3% إلى 343.54 دولار يوم الثلاثاء، في أول جلسة بعد أن أعلنت الشركة مساء الاثنين اتفاقا لسبع سنوات بقيمة تتجاوز 8.6 مليار دولار مع شركة أمريكية رائدة في الذكاء الاصطناعي، بمتوسط سنوي يتجاوز 1.2 مليار دولار، ورفعت توقعاتها لإيرادات 2026.'),
}

EARN = {}
EARN['HEI'] = ('2026-12-15', {
 'fa': ('فروش فصلی هیکو 21٪ رشد کرد و به رکورد 1.46 میلیارد دلار رسید؛ سود عملیاتی بخش الکترونیک 72٪ جهش کرد',
        'فروش خالص هیکو در فصل منتهی به 31 اکتبر 21٪ رشد کرد و به 1.459 میلیارد دلار رسید و سود خالص 33٪ افزایش یافت و به 250.4 میلیون دلار، یعنی 1.77 دلار برای هر سهم، رسید؛ فروش و سود خالص هر دو رکورد فصلی است. فروش بخش فناوری‌های الکترونیک 35٪ بالا رفت که 25٪ آن رشد بدون خرید شرکت بود و حاشیه‌ی عملیاتی این بخش به 29.6٪ رسید. سود نقدی شش‌ماهه 8٪ افزایش یافت و به 0.14 دلار رسید و شرکت برای سال مالی 2027 عدد مشخصی اعلام نکرد.'),
 'es': ('Las ventas trimestrales de HEICO suben un 21%, hasta un récord de 1.460 millones de dólares, y el beneficio operativo de electrónica salta un 72%',
        'Las ventas netas de HEICO subieron un 21%, hasta 1.459 millones de dólares, en el trimestre cerrado el 31 de octubre, y el beneficio neto un 33%, hasta 250,4 millones, o 1,77 dólares por acción; ventas y beneficio son récords trimestrales. Tecnologías Electrónicas creció un 35%, un 25% orgánico, con un margen operativo del 29,6%. El dividendo semestral sube un 8%, hasta 0,14 dólares; no hay previsión numérica para el ejercicio 2027.'),
 'pt': ('Vendas trimestrais da HEICO sobem 21%, para o recorde de US$ 1,46 bilhão, e lucro operacional de eletrônicos salta 72%',
        'As vendas líquidas da HEICO subiram 21%, para US$ 1,459 bilhão, no trimestre encerrado em 31 de outubro, e o lucro líquido 33%, para US$ 250,4 milhões, ou US$ 1,77 por ação; vendas e lucro são recordes trimestrais. A divisão de Tecnologias Eletrônicas cresceu 35%, 25% de forma orgânica, com margem operacional de 29,6%. O dividendo semestral sobe 8%, para US$ 0,14; não há projeção numérica para o ano fiscal de 2027.'),
 'de': ('HEICO steigert den Quartalsumsatz um 21 % auf den Rekordwert von 1,46 Mrd. Dollar – Betriebsgewinn der Elektroniksparte springt um 72 %',
        'HEICOs Nettoumsatz stieg im Quartal bis 31. Oktober um 21 % auf 1,459 Mrd. Dollar, der Nettogewinn um 33 % auf 250,4 Mio. Dollar oder 1,77 Dollar je Aktie; Umsatz und Gewinn sind Quartalsrekorde. Die Elektroniksparte wuchs um 35 %, davon 25 % organisch, bei einer operativen Marge von 29,6 %. Die Halbjahresdividende steigt um 8 % auf 0,14 Dollar; eine Zahlenprognose für das Geschäftsjahr 2027 gab es nicht.'),
 'fr': ('Le chiffre d’affaires trimestriel de HEICO bondit de 21 % à un record de 1,46 milliard de dollars, le résultat opérationnel de l’électronique de 72 %',
        'Le chiffre d’affaires net de HEICO a progressé de 21 % à 1,459 milliard de dollars au trimestre clos le 31 octobre et le bénéfice net de 33 % à 250,4 millions, soit 1,77 dollar par action ; chiffre d’affaires et bénéfice sont des records trimestriels. La division Technologies électroniques a crû de 35 %, dont 25 % en organique, avec une marge opérationnelle de 29,6 %. Le dividende semestriel augmente de 8 % à 0,14 dollar ; aucune prévision chiffrée pour l’exercice 2027.'),
 'it': ('Il fatturato trimestrale di HEICO sale del 21% al record di 1,46 miliardi di dollari, l’utile operativo dell’elettronica balza del 72%',
        'Il fatturato netto di HEICO è salito del 21% a 1,459 miliardi di dollari nel trimestre chiuso il 31 ottobre e l’utile netto del 33% a 250,4 milioni, pari a 1,77 dollari per azione; fatturato e utile sono record trimestrali. La divisione Tecnologie elettroniche è cresciuta del 35%, del 25% a livello organico, con un margine operativo del 29,6%. Il dividendo semestrale sale dell’8% a 0,14 dollari; nessuna previsione numerica per l’esercizio 2027.'),
 'tr': ('HEICO’nun çeyreklik satışları %21 artışla 1,46 milyar dolarlık rekora çıktı, elektronik faaliyet kârı %72 sıçradı',
        'HEICO’nun 31 Ekim’de biten çeyrekte net satışları %21 artışla 1,459 milyar dolara, net kârı %33 artışla 250,4 milyon dolara, yani hisse başına 1,77 dolara yükseldi; satış ve kâr çeyreklik rekor. Elektronik Teknolojiler grubu %35 büyüdü, bunun %25’i organikti ve faaliyet marjı %29,6 oldu. Altı aylık temettü %8 artışla 0,14 dolara çıkıyor; 2027 mali yılı için sayısal bir beklenti verilmedi.'),
 'ja': ('ヘイコ、四半期売上高が21%増の過去最高14.6億ドル、電子部門の営業利益は72%増',
        'ヘイコの10月31日までの四半期の純売上高は21%増の14.59億ドル、純利益は33%増の2億5040万ドル(1株当たり1.77ドル)で、売上高と純利益はいずれも四半期の過去最高でした。電子技術部門の売上高は35%増(うち買収を除く伸びは25%)、営業利益率は29.6%でした。半期配当は8%増の0.14ドルとし、2027年度の数値見通しは示していません。'),
 'ko': ('헤이코 분기 매출 21% 늘어 사상 최대 14억 6,000만 달러, 전자 부문 영업이익 72% 급증',
        '헤이코의 10월 31일 마감 분기 순매출은 21% 늘어난 14억 5,900만 달러, 순이익은 33% 늘어난 2억 5,040만 달러(주당 1.77달러)로, 매출과 순이익 모두 분기 사상 최대였습니다. 전자기술 부문 매출은 35% 늘었고 이 중 인수 효과를 뺀 성장은 25%였으며, 영업이익률은 29.6%였습니다. 반기 배당은 8% 올린 0.14달러이고, 2027 회계연도 수치 전망은 내놓지 않았습니다.'),
 'id': ('Penjualan kuartalan HEICO naik 21% ke rekor US$1,46 miliar, laba operasi segmen elektronik melonjak 72%',
        'Penjualan bersih HEICO pada kuartal yang berakhir 31 Oktober naik 21% menjadi US$1,459 miliar dan laba bersih naik 33% menjadi US$250,4 juta, atau US$1,77 per saham; penjualan dan laba sama-sama rekor kuartalan. Segmen Teknologi Elektronik tumbuh 35%, 25% secara organik, dengan margin operasi 29,6%. Dividen semesteran naik 8% menjadi US$0,14; tidak ada proyeksi angka untuk tahun fiskal 2027.'),
 'vi': ('Doanh số quý của HEICO tăng 21% lên mức kỷ lục 1,46 tỷ USD, lợi nhuận hoạt động mảng điện tử tăng vọt 72%',
        'Doanh số thuần của HEICO trong quý kết thúc ngày 31/10 tăng 21% lên 1,459 tỷ USD và lợi nhuận ròng tăng 33% lên 250,4 triệu USD, tức 1,77 USD mỗi cổ phiếu; doanh số và lợi nhuận đều là kỷ lục theo quý. Mảng Công nghệ Điện tử tăng 35%, trong đó tăng trưởng hữu cơ là 25%, với biên lợi nhuận hoạt động 29,6%. Cổ tức nửa năm tăng 8% lên 0,14 USD; công ty không đưa ra dự báo bằng con số cho năm tài chính 2027.'),
 'ar': ('إيرادات هيكو الفصلية ترتفع 21% إلى مستوى قياسي عند 1.46 مليار دولار، والربح التشغيلي لقطاع الإلكترونيات يقفز 72%',
        'ارتفع صافي إيرادات هيكو 21% إلى 1.459 مليار دولار في الربع المنتهي في 31 أكتوبر، وصعد صافي الربح 33% إلى 250.4 مليون دولار، أو 1.77 دولار للسهم، وسجل صافي الإيرادات وصافي الربح مستويين قياسيين فصليين. ونما قطاع التقنيات الإلكترونية 35%، منها 25% نمو عضوي، بهامش تشغيلي بلغ 29.6%. وترتفع التوزيعات النصف سنوية 8% إلى 0.14 دولار، ولم تقدم الشركة توقعات رقمية للسنة المالية 2027.'),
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
                doc.setdefault('move', {})[t] = {'d': D, 'headline': h, 'summary': sm}
        for t, (ed, by) in EARN.items():
            h, tk = by[lang]
            if lang == 'fa': h, tk = fa_num(h), fa_num(tk)
            check(lang, h + tk)
            doc['earn'][t] = {'d': ed, 'headline': h, 'takeaway': tk}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
