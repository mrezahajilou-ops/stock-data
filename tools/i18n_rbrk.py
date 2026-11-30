"""Rubrik Q3 FY2027 (reported 30 Nov 2026 after the close): headline + takeaway in 12 languages, written natively.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re
T, D = 'RBRK', '2026-11-30'
L = {
 'es': ("Rubrik supera todos sus objetivos y eleva su previsión anual, pero el menor crecimiento del nuevo ARR hunde la acción un 8% tras el cierre",
        "Los ingresos crecieron un 32%, hasta 461,5 millones de dólares, y el BPA ajustado fue de 0,27 dólares, frente a los 0,08 dólares y 430 millones esperados. El ARR de suscripción subió un 32%, hasta 1.780 millones, pero el nuevo ARR neto creció un 25%, tras un 35% en el segundo trimestre. Rubrik elevó su previsión anual de ingresos a 1.732–1.734 millones y la de BPA ajustado a 0,70–0,72 dólares."),
 'pt': ("Rubrik supera todas as metas e eleva a projeção anual, mas crescimento menor do novo ARR derruba a ação em 8% após o fechamento",
        "A receita cresceu 32%, para US$ 461,5 milhões, e o lucro ajustado por ação foi de US$ 0,27, ante US$ 0,08 e US$ 430 milhões esperados. O ARR de assinaturas subiu 32%, para US$ 1,78 bilhão, mas o novo ARR líquido cresceu 25%, depois de 35% no segundo trimestre. A Rubrik elevou a projeção anual de receita para US$ 1,732–1,734 bilhão e a de lucro ajustado por ação para US$ 0,70–0,72."),
 'de': ("Rubrik übertrifft alle Ziele und hebt die Jahresprognose an – doch langsameres Neugeschäft beim ARR schickt die Aktie nachbörslich rund 8 % ins Minus",
        "Der Umsatz stieg um 32 % auf 461,5 Mio. $, der bereinigte Gewinn je Aktie lag bei 0,27 $ – erwartet waren 0,08 $ und 430 Mio. $ Umsatz. Der wiederkehrende Abo-Umsatz (ARR) wuchs um 32 % auf 1,78 Mrd. $, der neu hinzugekommene ARR aber nur um 25 % nach 35 % im zweiten Quartal. Rubrik erhöhte die Jahresprognose für den Umsatz auf 1,732–1,734 Mrd. $ und für den bereinigten Gewinn je Aktie auf 0,70–0,72 $."),
 'fr': ("Rubrik dépasse tous ses objectifs et relève sa prévision annuelle, mais le ralentissement du nouvel ARR fait chuter l’action d’environ 8 % après la clôture",
        "Le chiffre d’affaires a progressé de 32 %, à 461,5 M$, et le BPA ajusté a atteint 0,27 $, contre 0,08 $ et 430 M$ attendus. L’ARR d’abonnement a grimpé de 32 %, à 1,78 Md$, mais le nouvel ARR net n’a progressé que de 25 %, après 35 % au deuxième trimestre. Rubrik a relevé sa prévision annuelle de chiffre d’affaires à 1,732–1,734 Md$ et de BPA ajusté à 0,70–0,72 $."),
 'it': ("Rubrik batte tutti gli obiettivi e alza le stime annuali, ma la crescita più lenta del nuovo ARR fa scendere il titolo dell’8% dopo la chiusura",
        "I ricavi sono saliti del 32%, a 461,5 milioni di dollari, e l’utile rettificato per azione è stato di 0,27 dollari, contro 0,08 dollari e 430 milioni attesi. L’ARR da abbonamenti è cresciuto del 32%, a 1,78 miliardi, ma il nuovo ARR netto è salito del 25%, dopo il 35% del secondo trimestre. Rubrik ha alzato la previsione annuale dei ricavi a 1,732–1,734 miliardi e dell’utile rettificato per azione a 0,70–0,72 dollari."),
 'tr': ("Rubrik tüm hedefleri aştı ve yıllık beklentisini yükseltti, ancak yeni ARR büyümesinin yavaşlaması hisseyi kapanış sonrası yaklaşık %8 düşürdü",
        "Gelir %32 artarak 461,5 milyon dolara çıktı, düzeltilmiş hisse başına kâr 0,27 dolar oldu; beklenti 0,08 dolar ve 430 milyon dolardı. Abonelik ARR’si %32 artışla 1,78 milyar dolara ulaştı, ancak net yeni ARR ikinci çeyrekteki %35’in ardından %25 büyüdü. Rubrik yıllık gelir beklentisini 1,732–1,734 milyar dolara, düzeltilmiş hisse başına kâr beklentisini 0,70–0,72 dolara yükseltti."),
 'ja': ("ルーブリク、全目標を上回り通期見通しを上方修正　新規ARRの伸び鈍化で株価は時間外で約8％下落",
        "売上高は前年同期比32％増の4億6150万ドル、調整後1株利益は0.27ドルで、市場予想の0.08ドル、売上高4億3000万ドルを上回った。サブスクリプションARRは32％増の17.8億ドルだったが、純新規ARRの伸びは第2四半期の35％から25％に鈍化した。通期の売上高見通しは17.32億〜17.34億ドル、調整後1株利益は0.70〜0.72ドルに引き上げた。"),
 'ko': ("루브릭, 모든 목표 웃돌고 연간 전망 상향… 신규 ARR 증가세 둔화에 시간외 주가 약 8% 하락",
        "매출은 32% 늘어난 4억 6,150만 달러, 조정 주당순이익은 0.27달러로 시장 예상치 0.08달러와 매출 4억 3,000만 달러를 웃돌았다. 구독 ARR은 32% 증가한 17억 8,000만 달러였지만, 순신규 ARR 증가율은 2분기 35%에서 25%로 낮아졌다. 루브릭은 연간 매출 전망을 17억 3,200만~17억 3,400만 달러로, 조정 주당순이익 전망을 0.70~0.72달러로 올렸다."),
 'id': ("Rubrik melampaui semua target dan menaikkan proyeksi tahunan, tetapi melambatnya ARR baru membuat saham turun sekitar 8% setelah penutupan",
        "Pendapatan naik 32% menjadi US$461,5 juta dan laba per saham yang disesuaikan US$0,27, di atas perkiraan US$0,08 dan pendapatan US$430 juta. ARR langganan tumbuh 32% menjadi US$1,78 miliar, tetapi ARR baru bersih hanya tumbuh 25% setelah 35% pada kuartal kedua. Rubrik menaikkan proyeksi pendapatan tahunan menjadi US$1,732–1,734 miliar dan laba per saham yang disesuaikan menjadi US$0,70–0,72."),
 'vi': ("Rubrik vượt mọi mục tiêu và nâng dự báo cả năm, nhưng ARR mới tăng chậm lại khiến cổ phiếu giảm khoảng 8% sau giờ giao dịch",
        "Doanh thu tăng 32% lên 461,5 triệu USD và lợi nhuận điều chỉnh trên mỗi cổ phiếu đạt 0,27 USD, vượt mức dự báo 0,08 USD và doanh thu 430 triệu USD. ARR thuê bao tăng 32% lên 1,78 tỷ USD, nhưng ARR mới ròng chỉ tăng 25%, sau mức 35% trong quý II. Rubrik nâng dự báo doanh thu cả năm lên 1,732–1,734 tỷ USD và lợi nhuận điều chỉnh trên mỗi cổ phiếu lên 0,70–0,72 USD."),
 'fa': ("روبریک از همه‌ی هدف‌هایش جلو زد و پیش‌بینی سالانه را بالا برد، اما کندتر شدن رشد درآمد تکرارشونده‌ی تازه سهم را بعد از بسته شدن بازار حدود 8% پایین برد",
        "درآمد با 32% رشد به 461.5 میلیون دلار رسید و سود تعدیل‌شده‌ی هر سهم 0.27 دلار بود، در برابر انتظار 0.08 دلار و درآمد 430 میلیون دلار. درآمد تکرارشونده‌ی سالانه‌ی اشتراک‌ها 32% رشد کرد و به 1.78 میلیارد دلار رسید، اما رشد درآمد تکرارشونده‌ی تازه از 35% در فصل دوم به 25% کم شد. روبریک پیش‌بینی درآمد سالانه را به 1.732 تا 1.734 میلیارد دلار و سود تعدیل‌شده‌ی هر سهم را به 0.70 تا 0.72 دلار بالا برد."),
 'ar': ("روبريك تتجاوز كل أهدافها وترفع توقعاتها السنوية، لكن تباطؤ نمو الإيرادات المتكررة الجديدة يهبط بالسهم نحو 8% بعد الإغلاق",
        "ارتفعت الإيرادات 32% إلى 461.5 مليون دولار، وبلغ ربح السهم المعدل 0.27 دولار مقابل توقعات عند 0.08 دولار وإيرادات 430 مليون دولار. ونمت الإيرادات السنوية المتكررة من الاشتراكات 32% إلى 1.78 مليار دولار، لكن نمو الإيرادات المتكررة الجديدة الصافية تباطأ إلى 25% بعد 35% في الربع الثاني. ورفعت روبريك توقعاتها لإيرادات العام إلى ما بين 1.732 و1.734 مليار دولار، ولربح السهم المعدل إلى ما بين 0.70 و0.72 دولار."),
}
FA_DIG = str.maketrans('0123456789%', '۰۱۲۳۴۵۶۷۸۹٪')
def fa_num(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '٬', s)
    s = re.sub(r'(?<=\d)\.(?=\d)', '٫', s)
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
        if lang == 'ar':
            assert not re.search('[پچژگک]', h + tk), lang
        doc.setdefault('earn', {})[T] = {'d': D, 'headline': h, 'takeaway': tk}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, len(doc['earn']))
