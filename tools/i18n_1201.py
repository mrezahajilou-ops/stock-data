"""Results reported 1 Dec 2026 (MRVL, OKTA, NTAP, MDB) and movers of 1 Dec 2026 (PCVX, BE, RBRK):
earnings headline + takeaway in 12 languages, movers in fa/es/tr/ar, written natively.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re
D = '2026-12-01'
EARN = {
 'MRVL': {
  'es': ("Marvell logra ingresos récord de 3.155 millones de dólares con un salto del 75% en centros de datos y prevé 3.900 millones",
         "Los ingresos crecieron un 52%, hasta un récord de 3.155 millones de dólares, y el BPA ajustado fue de 1,11 dólares, frente a 0,76 dólares un año antes. Las ventas a centros de datos subieron un 75%, hasta 2.650 millones, el 84% del total. Para el cuarto trimestre Marvell prevé ingresos de 3.900 millones, con un margen del 5%, y un BPA ajustado de 1,47 dólares."),
  'pt': ("Marvell tem receita recorde de US$ 3,155 bilhões com salto de 75% em data centers e projeta US$ 3,9 bilhões",
         "A receita cresceu 52%, para o recorde de US$ 3,155 bilhões, e o lucro ajustado por ação foi de US$ 1,11, ante US$ 0,76 um ano antes. A receita de data centers subiu 75%, para US$ 2,65 bilhões, 84% do total. Para o quarto trimestre, a Marvell projeta receita de US$ 3,9 bilhões, com margem de 5% para mais ou para menos, e lucro ajustado por ação de US$ 1,47."),
  'de': ("Marvell erzielt Rekordumsatz von 3,155 Mrd. $ – Rechenzentrumsgeschäft wächst um 75 %, Ausblick 3,9 Mrd. $",
         "Der Umsatz stieg um 52 % auf den Rekordwert von 3,155 Mrd. $, der bereinigte Gewinn je Aktie lag bei 1,11 $ nach 0,76 $ im Vorjahr. Das Rechenzentrumsgeschäft wuchs um 75 % auf 2,65 Mrd. $ und macht 84 % des Umsatzes aus. Für das vierte Quartal erwartet Marvell 3,9 Mrd. $ Umsatz (plus/minus 5 %) und einen bereinigten Gewinn je Aktie von 1,47 $."),
  'fr': ("Marvell signe un chiffre d’affaires record de 3,155 Md$, porté par un bond de 75 % des centres de données, et vise 3,9 Md$",
         "Le chiffre d’affaires a progressé de 52 %, à un record de 3,155 Md$, et le BPA ajusté a atteint 1,11 $, contre 0,76 $ un an plus tôt. Les centres de données ont bondi de 75 %, à 2,65 Md$, soit 84 % du total. Pour le quatrième trimestre, Marvell prévoit 3,9 Md$ de chiffre d’affaires, à 5 % près, et un BPA ajusté de 1,47 $."),
  'it': ("Marvell, ricavi record per 3,155 miliardi di dollari con un balzo del 75% nei data center e previsione di 3,9 miliardi",
         "I ricavi sono saliti del 52%, al record di 3,155 miliardi di dollari, e l’utile rettificato per azione è stato di 1,11 dollari, contro 0,76 dollari un anno prima. I ricavi dai data center sono cresciuti del 75%, a 2,65 miliardi, l’84% del totale. Per il quarto trimestre Marvell prevede ricavi di 3,9 miliardi, più o meno il 5%, e un utile rettificato per azione di 1,47 dollari."),
  'tr': ("Marvell, veri merkezlerindeki %75’lik sıçramayla 3,155 milyar dolarlık rekor gelir açıkladı ve 3,9 milyar dolar öngördü",
         "Gelir %52 artışla 3,155 milyar dolarlık rekora ulaştı, düzeltilmiş hisse başına kâr bir yıl önceki 0,76 dolardan 1,11 dolara çıktı. Veri merkezi geliri %75 artışla 2,65 milyar dolara yükseldi ve toplamın %84’ünü oluşturdu. Marvell dördüncü çeyrek için ±%5 aralıkla 3,9 milyar dolar gelir ve 1,47 dolar düzeltilmiş hisse başına kâr bekliyor."),
  'ja': ("マーベル、データセンター75％増で過去最高の売上高31.55億ドル　次四半期は39億ドルを予想",
         "売上高は前年同期比52％増の31.55億ドルと過去最高を更新し、調整後1株利益は前年の0.76ドルから1.11ドルに増えた。データセンター向けは75％増の26.5億ドルで、売上高の84％を占めた。第4四半期の売上高は39億ドル（上下5％）、調整後1株利益は1.47ドルを見込む。"),
  'ko': ("마벨, 데이터센터 75% 급증에 사상 최대 매출 31억 5,500만 달러… 다음 분기 39억 달러 전망",
         "매출은 52% 늘어난 31억 5,500만 달러로 사상 최대를 기록했고, 조정 주당순이익은 1년 전 0.76달러에서 1.11달러로 증가했다. 데이터센터 매출은 75% 증가한 26억 5,000만 달러로 전체의 84%를 차지했다. 마벨은 4분기 매출을 39억 달러(±5%), 조정 주당순이익을 1.47달러로 제시했다."),
  'id': ("Marvell cetak pendapatan rekor US$3,155 miliar berkat lonjakan 75% pusat data dan proyeksikan US$3,9 miliar",
         "Pendapatan naik 52% menjadi rekor US$3,155 miliar dan laba per saham yang disesuaikan US$1,11, dibanding US$0,76 setahun sebelumnya. Pendapatan pusat data tumbuh 75% menjadi US$2,65 miliar, 84% dari total. Untuk kuartal keempat Marvell memproyeksikan pendapatan US$3,9 miliar, plus minus 5%, dan laba per saham yang disesuaikan US$1,47."),
  'vi': ("Marvell đạt doanh thu kỷ lục 3,155 tỷ USD nhờ mảng trung tâm dữ liệu tăng 75%, dự báo 3,9 tỷ USD quý tới",
         "Doanh thu tăng 52% lên mức kỷ lục 3,155 tỷ USD, lợi nhuận điều chỉnh trên mỗi cổ phiếu đạt 1,11 USD so với 0,76 USD một năm trước. Doanh thu trung tâm dữ liệu tăng 75% lên 2,65 tỷ USD, chiếm 84% tổng doanh thu. Marvell dự báo doanh thu quý IV đạt 3,9 tỷ USD, cộng trừ 5%, và lợi nhuận điều chỉnh 1,47 USD mỗi cổ phiếu."),
  'fa': ("مارول با جهش 75 درصدی فروش به مراکز داده به درآمد رکورد 3.155 میلیارد دلار رسید و برای فصل بعد 3.9 میلیارد پیش‌بینی کرد",
         "درآمد با 52% رشد به رکورد 3.155 میلیارد دلار رسید و سود تعدیل‌شده‌ی هر سهم 1.11 دلار بود، در برابر 0.76 دلار یک سال پیش. درآمد مراکز داده 75% بالا رفت و به 2.65 میلیارد دلار رسید که 84% کل فروش است. مارول برای فصل چهارم درآمد 3.9 میلیارد دلار با 5% بالا و پایین و سود تعدیل‌شده‌ی 1.47 دلار برای هر سهم پیش‌بینی کرده است."),
  'ar': ("مارفيل تحقق إيرادات قياسية عند 3.155 مليار دولار مع قفزة 75% في مراكز البيانات وتتوقع 3.9 مليار دولار",
         "ارتفعت الإيرادات 52% إلى مستوى قياسي عند 3.155 مليار دولار، وبلغ ربح السهم المعدل 1.11 دولار مقابل 0.76 دولار قبل عام. ونمت إيرادات مراكز البيانات 75% إلى 2.65 مليار دولار، أي 84% من الإجمالي. وتتوقع مارفيل للربع الرابع إيرادات 3.9 مليار دولار بهامش 5% صعوداً أو هبوطاً، وربحاً معدلاً للسهم عند 1.47 دولار."),
 },
 'OKTA': {
  'es': ("Okta supera su previsión con 834 millones de dólares en ingresos, sus obligaciones pendientes superan los 5.000 millones y eleva su guía anual",
         "Los ingresos crecieron un 12%, hasta 834 millones de dólares, por encima de los 813–817 millones previstos, y el BPA ajustado fue de 1,04 dólares, frente a 0,82. Las obligaciones de desempeño pendientes subieron un 17%, hasta 5.019 millones, por primera vez por encima de 5.000 millones. Okta elevó su previsión de ingresos anuales a 3.241–3.245 millones y prevé 837–841 millones en el cuarto trimestre."),
  'pt': ("Okta supera a própria projeção com receita de US$ 834 milhões, obrigações a cumprir passam de US$ 5 bilhões e guia anual sobe",
         "A receita cresceu 12%, para US$ 834 milhões, acima da projeção de US$ 813–817 milhões, e o lucro ajustado por ação foi de US$ 1,04, ante US$ 0,82. As obrigações de desempenho remanescentes subiram 17%, para US$ 5,019 bilhões, pela primeira vez acima de US$ 5 bilhões. A Okta elevou a projeção de receita anual para US$ 3,241–3,245 bilhões e espera US$ 837–841 milhões no quarto trimestre."),
  'de': ("Okta übertrifft eigene Prognose mit 834 Mio. $ Umsatz – Auftragsbestand erstmals über 5 Mrd. $, Jahresausblick angehoben",
         "Der Umsatz stieg um 12 % auf 834 Mio. $ und lag damit über der eigenen Prognose von 813–817 Mio. $; der bereinigte Gewinn je Aktie erreichte 1,04 $ nach 0,82 $. Die verbleibenden Leistungsverpflichtungen wuchsen um 17 % auf 5,019 Mrd. $ und überschritten erstmals 5 Mrd. $. Okta hob die Umsatzprognose für das Gesamtjahr auf 3,241–3,245 Mrd. $ an und erwartet im vierten Quartal 837–841 Mio. $."),
  'fr': ("Okta dépasse sa prévision avec 834 M$ de chiffre d’affaires, ses obligations restantes passent les 5 Md$ et il relève sa prévision annuelle",
         "Le chiffre d’affaires a progressé de 12 %, à 834 M$, au-dessus de la fourchette prévue de 813–817 M$, et le BPA ajusté a atteint 1,04 $, contre 0,82 $. Les obligations de prestation restantes ont augmenté de 17 %, à 5,019 Md$, au-dessus de 5 Md$ pour la première fois. Okta a relevé sa prévision annuelle de chiffre d’affaires à 3,241–3,245 Md$ et attend 837–841 M$ au quatrième trimestre."),
  'it': ("Okta batte le proprie stime con 834 milioni di dollari di ricavi, gli obblighi residui superano i 5 miliardi e alza la guida annuale",
         "I ricavi sono saliti del 12%, a 834 milioni di dollari, oltre la previsione di 813–817 milioni, e l’utile rettificato per azione è stato di 1,04 dollari, contro 0,82. Gli obblighi di prestazione residui sono cresciuti del 17%, a 5,019 miliardi, per la prima volta sopra i 5 miliardi. Okta ha alzato la previsione dei ricavi annuali a 3,241–3,245 miliardi e prevede 837–841 milioni nel quarto trimestre."),
  'tr': ("Okta 834 milyon dolarlık gelirle kendi tahminini aştı, kalan edim yükümlülükleri 5 milyar doları geçti ve yıllık beklentisini yükseltti",
         "Gelir %12 artışla 834 milyon dolara ulaşarak 813–817 milyon dolarlık beklentiyi aştı, düzeltilmiş hisse başına kâr 0,82 dolardan 1,04 dolara çıktı. Kalan edim yükümlülükleri %17 artışla 5,019 milyar dolara yükseldi ve ilk kez 5 milyar doları geçti. Okta yıllık gelir beklentisini 3,241–3,245 milyar dolara çıkardı ve dördüncü çeyrekte 837–841 milyon dolar bekliyor."),
  'ja': ("オクタ、売上高8.34億ドルで自社予想を上回る　残存履行義務が初の50億ドル超え、通期見通しを上方修正",
         "売上高は前年同期比12％増の8.34億ドルで、自社予想の8.13億〜8.17億ドルを上回った。調整後1株利益は0.82ドルから1.04ドルに増えた。残存履行義務は17％増の50.19億ドルと初めて50億ドルを超えた。通期の売上高見通しを32.41億〜32.45億ドルに引き上げ、第4四半期は8.37億〜8.41億ドルを見込む。"),
  'ko': ("옥타, 매출 8억 3,400만 달러로 자체 전망 상회… 잔여이행의무 첫 50억 달러 돌파, 연간 전망 상향",
         "매출은 12% 늘어난 8억 3,400만 달러로 회사 전망치 8억 1,300만~8억 1,700만 달러를 웃돌았고, 조정 주당순이익은 0.82달러에서 1.04달러로 늘었다. 잔여이행의무는 17% 증가한 50억 1,900만 달러로 처음 50억 달러를 넘었다. 옥타는 연간 매출 전망을 32억 4,100만~32억 4,500만 달러로 높였고 4분기 매출은 8억 3,700만~8억 4,100만 달러로 제시했다."),
  'id': ("Okta lampaui proyeksinya sendiri dengan pendapatan US$834 juta, kewajiban kinerja tersisa tembus US$5 miliar, panduan tahunan naik",
         "Pendapatan naik 12% menjadi US$834 juta, di atas proyeksi US$813–817 juta, dan laba per saham yang disesuaikan US$1,04, dibanding US$0,82. Kewajiban kinerja yang tersisa tumbuh 17% menjadi US$5,019 miliar, pertama kali di atas US$5 miliar. Okta menaikkan proyeksi pendapatan tahunan menjadi US$3,241–3,245 miliar dan memperkirakan US$837–841 juta pada kuartal keempat."),
  'vi': ("Okta vượt dự báo của chính mình với doanh thu 834 triệu USD, nghĩa vụ hợp đồng còn lại vượt 5 tỷ USD và nâng dự báo năm",
         "Doanh thu tăng 12% lên 834 triệu USD, cao hơn mức dự báo 813–817 triệu USD, lợi nhuận điều chỉnh trên mỗi cổ phiếu đạt 1,04 USD so với 0,82 USD. Nghĩa vụ hợp đồng còn lại tăng 17% lên 5,019 tỷ USD, lần đầu vượt 5 tỷ USD. Okta nâng dự báo doanh thu cả năm lên 3,241–3,245 tỷ USD và dự kiến 837–841 triệu USD trong quý IV."),
  'fa': ("اوکتا با درآمد 834 میلیون دلار از پیش‌بینی خودش جلو زد، تعهدات قراردادی باقی‌مانده از 5 میلیارد دلار گذشت و پیش‌بینی سالانه بالا رفت",
         "درآمد با 12% رشد به 834 میلیون دلار رسید و از پیش‌بینی 813 تا 817 میلیون دلاری شرکت بالاتر بود؛ سود تعدیل‌شده‌ی هر سهم هم از 0.82 به 1.04 دلار رسید. ارزش قراردادهای اشتراکی که هنوز درآمد نشده‌اند 17% رشد کرد و برای اولین بار از 5 میلیارد دلار گذشت و به 5.019 میلیارد رسید. اوکتا پیش‌بینی درآمد سالانه را به 3.241 تا 3.245 میلیارد دلار بالا برد و برای فصل چهارم 837 تا 841 میلیون دلار انتظار دارد."),
  'ar': ("أوكتا تتجاوز توقعاتها بإيرادات 834 مليون دولار، والتزامات الأداء المتبقية تتخطى 5 مليارات دولار، وترفع توقعات العام",
         "ارتفعت الإيرادات 12% إلى 834 مليون دولار، فوق توجيه الشركة بين 813 و817 مليون دولار، وبلغ ربح السهم المعدل 1.04 دولار مقابل 0.82 دولار. ونمت التزامات الأداء المتبقية 17% إلى 5.019 مليار دولار، متجاوزة 5 مليارات للمرة الأولى. ورفعت أوكتا توقعات إيرادات العام إلى ما بين 3.241 و3.245 مليار دولار، وتتوقع ما بين 837 و841 مليون دولار في الربع الرابع."),
 },
 'NTAP': {
  'es': ("NetApp dispara sus ingresos un 35%, hasta un récord de 2.300 millones de dólares, y eleva casi 1.000 millones su previsión anual",
         "Los ingresos crecieron un 35%, hasta un récord de 2.300 millones de dólares, por encima del rango previsto, y el BPA ajustado marcó un récord de 2,84 dólares, frente a 2,05. Las ventas de sistemas de almacenamiento totalmente flash subieron un 45%, hasta 1.480 millones, y la facturación un 39%. NetApp elevó su previsión de ingresos del año fiscal 2027 a 8.925–9.175 millones, desde 7.975–8.225 millones, y la de BPA ajustado a 11,10–11,40 dólares."),
  'pt': ("NetApp aumenta a receita em 35%, para o recorde de US$ 2,30 bilhões, e eleva a projeção anual em quase US$ 1 bilhão",
         "A receita cresceu 35%, para o recorde de US$ 2,30 bilhões, acima da faixa projetada, e o lucro ajustado por ação atingiu o recorde de US$ 2,84, ante US$ 2,05. As vendas de sistemas de armazenamento totalmente flash subiram 45%, para US$ 1,48 bilhão, e o faturamento 39%. A NetApp elevou a projeção de receita do ano fiscal 2027 para US$ 8,925–9,175 bilhões, de US$ 7,975–8,225 bilhões, e a de lucro ajustado por ação para US$ 11,10–11,40."),
  'de': ("NetApp steigert den Umsatz um 35 % auf Rekord von 2,30 Mrd. $ und hebt die Jahresprognose um fast 1 Mrd. $ an",
         "Der Umsatz stieg um 35 % auf den Rekordwert von 2,30 Mrd. $ und lag über der Prognosespanne; der bereinigte Gewinn je Aktie erreichte mit 2,84 $ nach 2,05 $ ebenfalls einen Rekord. Der Umsatz mit reinen Flash-Speichersystemen wuchs um 45 % auf 1,48 Mrd. $, die Rechnungsstellung um 39 %. NetApp hob die Umsatzprognose für das Geschäftsjahr 2027 von 7,975–8,225 Mrd. $ auf 8,925–9,175 Mrd. $ und den bereinigten Gewinn je Aktie auf 11,10–11,40 $ an."),
  'fr': ("NetApp fait bondir son chiffre d’affaires de 35 %, à un record de 2,30 Md$, et relève sa prévision annuelle de près de 1 Md$",
         "Le chiffre d’affaires a progressé de 35 %, à un record de 2,30 Md$, au-dessus de la fourchette prévue, et le BPA ajusté a atteint un record de 2,84 $, contre 2,05 $. Les ventes de baies de stockage 100 % flash ont bondi de 45 %, à 1,48 Md$, et la facturation de 39 %. NetApp a relevé sa prévision de chiffre d’affaires pour l’exercice 2027 à 8,925–9,175 Md$, contre 7,975–8,225 Md$, et celle de BPA ajusté à 11,10–11,40 $."),
  'it': ("NetApp aumenta i ricavi del 35%, al record di 2,30 miliardi di dollari, e alza la guida annuale di quasi 1 miliardo",
         "I ricavi sono saliti del 35%, al record di 2,30 miliardi di dollari, sopra la forchetta prevista, e l’utile rettificato per azione ha toccato il record di 2,84 dollari, contro 2,05. Le vendite di sistemi di archiviazione interamente flash sono cresciute del 45%, a 1,48 miliardi, e la fatturazione del 39%. NetApp ha alzato la previsione dei ricavi dell’esercizio 2027 a 8,925–9,175 miliardi, da 7,975–8,225 miliardi, e dell’utile rettificato per azione a 11,10–11,40 dollari."),
  'tr': ("NetApp geliri %35 artışla 2,30 milyar dolarlık rekora taşıdı ve yıllık beklentisini yaklaşık 1 milyar dolar yükseltti",
         "Gelir %35 artışla 2,30 milyar dolarlık rekora ulaştı ve beklenti aralığının üzerinde kaldı; düzeltilmiş hisse başına kâr 2,05 dolardan 2,84 dolarla rekor kırdı. Tamamen flash depolama sistemlerinin geliri %45 artışla 1,48 milyar dolara, faturalamalar %39 yükseldi. NetApp 2027 mali yılı gelir beklentisini 7,975–8,225 milyar dolardan 8,925–9,175 milyar dolara, düzeltilmiş hisse başına kâr beklentisini 11,10–11,40 dolara çıkardı."),
  'ja': ("ネットアップ、売上高35％増で過去最高の23億ドル　通期見通しを約10億ドル上方修正",
         "売上高は前年同期比35％増の23.0億ドルと過去最高で、会社予想の範囲を上回った。調整後1株利益も2.05ドルから2.84ドルと過去最高。オールフラッシュ・ストレージの売上高は45％増の14.8億ドル、請求額は39％増えた。2027年度の売上高見通しを79.75億〜82.25億ドルから89.25億〜91.75億ドルに、調整後1株利益を11.10〜11.40ドルに引き上げた。"),
  'ko': ("넷앱, 매출 35% 늘어 사상 최대 23억 달러… 연간 전망 약 10억 달러 상향",
         "매출은 35% 늘어난 23억 달러로 사상 최대를 기록하며 회사 전망 범위를 웃돌았고, 조정 주당순이익도 2.05달러에서 2.84달러로 사상 최대였다. 올플래시 스토리지 매출은 45% 증가한 14억 8,000만 달러, 청구액은 39% 늘었다. 넷앱은 2027 회계연도 매출 전망을 79억 7,500만~82억 2,500만 달러에서 89억 2,500만~91억 7,500만 달러로, 조정 주당순이익 전망을 11.10~11.40달러로 올렸다."),
  'id': ("NetApp naikkan pendapatan 35% ke rekor US$2,30 miliar dan tambah proyeksi tahunan hampir US$1 miliar",
         "Pendapatan naik 35% menjadi rekor US$2,30 miliar, di atas kisaran proyeksi, dan laba per saham yang disesuaikan mencetak rekor US$2,84, dibanding US$2,05. Penjualan sistem penyimpanan all-flash tumbuh 45% menjadi US$1,48 miliar dan tagihan naik 39%. NetApp menaikkan proyeksi pendapatan tahun fiskal 2027 menjadi US$8,925–9,175 miliar dari US$7,975–8,225 miliar, serta laba per saham yang disesuaikan menjadi US$11,10–11,40."),
  'vi': ("NetApp tăng doanh thu 35% lên mức kỷ lục 2,30 tỷ USD, nâng dự báo năm thêm gần 1 tỷ USD",
         "Doanh thu tăng 35% lên mức kỷ lục 2,30 tỷ USD, vượt khoảng dự báo, lợi nhuận điều chỉnh trên mỗi cổ phiếu cũng lập kỷ lục 2,84 USD so với 2,05 USD. Doanh thu hệ thống lưu trữ toàn flash tăng 45% lên 1,48 tỷ USD, giá trị hóa đơn tăng 39%. NetApp nâng dự báo doanh thu năm tài chính 2027 từ 7,975–8,225 tỷ USD lên 8,925–9,175 tỷ USD và lợi nhuận điều chỉnh lên 11,10–11,40 USD mỗi cổ phiếu."),
  'fa': ("نت‌اپ درآمدش را 35 درصد بالا برد و به رکورد 2.30 میلیارد دلار رساند؛ پیش‌بینی سالانه حدود یک میلیارد دلار بالاتر رفت",
         "درآمد با 35% رشد به رکورد 2.30 میلیارد دلار رسید و از سقف پیش‌بینی شرکت بالاتر بود؛ سود تعدیل‌شده‌ی هر سهم هم با 2.84 دلار، در برابر 2.05 دلار پارسال، رکورد زد. فروش سامانه‌های ذخیره‌سازی تمام‌فلش 45% رشد کرد و به 1.48 میلیارد دلار رسید و صورت‌حساب‌های صادرشده 39% بالا رفت. نت‌اپ پیش‌بینی درآمد سال مالی 2027 را از 7.975 تا 8.225 به 8.925 تا 9.175 میلیارد دلار و سود تعدیل‌شده‌ی هر سهم را به 11.10 تا 11.40 دلار بالا برد."),
  'ar': ("نت آب ترفع إيراداتها 35% إلى مستوى قياسي عند 2.30 مليار دولار وتزيد توقعات العام نحو مليار دولار",
         "ارتفعت الإيرادات 35% إلى مستوى قياسي عند 2.30 مليار دولار، فوق نطاق التوجيه، وبلغ ربح السهم المعدل مستوى قياسياً عند 2.84 دولار مقابل 2.05 دولار. ونمت مبيعات أنظمة التخزين السريعة بالكامل 45% إلى 1.48 مليار دولار، والفواتير الصادرة 39%. ورفعت نت آب توقعات إيرادات السنة المالية 2027 من 7.975 إلى 8.225 مليار دولار إلى ما بين 8.925 و9.175 مليار، وربح السهم المعدل إلى ما بين 11.10 و11.40 دولار."),
 },
 'MDB': {
  'es': ("MongoDB supera su previsión con un crecimiento del 24% y Atlas sube un 29%; eleva su guía anual tras comprar Firebolt",
         "Los ingresos crecieron un 24%, hasta 781,7 millones de dólares, por encima del rango previsto, y Atlas subió un 29% hasta cerca del 77% de las ventas. MongoDB obtuvo un beneficio operativo contable de 34,1 millones, el BPA ajustado subió a 1,68 dólares desde 1,32 y el flujo de caja libre alcanzó 169,2 millones. Elevó su previsión de ingresos anuales a 3.055–3.060 millones y cerró la compra de Firebolt por unos 164 millones."),
  'pt': ("MongoDB supera a projeção com crescimento de 24% e Atlas sobe 29%; eleva o guia anual após comprar a Firebolt",
         "A receita cresceu 24%, para US$ 781,7 milhões, acima da faixa projetada, e o Atlas subiu 29%, chegando a cerca de 77% das vendas. A MongoDB teve lucro operacional contábil de US$ 34,1 milhões, o lucro ajustado por ação subiu para US$ 1,68, de US$ 1,32, e o fluxo de caixa livre chegou a US$ 169,2 milhões. A empresa elevou a projeção de receita anual para US$ 3,055–3,060 bilhões e concluiu a compra da Firebolt por cerca de US$ 164 milhões."),
  'de': ("MongoDB übertrifft Prognose mit 24 % Wachstum, Atlas legt um 29 % zu – Jahresausblick nach Firebolt-Kauf angehoben",
         "Der Umsatz stieg um 24 % auf 781,7 Mio. $ und lag über der Prognosespanne; Atlas wuchs um 29 % und steht inzwischen für rund 77 % der Erlöse. MongoDB schrieb einen operativen Gewinn nach US-GAAP von 34,1 Mio. $, der bereinigte Gewinn je Aktie stieg von 1,32 $ auf 1,68 $, der freie Cashflow auf 169,2 Mio. $. Die Umsatzprognose für das Gesamtjahr wurde auf 3,055–3,060 Mrd. $ erhöht; der Kauf von Firebolt für rund 164 Mio. $ ist abgeschlossen."),
  'fr': ("MongoDB dépasse sa prévision avec 24 % de croissance et Atlas en hausse de 29 % ; prévision annuelle relevée après le rachat de Firebolt",
         "Le chiffre d’affaires a progressé de 24 %, à 781,7 M$, au-dessus de la fourchette prévue, et Atlas a bondi de 29 %, pour environ 77 % des ventes. MongoDB a dégagé un résultat d’exploitation comptable de 34,1 M$, son BPA ajusté est passé de 1,32 $ à 1,68 $ et le flux de trésorerie disponible a atteint 169,2 M$. La société a relevé sa prévision annuelle de chiffre d’affaires à 3,055–3,060 Md$ et finalisé le rachat de Firebolt pour environ 164 M$."),
  'it': ("MongoDB batte le stime con una crescita del 24% e Atlas a +29%; alza la guida annuale dopo l’acquisto di Firebolt",
         "I ricavi sono saliti del 24%, a 781,7 milioni di dollari, sopra la forchetta prevista, e Atlas è cresciuto del 29%, arrivando a circa il 77% delle vendite. MongoDB ha registrato un utile operativo contabile di 34,1 milioni, l’utile rettificato per azione è salito a 1,68 dollari da 1,32 e il flusso di cassa libero ha raggiunto 169,2 milioni. Ha alzato la previsione dei ricavi annuali a 3,055–3,060 miliardi e completato l’acquisto di Firebolt per circa 164 milioni."),
  'tr': ("MongoDB %24 büyümeyle beklentisini aştı, Atlas %29 yükseldi; Firebolt alımının ardından yıllık beklentisini artırdı",
         "Gelir %24 artışla 781,7 milyon dolara ulaşarak beklenti aralığını aştı; Atlas %29 büyüyerek satışların yaklaşık %77’sine ulaştı. MongoDB 34,1 milyon dolarlık muhasebe esaslı faaliyet kârı elde etti, düzeltilmiş hisse başına kâr 1,32 dolardan 1,68 dolara çıktı ve serbest nakit akışı 169,2 milyon dolar oldu. Şirket yıllık gelir beklentisini 3,055–3,060 milyar dolara yükseltti ve Firebolt’u yaklaşık 164 milyon dolara satın almayı tamamladı."),
  'ja': ("モンゴDB、売上高24％増で会社予想を上回る　アトラス29％増、ファイアボルト買収後に通期見通しを引き上げ",
         "売上高は前年同期比24％増の7.817億ドルで会社予想の範囲を上回り、アトラスは29％増えて売上高の約77％を占めた。会計基準の営業利益は3410万ドルの黒字となり、調整後1株利益は1.32ドルから1.68ドルに、フリーキャッシュフローは1.692億ドルに増えた。通期の売上高見通しを30.55億〜30.60億ドルに引き上げ、ファイアボルトの買収（約1.64億ドル）を完了した。"),
  'ko': ("몽고DB, 24% 성장으로 전망 상회… 아틀라스 29% 증가, 파이어볼트 인수 후 연간 전망 상향",
         "매출은 24% 늘어난 7억 8,170만 달러로 회사 전망 범위를 웃돌았고, 아틀라스는 29% 늘어 매출의 약 77%를 차지했다. 회계 기준 영업이익은 3,410만 달러 흑자였고, 조정 주당순이익은 1.32달러에서 1.68달러로, 잉여현금흐름은 1억 6,920만 달러로 늘었다. 연간 매출 전망은 30억 5,500만~30억 6,000만 달러로 높였고, 약 1억 6,400만 달러에 파이어볼트 인수를 마무리했다."),
  'id': ("MongoDB lampaui proyeksi dengan pertumbuhan 24% dan Atlas naik 29%; panduan tahunan dinaikkan usai membeli Firebolt",
         "Pendapatan naik 24% menjadi US$781,7 juta, di atas kisaran proyeksi, dan Atlas tumbuh 29% hingga sekitar 77% dari penjualan. MongoDB mencatat laba operasi akuntansi US$34,1 juta, laba per saham yang disesuaikan naik menjadi US$1,68 dari US$1,32, dan arus kas bebas mencapai US$169,2 juta. Perusahaan menaikkan proyeksi pendapatan tahunan menjadi US$3,055–3,060 miliar dan menuntaskan pembelian Firebolt senilai sekitar US$164 juta."),
  'vi': ("MongoDB vượt dự báo với mức tăng 24%, Atlas tăng 29%; nâng dự báo năm sau thương vụ mua Firebolt",
         "Doanh thu tăng 24% lên 781,7 triệu USD, vượt khoảng dự báo, trong đó Atlas tăng 29% và chiếm khoảng 77% doanh thu. MongoDB có lãi hoạt động theo chuẩn kế toán 34,1 triệu USD, lợi nhuận điều chỉnh trên mỗi cổ phiếu tăng từ 1,32 USD lên 1,68 USD và dòng tiền tự do đạt 169,2 triệu USD. Công ty nâng dự báo doanh thu cả năm lên 3,055–3,060 tỷ USD và đã hoàn tất mua Firebolt với giá khoảng 164 triệu USD."),
  'fa': ("مانگو‌دی‌بی با رشد 24 درصدی از پیش‌بینی‌اش جلو زد و اطلس 29 درصد رشد کرد؛ پیش‌بینی سالانه بعد از خرید فایربولت بالا رفت",
         "درآمد با 24% رشد به 781.7 میلیون دلار رسید و از سقف پیش‌بینی شرکت بالاتر بود؛ اطلس، سرویس ابری پایگاه داده، 29% رشد کرد و حالا حدود 77% فروش است. شرکت 34.1 میلیون دلار سود عملیاتی حسابداری ثبت کرد، سود تعدیل‌شده‌ی هر سهم از 1.32 به 1.68 دلار رسید و جریان نقد آزاد 169.2 میلیون دلار شد. مانگو‌دی‌بی پیش‌بینی درآمد سالانه را به 3.055 تا 3.060 میلیارد دلار بالا برد و خرید فایربولت را با حدود 164 میلیون دلار تمام کرد."),
  'ar': ("مونغو دي بي تتجاوز توقعاتها بنمو 24% وأطلس تنمو 29%، وترفع توقعات العام بعد شراء فايربولت",
         "ارتفعت الإيرادات 24% إلى 781.7 مليون دولار، فوق نطاق التوجيه، ونمت أطلس 29% لتشكل نحو 77% من المبيعات. وحققت الشركة ربحاً تشغيلياً بالمعايير المحاسبية الرسمية قدره 34.1 مليون دولار، وارتفع ربح السهم المعدل إلى 1.68 دولار من 1.32 دولار، وبلغ التدفق النقدي الحر 169.2 مليون دولار. ورفعت توقعات إيرادات العام إلى ما بين 3.055 و3.060 مليار دولار، وأتمت شراء فايربولت بنحو 164 مليون دولار."),
 },
}
MOVE = {
 'PCVX': {
  'es': ("Vaxcyte se desploma un 23% porque los datos infantiles de su vacuna VAX-31 dejan dudas sobre la dosis",
         "Vaxcyte cayó un 23,1%, hasta 50,00 dólares, después de actualizar los resultados de su estudio en bebés de la vacuna neumocócica VAX-31: la dosis elegida mostró buena respuesta, pero la empresa admitió que debe mejorar la de cuatro serotipos."),
  'tr': ("Vaxcyte, VAX-31 aşısının bebek verileri doz konusunda soru işareti bırakınca %23 değer kaybetti",
         "Vaxcyte, pnömokok aşısı VAX-31’in bebek çalışmasına ait sonuçları güncelledikten sonra %23,1 düşüşle 50,00 dolara geriledi: seçilen doz olumlu bağışıklık yanıtı verdi, ancak şirket dört serotipte yanıtı iyileştirmesi gerektiğini kabul etti."),
  'fa': ("سهم واکسایت 23 درصد سقوط کرد؛ نتایج واکسن پنوموکوک این شرکت در نوزادان درباره‌ی دوز مناسب پرسش‌هایی باقی گذاشت",
         "سهم واکسایت روز سه‌شنبه 23.1% افت کرد و به 50.00 دلار رسید. شرکت گفت دوز انتخاب‌شده‌ی واکسن در آزمایش نوزادان پاسخ ایمنی مثبتی داشته، اما باید پاسخ ایمنی را برای چهار سویه بهتر کند؛ یعنی مسیر مرحله‌ی سوم هنوز روشن نیست."),
  'ar': ("سهم فاكسايت يهوي 23% بعد بيانات لقاح المكورات الرئوية لدى الرضع التي تركت أسئلة حول الجرعة",
         "تراجع سهم فاكسايت 23.1% إلى 50.00 دولار يوم الثلاثاء بعد تحديث نتائج دراسة لقاحها للمكورات الرئوية لدى الرضع: أظهرت الجرعة المختارة استجابة مناعية إيجابية، لكن الشركة قالت إنها تبحث تحسين الاستجابة لأربعة أنماط مصلية."),
 },
 'BE': {
  'es': ("Bloom Energy sube otro 18% tras informarse de que SpaceX usará sus pilas de combustible en Starbase",
         "Bloom Energy subió un 18,1%, hasta 227,22 dólares, la mayor subida del mercado, después de que Bloomberg informara de que SpaceX planea alimentar un centro de datos de IA en Starbase, Texas, con sus pilas de combustible. Aún no hay contrato anunciado."),
  'tr': ("Bloom Energy, SpaceX’in Starbase’te yakıt hücrelerini kullanacağı haberiyle %18 daha yükseldi",
         "Bloom Energy, Bloomberg’in SpaceX’in Teksas’taki Starbase’te bir yapay zekâ veri merkezini Bloom’un yakıt hücreleriyle besleyeceğini bildirmesinin ardından %18,1 yükselişle 227,22 dolara çıktı. Henüz imzalı bir anlaşma açıklanmadı."),
  'fa': ("سهم بلوم انرژی با خبر استفاده‌ی اسپیس‌ایکس از پیل‌های سوختی‌اش در استاربیس، 18 درصد دیگر بالا رفت",
         "سهم بلوم انرژی روز سه‌شنبه با 18.1% رشد به 227.22 دلار رسید و بیشترین رشد بازار را داشت. بلومبرگ گزارش داد اسپیس‌ایکس می‌خواهد یک مرکز داده‌ی هوش مصنوعی را در استاربیس تگزاس با پیل‌های سوختی بلوم تأمین کند؛ هنوز قراردادی اعلام نشده است."),
  'ar': ("سهم بلوم إنرجي يقفز 18% أخرى بعد تقرير عن استخدام سبيس إكس خلايا وقودها في ستاربيس",
         "ارتفع سهم بلوم إنرجي 18.1% إلى 227.22 دولار يوم الثلاثاء، وهو أكبر ارتفاع في السوق، بعد أن نقلت بلومبرغ أن سبيس إكس تخطط لتشغيل مركز بيانات للذكاء الاصطناعي في ستاربيس بتكساس بخلايا وقود بلوم. ولم يُعلن عن عقد موقع بعد."),
 },
 'RBRK': {
  'es': ("Rubrik cae un 14% porque el menor crecimiento del nuevo ingreso recurrente pesa más que sus buenos resultados",
         "Rubrik bajó un 13,6%, hasta 100,85 dólares, tras sus resultados del tercer trimestre: superó las previsiones y elevó su guía anual, pero el nuevo ARR neto creció un 25%, frente al 35% del trimestre anterior."),
  'tr': ("Rubrik, yeni tekrarlayan gelirdeki yavaşlama güçlü sonuçların önüne geçince %14 düştü",
         "Rubrik üçüncü çeyrek sonuçlarının ardından %13,6 düşüşle 100,85 dolara geriledi: beklentileri aştı ve yıllık tahminini yükseltti, ancak net yeni ARR önceki çeyrekteki %35’in ardından %25 büyüdü."),
  'fa': ("سهم روبریک 14 درصد افت کرد؛ کندتر شدن رشد درآمد تکرارشونده‌ی تازه از نتایج خوب مهم‌تر بود",
         "سهم روبریک بعد از گزارش فصل سوم 13.6% افت کرد و به 100.85 دلار رسید. شرکت از پیش‌بینی‌ها جلو زد و پیش‌بینی سالانه را بالا برد، اما رشد درآمد تکرارشونده‌ی تازه از 35% در فصل قبل به 25% کم شد."),
  'ar': ("سهم روبريك يتراجع 14% لأن تباطؤ الإيرادات المتكررة الجديدة طغى على النتائج القوية",
         "تراجع سهم روبريك 13.6% إلى 100.85 دولار بعد نتائج الربع الثالث: تجاوزت الشركة التوقعات ورفعت توجيهها السنوي، لكن نمو الإيرادات السنوية المتكررة الجديدة الصافية تباطأ إلى 25% بعد 35% في الربع السابق."),
 },
}
FA_DIG = str.maketrans('0123456789%', '۰۱۲۳۴۵۶۷۸۹٪')
def fa_num(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '٬', s)
    s = re.sub(r'(?<=\d)\.(?=\d)', '٫', s)
    return s.translate(FA_DIG)

def check(lang, s):
    if lang in ('fa', 'ar'):
        assert not re.search(r'[A-Za-z]|حلال|حرام|شرع', s), (lang, s[:80])
    if lang == 'ar':
        assert not re.search('[پچژگک]', s), (lang, s[:80])
    if lang in ('es', 'tr'):
        assert not re.search('[؀-ۿ]', s), lang

if __name__ == '__main__':
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    langs = ['es', 'pt', 'de', 'fr', 'it', 'tr', 'ja', 'ko', 'id', 'vi', 'fa', 'ar']
    for lang in langs:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, by in EARN.items():
            h, tk = by[lang]
            if lang == 'fa': h, tk = fa_num(h), fa_num(tk)
            check(lang, h + tk)
            doc.setdefault('earn', {})[t] = {'d': D, 'headline': h, 'takeaway': tk}
        for t, by in MOVE.items():
            if lang not in by: continue
            h, sm = by[lang]
            if lang == 'fa': h, sm = fa_num(h), fa_num(sm)
            check(lang, h + sm)
            doc.setdefault('move', {})[t] = {'d': D, 'headline': h, 'summary': sm}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, len(doc['earn']), len(doc.get('move', {})))
