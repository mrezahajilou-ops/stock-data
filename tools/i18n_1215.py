"""15 Dec 2026: movers of Mon 14 Dec 2026 (Oruka on one-year psoriasis data; SELLAS after early SLS009 leukemia data;
Perimeter on joining the S&P SmallCap 600) in fa, es, tr, ar, and the Oracle fiscal Q2 2027 earnings note in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-14'
PX = {'ORKA': ('16.3', '109.37'), 'SLS': ('14.5', '14.15'), 'PRM': ('11.5', '31.50')}
MOVE = {}
MOVE['ORKA'] = {
 'fa': ('سهم اوروکا تراپیوتیکس پس از نتایج یک‌ساله‌ی درمان پسوریازیس 16.3٪ جهش کرد',
        'سهم اوروکا تراپیوتیکس دوشنبه 16.3٪ بالا رفت و به 109.37 دلار رسید. نتایج هفته‌ی 52 کارآزمایی مرحله‌ی دوم نشان داد 89٪ بیمارانی که پوستشان کاملاً پاک شده بود، یک سال بدون دوز تازه پاک ماندند؛ نتیجه‌ای که از تزریق سالی یک بار پشتیبانی می‌کند. مرحله‌ی سوم در سه‌ماهه‌ی اول 2027 آغاز می‌شود.'),
 'es': ('Oruka Therapeutics se dispara un 16,3% tras datos a un año que respaldan una dosis anual contra la psoriasis',
        'Oruka Therapeutics subió un 16,3%, hasta 109,37 dólares, el lunes, después de que los resultados a 52 semanas de su ensayo de fase 2a mostraran que el 89% de los pacientes con la piel totalmente limpia la mantuvo así un año sin nuevas dosis de ORKA-001. La fase 3 comenzará en el primer trimestre de 2027.'),
 'tr': ('Oruka Therapeutics, sedef hastalığında yılda bir doz ihtimalini destekleyen bir yıllık verilerle %16,3 yükseldi',
        'Oruka Therapeutics pazartesi %16,3 artışla 109,37 dolara çıktı. Faz 2a çalışmasının 52. hafta sonuçları, cildi tamamen temizlenen hastaların %89’unun yeni doz almadan bir yıl boyunca temiz kaldığını gösterdi. Şirket faz 3 çalışmasına 2027’nin ilk çeyreğinde başlamayı planlıyor.'),
 'ar': ('سهم أوروكا ثيرابيوتكس يقفز 16.3% بعد نتائج عام كامل تدعم جرعة سنوية لعلاج الصدفية',
        'ارتفع سهم أوروكا ثيرابيوتكس 16.3% إلى 109.37 دولار يوم الاثنين، بعد أن أظهرت نتائج الأسبوع 52 من تجربة المرحلة الثانية أن 89% من المرضى الذين صفت بشرتهم تماما بقيت صافية عاما كاملا دون جرعات جديدة، ما يدعم إعطاء الدواء مرة واحدة في السنة. وتبدأ المرحلة الثالثة في الربع الأول من 2027.'),
}
MOVE['SLS'] = {
 'fa': ('سهم سلاس لایف ساینسز پس از داده‌های اولیه‌ی داروی سرطان خون 14.5٪ افت کرد',
        'سهم سلاس لایف ساینسز دوشنبه 14.5٪ پایین آمد و به 14.15 دلار رسید. داده‌های اولیه‌ی مرحله‌ی دوم نشان داد در گروه کوچکی از بیماران تازه‌تشخیص با یک جهش ژنی پرخطر، 8 نفر از 9 بیمار به ترکیب دارویی پاسخ دادند، در برابر 4 نفر از 10 بیمار در گروه شاهد. سهم که از نوامبر تند رشد کرده بود، پس از رشد اولیه در روز معاملاتی به افت برگشت.'),
 'es': ('SELLAS cae un 14,5% tras datos iniciales de SLS009 pese a una respuesta del 89% en un subgrupo pequeño',
        'SELLAS Life Sciences cayó un 14,5%, hasta 14,15 dólares, el lunes, después de publicar datos preliminares de fase 2 de su fármaco contra la leucemia SLS009. En pacientes con mutación TP53 respondieron 8 de 9 con la combinación frente a 4 de 10 en el grupo de control; la acción, que había subido con fuerza desde noviembre, borró una subida inicial.'),
 'tr': ('SELLAS, küçük bir alt grupta %89 yanıt oranına rağmen SLS009 ön verilerinin ardından %14,5 düştü',
        'SELLAS Life Sciences pazartesi %14,5 düşüşle 14,15 dolara geriledi. Lösemi ilacı SLS009 için açıklanan ön faz 2 verilerinde TP53 mutasyonlu hastaların 9’unun 8’i kombinasyona yanıt verirken kontrol grubunda bu oran 10’da 4 oldu. Kasımdan bu yana hızla yükselen hisse, günün başındaki artışını geri verdi.'),
 'ar': ('سهم سيلاس لايف ساينسز يتراجع 14.5% بعد بيانات أولية لدواء سرطان الدم رغم استجابة 89% في مجموعة صغيرة',
        'تراجع سهم سيلاس لايف ساينسز 14.5% إلى 14.15 دولار يوم الاثنين، بعد إعلان بيانات أولية من المرحلة الثانية لدوائها لسرطان الدم. ففي مجموعة صغيرة من المرضى المشخصين حديثا والحاملين لطفرة جينية معينة استجاب 8 من 9 مرضى للتركيبة مقابل 4 من 10 في مجموعة المقارنة، وتخلى السهم الذي صعد بقوة منذ نوفمبر عن ارتفاعه في بداية الجلسة.'),
}
MOVE['PRM'] = {
 'fa': ('سهم پریمیتر گروپ با ورود به شاخص اس‌اندپی اسمال‌کپ ۶۰۰ 11.5٪ بالا رفت',
        'سهم پریمیتر گروپ دوشنبه 11.5٪ رشد کرد و به 31.50 دلار رسید. شرکت شاخص‌ساز اس‌اندپی داو جونز جمعه شب اعلام کرد این شرکت پیش از بازگشایی چهارشنبه 16 دسامبر جای اورگانون را در شاخص شرکت‌های کوچک اس‌اندپی می‌گیرد؛ صندوق‌های شاخصی باید تا آن زمان این سهم را در سبد خود داشته باشند.'),
 'es': ('Perimeter Group sube un 11,5% tras anunciar S&P que entrará en el S&P SmallCap 600',
        'Perimeter Group subió un 11,5%, hasta 31,50 dólares, el lunes, después de que S&P Dow Jones Indices anunciara el viernes por la noche que la empresa sustituirá a Organon en el índice S&P SmallCap 600 antes de la apertura del miércoles 16 de diciembre; los fondos indexados deben tener la acción para esa fecha.'),
 'tr': ('Perimeter Group, S&P SmallCap 600 endeksine gireceğinin açıklanmasıyla %11,5 yükseldi',
        'Perimeter Group pazartesi %11,5 artışla 31,50 dolara çıktı. S&P Dow Jones Indices cuma akşamı şirketin 16 Aralık çarşamba açılışından önce S&P SmallCap 600 endeksinde Organon’un yerini alacağını duyurdu; endeks fonlarının hisseyi o tarihe kadar portföylerine eklemesi gerekiyor.'),
 'ar': ('سهم بيريميتر غروب يرتفع 11.5% بعد إعلان انضمامه إلى مؤشر إس آند بي للشركات الصغيرة',
        'ارتفع سهم بيريميتر غروب 11.5% إلى 31.50 دولار يوم الاثنين، بعد أن أعلنت إس آند بي داو جونز للمؤشرات مساء الجمعة أن الشركة ستحل محل أورغانون في مؤشر الشركات الصغيرة قبل افتتاح الأربعاء 16 ديسمبر، إذ يتعين على صناديق المؤشرات امتلاك السهم بحلول ذلك الموعد.'),
}

EARN = {}
EARN['ORCL'] = ('2026-12-14', {
 'fa': ('درآمد اوراکل 38٪ و درآمد ابری 80٪ رشد کرد، اما جریان نقد آزاد فصل منفی 24.4 میلیارد دلار شد',
        'درآمد اوراکل در فصل منتهی به 30 نوامبر 38٪ رشد کرد و به 22.09 میلیارد دلار رسید و سود تعدیل‌شده‌ی هر سهم 2.04 دلار بود؛ هر دو بالاتر از انتظار. زیرساخت ابری 146٪ رشد کرد، اما 30.8 میلیارد دلار هزینه‌ی سرمایه‌ای جریان نقد آزاد را به منفی 24.4 میلیارد دلار رساند و قراردادهای انجام‌نشده از 664 به 638 میلیارد دلار کم شد.'),
 'es': ('Los ingresos de Oracle suben un 38% y los de la nube un 80%, pero el flujo de caja libre del trimestre es de menos 24.400 millones',
        'Los ingresos de Oracle subieron un 38%, hasta 22.090 millones de dólares, en el trimestre cerrado el 30 de noviembre, y el beneficio ajustado fue de 2,04 dólares por acción, ambos por encima de lo previsto. La infraestructura en la nube creció un 146%, pero una inversión de 30.800 millones dejó el flujo de caja libre en menos 24.400 millones y la cartera bajó de 664.000 a 638.000 millones.'),
 'pt': ('Receita da Oracle sobe 38% e a da nuvem 80%, mas o fluxo de caixa livre do trimestre fica em menos US$ 24,4 bilhões',
        'A receita da Oracle subiu 38%, para US$ 22,09 bilhões, no trimestre encerrado em 30 de novembro, e o lucro ajustado foi de US$ 2,04 por ação, ambos acima do esperado. A infraestrutura em nuvem cresceu 146%, mas investimentos de US$ 30,8 bilhões deixaram o fluxo de caixa livre em menos US$ 24,4 bilhões, e a carteira de contratos caiu de US$ 664 bilhões para US$ 638 bilhões.'),
 'de': ('Oracles Umsatz steigt um 38 %, das Cloud-Geschäft um 80 % – der freie Cashflow liegt im Quartal bei minus 24,4 Mrd. Dollar',
        'Oracles Umsatz stieg im Quartal bis 30. November um 38 % auf 22,09 Mrd. Dollar, der bereinigte Gewinn je Aktie lag bei 2,04 Dollar – beides über den Erwartungen. Die Cloud-Infrastruktur wuchs um 146 %, doch Investitionen von 30,8 Mrd. Dollar drückten den freien Cashflow auf minus 24,4 Mrd., und der Auftragsbestand sank von 664 auf 638 Mrd. Dollar.'),
 'fr': ('Le chiffre d’affaires d’Oracle bondit de 38 % et le cloud de 80 %, mais le flux de trésorerie disponible du trimestre est de moins 24,4 milliards',
        'Le chiffre d’affaires d’Oracle a progressé de 38 % à 22,09 milliards de dollars au trimestre clos le 30 novembre et le bénéfice ajusté atteint 2,04 dollars par action, au-dessus des attentes. L’infrastructure cloud a crû de 146 %, mais 30,8 milliards d’investissements ont porté le flux de trésorerie disponible à moins 24,4 milliards, et le carnet de commandes est passé de 664 à 638 milliards.'),
 'it': ('I ricavi di Oracle salgono del 38% e il cloud dell’80%, ma il flusso di cassa libero del trimestre è di meno 24,4 miliardi',
        'I ricavi di Oracle sono saliti del 38% a 22,09 miliardi di dollari nel trimestre chiuso il 30 novembre e l’utile rettificato è stato di 2,04 dollari per azione, entrambi sopra le attese. L’infrastruttura cloud è cresciuta del 146%, ma investimenti per 30,8 miliardi hanno portato il flusso di cassa libero a meno 24,4 miliardi e il portafoglio ordini è sceso da 664 a 638 miliardi.'),
 'tr': ('Oracle’ın geliri %38, bulut geliri %80 arttı; ancak çeyreklik serbest nakit akışı eksi 24,4 milyar dolar oldu',
        'Oracle’ın 30 Kasım’da biten çeyrekte geliri %38 artışla 22,09 milyar dolara çıktı ve düzeltilmiş hisse başı kâr 2,04 dolar oldu; ikisi de beklentilerin üzerinde. Bulut altyapısı %146 büyüdü, ancak 30,8 milyar dolarlık yatırım serbest nakit akışını eksi 24,4 milyar dolara indirdi ve sipariş birikimi 664 milyar dolardan 638 milyar dolara geriledi.'),
 'ja': ('オラクル、売上高38%増・クラウド80%増も、四半期のフリーキャッシュフローはマイナス244億ドル',
        'オラクルの11月30日までの四半期の売上高は38%増の220.9億ドル、調整後1株利益は2.04ドルで、いずれも市場予想を上回りました。クラウドインフラは146%増えましたが、308億ドルの設備投資でフリーキャッシュフローはマイナス244億ドルとなり、受注残は6640億ドルから6380億ドルに減りました。'),
 'ko': ('오라클 매출 38%·클라우드 80% 증가, 분기 잉여현금흐름은 −244억 달러',
        '오라클의 11월 30일 마감 분기 매출은 38% 늘어난 220억 9,000만 달러, 조정 주당순이익은 2.04달러로 모두 예상치를 웃돌았습니다. 클라우드 인프라는 146% 늘었지만 308억 달러의 설비투자로 잉여현금흐름은 −244억 달러가 됐고, 수주 잔고는 6,640억 달러에서 6,380억 달러로 줄었습니다.'),
 'id': ('Pendapatan Oracle naik 38% dan cloud 80%, tetapi arus kas bebas kuartal ini minus US$24,4 miliar',
        'Pendapatan Oracle pada kuartal yang berakhir 30 November naik 38% menjadi US$22,09 miliar dan laba disesuaikan US$2,04 per saham, keduanya di atas perkiraan. Infrastruktur cloud tumbuh 146%, tetapi belanja modal US$30,8 miliar membuat arus kas bebas minus US$24,4 miliar, dan nilai kontrak yang belum dipenuhi turun dari US$664 miliar menjadi US$638 miliar.'),
 'vi': ('Doanh thu Oracle tăng 38%, mảng đám mây tăng 80%, nhưng dòng tiền tự do trong quý âm 24,4 tỷ USD',
        'Doanh thu của Oracle trong quý kết thúc ngày 30/11 tăng 38% lên 22,09 tỷ USD và lợi nhuận điều chỉnh đạt 2,04 USD mỗi cổ phiếu, đều vượt dự báo. Hạ tầng đám mây tăng 146%, nhưng 30,8 tỷ USD chi đầu tư khiến dòng tiền tự do âm 24,4 tỷ USD, và giá trị hợp đồng chưa thực hiện giảm từ 664 tỷ USD xuống 638 tỷ USD.'),
 'ar': ('إيرادات أوراكل ترتفع 38% والحوسبة السحابية 80%، لكن التدفق النقدي الحر في الربع سالب 24.4 مليار دولار',
        'ارتفعت إيرادات أوراكل 38% إلى 22.09 مليار دولار في الربع المنتهي في 30 نوفمبر، وبلغت ربحية السهم المعدلة 2.04 دولار، وكلاهما فوق التوقعات. ونمت البنية التحتية السحابية 146%، لكن إنفاقا رأسماليا قدره 30.8 مليار دولار جعل التدفق النقدي الحر سالبا بمقدار 24.4 مليار دولار، وتراجعت التزامات الأداء المتبقية من 664 إلى 638 مليار دولار.'),
})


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
