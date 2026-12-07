"""7 Dec 2026: movers of 4 Dec 2026 (SEC fraud case against Freedom Holding; SentinelOne and Docusign results;
AI-infrastructure selloff on OpenAI slowdown worries) in fa, es, tr, ar; earnings notes S, HRL, GWRE in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-04'
MOVE = {}
MOVE['FRHC'] = {
 'fa': ('سهم فریدم هولدینگ 25.4٪ سقوط کرد؛ کمیسیون بورس آمریکا شرکت و مدیرعاملش را به کلاه‌برداری متهم کرد',
        'سهم فریدم هولدینگ جمعه 25.4٪ افت کرد و به 131.01 دلار رسید. کمیسیون بورس آمریکا از شرکت و مدیرعاملش، تیمور تورلوف، شکایت کرد و گفت شرکت دربارهٔ خرید واقعی سهام آمریکایی برای مشتریانش سرمایه‌گذاران را گمراه کرده است. فریدم این اتهام‌ها را رد کرد.'),
 'es': ('Freedom Holding se hunde un 25,4% después de que la SEC acuse de fraude a la empresa y a su consejero delegado',
        'Freedom Holding cayó un 25,4%, hasta 131,01 dólares, el viernes después de que la SEC demandara a la compañía y a su consejero delegado, Timur Turlov, por engañar presuntamente a los inversores sobre si su bróker en el extranjero compraba de verdad acciones estadounidenses para sus clientes. Freedom rechaza las acusaciones.'),
 'tr': ('Freedom Holding, SEC şirketi ve CEO’sunu dolandırıcılıkla suçlayınca %25,4 çöktü',
        'Freedom Holding cuma günü %25,4 düşüşle 131,01 dolara indi. SEC, şirketin yurt dışındaki aracı kurumunun müşteriler için gerçekten ABD hissesi alıp almadığı konusunda yatırımcıları yanılttığı iddiasıyla şirkete ve CEO Timur Turlov’a dava açtı. Freedom iddiaları reddetti.'),
 'ar': ('سهم فريدم هولدينغ يهوي 25.4% بعد اتهام هيئة الأوراق المالية الأمريكية للشركة ورئيسها التنفيذي بالاحتيال',
        'هبط سهم فريدم هولدينغ 25.4% إلى 131.01 دولار يوم الجمعة بعد أن رفعت هيئة الأوراق المالية الأمريكية دعوى على الشركة ورئيسها التنفيذي تيمور تورلوف، متهمة إياها بتضليل المستثمرين بشأن شراء أسهم أمريكية فعلياً لعملائها. ونفت الشركة الاتهامات.'),
}
MOVE['S'] = {
 'fa': ('سهم سنتینل‌وان 20٪ جهش کرد؛ حاشیهٔ سود رکورد زد، پیش‌بینی سال بالا رفت و بازخرید 300 میلیون دلاری تصویب شد',
        'سهم سنتینل‌وان جمعه 20.0٪ رشد کرد و به 31.89 دلار رسید. درآمد فصل سوم 22٪ رشد کرد و به 314.7 میلیون دلار رسید، حاشیهٔ عملیاتی تعدیل‌شده به رکورد 14.4٪ رسید، شرکت پیش‌بینی سالانه را بالا برد و هیئت‌مدیره بازخرید 300 میلیون دلار سهام را تصویب کرد.'),
 'es': ('SentinelOne se dispara un 20% con un margen récord, guía al alza y recompra de 300 millones',
        'SentinelOne subió un 20,0%, hasta 31,89 dólares, el viernes después de que los ingresos del tercer trimestre crecieran un 22%, hasta 314,7 millones de dólares, el margen operativo ajustado marcara un récord del 14,4%, la empresa elevara su guía anual y aprobara una recompra de 300 millones.'),
 'tr': ('SentinelOne rekor marj, yükseltilen tahmin ve 300 milyon dolarlık geri alımla %20 sıçradı',
        'SentinelOne cuma günü %20,0 artışla 31,89 dolara çıktı: üçüncü çeyrek geliri %22 artışla 314,7 milyon dolar oldu, düzeltilmiş faaliyet marjı %14,4 ile rekor kırdı, şirket yıllık tahminini yükseltti ve 300 milyon dolarlık hisse geri alımı onaylandı.'),
 'ar': ('سهم سنتينل ون يقفز 20% بعد هامش قياسي ورفع التوقعات وبرنامج لتقليص عدد الأسهم بقيمة 300 مليون دولار',
        'قفز سهم سنتينل ون 20.0% إلى 31.89 دولار يوم الجمعة بعد نمو إيرادات الربع الثالث 22% إلى 314.7 مليون دولار، وبلوغ الهامش التشغيلي المعدّل مستوى قياسياً عند 14.4%، ورفع توقعات السنة، والموافقة على تقليص عدد الأسهم بقيمة 300 مليون دولار.'),
}
MOVE['DOCU'] = {
 'fa': ('سهم داکیوساین 15.1٪ بالا رفت؛ نتایج بهتر از انتظار و پیش‌بینی بالاتر',
        'سهم داکیوساین جمعه 15.1٪ رشد کرد و به 88.28 دلار رسید. درآمد فصل سوم 9.6٪ رشد کرد و به 896.9 میلیون دلار رسید، سود هر سهم از 0.40 به 0.57 دلار رسید و شرکت پیش‌بینی درآمد سال را به 3.513 تا 3.515 میلیارد دلار بالا برد.'),
 'es': ('Docusign sube un 15,1% tras un trimestre por encima de lo previsto y una guía más alta',
        'Docusign subió un 15,1%, hasta 88,28 dólares, el viernes después de que los ingresos del tercer trimestre crecieran un 9,6%, hasta 896,9 millones de dólares, el BPA pasara de 0,40 a 0,57 dólares y la empresa elevara su previsión anual de ingresos a 3.513–3.515 millones.'),
 'tr': ('Docusign güçlü çeyrek ve yükseltilen tahminle %15,1 yükseldi',
        'Docusign cuma günü %15,1 artışla 88,28 dolara çıktı: üçüncü çeyrek geliri %9,6 artışla 896,9 milyon dolar oldu, hisse başına kâr 0,40’tan 0,57 dolara yükseldi ve şirket yıllık gelir tahminini 3.513–3.515 milyon dolara çıkardı.'),
 'ar': ('سهم دوكيوساين يرتفع 15.1% بعد نتائج فاقت التوقعات ورفع التوجيهات',
        'ارتفع سهم دوكيوساين 15.1% إلى 88.28 دولار يوم الجمعة بعد نمو إيرادات الربع الثالث 9.6% إلى 896.9 مليون دولار، وارتفاع ربحية السهم من 0.40 إلى 0.57 دولار، ورفع توقع إيرادات السنة إلى 3,513–3,515 مليون دولار.'),
}
AI = {'CRWV': ('کورویو', 'CoreWeave', 'CoreWeave', 'كور ويف', '12.2', '47.94'),
      'NBIS': ('نبیوس', 'Nebius', 'Nebius', 'نيبيوس', '11.5', '101.65'),
      'IREN': ('آیرن', 'IREN', 'IREN', 'آيرين', '11.2', '14.48'),
      'APLD': ('اپلاید دیجیتال', 'Applied Digital', 'Applied Digital', 'أبلايد ديجيتال', '10.4', '14.49')}
for t, (fa, es, tr, ar, p, c) in AI.items():
    pe, ce = p.replace('.', ','), c.replace('.', ',')
    MOVE[t] = {
     'fa': (f'سهم {fa} {p}٪ افت کرد؛ نگرانی از کندی کار اوپن‌ای‌آی سهام زیرساخت هوش مصنوعی را پایین آورد',
            f'سهم {fa} جمعه {p}٪ افت کرد و به {c} دلار رسید. گزارش‌های کندی کار اوپن‌ای‌آی دوباره این تردید را زنده کرد که آیا صدها میلیارد دلار هزینه برای مراکز دادهٔ هوش مصنوعی بازده مورد انتظار را می‌دهد.'),
     'es': (f'{es} cae un {pe}% porque las dudas sobre OpenAI golpean a las acciones de infraestructura de IA',
            f'{es} cayó un {pe}%, hasta {ce} dólares, el viernes, después de que informaciones sobre una desaceleración en OpenAI reavivaran las dudas sobre si los cientos de miles de millones invertidos en centros de datos de IA darán el rendimiento esperado.'),
     'tr': (f'{tr}, OpenAI’deki yavaşlama endişeleri yapay zekâ altyapı hisselerini vurunca %{pe} düştü',
            f'{tr} cuma günü %{pe} düşüşle {ce} dolara indi. OpenAI’de yavaşlama haberleri, yapay zekâ veri merkezlerine harcanan yüz milyarlarca doların beklenen getiriyi sağlayıp sağlamayacağı konusundaki şüpheleri yeniden canlandırdı.'),
     'ar': (f'سهم {ar} يتراجع {p}% مع ضغط مخاوف تباطؤ أوبن إيه آي على أسهم البنية التحتية للذكاء الاصطناعي',
            f'تراجع سهم {ar} {p}% إلى {c} دولار يوم الجمعة، بعد أن أعادت تقارير عن تباطؤ لدى أوبن إيه آي إحياء الشكوك في أن مئات المليارات المنفقة على مراكز بيانات الذكاء الاصطناعي ستحقق العائد المنتظر.'),
    }
ED = '2026-12-03'
EARN = {
'S': {
 'fa': ('درآمد سنتینل‌وان 22٪ رشد کرد و به 314.7 میلیون دلار رسید؛ حاشیهٔ عملیاتی رکورد زد و پیش‌بینی بالا رفت',
        'درآمد فصل منتهی به 31 اکتبر 22٪ و درآمد تکرارشوندهٔ سالانه 21٪ رشد کرد و به 1.276 میلیارد دلار رسید. حاشیهٔ عملیاتی تعدیل‌شده از 6.8٪ به رکورد 14.4٪ رسید و سود تعدیل‌شدهٔ هر سهم از 0.07 به 0.11 دلار؛ اما طبق استاندارد حسابداری هنوز 0.12 دلار زیان هر سهم بود. شرکت پیش‌بینی سال را بالا برد و بازخرید 300 میلیون دلاری را تصویب کرد.'),
 'es': ('Los ingresos de SentinelOne crecen un 22%, hasta 314,7 millones, con un margen operativo récord; eleva su guía',
        'Los ingresos del trimestre cerrado el 31 de octubre crecieron un 22% y los ingresos recurrentes anuales un 21%, hasta 1.276 millones de dólares. El margen operativo ajustado pasó del 6,8% a un récord del 14,4% y el BPA ajustado de 0,07 a 0,11 dólares, aunque en términos contables aún perdió 0,12 dólares por acción. Elevó su guía anual y aprobó una recompra de 300 millones.'),
 'pt': ('Receita da SentinelOne cresce 22%, para US$ 314,7 milhões, com margem operacional recorde; projeção elevada',
        'A receita do trimestre encerrado em 31 de outubro cresceu 22% e a receita recorrente anual 21%, para US$ 1,276 bilhão. A margem operacional ajustada foi de 6,8% para um recorde de 14,4% e o lucro ajustado por ação de US$ 0,07 para US$ 0,11, embora no critério contábil ainda haja prejuízo de US$ 0,12 por ação. A empresa elevou a projeção anual e aprovou recompra de US$ 300 milhões.'),
 'de': ('SentinelOne steigert den Umsatz um 22 % auf 314,7 Mio. $ bei Rekordmarge und hebt die Prognose',
        'Der Umsatz im Quartal bis 31. Oktober stieg um 22 %, der wiederkehrende Jahresumsatz um 21 % auf 1,276 Mrd. $. Die bereinigte operative Marge kletterte von 6,8 % auf einen Rekord von 14,4 %, der bereinigte Gewinn je Aktie von 0,07 auf 0,11 $; nach US-GAAP blieb ein Verlust von 0,12 $ je Aktie. Die Jahresprognose wurde angehoben und ein Rückkauf über 300 Mio. $ genehmigt.'),
 'fr': ('SentinelOne augmente son chiffre d’affaires de 22 %, à 314,7 M$, avec une marge record et relève ses prévisions',
        'Le chiffre d’affaires du trimestre clos le 31 octobre a progressé de 22 % et les revenus récurrents annuels de 21 %, à 1,276 Md$. La marge opérationnelle ajustée passe de 6,8 % à un record de 14,4 % et le BPA ajusté de 0,07 $ à 0,11 $, mais en normes comptables la perte reste de 0,12 $ par action. La société relève ses prévisions et autorise un rachat de 300 M$.'),
 'it': ('I ricavi di SentinelOne crescono del 22%, a 314,7 milioni, con margine operativo record; previsioni al rialzo',
        'I ricavi del trimestre chiuso il 31 ottobre sono cresciuti del 22% e i ricavi ricorrenti annui del 21%, a 1,276 miliardi di dollari. Il margine operativo rettificato è passato dal 6,8% al record del 14,4% e l’utile rettificato per azione da 0,07 a 0,11 dollari, ma in termini contabili resta una perdita di 0,12 dollari per azione. Previsioni annue alzate e riacquisto da 300 milioni.'),
 'tr': ('SentinelOne’ın geliri %22 artışla 314,7 milyon dolara çıktı, faaliyet marjı rekor kırdı; tahmin yükseltildi',
        '31 Ekim’de biten çeyrekte gelir %22, yıllık yinelenen gelir %21 artışla 1,276 milyar dolara çıktı. Düzeltilmiş faaliyet marjı %6,8’den rekor %14,4’e, düzeltilmiş hisse başına kâr 0,07’den 0,11 dolara yükseldi; muhasebe esasına göre hisse başına 0,12 dolar zarar sürdü. Şirket yıllık tahminini yükseltti ve 300 milyon dolarlık geri alımı onayladı.'),
 'ja': ('センチネルワン、売上高22%増の3.147億ドル　営業利益率は過去最高、見通しを上方修正',
        '10月31日までの四半期の売上高は22%増、年間経常収益は21%増の12.76億ドル。調整後営業利益率は6.8%から過去最高の14.4%に、調整後EPSは0.07ドルから0.11ドルに改善したが、GAAPでは1株0.12ドルの赤字だった。通期見通しを引き上げ、3億ドルの自社株買いを承認した。'),
 'ko': ('센티넬원 매출 22% 늘어난 3억 1,470만 달러, 영업이익률 사상 최고… 전망 상향',
        '10월 31일 끝난 분기 매출은 22%, 연간 반복 매출은 21% 늘어난 12억 7,600만 달러다. 조정 영업이익률은 6.8%에서 사상 최고인 14.4%로, 조정 주당순이익은 0.07달러에서 0.11달러로 개선됐지만 회계 기준으로는 주당 0.12달러 적자다. 연간 전망을 올리고 3억 달러 자사주 매입을 승인했다.'),
 'id': ('Pendapatan SentinelOne naik 22% menjadi 314,7 juta dolar AS dengan margin operasi rekor; proyeksi dinaikkan',
        'Pendapatan kuartal yang berakhir 31 Oktober naik 22% dan pendapatan berulang tahunan 21% menjadi 1,276 miliar dolar AS. Margin operasi disesuaikan naik dari 6,8% ke rekor 14,4% dan laba per saham disesuaikan dari 0,07 menjadi 0,11 dolar AS, meski secara akuntansi masih rugi 0,12 dolar AS per saham. Proyeksi tahunan dinaikkan dan pembelian kembali 300 juta dolar AS disetujui.'),
 'vi': ('Doanh thu SentinelOne tăng 22% lên 314,7 triệu USD, biên hoạt động kỷ lục; nâng dự báo',
        'Doanh thu quý kết thúc ngày 31/10 tăng 22%, doanh thu định kỳ hằng năm tăng 21% lên 1,276 tỷ USD. Biên hoạt động điều chỉnh tăng từ 6,8% lên mức kỷ lục 14,4%, EPS điều chỉnh từ 0,07 lên 0,11 USD, dù theo chuẩn kế toán vẫn lỗ 0,12 USD mỗi cổ phiếu. Công ty nâng dự báo năm và duyệt mua lại 300 triệu USD cổ phiếu.'),
 'ar': ('إيرادات سنتينل ون تنمو 22% إلى 314.7 مليون دولار مع هامش تشغيلي قياسي ورفع التوقعات',
        'نمت إيرادات الربع المنتهي في 31 أكتوبر 22% والإيرادات السنوية المتكررة 21% إلى 1.276 مليار دولار. وارتفع الهامش التشغيلي المعدّل من 6.8% إلى مستوى قياسي عند 14.4%، والربحية المعدّلة للسهم من 0.07 إلى 0.11 دولار، مع بقاء خسارة محاسبية قدرها 0.12 دولار للسهم. ورفعت الشركة توقعات السنة ووافقت على تقليص عدد الأسهم بقيمة 300 مليون دولار.'),
},
'HRL': {
 'fa': ('هورمل فودز در سال مالی 2026 به فروش 12.1 میلیارد دلار و سود تعدیل‌شدهٔ 1.44 دلار رسید؛ پیش‌بینی 2027 پایین‌تر است',
        'فروش سال 12.1 میلیارد دلار بود با رشد ارگانیک 0.4٪، سود عملیاتی تعدیل‌شده 4.1٪ بالا رفت و به 1.1 میلیارد دلار رسید و جریان نقد عملیاتی 32٪ رشد کرد. در فصل چهارم فروش ارگانیک 1.5٪ کم شد. برای سال مالی 2027 سود تعدیل‌شدهٔ هر سهم 1.32 تا 1.42 دلار پیش‌بینی شده که کمتر از 1.44 دلار امسال است.'),
 'es': ('Hormel Foods cierra 2026 con ventas de 12.100 millones y BPA ajustado de 1,44 dólares; guía 2027 de 1,32–1,42',
        'Las ventas del año fueron de 12.100 millones de dólares, con un crecimiento orgánico del 0,4%; el beneficio operativo ajustado subió un 4,1%, hasta 1.100 millones, y el flujo de caja operativo un 32%. En el cuarto trimestre las ventas orgánicas cayeron un 1,5%. Para 2027 prevé un BPA ajustado de 1,32 a 1,42 dólares, por debajo del 1,44 de este año.'),
 'pt': ('Hormel Foods fecha 2026 com vendas de US$ 12,1 bilhões e lucro ajustado por ação de US$ 1,44; projeção de 2027 em US$ 1,32–1,42',
        'As vendas do ano foram de US$ 12,1 bilhões, com crescimento orgânico de 0,4%; o lucro operacional ajustado subiu 4,1%, para US$ 1,1 bilhão, e o fluxo de caixa operacional 32%. No quarto trimestre as vendas orgânicas caíram 1,5%. Para 2027 a empresa projeta lucro ajustado por ação de US$ 1,32 a US$ 1,42, abaixo do US$ 1,44 deste ano.'),
 'de': ('Hormel Foods: Umsatz 12,1 Mrd. $ und bereinigter Gewinn je Aktie 1,44 $ im Geschäftsjahr 2026; Prognose 2027 bei 1,32–1,42 $',
        'Der Jahresumsatz lag bei 12,1 Mrd. $ mit organischem Wachstum von 0,4 %; das bereinigte Betriebsergebnis stieg um 4,1 % auf 1,1 Mrd. $, der operative Mittelzufluss um 32 %. Im vierten Quartal sank der organische Umsatz um 1,5 %. Für 2027 erwartet Hormel einen bereinigten Gewinn je Aktie von 1,32 bis 1,42 $, weniger als die 1,44 $ dieses Jahres.'),
 'fr': ('Hormel Foods : ventes de 12,1 Md$ et BPA ajusté de 1,44 $ en 2026 ; prévision 2027 de 1,32–1,42 $',
        'Les ventes annuelles atteignent 12,1 Md$, avec une croissance organique de 0,4 % ; le résultat opérationnel ajusté progresse de 4,1 %, à 1,1 Md$, et le flux de trésorerie d’exploitation de 32 %. Au quatrième trimestre, les ventes organiques reculent de 1,5 %. Pour 2027, Hormel prévoit un BPA ajusté de 1,32 à 1,42 $, inférieur aux 1,44 $ de cette année.'),
 'it': ('Hormel Foods chiude il 2026 con vendite per 12,1 miliardi e utile rettificato per azione di 1,44 dollari; 2027 a 1,32–1,42',
        'Le vendite annue sono state di 12,1 miliardi di dollari, con crescita organica dello 0,4%; l’utile operativo rettificato è salito del 4,1%, a 1,1 miliardi, e il flusso di cassa operativo del 32%. Nel quarto trimestre le vendite organiche sono calate dell’1,5%. Per il 2027 Hormel prevede un utile rettificato per azione di 1,32–1,42 dollari, sotto gli 1,44 di quest’anno.'),
 'tr': ('Hormel Foods 2026’da 12,1 milyar dolar satış ve 1,44 dolar düzeltilmiş hisse başına kâr açıkladı; 2027 tahmini 1,32–1,42',
        'Yıllık satışlar %0,4 organik büyümeyle 12,1 milyar dolar oldu; düzeltilmiş faaliyet kârı %4,1 artışla 1,1 milyar dolara, faaliyet nakit akışı %32 yükseldi. Dördüncü çeyrekte organik satışlar %1,5 geriledi. Hormel 2027 için 1,32–1,42 dolar düzeltilmiş hisse başına kâr bekliyor; bu, bu yılki 1,44 doların altında.'),
 'ja': ('ホーメル・フーズ、2026年度は売上高121億ドル・調整後EPS1.44ドル　2027年度見通しは1.32〜1.42ドル',
        '通期売上高は121億ドルで既存事業ベースの伸びは0.4%、調整後営業利益は4.1%増の11億ドル、営業キャッシュフローは32%増えた。第4四半期の既存事業売上高は1.5%減。2027年度の調整後EPSは1.32〜1.42ドルと、今期の1.44ドルを下回る見通しだ。'),
 'ko': ('호멜 푸즈 2026 회계연도 매출 121억 달러·조정 주당순이익 1.44달러… 2027년 전망 1.32~1.42달러',
        '연간 매출은 121억 달러로 유기적 성장률 0.4%, 조정 영업이익은 4.1% 늘어난 11억 달러, 영업현금흐름은 32% 늘었다. 4분기 유기적 매출은 1.5% 줄었다. 2027 회계연도 조정 주당순이익은 1.32~1.42달러로 올해 1.44달러보다 낮게 전망했다.'),
 'id': ('Hormel Foods 2026: penjualan 12,1 miliar dolar AS dan laba per saham disesuaikan 1,44 dolar AS; proyeksi 2027 1,32–1,42',
        'Penjualan setahun 12,1 miliar dolar AS dengan pertumbuhan organik 0,4%; laba operasi disesuaikan naik 4,1% menjadi 1,1 miliar dolar AS dan arus kas operasi naik 32%. Pada kuartal keempat penjualan organik turun 1,5%. Untuk 2027 Hormel memproyeksikan laba per saham disesuaikan 1,32–1,42 dolar AS, di bawah 1,44 dolar AS tahun ini.'),
 'vi': ('Hormel Foods năm tài chính 2026: doanh số 12,1 tỷ USD, EPS điều chỉnh 1,44 USD; dự báo 2027 là 1,32–1,42 USD',
        'Doanh số cả năm 12,1 tỷ USD, tăng trưởng hữu cơ 0,4%; lợi nhuận hoạt động điều chỉnh tăng 4,1% lên 1,1 tỷ USD, dòng tiền hoạt động tăng 32%. Quý IV doanh số hữu cơ giảm 1,5%. Năm tài chính 2027, Hormel dự báo EPS điều chỉnh 1,32–1,42 USD, thấp hơn mức 1,44 USD năm nay.'),
 'ar': ('هورمل فودز تسجل مبيعات 12.1 مليار دولار وربحية معدّلة 1.44 دولار في 2026 وتتوقع 1.32–1.42 دولار في 2027',
        'بلغت مبيعات السنة 12.1 مليار دولار بنمو عضوي 0.4%، وارتفع الربح التشغيلي المعدّل 4.1% إلى 1.1 مليار دولار والتدفق النقدي من العمليات 32%. وفي الربع الرابع تراجعت المبيعات العضوية 1.5%. وتتوقع الشركة ربحية معدّلة بين 1.32 و1.42 دولار للسهم في السنة المالية 2027، أقل من 1.44 دولار هذا العام.'),
},
'GWRE': {
 'fa': ('درآمد گایدوایر 15٪ رشد کرد و به 381.4 میلیون دلار رسید؛ درآمد اشتراک 29٪ بالا رفت',
        'درآمد فصل منتهی به 31 اکتبر 15٪ رشد کرد و به 381.4 میلیون دلار رسید و درآمد اشتراک و پشتیبانی 29٪ بالا رفت و به 287.7 میلیون دلار رسید. درآمد تکرارشوندهٔ سالانه با 19٪ رشد به نرخ ارز ثابت به 1.262 میلیارد دلار رسید و سود هر سهم از 0.36 به 0.42 دلار رسید. نتایج از سقف پیش‌بینی شرکت بالاتر بود.'),
 'es': ('Los ingresos de Guidewire crecen un 15%, hasta 381,4 millones; las suscripciones suben un 29%',
        'Los ingresos del trimestre cerrado el 31 de octubre crecieron un 15%, hasta 381,4 millones de dólares, impulsados por un alza del 29% en suscripciones y soporte, hasta 287,7 millones. Los ingresos recurrentes anuales llegaron a 1.262 millones, un 19% más a tipo de cambio constante, y el BPA pasó de 0,36 a 0,42 dólares. Los resultados superaron el máximo de su guía.'),
 'pt': ('Receita da Guidewire cresce 15%, para US$ 381,4 milhões; assinaturas sobem 29%',
        'A receita do trimestre encerrado em 31 de outubro cresceu 15%, para US$ 381,4 milhões, puxada por alta de 29% em assinaturas e suporte, para US$ 287,7 milhões. A receita recorrente anual chegou a US$ 1,262 bilhão, alta de 19% com câmbio constante, e o lucro por ação foi de US$ 0,36 para US$ 0,42. Os resultados superaram o topo da projeção.'),
 'de': ('Guidewire steigert den Umsatz um 15 % auf 381,4 Mio. $, Abo-Erlöse plus 29 %',
        'Der Umsatz im Quartal bis 31. Oktober stieg um 15 % auf 381,4 Mio. $, getragen von einem Plus von 29 % bei Abonnements und Support auf 287,7 Mio. $. Der wiederkehrende Jahresumsatz erreichte 1,262 Mrd. $, währungsbereinigt 19 % mehr, und der Gewinn je Aktie stieg von 0,36 auf 0,42 $. Die Ergebnisse lagen über dem oberen Ende der Prognose.'),
 'fr': ('Guidewire augmente son chiffre d’affaires de 15 %, à 381,4 M$ ; les abonnements progressent de 29 %',
        'Le chiffre d’affaires du trimestre clos le 31 octobre a progressé de 15 %, à 381,4 M$, porté par une hausse de 29 % des abonnements et du support, à 287,7 M$. Les revenus récurrents annuels atteignent 1,262 Md$, en hausse de 19 % à taux de change constant, et le BPA passe de 0,36 $ à 0,42 $. Les résultats dépassent le haut de la fourchette prévue.'),
 'it': ('I ricavi di Guidewire crescono del 15%, a 381,4 milioni; abbonamenti +29%',
        'I ricavi del trimestre chiuso il 31 ottobre sono cresciuti del 15%, a 381,4 milioni di dollari, trainati da un +29% di abbonamenti e assistenza, a 287,7 milioni. I ricavi ricorrenti annui sono arrivati a 1,262 miliardi, +19% a cambi costanti, e l’utile per azione è salito da 0,36 a 0,42 dollari. I risultati hanno superato il massimo delle previsioni.'),
 'tr': ('Guidewire’ın geliri %15 artışla 381,4 milyon dolara çıktı; abonelik geliri %29 yükseldi',
        '31 Ekim’de biten çeyrekte gelir, abonelik ve destek gelirindeki %29’luk artışla 287,7 milyon dolara çıkmasının etkisiyle %15 artarak 381,4 milyon dolar oldu. Yıllık yinelenen gelir sabit kurla %19 artışla 1,262 milyar dolara ulaştı, hisse başına kâr 0,36’dan 0,42 dolara yükseldi. Sonuçlar tahmin aralığının üst ucunu aştı.'),
 'ja': ('ガイドワイヤー、売上高15%増の3.814億ドル　サブスクリプション収入は29%増',
        '10月31日までの四半期の売上高は15%増の3.814億ドルで、サブスクリプション・サポート収入が29%増の2.877億ドルと伸びをけん引した。年間経常収益は為替一定で19%増の12.62億ドル、EPSは0.36ドルから0.42ドルに増えた。業績は会社見通しの上限を上回った。'),
 'ko': ('가이드와이어 매출 15% 늘어난 3억 8,140만 달러… 구독 매출 29% 증가',
        '10월 31일 끝난 분기 매출은 15% 늘어난 3억 8,140만 달러로, 구독·지원 매출이 29% 늘어난 2억 8,770만 달러를 기록하며 성장을 이끌었다. 연간 반복 매출은 고정 환율 기준 19% 늘어난 12억 6,200만 달러, 주당순이익은 0.36달러에서 0.42달러로 늘었다. 실적은 회사 전망 상단을 넘었다.'),
 'id': ('Pendapatan Guidewire naik 15% menjadi 381,4 juta dolar AS; pendapatan langganan naik 29%',
        'Pendapatan kuartal yang berakhir 31 Oktober naik 15% menjadi 381,4 juta dolar AS, didorong kenaikan 29% pada langganan dan dukungan menjadi 287,7 juta dolar AS. Pendapatan berulang tahunan mencapai 1,262 miliar dolar AS, naik 19% dengan kurs tetap, dan laba per saham naik dari 0,36 menjadi 0,42 dolar AS. Hasilnya melampaui batas atas proyeksi.'),
 'vi': ('Doanh thu Guidewire tăng 15% lên 381,4 triệu USD; doanh thu thuê bao tăng 29%',
        'Doanh thu quý kết thúc ngày 31/10 tăng 15% lên 381,4 triệu USD, nhờ doanh thu thuê bao và hỗ trợ tăng 29% lên 287,7 triệu USD. Doanh thu định kỳ hằng năm đạt 1,262 tỷ USD, tăng 19% theo tỷ giá cố định, và EPS tăng từ 0,36 lên 0,42 USD. Kết quả vượt mức cao nhất trong dự báo.'),
 'ar': ('إيرادات غايدواير تنمو 15% إلى 381.4 مليون دولار وإيرادات الاشتراكات ترتفع 29%',
        'نمت إيرادات الربع المنتهي في 31 أكتوبر 15% إلى 381.4 مليون دولار، بدفع من ارتفاع إيرادات الاشتراكات والدعم 29% إلى 287.7 مليون دولار. وبلغت الإيرادات السنوية المتكررة 1.262 مليار دولار بنمو 19% بأسعار صرف ثابتة، وارتفعت ربحية السهم من 0.36 إلى 0.42 دولار. وجاءت النتائج أعلى من الحد الأعلى لتوقعات الشركة.'),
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
