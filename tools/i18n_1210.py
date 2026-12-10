"""10 Dec 2026: movers of 9 Dec 2026 (MBX Biosciences on obesity-drug data; AeroVironment, Chewy and Navan after results;
Modexus on Samsung's agreed takeover; Dianthus on trial results; Micron as its buyback limits expire) in fa, es, tr, ar;
earnings note ADBE in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-09'
MOVE = {}
MOVE['MBX'] = {
 'fa': ('سهم ام‌بی‌ایکس بایوساینسز با انتشار نتایج اولیهٔ داروی چاقی ماهی‌یک‌بار 64.1٪ جهش کرد و رکورد زد',
        'سهم ام‌بی‌ایکس بایوساینسز چهارشنبه 64.1٪ بالا رفت و به 80.38 دلار رسید که بالاترین قیمت پایانی تاریخ آن است. شرکت نتایج 12 هفته‌ای آزمایش مرحلهٔ اول داروی چاقی خود را منتشر کرد؛ دارویی که برای تزریق ماهی یک بار طراحی شده است. شرکت پس از پایان بازار عرضهٔ 400 میلیون دلاری سهام را اعلام کرد.'),
 'es': ('MBX Biosciences se dispara un 64,1%, hasta un récord, tras los primeros datos de su fármaco mensual contra la obesidad',
        'MBX Biosciences subió un 64,1%, hasta 80,38 dólares, el miércoles, su cierre más alto, después de presentar resultados a 12 semanas de un ensayo de fase 1 de MBX 4291, su fármaco contra la obesidad diseñado para una inyección mensual. Tras el cierre anunció una oferta de acciones de 400 millones de dólares.'),
 'tr': ('MBX Biosciences, ayda bir uygulanan obezite ilacının ilk verileriyle %64,1 sıçrayarak rekor kırdı',
        'MBX Biosciences çarşamba günü %64,1 artışla 80,38 dolara çıkarak tarihinin en yüksek kapanışını yaptı. Şirket, ayda bir enjeksiyon için tasarlanan obezite ilacı MBX 4291’in faz 1 çalışmasından 12 haftalık sonuçları açıkladı. Kapanıştan sonra 400 milyon dolarlık hisse arzı duyurdu.'),
 'ar': ('سهم إم بي إكس بايوساينسز يقفز 64.1% إلى مستوى قياسي بعد نتائج أولية لدوائها الشهري للسمنة',
        'ارتفع سهم إم بي إكس بايوساينسز 64.1% إلى 80.38 دولار يوم الأربعاء، وهو أعلى إغلاق في تاريخه، بعد أن أعلنت الشركة نتائج اثني عشر أسبوعاً من تجربة المرحلة الأولى لدوائها للسمنة المصمم ليُحقن مرة في الشهر. وبعد الإغلاق أعلنت طرح أسهم بقيمة 400 مليون دولار.'),
}
MOVE['AVAV'] = {
 'fa': ('سهم ایروایرونمنت پس از درآمد فصلی رکورد و بالا بردن پیش‌بینی سال 33.8٪ جهش کرد',
        'سهم ایروایرونمنت چهارشنبه 33.8٪ بالا رفت و به 140.05 دلار رسید. این سازندهٔ پهپاد و فناوری دفاعی درآمد فصل دوم مالی را 549.5 میلیون دلار اعلام کرد که 16٪ رشد و یک رکورد است، و پیش‌بینی سال مالی 2027 را در همهٔ شاخص‌ها بالا برد: درآمد 2.175 تا 2.275 میلیارد دلار.'),
 'es': ('AeroVironment salta un 33,8% tras ingresos trimestrales récord y una previsión anual más alta',
        'AeroVironment subió un 33,8%, hasta 140,05 dólares, el miércoles después de presentar ingresos récord de 549,5 millones de dólares en su segundo trimestre fiscal, un 16% más, y elevar su previsión para el ejercicio 2027 en todas las métricas: ingresos de 2.175 a 2.275 millones de dólares.'),
 'tr': ('AeroVironment, rekor çeyrek geliri ve yükseltilen yıllık beklentiyle %33,8 sıçradı',
        'AeroVironment çarşamba günü %33,8 artışla 140,05 dolara çıktı. İnsansız hava aracı ve savunma teknolojisi üreticisi mali ikinci çeyrekte %16 artışla 549,5 milyon dolarlık rekor gelir açıkladı ve 2027 mali yılı beklentisini tüm kalemlerde yükseltti: gelir 2,175-2,275 milyar dolar.'),
 'ar': ('سهم إيروفايرونمنت يقفز 33.8% بعد إيرادات فصلية قياسية ورفع توقعات السنة',
        'ارتفع سهم إيروفايرونمنت 33.8% إلى 140.05 دولار يوم الأربعاء بعد أن أعلنت شركة الطائرات المسيّرة وتقنيات الدفاع إيرادات قياسية للربع المالي الثاني بلغت 549.5 مليون دولار بنمو 16%، ورفعت توقعاتها للسنة المالية 2027 في كل المؤشرات: إيرادات بين 2.175 و2.275 مليار دولار.'),
}
MOVE['CHWY'] = {
 'fa': ('سهم چویی پس از رشد 8.3 درصدی فروش فصل سوم و بهتر شدن حاشیهٔ سود 28.2٪ جهش کرد',
        'سهم چویی چهارشنبه 28.2٪ بالا رفت و به 26.38 دلار رسید. این فروشگاه اینترنتی لوازم حیوانات خانگی فروش خالص فصل سوم را 3.38 میلیارد دلار با 8.3٪ رشد و سود خالص را 77.4 میلیون دلار اعلام کرد. سود عملیاتی تعدیل‌شده پیش از بهره، مالیات و استهلاک به 229.8 میلیون دلار رسید.'),
 'es': ('Chewy se dispara un 28,2% tras crecer sus ventas un 8,3% en el tercer trimestre y mejorar sus márgenes',
        'Chewy subió un 28,2%, hasta 26,38 dólares, el miércoles después de que la tienda en línea para mascotas presentara ventas netas de 3.380 millones de dólares en el tercer trimestre, un 8,3% más, un beneficio neto de 77,4 millones y un EBITDA ajustado de 229,8 millones, 48,9 millones más que un año antes.'),
 'tr': ('Chewy, üçüncü çeyrek satışları %8,3 artıp kâr marjları genişleyince %28,2 sıçradı',
        'Chewy çarşamba günü %28,2 artışla 26,38 dolara çıktı. İnternetten evcil hayvan ürünleri satan şirket üçüncü çeyrekte %8,3 artışla 3,38 milyar dolar net satış, 77,4 milyon dolar net kâr ve bir yıl öncesine göre 48,9 milyon dolar artışla 229,8 milyon dolar düzeltilmiş FAVÖK açıkladı.'),
 'ar': ('سهم تشوي يقفز 28.2% بعد نمو مبيعات الربع الثالث 8.3% واتساع هوامش الربح',
        'ارتفع سهم تشوي 28.2% إلى 26.38 دولار يوم الأربعاء بعد أن أعلن متجر مستلزمات الحيوانات الأليفة عبر الإنترنت مبيعات صافية للربع الثالث بلغت 3.38 مليار دولار بنمو 8.3%، وصافي ربح 77.4 مليون دولار، وأرباحاً معدلة قبل الفوائد والضرائب والإهلاك بلغت 229.8 مليون دولار.'),
}
MOVE['MOD'] = {
 'fa': ('سهم مودکسس پس از توافق سامسونگ برای تملک نقدی شرکت به قیمت هر سهم 267.35 دلار 22.7٪ بالا رفت',
        'سهم مودکسس سولوشنز چهارشنبه 22.7٪ بالا رفت و به 251.00 دلار رسید. سامسونگ الکترونیکس توافق قطعی امضا کرد که این سازندهٔ سامانه‌های خنک‌کنندهٔ مراکز داده را به قیمت نقدی 267.35 دلار برای هر سهم تملک کند؛ ارزش کل سهام حدود 14.5 میلیارد دلار. رأی سهامداران هنوز لازم است.'),
 'es': ('Modexus Solutions sube un 22,7% después de que Samsung acuerde su compra por 267,35 dólares por acción en efectivo',
        'Modexus Solutions subió un 22,7%, hasta 251,00 dólares, el miércoles después de que Samsung Electronics firmara un acuerdo definitivo para adquirir al fabricante de sistemas de refrigeración para centros de datos por 267,35 dólares por acción en efectivo, unos 14.500 millones de dólares en total. Falta el voto de los accionistas.'),
 'tr': ('Modexus Solutions, Samsung’un hisse başına 267,35 dolar nakit ödeyerek şirketi almayı kabul etmesiyle %22,7 yükseldi',
        'Modexus Solutions çarşamba günü %22,7 artışla 251,00 dolara çıktı. Samsung Electronics, veri merkezi soğutma sistemleri üreticisini hisse başına 267,35 dolar nakit karşılığında, toplam yaklaşık 14,5 milyar dolara satın almak için kesin anlaşma imzaladı. Hissedar oylaması henüz yapılmadı.'),
 'ar': ('سهم مودكسس يرتفع 22.7% بعد اتفاق سامسونغ على الاستحواذ عليها نقداً بسعر 267.35 دولار للسهم',
        'ارتفع سهم مودكسس سوليوشنز 22.7% إلى 251.00 دولار يوم الأربعاء بعد أن وقّعت سامسونغ إلكترونيكس اتفاقاً نهائياً للاستحواذ على صانعة أنظمة تبريد مراكز البيانات نقداً بسعر 267.35 دولار للسهم، أي نحو 14.5 مليار دولار. وما زال الاتفاق يحتاج إلى تصويت المساهمين.'),
}
MOVE['DNTH'] = {
 'fa': ('سهم دیانتوس تراپیوتیکس پس از موفقیت داروی بیماری عصبی‌اش در آزمایش مرحلهٔ دوم 21.0٪ بالا رفت',
        'سهم دیانتوس تراپیوتیکس چهارشنبه 21.0٪ بالا رفت و به 98.09 دلار رسید. شرکت نتایج مثبت آزمایش مرحلهٔ دوم داروی خود را در یک بیماری نادر خودایمنی عصبی اعلام کرد: در 46 بیمار، قدرت مشت در هر دو دوز به شکل معناداری بهتر شد و عارضهٔ جدی گزارش نشد.'),
 'es': ('Dianthus Therapeutics gana un 21,0% tras el éxito de su fármaco para una enfermedad nerviosa en un ensayo de fase 2',
        'Dianthus Therapeutics subió un 21,0%, hasta 98,09 dólares, el miércoles después de presentar resultados positivos de un ensayo de fase 2 de claseprubart en neuropatía motora multifocal: en 46 pacientes, la fuerza de agarre mejoró de forma significativa con ambas dosis y no hubo efectos adversos graves.'),
 'tr': ('Dianthus Therapeutics, sinir hastalığı ilacının faz 2 çalışmasındaki başarısıyla %21,0 yükseldi',
        'Dianthus Therapeutics çarşamba günü %21,0 artışla 98,09 dolara çıktı. Şirket, claseprubart’ın multifokal motor nöropatideki faz 2 çalışmasından olumlu sonuçlar açıkladı: 46 hastada kavrama gücü her iki dozda da anlamlı biçimde arttı ve ciddi yan etki görülmedi.'),
 'ar': ('سهم ديانثوس ثيرابيوتكس يرتفع 21.0% بعد نجاح دوائها لمرض عصبي في تجربة المرحلة الثانية',
        'ارتفع سهم ديانثوس ثيرابيوتكس 21.0% إلى 98.09 دولار يوم الأربعاء بعد أن أعلنت الشركة نتائج إيجابية لتجربة المرحلة الثانية لدوائها في مرض مناعي نادر يصيب الأعصاب الحركية: لدى 46 مريضاً تحسنت قوة قبضة اليد بوضوح في الجرعتين ولم تُسجَّل آثار جانبية خطيرة.'),
}
MOVE['NAVN'] = {
 'fa': ('سهم ناوان پس از رشد 40 درصدی درآمد و ثبت نخستین سود عملیاتی 17.7٪ بالا رفت',
        'سهم ناوان چهارشنبه 17.7٪ بالا رفت و به 33.84 دلار رسید. این سکوی سفر کاری و مدیریت هزینه درآمد فصل سوم را 273 میلیون دلار با 40٪ رشد اعلام کرد، برای نخستین بار سود عملیاتی ثبت کرد و پیش‌بینی درآمد سال مالی را به 963 تا 965 میلیون دلار بالا برد.'),
 'es': ('Navan sube un 17,7% tras crecer sus ingresos un 40% y lograr su primer beneficio operativo',
        'Navan subió un 17,7%, hasta 33,84 dólares, el miércoles después de que la plataforma de viajes de negocios y gastos presentara ingresos de 273 millones de dólares en su tercer trimestre, un 40% más, su primer beneficio operativo y una previsión anual de ingresos más alta, de 963 a 965 millones de dólares.'),
 'tr': ('Navan, geliri %40 artıp ilk faaliyet kârını açıklayınca %17,7 yükseldi',
        'Navan çarşamba günü %17,7 artışla 33,84 dolara çıktı. İş seyahati ve harcama yönetimi platformu üçüncü çeyrekte %40 artışla 273 milyon dolar gelir ve tarihindeki ilk faaliyet kârını açıkladı, mali yıl gelir beklentisini 963-965 milyon dolara yükseltti.'),
 'ar': ('سهم نافان يرتفع 17.7% بعد نمو الإيرادات 40% وتحقيق أول ربح تشغيلي',
        'ارتفع سهم نافان 17.7% إلى 33.84 دولار يوم الأربعاء بعد أن أعلنت منصة سفر الأعمال وإدارة المصاريف إيرادات للربع الثالث بلغت 273 مليون دولار بنمو 40%، وحققت أول ربح تشغيلي في تاريخها، ورفعت توقع إيرادات السنة المالية إلى ما بين 963 و965 مليون دولار.'),
}
MOVE['MU'] = {
 'fa': ('سهم مایکرون در روز پایان محدودیت بازخرید سهام 11.1٪ بالا رفت',
        'سهم مایکرون تکنولوژی چهارشنبه 11.1٪ بالا رفت و به 739.08 دلار رسید. در همین روز محدودیت بازخرید سهام که به کمک‌هزینهٔ دولتی صنعت تراشه وابسته بود پایان یافت و مجوز 35.16 میلیارد دلاری بازخرید سهام اجرایی شد. گزارش فصلی شرکت 17 دسامبر منتشر می‌شود.'),
 'es': ('Micron sube un 11,1% el día en que expiran sus límites a la recompra de acciones',
        'Micron Technology subió un 11,1%, hasta 739,08 dólares, el miércoles, el día en que expiraron las restricciones a la recompra de acciones ligadas a su financiación de la ley CHIPS y entró en vigor una autorización de recompra de 35.160 millones de dólares. Presenta resultados el 17 de diciembre.'),
 'tr': ('Micron, hisse geri alım sınırlarının sona erdiği gün %11,1 yükseldi',
        'Micron Technology çarşamba günü %11,1 artışla 739,08 dolara çıktı. Aynı gün, CHIPS Yasası kapsamındaki devlet desteğine bağlı hisse geri alım kısıtlamaları sona erdi ve 35,16 milyar dolarlık geri alım yetkisi yürürlüğe girdi. Şirket çeyrek sonuçlarını 17 Aralık’ta açıklayacak.'),
 'ar': ('سهم مايكرون يرتفع 11.1% في يوم انتهاء القيود على تقليص عدد أسهمها',
        'ارتفع سهم مايكرون تكنولوجي 11.1% إلى 739.08 دولار يوم الأربعاء، وهو اليوم الذي انتهت فيه القيود المرتبطة بالدعم الحكومي لصناعة الرقائق على تقليص عدد أسهمها، وبدأ سريان تفويض بقيمة 35.16 مليار دولار لهذا الغرض. وتعلن الشركة نتائجها الفصلية في 17 ديسمبر.'),
}
ED = '2026-12-09'
EARN = {
'ADBE': {
 'fa': ('درآمد فصلی ادوبی با 11٪ رشد به رکورد 6.87 میلیارد دلار رسید؛ شرکت برای سال آینده رشد کندتر درآمد تکرارشونده را پیش‌بینی کرد',
        'درآمد ادوبی در فصل چهارم مالی 11٪ رشد کرد و به رکورد 6.87 میلیارد دلار رسید و سود رقیق‌شدهٔ هر سهم 4.80 دلار بود. درآمد سالانهٔ تکرارشونده با 9.5٪ رشد به 28.10 میلیارد دلار رسید. برای سال مالی 2027 شرکت درآمد 27.90 تا 28.10 میلیارد دلار و رشد حدود 3 درصدی درآمد تکرارشونده را هدف گرفته است.'),
 'es': ('Adobe cierra su ejercicio 2026 con ingresos trimestrales récord de 6.870 millones, un 11% más, y prevé menor crecimiento recurrente',
        'Los ingresos de Adobe en el cuarto trimestre crecieron un 11%, hasta un récord de 6.870 millones de dólares, con un BPA diluido de 4,80 dólares. Los ingresos recurrentes anualizados cerraron en 28.100 millones, un 9,5% más. Para el ejercicio 2027 prevé ingresos de 27.900 a 28.100 millones y un crecimiento de los ingresos recurrentes de alrededor del 3%.'),
 'pt': ('Adobe fecha o ano fiscal de 2026 com receita trimestral recorde de US$ 6,87 bilhões, alta de 11%, e projeta receita recorrente mais lenta',
        'A receita da Adobe no quarto trimestre cresceu 11%, para o recorde de US$ 6,87 bilhões, com lucro diluído por ação de US$ 4,80. A receita recorrente anualizada fechou em US$ 28,10 bilhões, alta de 9,5%. Para o ano fiscal de 2027 a empresa projeta receita de US$ 27,90 bilhões a US$ 28,10 bilhões e crescimento de cerca de 3% da receita recorrente.'),
 'de': ('Adobe schließt Geschäftsjahr 2026 mit Rekord-Quartalsumsatz von 6,87 Mrd. $ (+11 %) ab und erwartet langsameres Wachstum der wiederkehrenden Erlöse',
        'Adobe steigerte den Umsatz im vierten Quartal um 11 % auf den Rekordwert von 6,87 Mrd. $; der verwässerte Gewinn je Aktie betrug 4,80 $. Die annualisierten wiederkehrenden Erlöse lagen zum Jahresende bei 28,10 Mrd. $ (+9,5 %). Für das Geschäftsjahr 2027 erwartet Adobe 27,90 bis 28,10 Mrd. $ Umsatz und rund 3 % Wachstum der wiederkehrenden Erlöse.'),
 'fr': ('Adobe clôt son exercice 2026 sur un chiffre d’affaires trimestriel record de 6,87 Md$ (+11 %) et prévoit un ralentissement du revenu récurrent',
        'Le chiffre d’affaires d’Adobe au quatrième trimestre a progressé de 11 %, à un record de 6,87 Md$, pour un BPA dilué de 4,80 $. Le revenu récurrent annualisé a terminé l’exercice à 28,10 Md$ (+9,5 %). Pour l’exercice 2027, le groupe vise un chiffre d’affaires de 27,90 à 28,10 Md$ et une croissance du revenu récurrent d’environ 3 %.'),
 'it': ('Adobe chiude l’esercizio 2026 con ricavi trimestrali record di 6,87 miliardi (+11%) e prevede ricavi ricorrenti in rallentamento',
        'I ricavi di Adobe nel quarto trimestre sono cresciuti dell’11%, al record di 6,87 miliardi di dollari, con un utile diluito per azione di 4,80 dollari. I ricavi ricorrenti annualizzati hanno chiuso l’esercizio a 28,10 miliardi (+9,5%). Per l’esercizio 2027 la società indica ricavi tra 27,90 e 28,10 miliardi e una crescita dei ricavi ricorrenti di circa il 3%.'),
 'tr': ('Adobe 2026 mali yılını %11 artışla 6,87 milyar dolarlık rekor çeyrek geliriyle kapattı, yinelenen gelirde yavaşlama öngörüyor',
        'Adobe’nin dördüncü çeyrek geliri %11 artışla 6,87 milyar dolarlık rekora ulaştı; seyreltilmiş hisse başına kâr 4,80 dolar oldu. Yıllıklandırılmış yinelenen gelir %9,5 artışla 28,10 milyar dolara çıktı. Şirket 2027 mali yılı için 27,90-28,10 milyar dolar gelir ve yinelenen gelirde yaklaşık %3 büyüme hedefliyor.'),
 'ja': ('アドビ、第4四半期売上高は11%増の68.7億ドルで過去最高　来期は経常収益の伸び鈍化を見込む',
        'アドビの第4四半期売上高は11%増の68億7000万ドルと過去最高になり、希薄化後EPSは4.80ドルだった。年換算の経常収益は9.5%増の281億ドルで期末を迎えた。2027年度は売上高279億〜281億ドル、経常収益の伸びは約3%を見込む。'),
 'ko': ('어도비, 4분기 매출 11% 늘어난 68억 7,000만 달러로 사상 최대… 내년 반복 매출 성장 둔화 전망',
        '어도비의 4분기 매출은 11% 늘어난 68억 7,000만 달러로 사상 최대였고, 희석 주당순이익은 4.80달러였다. 연간 환산 반복 매출은 9.5% 늘어난 281억 달러로 회계연도를 마쳤다. 2027 회계연도에는 매출 279억~281억 달러, 반복 매출 성장률 약 3%를 목표로 제시했다.'),
 'id': ('Adobe menutup tahun fiskal 2026 dengan rekor pendapatan kuartalan 6,87 miliar dolar AS, naik 11%, dan memperkirakan pendapatan berulang melambat',
        'Pendapatan Adobe pada kuartal keempat naik 11% menjadi rekor 6,87 miliar dolar AS, dengan laba dilusian per saham 4,80 dolar AS. Pendapatan berulang tahunan mengakhiri tahun di 28,10 miliar dolar AS, naik 9,5%. Untuk tahun fiskal 2027 Adobe menargetkan pendapatan 27,90 hingga 28,10 miliar dolar AS dan pertumbuhan pendapatan berulang sekitar 3%.'),
 'vi': ('Adobe khép lại năm tài chính 2026 với doanh thu quý kỷ lục 6,87 tỷ USD, tăng 11%, và dự báo doanh thu định kỳ tăng chậm lại',
        'Doanh thu quý IV của Adobe tăng 11% lên mức kỷ lục 6,87 tỷ USD, EPS pha loãng đạt 4,80 USD. Doanh thu định kỳ quy năm kết thúc năm ở mức 28,10 tỷ USD, tăng 9,5%. Cho năm tài chính 2027, công ty đặt mục tiêu doanh thu 27,90 đến 28,10 tỷ USD và tăng trưởng doanh thu định kỳ khoảng 3%.'),
 'ar': ('أدوبي تختتم سنتها المالية 2026 بإيرادات فصلية قياسية 6.87 مليار دولار بنمو 11% وتتوقع تباطؤ نمو الإيرادات المتكررة',
        'ارتفعت إيرادات أدوبي في الربع الرابع 11% إلى مستوى قياسي بلغ 6.87 مليار دولار، وبلغت ربحية السهم المخففة 4.80 دولار. وأنهت الإيرادات السنوية المتكررة السنة عند 28.10 مليار دولار بنمو 9.5%. وللسنة المالية 2027 تستهدف الشركة إيرادات بين 27.90 و28.10 مليار دولار ونمواً للإيرادات المتكررة بنحو 3%.'),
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
