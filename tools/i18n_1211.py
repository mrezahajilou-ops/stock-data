"""11 Dec 2026: movers of 10 Dec 2026 (Birkenstock, Uranium Energy and Ciena after results; Coty on a Goldman Sachs downgrade;
Viking on takeover talk; Tempus AI on a Wells Fargo initiation; Applied Digital on Nscale's paused project; Symbotic on a
SoftBank block sale) in fa, es, tr, ar; earnings notes CIEN, COST (10 Dec) and SUNB (8 Dec) in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-10'
PX = {'BIRK': ('23.1', '25.01'), 'COTY': ('16.8', '3.61'), 'UEC': ('15.8', '5.05'), 'VKTX': ('15.6', '40.39'),
      'TEM': ('12.4', '54.55'), 'CIEN': ('11.6', '233.57'), 'APLD': ('10.8', '11.64'), 'SYM': ('10.2', '31.97')}
MOVE = {}
MOVE['BIRK'] = {
 'fa': ('سهم بیرکن‌استاک پس از هشدار دربارهٔ کند شدن رشد آمریکا 23.1٪ سقوط کرد',
        'سهم بیرکن‌استاک پنجشنبه 23.1٪ افت کرد و به 25.01 دلار رسید، با اینکه درآمد فصل چهارم و سود سالانه از اهداف خود شرکت بهتر بود. مدیران گفتند تقاضا در قارهٔ آمریکا بیشتر روی یک مدل، صندل بستن، متمرکز شده و رشد این منطقه در سال مالی 2027 کند می‌شود.'),
 'es': ('Birkenstock se desploma un 23,1% al advertir de que su crecimiento en América se frenará',
        'Birkenstock cayó un 23,1%, hasta 25,01 dólares, el jueves, aunque los ingresos del cuarto trimestre y el beneficio anual superaron sus propios objetivos. La empresa dijo que la demanda en América se concentra en su zueco Boston y que el crecimiento en la región se frenará en el ejercicio 2027.'),
 'tr': ('Birkenstock, Amerika’daki büyümenin yavaşlayacağı uyarısıyla %23,1 çöktü',
        'Birkenstock perşembe günü %23,1 düşüşle 25,01 dolara geriledi; oysa dördüncü çeyrek geliri ve yıllık kârı şirketin kendi hedeflerinin üzerindeydi. Şirket, Amerika’daki talebin Boston terliğinde yoğunlaştığını ve bölgedeki büyümenin 2027 mali yılında yavaşlayacağını söyledi.'),
 'ar': ('سهم بيركنستوك يهوي 23.1% بعد تحذيرها من تباطؤ النمو في الأمريكتين',
        'هبط سهم بيركنستوك 23.1% إلى 25.01 دولار يوم الخميس، رغم أن إيرادات الربع الرابع والأرباح السنوية جاءت أعلى من أهداف الشركة نفسها. وقالت الشركة إن الطلب في الأمريكتين بات مركزاً على حذاء واحد من تشكيلتها، وإن النمو هناك سيتباطأ في السنة المالية 2027.'),
}
MOVE['COTY'] = {
 'fa': ('سهم کوتی با کاهش توصیهٔ گلدمن ساکس به فروش، به‌خاطر از دست رفتن مجوز گوچی، 16.8٪ افت کرد',
        'سهم کوتی پنجشنبه برای پنجمین روز پیاپی پایین آمد و با افت 16.8٪ به 3.61 دلار رسید. گلدمن ساکس توصیهٔ خود را از خنثی به فروش کاهش داد و قیمت هدف 2.80 دلار تعیین کرد. دلیل آن بازگرداندن زودهنگام مجوز محصولات زیبایی گوچی تا ژوئن 2027 و سال‌ها از دست دادن سهم بازار است.'),
 'es': ('Coty se hunde un 16,8% después de que Goldman Sachs la rebaje a vender por la pérdida de la licencia de Gucci',
        'Coty cayó un 16,8%, hasta 3,61 dólares, el jueves, su quinta caída seguida, después de que Goldman Sachs rebajara su recomendación de neutral a vender con un precio objetivo de 2,80 dólares. El banco citó la devolución anticipada de la licencia de belleza de Gucci, prevista para junio de 2027, y años de pérdida de cuota de mercado.'),
 'tr': ('Coty, Goldman Sachs’ın Gucci lisansı kaybı nedeniyle önerisini sat’a indirmesiyle %16,8 düştü',
        'Coty perşembe günü üst üste beşinci kez düşerek %16,8 kayıpla 3,61 dolara geriledi. Goldman Sachs önerisini nötrden sat’a indirdi ve 2,80 dolarlık hedef fiyat belirledi. Banka, Gucci güzellik lisansının Haziran 2027’ye kadar erken iadesini ve yıllardır süren pazar payı kaybını gerekçe gösterdi.'),
 'ar': ('سهم كوتي يتراجع 16.8% بعد أن خفّض غولدمان ساكس تقييمه بسبب خسارة ترخيص غوتشي',
        'تراجع سهم كوتي 16.8% إلى 3.61 دولار يوم الخميس، في خامس انخفاض متتالٍ، بعد أن خفّض غولدمان ساكس تقييمه للسهم من محايد إلى سلبي وحدد سعراً مستهدفاً عند 2.80 دولار. وأشار البنك إلى إعادة ترخيص منتجات التجميل لعلامة غوتشي مبكراً بحلول يونيو 2027 وإلى تراجع حصة الشركة السوقية على مدى سنوات.'),
}
MOVE['UEC'] = {
 'fa': ('سهم اورانیوم انرژی با زیان فصلی بزرگ‌تر و فروش صفر 15.8٪ افت کرد و به کف 52 هفته رسید',
        'سهم اورانیوم انرژی پنجشنبه 15.8٪ افت کرد و به 5.05 دلار رسید که پایین‌ترین قیمت 52 هفتهٔ اخیر است. زیان خالص فصل اول مالی به 58.0 میلیون دلار، یعنی 0.12 دلار برای هر سهم، رسید که دو برابر انتظار تحلیلگران بود و شرکت در این فصل هیچ فروشی نداشت.'),
 'es': ('Uranium Energy cae un 15,8%, a mínimos de 52 semanas, tras ampliar su pérdida trimestral sin ventas',
        'Uranium Energy cayó un 15,8%, hasta 5,05 dólares, el jueves, su nivel más bajo en 52 semanas, después de que la pérdida de su primer trimestre fiscal se ampliara a 58,0 millones de dólares, o 0,12 dólares por acción, el doble de lo que esperaban los analistas, en un trimestre sin ventas de uranio.'),
 'tr': ('Uranium Energy, satışsız bir çeyrekte zararını büyütünce %15,8 düşerek 52 haftanın dibine indi',
        'Uranium Energy perşembe günü %15,8 düşüşle 5,05 dolara gerileyerek 52 haftanın en düşük seviyesine indi. İlk mali çeyrekteki net zarar 58,0 milyon dolara, hisse başına 0,12 dolara çıktı; bu, analistlerin beklediğinin iki katıydı ve şirket çeyrekte hiç uranyum satmadı.'),
 'ar': ('سهم يورانيوم إنرجي يتراجع 15.8% إلى أدنى مستوى في 52 أسبوعاً بعد اتساع خسارته الفصلية',
        'تراجع سهم يورانيوم إنرجي 15.8% إلى 5.05 دولار يوم الخميس، وهو أدنى مستوى له في 52 أسبوعاً، بعد أن اتسعت خسارة الربع الأول من سنتها المالية إلى 58.0 مليون دولار، أي 0.12 دولار للسهم، وهو ضعف ما توقعه المحللون، في ربع لم تسجل فيه الشركة أي إيرادات من اليورانيوم.'),
}
MOVE['VKTX'] = {
 'fa': ('سهم وایکینگ تراپیوتیکس در دومین روز رشد با شایعهٔ تأییدنشدهٔ تصاحب از سوی ابوی 15.6٪ جهش کرد',
        'سهم وایکینگ تراپیوتیکس پنجشنبه 15.6٪ بالا رفت و به 40.39 دلار رسید، پس از رشد 13.1٪ در روز چهارشنبه. گزارش‌های ردیابی پرواز از سفر هواپیماهای شرکت ابوی به سن‌دیگو، محل دفتر وایکینگ، خبر داده بود؛ هیچ‌یک از دو شرکت مذاکره‌ای را تأیید نکرده‌اند و کل بازار 2.9٪ افت کرد.'),
 'es': ('Viking Therapeutics sube un 15,6% por segundo día ante rumores no confirmados de una oferta de AbbVie',
        'Viking Therapeutics subió un 15,6%, hasta 40,39 dólares, el jueves, tras ganar un 13,1% el miércoles, por especulaciones de que AbbVie podría comprar a la desarrolladora de fármacos contra la obesidad. Ninguna de las dos empresas ha confirmado conversaciones, y el mercado cayó un 2,9% ese día.'),
 'tr': ('Viking Therapeutics, AbbVie’nin teklif vereceğine dair doğrulanmamış söylentilerle ikinci gün %15,6 yükseldi',
        'Viking Therapeutics, çarşamba günkü %13,1’lik yükselişin ardından perşembe günü de %15,6 artışla 40,39 dolara çıktı. AbbVie’nin obezite ilacı geliştiren şirkete teklif verebileceği söylentileri yayıldı; iki şirket de herhangi bir görüşmeyi doğrulamadı ve piyasa genelinde %2,9 düştü.'),
 'ar': ('سهم فايكنغ ثيرابيوتكس يقفز 15.6% لليوم الثاني على تكهنات غير مؤكدة باستحواذ أبفي عليها',
        'ارتفع سهم فايكنغ ثيرابيوتكس 15.6% إلى 40.39 دولار يوم الخميس، بعد صعوده 13.1% يوم الأربعاء، مع انتشار تكهنات بأن أبفي قد تسعى إلى الاستحواذ على الشركة المطورة لأدوية السمنة. ولم تؤكد أي من الشركتين وجود محادثات، فيما تراجعت السوق 2.9% في اليوم نفسه.'),
}
MOVE['TEM'] = {
 'fa': ('سهم تمپوس ای‌آی پس از توصیهٔ خنثی ولز فارگو و فروش گسترده در سهام هوش مصنوعی 12.4٪ افت کرد',
        'سهم تمپوس ای‌آی پنجشنبه 12.4٪ افت کرد و به 54.55 دلار رسید، یعنی چهار برابر افت 2.9٪ شاخص اس‌اندپی 500. ولز فارگو پوشش این سهم را با توصیهٔ خنثی آغاز کرد و هم‌زمان سهام گران هوش مصنوعی پس از توقف یک پروژهٔ بزرگ مرکز داده به‌شدت فروخته شدند.'),
 'es': ('Tempus AI cae un 12,4% tras una valoración neutral de Wells Fargo y la venta generalizada de valores de IA',
        'Tempus AI cayó un 12,4%, hasta 54,55 dólares, el jueves, cuatro veces más que el 2,9% que perdió el S&P 500, después de que Wells Fargo iniciara su cobertura con una recomendación neutral en un día de fuertes ventas en valores de inteligencia artificial tras la pausa de un gran proyecto de centros de datos.'),
 'tr': ('Tempus AI, Wells Fargo’nun nötr başlangıcı ve yapay zekâ hisselerindeki satışla %12,4 düştü',
        'Tempus AI perşembe günü %12,4 düşüşle 54,55 dolara geriledi; bu, S&P 500’ün %2,9’luk kaybının dört katıydı. Wells Fargo hisseyi nötr öneriyle takibe aldı; aynı gün büyük bir veri merkezi projesinin durdurulması haberiyle yapay zekâ hisselerinde sert satış yaşandı.'),
 'ar': ('سهم تيمبوس للذكاء الاصطناعي يتراجع 12.4% بعد تقييم محايد من ويلز فارغو وموجة هبوط في أسهم الذكاء الاصطناعي',
        'تراجع سهم تيمبوس للذكاء الاصطناعي 12.4% إلى 54.55 دولار يوم الخميس، أي أربعة أضعاف تراجع مؤشر ستاندرد آند بورز 500 البالغ 2.9%، بعد أن بدأ ويلز فارغو تغطية السهم بتقييم محايد، في يوم هبطت فيه أسهم الذكاء الاصطناعي بعد توقف مشروع كبير لمراكز البيانات.'),
}
MOVE['CIEN'] = {
 'fa': ('سهم سینا با هزینهٔ 128 میلیون دلاری موجودی کالا 11.6٪ افت کرد، با وجود افزایش پیش‌بینی 2027',
        'سهم سینا پنجشنبه 11.6٪ افت کرد و به 233.57 دلار رسید. هزینهٔ غیرنقدی 128 میلیون دلاری بابت موجودی کالای مازاد، حاشیهٔ سود ناخالص و سود فصل چهارم را پایین‌تر از انتظار برد؛ این در حالی بود که درآمد 33٪ رشد کرد، هدف درآمد سال مالی 2027 بالا رفت و برنامهٔ بازخرید 5 میلیارد دلاری سهام اعلام شد.'),
 'es': ('Ciena cae un 11,6% por un cargo de inventario de 128 millones que recorta su margen, pese a mejorar sus previsiones para 2027',
        'Ciena cayó un 11,6%, hasta 233,57 dólares, el jueves, después de que un cargo de inventario de 128 millones de dólares dejara el margen bruto y el beneficio del cuarto trimestre por debajo de lo esperado, eclipsando un alza del 33% en los ingresos, la mejora de sus objetivos para 2027 y una nueva recompra de acciones de 5.000 millones.'),
 'tr': ('Ciena, marjını düşüren 128 milyon dolarlık stok gideriyle 2027 beklentisini yükseltmesine rağmen %11,6 düştü',
        'Ciena perşembe günü %11,6 düşüşle 233,57 dolara geriledi. 128 milyon dolarlık stok gideri dördüncü çeyrek brüt marjını ve kârını beklentilerin altına çekti; bu, gelirdeki %33’lük artışı, yükseltilen 2027 hedeflerini ve 5 milyar dolarlık yeni hisse geri alım programını gölgede bıraktı.'),
 'ar': ('سهم سيينا يتراجع 11.6% بعد رسوم مخزون بقيمة 128 مليون دولار خفضت هامشه رغم رفع توقعات 2027',
        'تراجع سهم سيينا 11.6% إلى 233.57 دولار يوم الخميس، بعد أن خفضت رسوم غير نقدية بقيمة 128 مليون دولار على المخزون الهامش الإجمالي وأرباح الربع الرابع إلى ما دون التوقعات، وطغى ذلك على نمو الإيرادات 33% ورفع أهداف السنة المالية 2027 وإعلان برنامج بقيمة 5 مليارات دولار لتقليص عدد الأسهم.'),
}
MOVE['APLD'] = {
 'fa': ('سهم اپلاید دیجیتال با توقف پروژهٔ انسکیل و افزایش نرخ بهره 10.8٪ افت کرد',
        'سهم اپلاید دیجیتال پنجشنبه 10.8٪ افت کرد و به 11.64 دلار رسید و زیان یک‌هفته‌ای آن به حدود یک‌چهارم رسید. سازندگان مراکز دادهٔ هوش مصنوعی پس از آنکه انسکیل ساخت یک پروژهٔ بزرگ را به‌دلیل کمبود تأمین مالی متوقف کرد و فدرال رزرو یک روز پیش‌تر نرخ بهره را بالا برد، فروخته شدند.'),
 'es': ('Applied Digital cae un 10,8% por la pausa del proyecto de Nscale y la subida de tipos de la Fed',
        'Applied Digital cayó un 10,8%, hasta 11,64 dólares, el jueves, y acumula una pérdida de cerca de una cuarta parte en una semana, ya que los constructores de centros de datos para IA sufrieron ventas después de que Nscale pausara un gran proyecto por falta de financiación y la Reserva Federal subiera los tipos el día anterior.'),
 'tr': ('Applied Digital, Nscale projesinin durması ve Fed’in faiz artışıyla %10,8 düştü',
        'Applied Digital perşembe günü %10,8 düşüşle 11,64 dolara geriledi ve haftalık kaybı yaklaşık dörtte bire ulaştı. Nscale’in finansman eksikliği nedeniyle büyük bir projeyi durdurması ve Fed’in bir gün önce faizi artırması, yapay zekâ veri merkezi kuran şirketlerde satışa yol açtı.'),
 'ar': ('سهم أبلايد ديجيتال يتراجع 10.8% بعد توقف مشروع إن سكيل ورفع الفيدرالي للفائدة',
        'تراجع سهم أبلايد ديجيتال 10.8% إلى 11.64 دولار يوم الخميس، لتبلغ خسارته في أسبوع نحو الربع، إذ تراجعت أسهم شركات بناء مراكز بيانات الذكاء الاصطناعي بعد أن أوقفت إن سكيل مشروعاً كبيراً لنقص التمويل ورفع الاحتياطي الفيدرالي سعر الفائدة في اليوم السابق.'),
}
MOVE['SYM'] = {
 'fa': ('سهم سیمبوتیک پس از فروش حدود 284 میلیون دلار سهام توسط شرکت وابسته به سافت‌بانک 10.2٪ افت کرد',
        'سهم سیمبوتیک پنجشنبه 10.2٪ افت کرد و به 31.97 دلار رسید. به گزارش بلومبرگ، یک شرکت وابسته به سافت‌بانک حدود 8.5 میلیون سهم به ارزش نزدیک 284 میلیون دلار را در یک معاملهٔ بلوکی با 6٪ تخفیف نسبت به قیمت پایانی چهارشنبه فروخت.'),
 'es': ('Symbotic cae un 10,2% después de que una filial de SoftBank venda unos 284 millones en acciones con descuento',
        'Symbotic cayó un 10,2%, hasta 31,97 dólares, el jueves, después de que una filial de SoftBank vendiera unos 8,5 millones de acciones, por unos 284 millones de dólares, en una operación en bloque con un descuento del 6% sobre el cierre del miércoles, según Bloomberg News.'),
 'tr': ('Symbotic, SoftBank iştirakinin yaklaşık 284 milyon dolarlık hisseyi iskontolu satmasıyla %10,2 düştü',
        'Symbotic perşembe günü %10,2 düşüşle 31,97 dolara geriledi. Bloomberg News’e göre bir SoftBank iştiraki, yaklaşık 284 milyon dolar değerindeki 8,5 milyon hisseyi çarşamba kapanışına göre %6 iskontolu bir blok işlemle sattı.'),
 'ar': ('سهم سيمبوتيك يتراجع 10.2% بعد أن طرحت شركة تابعة لسوفت بنك حصة بنحو 284 مليون دولار بخصم',
        'تراجع سهم سيمبوتيك 10.2% إلى 31.97 دولار يوم الخميس، بعد أن طرحت شركة تابعة لمجموعة سوفت بنك نحو 8.5 مليون سهم بقيمة تقارب 284 مليون دولار في صفقة مجمعة بخصم 6% عن سعر إغلاق الأربعاء، بحسب وكالة بلومبرغ.'),
}

EARN = {}
EARN['CIEN'] = ('2026-12-10', {
 'fa': ('درآمد سینا 33٪ رشد کرد و به 1.80 میلیارد دلار رسید، اما هزینهٔ 128 میلیون دلاری موجودی کالا حاشیهٔ سود فصل را پایین آورد',
        'درآمد فصل چهارم سینا 33٪ رشد کرد و به 1.80 میلیارد دلار رسید و درآمد سال مالی 2026 با رشد 36٪ به 6.47 میلیارد دلار رسید. هزینهٔ غیرنقدی 128 میلیون دلاری موجودی کالا حاشیهٔ سود ناخالص تعدیل‌شده را به 41.5٪ و سود تعدیل‌شدهٔ هر سهم را به 1.89 دلار رساند. شرکت هدف درآمد سال مالی 2027 را حدود 8.60 میلیارد دلار اعلام کرد و برنامهٔ بازخرید 5 میلیارد دلاری سهام را تصویب کرد.'),
 'es': ('Los ingresos de Ciena suben un 33%, hasta 1.800 millones de dólares, pero un cargo de inventario de 128 millones recorta el margen del trimestre',
        'Los ingresos del cuarto trimestre de Ciena subieron un 33%, hasta 1.800 millones de dólares, y los del ejercicio 2026 un 36%, hasta 6.470 millones. Un cargo de inventario sin efecto en caja de 128 millones redujo el margen bruto ajustado al 41,5% y el BPA ajustado a 1,89 dólares. La empresa elevó su objetivo de ingresos para 2027 a unos 8.600 millones y anunció una recompra de 5.000 millones.'),
 'pt': ('Receita da Ciena sobe 33%, para US$ 1,80 bilhão, mas uma baixa de estoque de US$ 128 milhões reduz a margem do trimestre',
        'A receita do quarto trimestre da Ciena subiu 33%, para US$ 1,80 bilhão, e a do ano fiscal de 2026 avançou 36%, para US$ 6,47 bilhões. Uma baixa contábil de estoque de US$ 128 milhões, sem efeito caixa, reduziu a margem bruta ajustada para 41,5% e o LPA ajustado para US$ 1,89. A empresa elevou a meta de receita para 2027 a cerca de US$ 8,60 bilhões e anunciou uma recompra de US$ 5 bilhões.'),
 'de': ('Cienas Umsatz steigt um 33 % auf 1,80 Mrd. US-Dollar, doch eine Lagerabschreibung von 128 Mio. drückt die Quartalsmarge',
        'Cienas Umsatz im vierten Quartal stieg um 33 % auf 1,80 Mrd. US-Dollar, im Geschäftsjahr 2026 um 36 % auf 6,47 Mrd. Eine nicht zahlungswirksame Lagerabschreibung von 128 Mio. Dollar senkte die bereinigte Bruttomarge auf 41,5 % und das bereinigte Ergebnis je Aktie auf 1,89 Dollar. Das Unternehmen hob sein Umsatzziel für 2027 auf rund 8,60 Mrd. an und kündigte Aktienrückkäufe über 5 Mrd. Dollar an.'),
 'fr': ('Le chiffre d’affaires de Ciena bondit de 33 % à 1,80 milliard de dollars, mais une dépréciation de stocks de 128 millions pèse sur la marge',
        'Le chiffre d’affaires du quatrième trimestre de Ciena a progressé de 33 % à 1,80 milliard de dollars, et celui de l’exercice 2026 de 36 % à 6,47 milliards. Une dépréciation de stocks sans effet sur la trésorerie de 128 millions a ramené la marge brute ajustée à 41,5 % et le BPA ajusté à 1,89 dollar. Le groupe vise environ 8,60 milliards de revenus en 2027 et annonce un rachat d’actions de 5 milliards.'),
 'it': ('I ricavi di Ciena salgono del 33% a 1,80 miliardi di dollari, ma una svalutazione delle scorte da 128 milioni riduce il margine',
        'I ricavi del quarto trimestre di Ciena sono saliti del 33% a 1,80 miliardi di dollari e quelli dell’esercizio 2026 del 36% a 6,47 miliardi. Una svalutazione delle scorte senza effetti di cassa da 128 milioni ha ridotto il margine lordo rettificato al 41,5% e l’utile rettificato per azione a 1,89 dollari. Il gruppo punta a ricavi di circa 8,60 miliardi nel 2027 e annuncia riacquisti di azioni per 5 miliardi.'),
 'tr': ('Ciena’nın geliri %33 artışla 1,80 milyar dolara çıktı, ancak 128 milyon dolarlık stok gideri çeyrek marjını düşürdü',
        'Ciena’nın dördüncü çeyrek geliri %33 artışla 1,80 milyar dolara, 2026 mali yılı geliri ise %36 artışla 6,47 milyar dolara ulaştı. 128 milyon dolarlık nakit dışı stok gideri düzeltilmiş brüt marjı %41,5’e, düzeltilmiş hisse başına kârı 1,89 dolara indirdi. Şirket 2027 gelir hedefini yaklaşık 8,60 milyar dolara yükseltti ve 5 milyar dolarlık hisse geri alımı açıkladı.'),
 'ja': ('シエナの売上高は33%増の18.0億ドル、ただし1億2,800万ドルの在庫評価損が四半期の利益率を押し下げ',
        'シエナの第4四半期売上高は33%増の18.0億ドル、2026年度の売上高は36%増の64.7億ドルとなった。1億2,800万ドルの非現金の在庫評価損により、調整後売上総利益率は41.5%、調整後1株利益は1.89ドルにとどまった。同社は2027年度の売上高目標を約86.0億ドルとし、50億ドルの自社株買いを発表した。'),
 'ko': ('시에나 매출 33% 늘어난 18억 달러, 1억 2,800만 달러 재고 비용이 분기 마진 끌어내려',
        '시에나의 4분기 매출은 33% 늘어난 18억 달러, 2026 회계연도 매출은 36% 늘어난 64억 7,000만 달러였다. 1억 2,800만 달러의 비현금성 재고 비용으로 조정 매출총이익률은 41.5%, 조정 주당순이익은 1.89달러에 그쳤다. 회사는 2027 회계연도 매출 목표를 약 86억 달러로 제시하고 50억 달러 규모의 자사주 매입을 발표했다.'),
 'id': ('Pendapatan Ciena naik 33% menjadi 1,80 miliar dolar AS, tetapi beban persediaan 128 juta dolar menekan margin kuartal',
        'Pendapatan kuartal keempat Ciena naik 33% menjadi 1,80 miliar dolar AS dan pendapatan tahun fiskal 2026 naik 36% menjadi 6,47 miliar dolar. Beban persediaan nontunai sebesar 128 juta dolar menurunkan margin kotor yang disesuaikan menjadi 41,5% dan laba per saham yang disesuaikan menjadi 1,89 dolar. Perusahaan menargetkan pendapatan sekitar 8,60 miliar dolar pada 2027 dan mengumumkan pembelian kembali saham 5 miliar dolar.'),
 'vi': ('Doanh thu Ciena tăng 33% lên 1,80 tỷ USD, nhưng khoản trích lập hàng tồn kho 128 triệu USD kéo biên lợi nhuận quý đi xuống',
        'Doanh thu quý IV của Ciena tăng 33% lên 1,80 tỷ USD, doanh thu năm tài chính 2026 tăng 36% lên 6,47 tỷ USD. Khoản trích lập hàng tồn kho không dùng tiền mặt 128 triệu USD khiến biên lợi nhuận gộp điều chỉnh giảm còn 41,5% và EPS điều chỉnh còn 1,89 USD. Công ty nâng mục tiêu doanh thu năm 2027 lên khoảng 8,60 tỷ USD và công bố chương trình mua lại cổ phiếu 5 tỷ USD.'),
 'ar': ('إيرادات سيينا ترتفع 33% إلى 1.80 مليار دولار لكن رسوم مخزون بقيمة 128 مليون دولار تخفض هامش الربع',
        'ارتفعت إيرادات سيينا في الربع الرابع 33% إلى 1.80 مليار دولار، وإيرادات السنة المالية 2026 بنسبة 36% إلى 6.47 مليار دولار. وخفضت رسوم غير نقدية بقيمة 128 مليون دولار على المخزون الهامش الإجمالي المعدل إلى 41.5% وربحية السهم المعدلة إلى 1.89 دولار. ورفعت الشركة هدف إيراداتها للسنة المالية 2027 إلى نحو 8.60 مليار دولار وأعلنت برنامجاً بقيمة 5 مليارات دولار لتقليص عدد الأسهم.'),
})
EARN['COST'] = ('2026-12-10', {
 'fa': ('فروش فصل اول کاستکو 12.7٪ رشد کرد و به 74.36 میلیارد دلار رسید و سود هر سهم با کمک اقلام یک‌باره به 5.66 دلار رسید',
        'فروش خالص کاستکو در 12 هفتهٔ منتهی به 22 نوامبر 12.7٪ رشد کرد و به 74.36 میلیارد دلار رسید و سود رقیق‌شدهٔ هر سهم از 4.50 دلار به 5.66 دلار افزایش یافت. این رقم شامل 0.73 دلار منافع یک‌بارهٔ مالیاتی و بازپرداخت تعرفه است و بدون آن سود هر سهم 4.93 دلار بود. درآمد حق عضویت 6.2٪ رشد کرد و به 1.41 میلیارد دلار رسید.'),
 'es': ('Las ventas de Costco en el primer trimestre suben un 12,7%, hasta 74.360 millones, y el BPA llega a 5,66 dólares con ayuda de partidas puntuales',
        'Las ventas netas de Costco subieron un 12,7%, hasta 74.360 millones de dólares, en las 12 semanas hasta el 22 de noviembre, y el BPA diluido pasó de 4,50 a 5,66 dólares. La cifra incluye 0,73 dólares de beneficios puntuales por impuestos y devoluciones de aranceles; sin ellos, el BPA fue de 4,93 dólares. Las cuotas de socio crecieron un 6,2%, hasta 1.410 millones.'),
 'pt': ('Vendas da Costco no primeiro trimestre sobem 12,7%, para US$ 74,36 bilhões, e o LPA chega a US$ 5,66 com ajuda de itens pontuais',
        'As vendas líquidas da Costco subiram 12,7%, para US$ 74,36 bilhões, nas 12 semanas até 22 de novembro, e o LPA diluído passou de US$ 4,50 para US$ 5,66. O número inclui US$ 0,73 de ganhos pontuais com impostos e reembolsos de tarifas; sem eles, o LPA foi de US$ 4,93. As taxas de associação cresceram 6,2%, para US$ 1,41 bilhão.'),
 'de': ('Costcos Umsatz im ersten Quartal steigt um 12,7 % auf 74,36 Mrd. Dollar, Gewinn je Aktie dank Einmaleffekten bei 5,66 Dollar',
        'Costcos Nettoumsatz stieg in den zwölf Wochen bis 22. November um 12,7 % auf 74,36 Mrd. US-Dollar, der verwässerte Gewinn je Aktie von 4,50 auf 5,66 Dollar. Darin stecken 0,73 Dollar aus einmaligen Steuer- und Zollrückerstattungseffekten; ohne sie lag der Gewinn je Aktie bei 4,93 Dollar. Die Mitgliedsgebühren wuchsen um 6,2 % auf 1,41 Mrd. Dollar.'),
 'fr': ('Les ventes de Costco au premier trimestre progressent de 12,7 % à 74,36 milliards et le BPA atteint 5,66 dollars grâce à des éléments ponctuels',
        'Les ventes nettes de Costco ont progressé de 12,7 % à 74,36 milliards de dollars sur les 12 semaines closes le 22 novembre, et le BPA dilué est passé de 4,50 à 5,66 dollars. Ce chiffre inclut 0,73 dollar d’éléments ponctuels liés à l’impôt et à des remboursements de droits de douane ; hors ces éléments, le BPA ressort à 4,93 dollars. Les cotisations des membres ont augmenté de 6,2 % à 1,41 milliard.'),
 'it': ('Le vendite di Costco nel primo trimestre salgono del 12,7% a 74,36 miliardi e l’utile per azione arriva a 5,66 dollari grazie a voci una tantum',
        'Le vendite nette di Costco sono salite del 12,7% a 74,36 miliardi di dollari nelle 12 settimane al 22 novembre e l’utile diluito per azione è passato da 4,50 a 5,66 dollari. Il dato include 0,73 dollari di benefici una tantum da imposte e rimborsi di dazi; senza di essi l’utile per azione è stato di 4,93 dollari. Le quote associative sono cresciute del 6,2% a 1,41 miliardi.'),
 'tr': ('Costco’nun ilk çeyrek satışları %12,7 artışla 74,36 milyar dolara çıktı, hisse başına kâr tek seferlik kalemlerle 5,66 dolar oldu',
        'Costco’nun 22 Kasım’da biten 12 haftalık dönemde net satışları %12,7 artışla 74,36 milyar dolara, seyreltilmiş hisse başına kârı 4,50 dolardan 5,66 dolara yükseldi. Bu rakam vergi ve gümrük vergisi iadelerinden gelen 0,73 dolarlık tek seferlik kazancı içeriyor; bunlar hariç hisse başına kâr 4,93 dolardı. Üyelik gelirleri %6,2 artışla 1,41 milyar dolara ulaştı.'),
 'ja': ('コストコの第1四半期売上高は12.7%増の743.6億ドル、一時的要因で1株利益は5.66ドルに',
        'コストコの11月22日までの12週間の純売上高は12.7%増の743.6億ドル、希薄化後1株利益は4.50ドルから5.66ドルに増えた。これには税金と関税還付による一時的な利益0.73ドルが含まれ、それを除くと1株利益は4.93ドルだった。会費収入は6.2%増の14.1億ドルだった。'),
 'ko': ('코스트코 1분기 매출 12.7% 늘어난 743억 6,000만 달러, 일회성 항목에 힘입어 주당순이익 5.66달러',
        '코스트코의 11월 22일까지 12주간 순매출은 12.7% 늘어난 743억 6,000만 달러, 희석 주당순이익은 4.50달러에서 5.66달러로 늘었다. 여기에는 세금과 관세 환급에 따른 일회성 이익 0.73달러가 포함되며, 이를 제외한 주당순이익은 4.93달러였다. 회비 수입은 6.2% 늘어난 14억 1,000만 달러였다.'),
 'id': ('Penjualan kuartal pertama Costco naik 12,7% menjadi 74,36 miliar dolar AS dan laba per saham mencapai 5,66 dolar berkat pos satu kali',
        'Penjualan bersih Costco naik 12,7% menjadi 74,36 miliar dolar AS dalam 12 minggu hingga 22 November, dan laba dilusian per saham naik dari 4,50 menjadi 5,66 dolar. Angka itu mencakup 0,73 dolar keuntungan satu kali dari pajak dan pengembalian tarif; tanpa itu, laba per saham 4,93 dolar. Pendapatan iuran anggota tumbuh 6,2% menjadi 1,41 miliar dolar.'),
 'vi': ('Doanh số quý I của Costco tăng 12,7% lên 74,36 tỷ USD, EPS đạt 5,66 USD nhờ các khoản một lần',
        'Doanh số thuần của Costco trong 12 tuần đến ngày 22 tháng 11 tăng 12,7% lên 74,36 tỷ USD, EPS pha loãng tăng từ 4,50 lên 5,66 USD. Con số này gồm 0,73 USD lợi ích một lần từ thuế và hoàn thuế quan; nếu loại bỏ, EPS là 4,93 USD. Phí hội viên tăng 6,2% lên 1,41 tỷ USD.'),
 'ar': ('مبيعات كوستكو في الربع الأول ترتفع 12.7% إلى 74.36 مليار دولار وربحية السهم تبلغ 5.66 دولار بدعم بنود لمرة واحدة',
        'ارتفع صافي مبيعات كوستكو 12.7% إلى 74.36 مليار دولار في الأسابيع الاثني عشر المنتهية في 22 نوفمبر، وزادت ربحية السهم المخففة من 4.50 إلى 5.66 دولار. ويشمل الرقم 0.73 دولار من مكاسب لمرة واحدة من الضرائب واسترداد رسوم جمركية، ومن دونها بلغت ربحية السهم 4.93 دولار. ونمت رسوم العضوية 6.2% إلى 1.41 مليار دولار.'),
})
EARN['SUNB'] = ('2026-12-08', {
 'fa': ('سان‌بلت رنتالز درآمد بی‌سابقهٔ 3.34 میلیارد دلاری با رشد 12.8٪ ثبت کرد و پیش‌بینی سال مالی 2027 را بالا برد',
        'درآمد فصل دوم سان‌بلت رنتالز 12.8٪ رشد کرد و به رکورد 3.34 میلیارد دلار رسید، درآمد اجاره 13.8٪ و سود رقیق‌شدهٔ هر سهم 18.4٪ رشد کرد و به 1.22 دلار رسید. درآمد اجارهٔ تجهیزات تخصصی 25.7٪ بالا رفت. شرکت هدف سال مالی 2027 را به رشد درآمد 10.5٪ تا 12.5٪ و سود تعدیل‌شدهٔ پیش از بهره، مالیات و استهلاک 5.15 تا 5.27 میلیارد دلار افزایش داد.'),
 'es': ('Sunbelt Rentals registra ingresos récord de 3.340 millones, un 12,8% más, y eleva sus previsiones para el ejercicio 2027',
        'Los ingresos del segundo trimestre de Sunbelt Rentals subieron un 12,8%, hasta un récord de 3.340 millones de dólares; los de alquiler crecieron un 13,8% y el BPA diluido un 18,4%, hasta 1,22 dólares. El alquiler especializado creció un 25,7%. La empresa elevó sus objetivos para 2027 a un crecimiento de ingresos del 10,5% al 12,5% y un EBITDA ajustado de 5.150 a 5.270 millones.'),
 'pt': ('Sunbelt Rentals registra receita recorde de US$ 3,34 bilhões, alta de 12,8%, e eleva projeções para o ano fiscal de 2027',
        'A receita do segundo trimestre da Sunbelt Rentals subiu 12,8%, para o recorde de US$ 3,34 bilhões; a receita de locação cresceu 13,8% e o LPA diluído 18,4%, para US$ 1,22. A locação especializada avançou 25,7%. A empresa elevou as metas de 2027 para crescimento de receita de 10,5% a 12,5% e EBITDA ajustado de US$ 5,15 bilhões a US$ 5,27 bilhões.'),
 'de': ('Sunbelt Rentals meldet Rekordumsatz von 3,34 Mrd. Dollar, plus 12,8 %, und hebt die Prognose für das Geschäftsjahr 2027',
        'Der Umsatz von Sunbelt Rentals im zweiten Quartal stieg um 12,8 % auf den Rekordwert von 3,34 Mrd. US-Dollar, die Mieterlöse um 13,8 % und der verwässerte Gewinn je Aktie um 18,4 % auf 1,22 Dollar. Das Spezialmietgeschäft wuchs um 25,7 %. Für 2027 erwartet das Unternehmen nun 10,5 % bis 12,5 % Umsatzwachstum und ein bereinigtes EBITDA von 5,15 bis 5,27 Mrd. Dollar.'),
 'fr': ('Sunbelt Rentals affiche un chiffre d’affaires record de 3,34 milliards, en hausse de 12,8 %, et relève ses prévisions 2027',
        'Le chiffre d’affaires du deuxième trimestre de Sunbelt Rentals a progressé de 12,8 % à un record de 3,34 milliards de dollars ; les revenus locatifs ont crû de 13,8 % et le BPA dilué de 18,4 % à 1,22 dollar. La location spécialisée a bondi de 25,7 %. Le groupe vise désormais pour 2027 une croissance du chiffre d’affaires de 10,5 % à 12,5 % et un EBITDA ajusté de 5,15 à 5,27 milliards.'),
 'it': ('Sunbelt Rentals registra ricavi record per 3,34 miliardi, +12,8%, e alza le previsioni per l’esercizio 2027',
        'I ricavi del secondo trimestre di Sunbelt Rentals sono saliti del 12,8% al record di 3,34 miliardi di dollari; i ricavi da noleggio sono cresciuti del 13,8% e l’utile diluito per azione del 18,4% a 1,22 dollari. Il noleggio specializzato è salito del 25,7%. Il gruppo ora punta per il 2027 a una crescita dei ricavi dal 10,5% al 12,5% e a un EBITDA rettificato da 5,15 a 5,27 miliardi.'),
 'tr': ('Sunbelt Rentals %12,8 artışla 3,34 milyar dolarlık rekor gelir açıkladı ve 2027 mali yılı tahminini yükseltti',
        'Sunbelt Rentals’ın ikinci çeyrek geliri %12,8 artışla 3,34 milyar dolarlık rekora ulaştı; kiralama geliri %13,8, seyreltilmiş hisse başına kâr ise %18,4 artışla 1,22 dolar oldu. Uzmanlık kiralama geliri %25,7 büyüdü. Şirket 2027 hedefini %10,5–12,5 gelir büyümesine ve 5,15–5,27 milyar dolarlık düzeltilmiş FAVÖK’e yükseltti.'),
 'ja': ('サンベルト・レンタルズ、売上高は12.8%増の過去最高33.4億ドル、2027年度見通しを上方修正',
        'サンベルト・レンタルズの第2四半期売上高は12.8%増の過去最高33.4億ドル、レンタル収入は13.8%増、希薄化後1株利益は18.4%増の1.22ドルとなった。専門機材レンタル収入は25.7%増えた。同社は2027年度の見通しを売上高10.5%〜12.5%増、調整後EBITDA51.5億〜52.7億ドルに引き上げた。'),
 'ko': ('선벨트 렌털스, 매출 12.8% 늘어난 사상 최대 33억 4,000만 달러… 2027 회계연도 전망 상향',
        '선벨트 렌털스의 2분기 매출은 12.8% 늘어난 사상 최대 33억 4,000만 달러, 렌털 매출은 13.8% 늘었고 희석 주당순이익은 18.4% 늘어난 1.22달러였다. 특수 장비 렌털 매출은 25.7% 증가했다. 회사는 2027 회계연도 전망을 매출 10.5~12.5% 성장, 조정 EBITDA 51억 5,000만~52억 7,000만 달러로 높였다.'),
 'id': ('Sunbelt Rentals mencatat pendapatan rekor 3,34 miliar dolar AS, naik 12,8%, dan menaikkan panduan tahun fiskal 2027',
        'Pendapatan kuartal kedua Sunbelt Rentals naik 12,8% ke rekor 3,34 miliar dolar AS; pendapatan sewa naik 13,8% dan laba dilusian per saham naik 18,4% menjadi 1,22 dolar. Sewa peralatan khusus tumbuh 25,7%. Perusahaan menaikkan target 2027 menjadi pertumbuhan pendapatan 10,5% hingga 12,5% dan EBITDA yang disesuaikan 5,15 hingga 5,27 miliar dolar.'),
 'vi': ('Sunbelt Rentals đạt doanh thu kỷ lục 3,34 tỷ USD, tăng 12,8%, và nâng dự báo năm tài chính 2027',
        'Doanh thu quý II của Sunbelt Rentals tăng 12,8% lên mức kỷ lục 3,34 tỷ USD; doanh thu cho thuê tăng 13,8% và EPS pha loãng tăng 18,4% lên 1,22 USD. Mảng cho thuê chuyên dụng tăng 25,7%. Công ty nâng mục tiêu năm 2027 lên mức tăng doanh thu 10,5% đến 12,5% và EBITDA điều chỉnh 5,15 đến 5,27 tỷ USD.'),
 'ar': ('صن بلت رنتالز تسجل إيرادات قياسية 3.34 مليار دولار بنمو 12.8% وترفع توقعات السنة المالية 2027',
        'ارتفعت إيرادات صن بلت رنتالز في الربع الثاني 12.8% إلى مستوى قياسي بلغ 3.34 مليار دولار، ونمت إيرادات التأجير 13.8% وربحية السهم المخففة 18.4% إلى 1.22 دولار. وقفزت إيرادات تأجير المعدات المتخصصة 25.7%. ورفعت الشركة أهداف السنة المالية 2027 إلى نمو في الإيرادات بين 10.5% و12.5% وأرباح معدلة قبل الفوائد والضرائب والإهلاك بين 5.15 و5.27 مليار دولار.'),
})

def _price_check():
    for t, (pct, close) in PX.items():
        for lang, (h, sm) in MOVE[t].items():
            txt = h + ' ' + sm
            p, c = (pct, close) if lang in ('fa', 'ar') else (pct.replace('.', ','), close.replace('.', ','))
            assert p in txt and c in txt, (t, lang, p, c)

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
