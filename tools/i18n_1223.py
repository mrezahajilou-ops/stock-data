"""23 Dec 2026: movers of Tue 22 Dec 2026 in fa, es, tr, ar, and the KB Home fourth-quarter fiscal 2026 earnings note in 12
languages, each written on its own (BIG CHANGE: no translation between languages). Farsi uses Latin digits here and is
converted to Persian digits on save; Farsi and Arabic carry no Latin letters; Arabic carries no buy/sell words."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {t: '2026-12-22' for t in ('AXTI', 'MP', 'CDNS', 'COHR', 'LEGN', 'SNPS')}
PX = {'AXTI': ('15.04', '34.58'), 'MP': ('13.95', '40.83'), 'CDNS': ('13.86', '277.71'), 'COHR': ('12.62', '248.63'),
      'LEGN': ('12.14', '17.16'), 'SNPS': ('10.68', '422.1')}
MOVE = {}
MOVE['AXTI'] = {
 'fa': ('سهم ای‌اکس‌تی با هشدار درباره‌ی رقبای چینی و لایحه‌ی صادرات تراشه 15.04٪ سقوط کرد',
        'سهم ای‌اکس‌تی، سازنده‌ی ویفرهای ایندیوم فسفید برای قطعات نوری مراکز داده، سه‌شنبه 15.04٪ افت کرد و به 34.58 دلار رسید. بیشتر تولید این شرکت در کارخانه‌هایش در چین انجام می‌شود و پکن همان روز وعده‌ی اقدام متقابل علیه لایحه‌ی آمریکا را داد. یک روز پیش‌تر هم کارگزاری ودبوش هشدار داده بود که محموله‌های تولیدکنندگان چینی ایندیوم فسفید رو به افزایش است و می‌تواند جایگاه شرکت‌هایی مانند ای‌اکس‌تی را تهدید کند.'),
 'es': ('AXT se desploma un 15,04% por la ley de chips y la competencia china en fosfuro de indio',
        'AXT cayó un 15,04% el martes, hasta 34,58 dólares. La empresa fabrica en China la mayor parte de sus obleas de fosfuro de indio, que se usan en componentes ópticos para centros de datos, y Pekín prometió ese mismo día contramedidas contra la ley estadounidense. Además, Wedbush advirtió el 21 de diciembre de que los envíos de los productores chinos crecen y pueden amenazar a proveedores ya establecidos como AXT.'),
 'tr': ('AXT %15,04 çakıldı; Wedbush Çinli indiyum fosfit üreticilerine dikkat çekti',
        'AXT hissesi salı günü %15,04 düşüşle 34,58 dolara geriledi. Wedbush 21 Aralık’ta yayımladığı notta Çinli indiyum fosfit üreticilerinin sevkiyatlarının arttığını ve AXT gibi köklü tedarikçileri tehdit edebileceğini yazmıştı. Şirket alt tabakalarının çoğunu Çin’deki tesislerinde üretiyor; Pekin de aynı gün ABD’nin çip yasasına karşı önlem alacağını açıkladı. Hisse yine de 2026 başından bu yana iki kattan fazla değer kazanmış durumda.'),
 'ar': ('سهم إيه إكس تي يهبط 15.04% بعد تحذير من المنافسة الصينية وإقرار قانون الرقائق',
        'انخفض سهم إيه إكس تي 15.04% إلى 34.58 دولار يوم الثلاثاء. وتنتج الشركة معظم رقاقات فوسفيد الإنديوم التي تدخل في المكونات الضوئية لمراكز البيانات في مصانعها بالصين، وقد تعهدت بكين في اليوم نفسه باتخاذ إجراءات مضادة ردا على القانون الأمريكي. وكانت شركة ويدبوش قد حذرت في 21 ديسمبر من أن شحنات المنتجين الصينيين تتزايد وقد تهدد الموردين الراسخين مثل إيه إكس تي.'),
}
MOVE['MP'] = {
 'fa': ('سهم ام‌پی متریالز با گمانه‌ی تلافی چین در عناصر کمیاب 13.95٪ جهش کرد',
        'سهم ام‌پی متریالز، دارنده‌ی معدن عناصر کمیاب خاکی مانتین پس در کالیفرنیا، سه‌شنبه 13.95٪ بالا رفت و به 40.83 دلار رسید. وزارت بازرگانی چین همان روز وعده داد در برابر لایحه‌ی صادرات تراشه‌ی آمریکا قاطعانه اقدام متقابل کند، بی‌آنکه از عناصر کمیاب نام ببرد، و همین گمانه‌ی محدودیت تازه‌ی چین بر این مواد را زنده کرد. سهم یونایتد استیتس آنتیمونی هم 36.24٪ بالا رفت.'),
 'es': ('MP Materials sube un 13,95% ante el temor a represalias chinas con las tierras raras',
        'MP Materials ganó un 13,95% el martes, hasta 40,83 dólares, después de que el Ministerio de Comercio chino prometiera contramedidas contra la ley de exportación de chips enviada al presidente Trump. Pekín no mencionó las tierras raras, pero los inversores recordaron que China domina su refinado y la fabricación de imanes. La prohibición del Pentágono de usar imanes de origen chino entra en vigor el 1 de enero de 2027.'),
 'tr': ('MP Materials %13,95 yükseldi: piyasa Çin’in nadir toprak elementleriyle misilleme yapabileceğini tartıyor',
        'Kaliforniya’daki Mountain Pass nadir toprak madenini işleten MP Materials salı günü %13,95 artışla 40,83 dolara çıktı. Çin Ticaret Bakanlığı, Kongre’nin onayladığı çip ihracat yasasına karşı kararlı biçimde karşı önlem alacağını açıkladı ancak nadir toprak elementlerinden söz etmedi. Kritik mineral hisseleri topluca yükseldi; United States Antimony %36,24 değer kazandı.'),
 'ar': ('سهم إم بي ماتيريالز يقفز 13.95% وسط ترقب رد صيني عبر المعادن النادرة',
        'ارتفع سهم إم بي ماتيريالز، التي تدير منجم ماونتن باس للمعادن الأرضية النادرة في كاليفورنيا، 13.95% إلى 40.83 دولار يوم الثلاثاء، بعد أن تعهدت وزارة التجارة الصينية باتخاذ إجراءات مضادة حازمة ردا على قانون تصدير الرقائق الأمريكي. ولم تذكر بكين المعادن النادرة، لكن المستثمرين استحضروا هيمنة الصين على تكريرها وعلى صناعة المغناطيسات، فيما يبدأ في الأول من يناير 2027 حظر البنتاغون للمغناطيسات صينية المنشأ.'),
}
MOVE['CDNS'] = {
 'fa': ('سهم کیدنس 13.86٪ سقوط کرد؛ بدترین روز از سال 2008 پس از تصویب لایحه‌ی صادرات تراشه',
        'سهم کیدنس دیزاین سیستمز سه‌شنبه 13.86٪ افت کرد و به 277.71 دلار رسید که بزرگ‌ترین افت یک‌روزه‌ی آن از دسامبر 2008 است. این نخستین روز معاملاتی پس از آن بود که مجلس نمایندگان آمریکا با 331 رأی موافق و بدون مخالف، لایحه‌ی سخت‌تر کردن صادرات تراشه‌های پیشرفته و ابزار تراشه‌سازی به چین را تصویب کرد. متن لایحه به نرم‌افزار طراحی تراشه اشاره‌ای ندارد، اما کارگزاری استون‌اکس عرضه‌ی مدل‌های تازه‌ی کلود از شرکت آنتروپیک را هم عامل فشار بر این بخش دانست.'),
 'es': ('Cadence se hunde un 13,86%, su peor sesión desde 2008, tras el voto del Congreso sobre chips y China',
        'Cadence Design Systems perdió un 13,86% el martes, hasta 277,71 dólares, en la primera sesión después de que la Cámara de Representantes aprobara por 331 votos a 0 un proyecto que endurece la exportación de chips avanzados y equipos de fabricación a China. El texto no menciona el software de diseño de chips, pero todo el sector cayó: el fondo de semiconductores SMH bajó un 4,74% y su rival Synopsys un 10,68%.'),
 'tr': ('Cadence %13,86 düştü: çip ihracat yasası sonrası 2008’den bu yana en kötü gün',
        'Cadence Design Systems salı günü %13,86 değer kaybederek 277,71 dolara indi; bu, Aralık 2008’den beri hissenin en sert günlük düşüşü oldu. ABD Temsilciler Meclisi’nin Çin’e gelişmiş çip ve çip üretim ekipmanı ihracatını sıkılaştıran yasayı 331’e 0 oyla kabul etmesinin ardından ilk işlem gününde çip hisseleri topluca geriledi. Aracı kurum StoneX, Anthropic’in yeni Claude modellerinin de çip tasarım yazılımında yapay zekâ rekabeti kaygısını artırdığını belirtti.'),
 'ar': ('سهم كادنس يهوي 13.86% في أسوأ يوم له منذ 2008 بعد إقرار مشروع قانون تصدير الرقائق',
        'تراجع سهم كادنس ديزاين سيستمز 13.86% إلى 277.71 دولار يوم الثلاثاء، في أول جلسة بعد أن أقر مجلس النواب الأمريكي بأغلبية 331 صوتا مقابل لا شيء مشروع قانون يشدد تصدير الرقائق المتقدمة ومعدات تصنيعها إلى الصين. ولا يذكر نص المشروع برمجيات تصميم الرقائق، غير أن أسهم القطاع كلها هبطت، ونزل سهم منافستها سينوبسيس 10.68%.'),
}
MOVE['COHR'] = {
 'fa': ('سهم کوهرنت با لایحه‌ی صادرات تراشه و طرح محدودیت مراکز داده 12.62٪ افت کرد',
        'سهم کوهرنت، سازنده‌ی قطعات نوری برای مراکز داده‌ی هوش مصنوعی، سه‌شنبه 12.62٪ پایین آمد و به 248.63 دلار رسید. افزون بر ریزش سهام تراشه پس از تصویب لایحه‌ی صادرات، وزارت بازرگانی آمریکا در حال نهایی کردن مقرراتی است که استفاده‌ی شرکت‌های چینی از توان پردازشی هوش مصنوعی در مراکز داده‌ی آمریکا را ممنوع می‌کند؛ شبکه‌ی سی‌ان‌بی‌سی افت سهام تأمین‌کنندگان مراکز داده را به همین طرح نسبت داد.'),
 'es': ('Coherent cae un 12,62% por la ley de chips y el plan para vetar a China en los centros de datos de EE. UU.',
        'Coherent bajó un 12,62% el martes, hasta 248,63 dólares. A la ley de exportación de chips aprobada por el Congreso se sumó un proyecto del Departamento de Comercio, en revisión en la Casa Blanca, para impedir que empresas chinas usen a distancia la capacidad de cómputo de inteligencia artificial alojada en centros de datos estadounidenses; CNBC lo señaló como causa de la caída de los proveedores de esos centros.'),
 'tr': ('Coherent %12,62 düştü: çip yasasına ABD veri merkezleri için Çin kısıtlaması planı eklendi',
        'Optik bileşen üreticisi Coherent salı günü %12,62 düşüşle 248,63 dolara indi. Çip ihracat yasasının yanı sıra ABD Ticaret Bakanlığı, Çinli şirketlerin ABD’deki veri merkezlerinde barındırılan yapay zekâ işlem gücünü uzaktan kullanmasını yasaklayacak bir kural üzerinde çalışıyor. Bakan Howard Lutnick kuralın birkaç hafta içinde çıkmasını beklediğini söyledi; CNBC veri merkezi tedarikçilerindeki düşüşü bu plana bağladı.'),
 'ar': ('سهم كوهيرنت يتراجع 12.62% بفعل قانون الرقائق وخطة لحرمان الشركات الصينية من مراكز البيانات الأمريكية',
        'هبط سهم كوهيرنت، المورد لمكونات الاتصالات الضوئية لمراكز البيانات، 12.62% إلى 248.63 دولار يوم الثلاثاء. وإلى جانب قانون تصدير الرقائق، تعمل وزارة التجارة الأمريكية على قاعدة تمنع الشركات الصينية من استخدام قدرات الحوسبة المخصصة للذكاء الاصطناعي في مراكز البيانات داخل الولايات المتحدة عن بعد، وربطت شبكة سي إن بي سي تراجع موردي مراكز البيانات بهذه الخطة.'),
}
MOVE['LEGN'] = {
 'fa': ('سهم لجند بایوتک پس از تأیید داروی سلولی رقیب از گیلیاد 12.14٪ افت کرد',
        'سهم لجند بایوتک سه‌شنبه 12.14٪ پایین آمد و به 17.16 دلار رسید. سازمان غذا و داروی آمریکا داروی سلول‌درمانی زندمیا، ساخت گیلیاد و شرکت تابعه‌اش کایت، را برای بزرگسالان مبتلا به مولتیپل میلوما که دست‌کم سه خط درمان قبلی را پشت سر گذاشته‌اند با روند تأیید تسریع‌شده مجاز کرد. این دارو رقیب کارویکتی است که لجند همراه با جانسون اند جانسون عرضه می‌کند و بیشتر درآمد شرکت از آن می‌آید.'),
 'es': ('Legend Biotech cae un 12,14% tras la aprobación de la terapia CAR-T rival de Gilead',
        'Legend Biotech perdió un 12,14% el martes, hasta 17,16 dólares, después de que la FDA concediera la aprobación acelerada a Zenddmya, la terapia CAR-T dirigida contra BCMA de Gilead y su filial Kite, para adultos con mieloma múltiple tras al menos tres líneas de tratamiento. Compite con Carvykti, que Legend comercializa con Johnson & Johnson y que aporta la mayor parte de sus ingresos.'),
 'tr': ('Legend Biotech, Gilead’in rakip hücre tedavisinin onayı sonrası %12,14 düştü',
        'Legend Biotech hissesi salı günü %12,14 düşüşle 17,16 dolara indi. ABD Gıda ve İlaç Dairesi (FDA), Gilead ve iştiraki Kite’ın BCMA hedefli CAR-T tedavisi Zenddmya’ya, en az üç tedavi hattından sonra nüks eden multipl miyelom hastaları için hızlandırılmış onay verdi. Tedavi, Legend’in Johnson & Johnson ile birlikte pazarladığı ve gelirlerinin büyük kısmını sağlayan Carvykti’ye rakip oluyor. Hisse son bir ayda yaklaşık %28 yükselmişti.'),
 'ar': ('سهم ليجند بايوتك يتراجع 12.14% بعد موافقة إدارة الغذاء والدواء على علاج منافس من جيلياد',
        'تراجع سهم ليجند بايوتك 12.14% إلى 17.16 دولار يوم الثلاثاء، بعد أن منحت إدارة الغذاء والدواء الأمريكية موافقة معجلة لعلاج زينديميا من جيلياد وشركتها التابعة كايت، وهو علاج بالخلايا التائية المعدلة يستهدف بروتين بي سي إم إيه لدى البالغين المصابين بالورم النقوي المتعدد بعد ثلاثة خطوط علاجية سابقة على الأقل. ويُعد العلاج منافسا لكارفيكتي الذي تسوقه ليجند مع جونسون آند جونسون ويشكل المصدر الرئيسي لإيراداتها.'),
}
MOVE['SNPS'] = {
 'fa': ('سهم سیناپسیس با فشار لایحه‌ی صادرات تراشه 10.68٪ افت کرد',
        'سهم سیناپسیس سه‌شنبه 10.68٪ پایین آمد و به 422.10 دلار رسید، پس از آنکه دوشنبه هم 1.6٪ افت کرده بود. خبر خاصی از خود شرکت منتشر نشد و افت سهم بخشی از ریزش گسترده‌ی سهام تراشه پس از تصویب لایحه‌ی محدودیت صادرات تراشه به چین بود. همان روز سهم انویدیا هم 4.60٪ افت کرد و مؤسسه‌ی اس‌اندپی گلوبال رتبه‌ی اعتباری آن را یک پله پایین آورد.'),
 'es': ('Synopsys cae un 10,68% y suma dos sesiones de pérdidas por la ley de exportación de chips',
        'Synopsys retrocedió un 10,68% el martes, hasta 422,10 dólares, después de haber perdido un 1,6% el lunes. La compañía no publicó noticias propias: el descenso formó parte de la caída general de los valores de chips tras la aprobación en el Congreso de la ley que restringe la exportación de chips avanzados y herramientas de fabricación a China. StoneX citó además los nuevos modelos Claude de Anthropic como un factor que pesa sobre el software de diseño de chips.'),
 'tr': ('Synopsys %10,68 geriledi; çip tasarım yazılımı satıştan en çok etkilenenler arasında',
        'Synopsys hissesi salı günü %10,68 düşüşle 422,10 dolara geriledi; pazartesi de %1,6 kaybetmişti. Şirketten özel bir haber gelmedi. Düşüş, Kongre’nin Çin’e çip ihracatını kısıtlayan yasayı onaylamasının ardından yaşanan genel çip satışının bir parçasıydı. Aynı gün S&P Global’in kredi notunu bir kademe indirdiği Nvidia da %4,60 değer kaybetti.'),
 'ar': ('سهم سينوبسيس ينخفض 10.68% مع امتداد خسائر شركات تصميم الرقائق',
        'انخفض سهم سينوبسيس 10.68% إلى 422.10 دولار يوم الثلاثاء بعد تراجعه 1.6% يوم الاثنين، دون أن تصدر الشركة أي خبر خاص بها. وجاء الهبوط ضمن موجة تراجع واسعة في أسهم الرقائق بعد إقرار الكونغرس قيودا جديدة على تصدير الرقائق إلى الصين، فيما رأت شركة الوساطة ستون إكس أن نماذج كلود الجديدة من أنثروبيك زادت المخاوف من منافسة الذكاء الاصطناعي لبرمجيات التصميم.'),
}
EARN = {}
EARN['KBH'] = ('2026-12-22', {
 'fa': ('کی‌بی هوم: سفارش‌های خالص 24 درصد کم شد و نرخ لغو قراردادها به 25 درصد رسید',
        'این خانه‌ساز آمریکایی در فصل چهارم سال مالی 2026 که 30 نوامبر به پایان رسید 1.54 میلیارد دلار درآمد داشت که 9 درصد کمتر از سال قبل است و سود خالصش از 101.5 به 65.5 میلیون دلار رسید. حاشیه‌ی سود ناخالص مسکن هم از 17.0 به 14.1 درصد پایین آمد. شرکت برای فصل اول سال مالی 2027 تحویل 2000 تا 2100 خانه را پیش‌بینی کرده و می‌گوید درآمد و سودآوری آن فصل پایین‌ترین سطح سال خواهد بود.'),
 'es': ('KB Home ingresa 1.540 millones, un 9% menos, y sus pedidos netos caen un 24%',
        'La constructora de viviendas cerró el 30 de noviembre su cuarto trimestre fiscal con un beneficio neto de 65,5 millones de dólares, 1,07 por acción, frente a 101,5 millones y 1,55 un año antes. Entregó 3.240 casas, un 10% menos, y las cancelaciones subieron al 25% de los pedidos brutos. Para el primer trimestre fiscal de 2027 calcula entre 2.000 y 2.100 entregas y un margen bruto de vivienda de entre el 11,2% y el 12,8%, frente al 14,1% del trimestre.'),
 'pt': ('KB Home tem queda de 9% na receita e diz que o 1º trimestre fiscal de 2027 deve ser o mais fraco do ano',
        'A construtora americana faturou US$ 1,54 bilhão no quarto trimestre fiscal, encerrado em 30 de novembro, e o lucro líquido caiu para US$ 65,5 milhões, ou US$ 1,07 por ação, de US$ 101,5 milhões. A margem bruta das casas recuou de 17,0% para 14,1% com mais pressão sobre os preços, e as encomendas líquidas diminuíram 24%, para 1.827 casas. Para o próximo trimestre, a empresa projeta de 2.000 a 2.100 entregas e margem entre 11,2% e 12,8%.'),
 'de': ('KB Home: Stornoquote steigt auf 25 %, Auftragseingang fällt um 24 %',
        'Im vierten Geschäftsquartal bis zum 30. November sank der Umsatz des US-Hausbauers um 9 % auf 1,54 Mrd. $, der Gewinn je Aktie fiel von 1,55 $ auf 1,07 $. Ausgeliefert wurden 3.240 Häuser, 10 % weniger als vor einem Jahr, und die Bruttomarge im Hausbau schrumpfte von 17,0 % auf 14,1 %. Für das erste Geschäftsquartal 2027 rechnet KB Home mit 2.000 bis 2.100 Auslieferungen und einer Bruttomarge von 11,2 bis 12,8 %.'),
 'fr': ('KB Home : bénéfice annuel par action divisé par deux et commandes en recul de 24 % au quatrième trimestre',
        'Sur l’exercice clos le 30 novembre, le constructeur américain a réalisé 5,03 Md$ de chiffre d’affaires, contre 6,24 Md$ un an plus tôt, et son bénéfice par action est passé de 6,15 $ à 3,06 $. Au seul quatrième trimestre, les revenus ont baissé de 9 % à 1,54 Md$ et le bénéfice net est tombé à 65,5 M$. KB Home prévoit 2 000 à 2 100 livraisons au premier trimestre 2027 et s’attend à ce que ce trimestre marque le point bas de l’année.'),
 'it': ('KB Home, ricavi giù del 9% e ordini netti in calo del 24% nonostante più comunità aperte',
        'Nel quarto trimestre fiscale, chiuso il 30 novembre, il costruttore statunitense ha consegnato 3.240 case, il 10% in meno, con ricavi per 1,54 miliardi di dollari e un utile per azione di 1,07 dollari contro 1,55. Gli ordini netti sono scesi a 1.827 abitazioni anche se il numero medio di comunità è salito del 4%, e le cancellazioni hanno raggiunto il 25%. Per il primo trimestre del 2027 la società stima tra 2.000 e 2.100 consegne.'),
 'tr': ('KB Home ilk çeyreğin yılın en zayıf dönemi olacağını söyledi; net siparişler %24 düştü',
        'ABD’li konut üreticisinin 30 Kasım’da biten mali dördüncü çeyrekte geliri %9 azalarak 1,54 milyar dolara geriledi, net kârı ise 101,5 milyon dolardan 65,5 milyon dolara indi. Hisse başına kâr 1,07 dolar oldu. Şirket 2027 mali yılının ilk çeyreği için 2.000-2.100 konut teslimatı ve %11,2 ile %12,8 arasında konut brüt kâr marjı bekliyor; son çeyrekte bu marj %14,1 idi.'),
 'ja': ('KBホーム、9〜11月期は9％減収　純受注24％減、解約率は25％に上昇',
        '米住宅建設会社の2026年11月期第4四半期の売上高は15億4000万ドル、純利益は6550万ドル（1株1.07ドル）で、前年同期の1億150万ドル（1.55ドル）から減った。引き渡し戸数は10％減の3240戸、住宅の粗利益率は17.0％から14.1％に低下した。2027年度第1四半期の引き渡しは2000〜2100戸を見込み、売上高と収益性は年間で最も低くなるとしている。'),
 'ko': ('KB홈, 4분기 순주문 24% 급감…취소율 25%로 상승',
        '미국 주택건설사 KB홈의 11월 30일 끝난 2026 회계연도 4분기 매출은 15억 4,000만 달러로 9% 줄었고, 주당순이익은 1.55달러에서 1.07달러로 감소했다. 주택 매출총이익률은 17.0%에서 14.1%로 낮아졌다. 회사는 2027 회계연도 1분기 매출과 수익성이 연중 최저가 될 것으로 보고, 주택 인계 2,000~2,100채와 매출총이익률 11.2~12.8%를 제시했다.'),
 'id': ('KB Home: margin kotor rumah turun ke 14,1% karena tekanan harga, pesanan bersih anjlok 24%',
        'Pendapatan pengembang rumah asal Amerika Serikat itu pada kuartal keempat tahun fiskal yang berakhir 30 November turun 9% menjadi 1,54 miliar dolar AS, sementara laba bersih merosot menjadi 65,5 juta dolar AS atau 1,07 dolar AS per saham. Tingkat pembatalan naik ke 25% dari 18%. Untuk kuartal pertama tahun fiskal 2027, perusahaan memperkirakan 2.000 hingga 2.100 rumah diserahkan dengan margin kotor 11,2% hingga 12,8%.'),
 'vi': ('KB Home: lợi nhuận năm tài chính 2026 giảm hơn một nửa, đơn đặt hàng quý 4 giảm 24%',
        'Trong năm tài chính kết thúc ngày 30/11, doanh thu của công ty xây nhà Mỹ giảm từ 6,24 tỷ USD xuống 5,03 tỷ USD và lợi nhuận ròng từ 428,8 triệu USD xuống 191,5 triệu USD. Riêng quý 4, doanh thu giảm 9% còn 1,54 tỷ USD, EPS đạt 1,07 USD so với 1,55 USD, và tỷ lệ hủy đơn tăng lên 25%. Công ty dự kiến doanh thu và khả năng sinh lời quý 1 năm tài chính 2027 sẽ ở mức thấp nhất trong năm.'),
 'ar': ('إيرادات كيه بي هوم تتراجع 9% وطلبات المنازل الصافية تنخفض 24% في الربع الرابع',
        'بلغت إيرادات شركة بناء المنازل الأمريكية 1.54 مليار دولار في الربع المنتهي في 30 نوفمبر، وتراجع صافي الدخل إلى 65.5 مليون دولار أو 1.07 دولار للسهم مقابل 101.5 مليون دولار قبل عام. وارتفعت نسبة إلغاء العقود إلى 25% من إجمالي الطلبات، وانخفض هامش الربح الإجمالي للمساكن من 17.0% إلى 14.1%. وتتوقع الشركة تسليم ما بين 2000 و2100 منزل في الربع الأول من السنة المالية 2027.'),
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
        assert not re.search('[يك]', ''.join(by['fa'])), ('fa arabic letters', t)
    for t, (ed, by) in EARN.items():
        assert not AR_BAN.search(''.join(by['ar'])), ('ar buy/sell word', t)
        assert not re.search('[يك]', ''.join(by['fa'])), ('fa arabic letters', t)
        assert not re.search('[\u067e\u0686\u0698\u06af\u06a9\u06cc]', ''.join(by['ar'])), ('ar persian letters', t)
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
