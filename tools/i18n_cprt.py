"""Copart Q1 FY2027 (reported 1 Dec 2026): headline + takeaway in 12 languages, written natively.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re
T, D = 'CPRT', '2026-12-01'
L = {
 'es': ("Los ingresos de Copart suben un 4,8%, pero el beneficio cae un 19% por la compra de ACV, menos ingresos por intereses y márgenes más débiles en EE. UU.",
        "Los ingresos crecieron un 4,8%, hasta 1.211 millones de dólares, en el trimestre cerrado el 31 de octubre, pero el beneficio neto cayó un 19%, hasta 327 millones, y el BPA diluido bajó de 0,41 a 0,35 dólares (0,37 ajustado). El beneficio operativo en EE. UU. retrocedió un 19% y el internacional subió un 9%. Copart cerró la compra de ACV el 16 de octubre, con un desembolso de unos 1.660 millones en efectivo, y recompró acciones por 720 millones."),
 'pt': ("Receita da Copart sobe 4,8%, mas o lucro cai 19% com a compra da ACV, menos receita financeira e margens mais fracas nos EUA",
        "A receita cresceu 4,8%, para US$ 1,21 bilhão, no trimestre encerrado em 31 de outubro, mas o lucro líquido caiu 19%, para US$ 327 milhões, e o lucro por ação diluído recuou de US$ 0,41 para US$ 0,35 (US$ 0,37 ajustado). O lucro operacional nos EUA caiu 19%, e o internacional subiu 9%. A Copart concluiu a compra da ACV em 16 de outubro, pagando cerca de US$ 1,66 bilhão em dinheiro, e recomprou US$ 720 milhões em ações."),
 'de': ("Copart steigert den Umsatz um 4,8 %, der Gewinn fällt aber um 19 % – belastet durch die ACV-Übernahme, geringere Zinserträge und schwächere US-Margen",
        "Der Umsatz stieg im Quartal bis 31. Oktober um 4,8 % auf 1,21 Mrd. $, der Nettogewinn fiel jedoch um 19 % auf 327 Mio. $ und das verwässerte Ergebnis je Aktie von 0,41 auf 0,35 $ (bereinigt 0,37 $). Das operative Ergebnis in den USA sank um 19 %, international stieg es um 9 %. Copart schloss die Übernahme von ACV am 16. Oktober ab, zahlte dafür rund 1,66 Mrd. $ in bar und kaufte für 720 Mio. $ eigene Aktien zurück."),
 'fr': ("Le chiffre d’affaires de Copart progresse de 4,8 %, mais le bénéfice recule de 19 % sous l’effet du rachat d’ACV, de produits d’intérêts en baisse et de marges américaines plus faibles",
        "Le chiffre d’affaires a augmenté de 4,8 %, à 1,21 milliard de dollars, au trimestre clos le 31 octobre, mais le bénéfice net a reculé de 19 %, à 327 millions, et le BPA dilué est passé de 0,41 à 0,35 $ (0,37 $ ajusté). Le résultat d’exploitation a baissé de 19 % aux États-Unis et progressé de 9 % à l’international. Copart a finalisé le rachat d’ACV le 16 octobre pour environ 1,66 milliard de dollars en numéraire et a racheté pour 720 millions de dollars d’actions."),
 'it': ("I ricavi di Copart crescono del 4,8%, ma l’utile scende del 19% per l’acquisizione di ACV, i minori interessi attivi e i margini più deboli negli Stati Uniti",
        "I ricavi sono saliti del 4,8%, a 1,21 miliardi di dollari, nel trimestre chiuso il 31 ottobre, ma l’utile netto è sceso del 19%, a 327 milioni, e l’EPS diluito è passato da 0,41 a 0,35 dollari (0,37 rettificato). L’utile operativo negli Stati Uniti è calato del 19%, quello internazionale è salito del 9%. Copart ha completato l’acquisizione di ACV il 16 ottobre, pagando circa 1,66 miliardi in contanti, e ha riacquistato azioni per 720 milioni."),
 'tr': ("Copart’ın geliri %4,8 arttı ama ACV satın alması, düşen faiz geliri ve zayıflayan ABD marjları nedeniyle kâr %19 geriledi",
        "31 Ekim’de biten çeyrekte gelir %4,8 artışla 1,21 milyar dolara çıktı, ancak net kâr %19 düşüşle 327 milyon dolara indi; seyreltilmiş hisse başına kâr 0,41 dolardan 0,35 dolara geriledi (düzeltilmiş 0,37 dolar). ABD’de faaliyet kârı %19 azalırken yurt dışında %9 arttı. Copart, ACV satın almasını 16 Ekim’de yaklaşık 1,66 milyar dolar nakitle tamamladı ve 720 milyon dolarlık hisse geri aldı."),
 'ja': ("コパートは売上高4.8%増も純利益は19%減、ACV買収と受取利息の減少、米国の利益率低下が重荷",
        "10月31日までの四半期の売上高は4.8%増の12.1億ドルでしたが、純利益は19%減の3.27億ドル、希薄化後EPSは0.41ドルから0.35ドル(調整後0.37ドル)に低下しました。米国の営業利益は19%減、海外は9%増でした。コパートは10月16日にACVの買収を完了し、現金で約16.6億ドルを支払ったほか、7.2億ドルの自社株買いを実施しました。"),
 'ko': ("코파트 매출 4.8% 늘었지만 순이익 19% 감소, ACV 인수와 이자수익 감소, 미국 수익성 약화가 부담",
        "10월 31일로 끝난 분기 매출은 4.8% 늘어난 12억 1,000만 달러였지만 순이익은 19% 줄어든 3억 2,700만 달러, 희석 주당순이익은 0.41달러에서 0.35달러(조정 0.37달러)로 낮아졌습니다. 미국 영업이익은 19% 줄었고 해외는 9% 늘었습니다. 코파트는 10월 16일 ACV 인수를 마무리하며 현금 약 16억 6,000만 달러를 지급했고, 7억 2,000만 달러어치 자사주를 매입했습니다."),
 'id': ("Pendapatan Copart naik 4,8%, tetapi laba turun 19% akibat akuisisi ACV, pendapatan bunga yang menyusut, dan margin AS yang melemah",
        "Pendapatan kuartal yang berakhir 31 Oktober naik 4,8% menjadi US$1,21 miliar, tetapi laba bersih turun 19% menjadi US$327 juta dan EPS dilusian turun dari US$0,41 menjadi US$0,35 (disesuaikan US$0,37). Laba operasi di AS turun 19%, sementara di luar negeri naik 9%. Copart menuntaskan akuisisi ACV pada 16 Oktober dengan pembayaran tunai sekitar US$1,66 miliar dan membeli kembali saham senilai US$720 juta."),
 'vi': ("Doanh thu Copart tăng 4,8% nhưng lợi nhuận giảm 19% vì thương vụ ACV, thu nhập lãi giảm và biên lợi nhuận tại Mỹ yếu đi",
        "Doanh thu quý kết thúc ngày 31/10 tăng 4,8% lên 1,21 tỷ USD, nhưng lợi nhuận ròng giảm 19% xuống 327 triệu USD và EPS pha loãng giảm từ 0,41 xuống 0,35 USD (0,37 USD sau điều chỉnh). Lợi nhuận hoạt động tại Mỹ giảm 19%, còn ở nước ngoài tăng 9%. Copart hoàn tất thương vụ mua ACV ngày 16/10, trả khoảng 1,66 tỷ USD tiền mặt, và mua lại 720 triệu USD cổ phiếu."),
 'fa': ("درآمد کوپارت 4.8 درصد بالا رفت، اما سودش 19 درصد کم شد؛ خرید شرکت ای‌سی‌وی، کاهش درآمد بهره و افت حاشیه‌ی سود در آمریکا اثر گذاشت",
        "درآمد فصل منتهی به 31 اکتبر با 4.8% رشد به 1.21 میلیارد دلار رسید، اما سود خالص 19% کم شد و به 327 میلیون دلار رسید و سود رقیق‌شده‌ی هر سهم از 0.41 به 0.35 دلار کاهش یافت (تعدیل‌شده 0.37 دلار). سود عملیاتی در آمریکا 19% کم شد و در بخش بین‌المللی 9% بیشتر شد. کوپارت خرید شرکت ای‌سی‌وی را 16 اکتبر با حدود 1.66 میلیارد دلار پول نقد تمام کرد و 720 میلیون دلار از سهام خودش را بازخرید کرد."),
 'ar': ("إيرادات كوبارت ترتفع 4.8% لكن أرباحها تتراجع 19% بفعل صفقة إيه سي في وتراجع دخل الفوائد وضعف الهوامش في أمريكا",
        "نمت الإيرادات 4.8% إلى 1.21 مليار دولار في الربع المنتهي في 31 أكتوبر، لكن صافي الربح تراجع 19% إلى 327 مليون دولار، وانخفضت ربحية السهم المخففة من 0.41 إلى 0.35 دولار (0.37 دولار معدّلة). وتراجع الربح التشغيلي في أمريكا 19% وارتفع في الأسواق الدولية 9%. وأتمت كوبارت الاستحواذ على إيه سي في في 16 أكتوبر بنحو 1.66 مليار دولار نقداً، وأعادت شراء أسهم بقيمة 720 مليون دولار."),
}
FA_DIG = str.maketrans('0123456789%', '۰۱۲۳۴۵۶۷۸۹٪')
def fa_num(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '٬', s)
    return s.translate(FA_DIG)

if __name__ == '__main__':
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang, (h, tk) in L.items():
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        if lang == 'fa':
            h, tk = fa_num(h), fa_num(tk)
        if lang in ('fa', 'ar'):
            assert not re.search(r'[A-Za-z]|حلال|حرام|شرع', h + tk), lang
        doc.setdefault('earn', {})[T] = {'d': D, 'headline': h, 'takeaway': tk}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, len(doc['earn']))
