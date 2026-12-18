"""18 Dec 2026: movers of Thu 17 Dec 2026 in fa, es, tr, ar (added when the 17 Dec closes are in the price data), and the Micron
fiscal Q1 2027 earnings note in 12 languages, each written on its own (BIG CHANGE: no translation between languages).
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters; Arabic carries
no buy/sell words (إيرادات for sales)."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {}
PX = {}
MOVE = {}
#MOVERS#
EARN = {}
EARN['MU'] = ('2026-12-17', {
 'fa': ('درآمد مایکرون به رکورد 63.61 میلیارد دلار رسید و شرکت برای فصل بعد حدود 68 میلیارد دلار پیش‌بینی کرد',
        'بزرگ‌ترین سازنده‌ی تراشه‌ی حافظه در آمریکا در فصل اول سال مالی 2027 که 3 دسامبر به پایان رسید 63.61 میلیارد دلار درآمد داشت؛ این رقم در فصل قبل 54.23 و یک سال پیش 13.64 میلیارد دلار بود. سود تعدیل‌شده‌ی هر سهم 39.93 دلار و سود حسابداری 41.19 دلار شد و هر دو از سقف پیش‌بینی خود شرکت بالاتر بود. حاشیه‌ی سود ناخالص تعدیل‌شده 87٪ ماند و پیش‌بینی فصل دوم درآمدی حدود 68 میلیارد دلار و سود تعدیل‌شده‌ی 43.50 دلار برای هر سهم است.'),
 'es': ('Micron factura un récord de 63.610 millones de dólares y anticipa unos 68.000 millones para el próximo trimestre',
        'Los ingresos de Micron alcanzaron un récord de 63.610 millones de dólares en el primer trimestre fiscal, cerrado el 3 de diciembre, frente a 54.230 millones del trimestre anterior y 13.640 millones de hace un año. El beneficio por acción ajustado fue de 39,93 dólares y el contable de 41,19, ambos por encima del techo de su propia previsión. Para el segundo trimestre espera unos 68.000 millones de ingresos, con un margen bruto cercano al 87%.'),
 'pt': ('Micron tem receita recorde de US$ 63,61 bilhões e projeta cerca de US$ 68 bilhões no próximo trimestre',
        'A fabricante de memórias encerrou em 3 de dezembro o primeiro trimestre fiscal de 2027 com receita de US$ 63,61 bilhões, contra US$ 54,23 bilhões no trimestre anterior e US$ 13,64 bilhões um ano antes. O lucro ajustado por ação foi de US$ 39,93, acima do teto da própria projeção, e a margem bruta ajustada ficou em 87,0%. Para o segundo trimestre, a Micron espera receita de cerca de US$ 68 bilhões e lucro ajustado de US$ 43,50 por ação.'),
 'de': ('Micron mit Rekordumsatz von 63,61 Milliarden Dollar – Prognose von rund 68 Milliarden für das nächste Quartal',
        'Im ersten Geschäftsquartal 2027 bis zum 3. Dezember setzte Micron 63,61 Milliarden Dollar um, nach 54,23 Milliarden im Vorquartal und 13,64 Milliarden vor einem Jahr. Der Nettogewinn nach US-GAAP betrug 47,21 Milliarden Dollar oder 41,19 Dollar je Aktie, bereinigt waren es 39,93 Dollar – beides über der Obergrenze der eigenen Prognose. Für das zweite Quartal erwartet der Speicherchiphersteller rund 68 Milliarden Dollar Umsatz bei einer Bruttomarge von etwa 87 %.'),
 'fr': ('Micron publie un chiffre d’affaires record de 63,61 milliards de dollars et vise environ 68 milliards au trimestre suivant',
        'Au premier trimestre de son exercice 2027, clos le 3 décembre, Micron a réalisé 63,61 milliards de dollars de chiffre d’affaires, contre 54,23 milliards le trimestre précédent et 13,64 milliards un an plus tôt. Le bénéfice ajusté par action atteint 39,93 dollars et le bénéfice comptable 41,19 dollars, au-dessus du haut de sa fourchette de prévision. Le groupe table sur environ 68 milliards de dollars au deuxième trimestre, avec une marge brute d’environ 87 %.'),
 'it': ('Micron, ricavi record per 63,61 miliardi di dollari e una previsione di circa 68 miliardi per il trimestre successivo',
        'Nel primo trimestre fiscale 2027, chiuso il 3 dicembre, i ricavi di Micron sono saliti a 63,61 miliardi di dollari, contro 54,23 miliardi del trimestre precedente e 13,64 miliardi di un anno prima. L’utile rettificato per azione è stato di 39,93 dollari, quello contabile di 41,19, entrambi oltre il massimo indicato dalla società. Per il secondo trimestre Micron prevede ricavi per circa 68 miliardi e un utile rettificato di 43,50 dollari per azione.'),
 'tr': ('Micron 63,61 milyar dolarla rekor gelir açıkladı, gelecek çeyrek için yaklaşık 68 milyar dolar bekliyor',
        'Bellek çipi üreticisi Micron’un 3 Aralık’ta biten 2027 mali yılı ilk çeyrek geliri 63,61 milyar dolar oldu; bu rakam önceki çeyrekte 54,23 milyar, bir yıl önce 13,64 milyar dolardı. Düzeltilmiş hisse başı kâr 39,93 dolar, yasal hisse başı kâr 41,19 dolar oldu ve ikisi de şirketin kendi tahmin aralığının üst sınırını aştı. Şirket ikinci çeyrek için yaklaşık 68 milyar dolar gelir ve yaklaşık %87 brüt marj öngörüyor.'),
 'ja': ('マイクロン、売上高が過去最高の636億1000万ドル　次の四半期は約680億ドルを予想',
        'マイクロンの12月3日までの2027年度第1四半期の売上高は636億1000万ドルで、前の四半期の542億3000万ドル、1年前の136億4000万ドルを上回り過去最高になりました。調整後の1株利益は39.93ドル、会計上の1株利益は41.19ドルで、いずれも会社予想の上限を超えました。第2四半期は売上高約680億ドル、粗利益率約87％、調整後の1株利益43.50ドルを見込んでいます。'),
 'ko': ('마이크론 매출 636억1,000만 달러로 사상 최대, 다음 분기 약 680억 달러 전망',
        '마이크론의 12월 3일 마감 2027 회계연도 1분기 매출은 636억1,000만 달러로 직전 분기 542억3,000만 달러, 1년 전 136억4,000만 달러를 넘어 사상 최대를 기록했습니다. 조정 주당순이익은 39.93달러, 회계 기준 주당순이익은 41.19달러로 모두 회사 전망의 상단을 넘었습니다. 회사는 2분기 매출 약 680억 달러, 총이익률 약 87%, 조정 주당순이익 43.50달러를 예상합니다.'),
 'id': ('Pendapatan Micron cetak rekor US$63,61 miliar, kuartal berikutnya diperkirakan sekitar US$68 miliar',
        'Produsen cip memori Micron membukukan pendapatan US$63,61 miliar pada kuartal pertama tahun fiskal 2027 yang berakhir 3 Desember, naik dari US$54,23 miliar di kuartal sebelumnya dan US$13,64 miliar setahun lalu. Laba per saham yang disesuaikan mencapai US$39,93 dan laba akuntansi US$41,19, keduanya di atas batas atas proyeksi perusahaan. Untuk kuartal kedua, Micron memperkirakan pendapatan sekitar US$68 miliar dengan margin kotor sekitar 87%.'),
 'vi': ('Doanh thu Micron đạt kỷ lục 63,61 tỷ USD, dự báo quý tới khoảng 68 tỷ USD',
        'Trong quý I tài khóa 2027 kết thúc ngày 3/12, Micron đạt doanh thu 63,61 tỷ USD, so với 54,23 tỷ USD quý trước và 13,64 tỷ USD một năm trước. Lợi nhuận điều chỉnh mỗi cổ phiếu là 39,93 USD và lợi nhuận kế toán 41,19 USD, đều vượt mức cao nhất trong dự báo của chính công ty. Cho quý II, Micron dự kiến doanh thu khoảng 68 tỷ USD, biên lợi nhuận gộp khoảng 87% và lợi nhuận điều chỉnh 43,50 USD mỗi cổ phiếu.'),
 'ar': ('إيرادات مايكرون تبلغ مستوى قياسياً عند 63.61 مليار دولار وتوقعات بنحو 68 ملياراً للربع المقبل',
        'بلغت إيرادات مايكرون، أكبر شركة أمريكية لرقائق الذاكرة، 63.61 مليار دولار في الربع الأول من سنتها المالية 2027 المنتهي في 3 ديسمبر، مقابل 54.23 مليار دولار في الربع السابق و13.64 مليار دولار قبل عام. وبلغت ربحية السهم المعدلة 39.93 دولار والمحاسبية 41.19 دولار، وكلتاهما فوق أعلى حدود توقعات الشركة. وتتوقع الشركة للربع الثاني إيرادات بنحو 68 مليار دولار وهامشاً إجمالياً يقارب 87%.'),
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
