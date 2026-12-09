"""9 Dec 2026: movers of 8 Dec 2026 (Cogent Biosciences on an expected FDA delay; Charter after AT&T's broadband comments;
SailPoint after results; Manchester United on Saudi takeover reports) in fa, es, tr, ar; earnings note AZO in 12 languages.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-08'
MOVE = {}
MOVE['COGT'] = {
 'fa': ('سهم کوجنت بایوساینسز 31.9٪ سقوط کرد؛ شرکت انتظار دارد سازمان غذا و داروی آمریکا تصمیم دربارهٔ نخستین داروی آن را عقب بیندازد',
        'سهم کوجنت بایوساینسز سه‌شنبه 31.9٪ افت کرد و به 26.20 دلار رسید. شرکت گفت انتظار دارد سازمان غذا و داروی آمریکا موعد 30 دسامبر برای تصمیم دربارهٔ بزوکلاستینیب، داروی اصلی شرکت، را تمدید کند و پیش از هر تأییدی یک برنامهٔ ایمنی بخواهد؛ به گزارش رسانه‌ها به‌خاطر خطر آسیب شدید کبدی.'),
 'es': ('Cogent Biosciences se desploma un 31,9% porque espera que la FDA retrase la aprobación de su primer fármaco',
        'Cogent Biosciences cayó un 31,9%, hasta 26,20 dólares, el martes después de decir que espera que la FDA prorrogue la fecha de decisión del 30 de diciembre sobre bezuclastinib, su fármaco principal, y que exija un programa de seguridad antes de aprobarlo, según la prensa por el riesgo de daño hepático grave.'),
 'tr': ('Cogent Biosciences, FDA’nın ilk ilacının onayını erteleyeceğini beklediğini açıklayınca %31,9 çöktü',
        'Cogent Biosciences salı günü %31,9 düşüşle 26,20 dolara indi. Şirket, FDA’nın ana ilacı bezuclastinib için 30 Aralık’taki karar tarihini uzatmasını ve onaydan önce bir güvenlik programı istemesini beklediğini açıkladı; basına göre gerekçe ciddi karaciğer hasarı riski.'),
 'ar': ('سهم كوجنت بايوساينسز يهوي 31.9% مع توقعها تأجيل الموافقة على أول أدويتها',
        'هبط سهم كوجنت بايوساينسز 31.9% إلى 26.20 دولار يوم الثلاثاء بعد أن قالت الشركة إنها تتوقع أن تمدد إدارة الغذاء والدواء الأمريكية موعد 30 ديسمبر للبت في دوائها الرئيسي بيزوكلاستينيب، وأن تطلب برنامج سلامة قبل أي موافقة، وفق التقارير بسبب خطر إصابات كبدية شديدة.'),
}
MOVE['CHTR'] = {
 'fa': ('سهم چارتر 11.5٪ جهش کرد و بهترین روزش از ژوئیهٔ 2024 را ثبت کرد؛ ای‌تی‌اند‌تی از فصل ضعیف اینترنت خانگی خبر داد',
        'سهم چارتر کامیونیکیشنز سه‌شنبه 11.5٪ بالا رفت و به 178.39 دلار رسید و کامکست 8.5٪ رشد کرد. مدیرعامل ای‌تی‌اند‌تی گفت جذب مشترک اینترنت در فصل چهارم «کمتر» خواهد بود و این نگرانی از ازدست‌دادن مشتریان کابلی به فیبر نوری را کاهش داد. چارتر هم هدف 2 میلیارد دلاری کاهش هزینه اعلام کرده است.'),
 'es': ('Charter salta un 11,5%, su mejor día desde julio de 2024, después de que AT&T anticipe un trimestre flojo en banda ancha',
        'Charter Communications subió un 11,5%, hasta 178,39 dólares, el martes, y Comcast un 8,5%, después de que el consejero delegado de AT&T dijera que sus altas de banda ancha del cuarto trimestre serán menores, lo que alivia el temor a que la fibra le quite clientes al cable. Charter además se fijó un objetivo de recorte de costes de 2.000 millones.'),
 'tr': ('Charter, AT&T zayıf bir genişbant çeyreği işaret edince %11,5 yükselerek Temmuz 2024’ten beri en iyi gününü yaşadı',
        'Charter Communications salı günü %11,5 artışla 178,39 dolara, Comcast %8,5 yükseldi. AT&T’nin CEO’su dördüncü çeyrekte genişbant abone artışının daha düşük olacağını söyledi; bu, fiberin kablo müşterilerini hızla aldığı endişesini hafifletti. Charter ayrıca 2 milyar dolarlık maliyet tasarrufu hedefi koydu.'),
 'ar': ('سهم تشارتر يقفز 11.5% في أفضل أيامه منذ يوليو 2024 بعد إشارة أيه تي أند تي إلى ربع ضعيف للإنترنت المنزلي',
        'ارتفع سهم تشارتر كوميونيكيشنز 11.5% إلى 178.39 دولار يوم الثلاثاء وسهم كومكاست 8.5%، بعد أن قال الرئيس التنفيذي لشركة أيه تي أند تي إن إضافات مشتركي الإنترنت في الربع الرابع ستكون أقل، ما خفف المخاوف من انتقال عملاء الكابل إلى الألياف الضوئية. كما حددت تشارتر هدفاً لخفض التكاليف بملياري دولار.'),
}
MOVE['SAIL'] = {
 'fa': ('سهم سیل‌پوینت پس از گزارش فصلی و بالا بردن پیش‌بینی سود 11.1٪ رشد کرد و سهام امنیت سایبری را دوباره بالا کشید',
        'سهم سیل‌پوینت سه‌شنبه 11.1٪ بالا رفت و به 26.19 دلار رسید. درآمد فصل سوم این شرکت امنیت هویت 17٪ رشد کرد و به 328.6 میلیون دلار رسید و شرکت پیش‌بینی سود عملیاتی تعدیل‌شده را بالا برد. فورتینت 9.6٪ و کرادسترایک 4.8٪ رشد کردند.'),
 'es': ('SailPoint sube un 11,1% tras sus resultados y una previsión de beneficio más alta que reaviva la ciberseguridad',
        'SailPoint subió un 11,1%, hasta 26,19 dólares, el martes después de que sus ingresos del tercer trimestre crecieran un 17%, hasta 328,6 millones de dólares, y elevara su previsión de beneficio operativo ajustado. Fortinet ganó un 9,6% y CrowdStrike un 4,8% en un rebote del sector.'),
 'tr': ('SailPoint, sonuçları ve yükseltilen kâr beklentisiyle %11,1 yükseldi, siber güvenlik hisseleri toparlandı',
        'SailPoint salı günü %11,1 artışla 26,19 dolara çıktı. Kimlik güvenliği şirketinin üçüncü çeyrek geliri %17 artışla 328,6 milyon dolar oldu ve şirket düzeltilmiş faaliyet kârı beklentisini yükseltti. Fortinet %9,6, CrowdStrike %4,8 yükseldi.'),
 'ar': ('سهم سيلبوينت يرتفع 11.1% بعد نتائجه ورفع توقعات أرباحه ويعيد الانتعاش لأسهم الأمن السيبراني',
        'ارتفع سهم سيلبوينت 11.1% إلى 26.19 دولار يوم الثلاثاء بعد أن نمت إيرادات الربع الثالث لشركة أمن الهوية 17% إلى 328.6 مليون دولار ورفعت توقعها للربح التشغيلي المعدّل. وصعد سهم فورتينت 9.6% وكراودسترايك 4.8%.'),
}
MOVE['MANU'] = {
 'fa': ('سهم منچستریونایتد پس از گزارش‌های آخر هفته دربارهٔ پیشنهاد احتمالی خرید از سوی گروهی سعودی 13.9٪ جهش کرد',
        'سهم منچستریونایتد سه‌شنبه 13.9٪ بالا رفت و به 24.26 دلار رسید. گزارش‌های یکشنبه حاکی بود که کنسرسیومی از شرکت‌ها و سرمایه‌گذاران سعودی خرید نیمی از سهام یا کل باشگاه را بررسی می‌کند. نه باشگاه و نه مالکانش در این باره اظهارنظر نکرده‌اند.'),
 'es': ('Manchester United se dispara un 13,9% por informaciones de una posible oferta saudí',
        'Manchester United subió un 13,9%, hasta 24,26 dólares, el martes, en su primera sesión completa después de que el fin de semana se informara de que un consorcio saudí de empresas e inversores privados estudia comprar la mitad o la totalidad del club. Ni el club ni sus dueños han hecho comentarios.'),
 'tr': ('Manchester United, olası Suudi satın alma teklifi haberleriyle %13,9 yükseldi',
        'Manchester United salı günü %13,9 artışla 24,26 dolara çıktı. Hafta sonu çıkan haberlere göre şirketler ve özel yatırımcılardan oluşan bir Suudi konsorsiyumu kulübün yarısını ya da tamamını almayı değerlendiriyor. Kulüp ve sahipleri yorum yapmadı.'),
 'ar': ('سهم مانشستر يونايتد يقفز 13.9% بعد تقارير عن عرض سعودي محتمل للاستحواذ',
        'ارتفع سهم مانشستر يونايتد 13.9% إلى 24.26 دولار يوم الثلاثاء، في أول جلسة كاملة بعد تقارير نهاية الأسبوع عن أن تحالفاً سعودياً من شركات ورجال أعمال يدرس شراء نصف النادي أو كامله. ولم يعلق النادي ولا مالكوه.'),
}
ED = '2026-12-08'
EARN = {
'AZO': {
 'fa': ('فروش اتوزون 7.2٪ رشد کرد و به 4.96 میلیارد دلار رسید؛ سود رقیق‌شدهٔ هر سهم 21٪ بالا رفت و به 37.51 دلار رسید',
        'فروش اتوزون در دورهٔ 12 هفته‌ای منتهی به 21 نوامبر 7.2٪ رشد کرد و به 4,961.5 میلیون دلار رسید و فروش فروشگاه‌های مشابه 3.7٪ و در آمریکا 3.5٪ بالا رفت. سود عملیاتی 14.7٪ رشد کرد و به 899.4 میلیون دلار رسید و سود رقیق‌شدهٔ هر سهم با کاهش تعداد سهم‌ها 21٪ بالا رفت و به 37.51 دلار رسید.'),
 'es': ('Las ventas de AutoZone suben un 7,2%, hasta 4.960 millones, y el BPA diluido un 21%, hasta 37,51 dólares',
        'Las ventas netas de AutoZone crecieron un 7,2%, hasta 4.961,5 millones de dólares, en las 12 semanas cerradas el 21 de noviembre, con ventas comparables un 3,7% más altas en toda la empresa y un 3,5% en EE. UU. El beneficio operativo subió un 14,7%, hasta 899,4 millones, y el BPA diluido un 21%, hasta 37,51 dólares, con menos acciones.'),
 'pt': ('Vendas da AutoZone sobem 7,2%, para US$ 4,96 bilhões, e lucro diluído por ação 21%, para US$ 37,51',
        'As vendas líquidas da AutoZone cresceram 7,2%, para US$ 4.961,5 milhões, nas 12 semanas encerradas em 21 de novembro, com vendas nas mesmas lojas 3,7% maiores na empresa e 3,5% nos EUA. O lucro operacional subiu 14,7%, para US$ 899,4 milhões, e o lucro diluído por ação 21%, para US$ 37,51, com menos ações.'),
 'de': ('AutoZone steigert Umsatz um 7,2 % auf 4,96 Mrd. $ und verwässerten Gewinn je Aktie um 21 % auf 37,51 $',
        'AutoZone steigerte den Nettoumsatz in den 12 Wochen bis 21. November um 7,2 % auf 4.961,5 Mio. $; flächenbereinigt wuchs er um 3,7 %, in den USA um 3,5 %. Das Betriebsergebnis stieg um 14,7 % auf 899,4 Mio. $, der verwässerte Gewinn je Aktie dank weniger Aktien um 21 % auf 37,51 $.'),
 'fr': ('AutoZone : ventes en hausse de 7,2 %, à 4,96 Md$, et BPA dilué en hausse de 21 %, à 37,51 $',
        'Les ventes nettes d’AutoZone ont progressé de 7,2 %, à 4 961,5 M$, sur les 12 semaines closes le 21 novembre, avec des ventes à magasins comparables en hausse de 3,7 % pour le groupe et de 3,5 % aux États-Unis. Le résultat opérationnel a augmenté de 14,7 %, à 899,4 M$, et le BPA dilué de 21 %, à 37,51 $, avec moins d’actions.'),
 'it': ('Le vendite di AutoZone salgono del 7,2%, a 4,96 miliardi, e l’utile diluito per azione del 21%, a 37,51 dollari',
        'Le vendite nette di AutoZone sono cresciute del 7,2%, a 4.961,5 milioni di dollari, nelle 12 settimane chiuse il 21 novembre, con vendite a parità di negozi in aumento del 3,7% per il gruppo e del 3,5% negli USA. L’utile operativo è salito del 14,7%, a 899,4 milioni, e l’utile diluito per azione del 21%, a 37,51 dollari, con meno azioni.'),
 'tr': ('AutoZone’un satışları %7,2 artışla 4,96 milyar dolara, seyreltilmiş hisse başına kârı %21 artışla 37,51 dolara çıktı',
        'AutoZone’un 21 Kasım’da biten 12 haftalık dönemde net satışları %7,2 artışla 4.961,5 milyon dolar oldu; aynı mağaza satışları şirket genelinde %3,7, ABD’de %3,5 arttı. Faaliyet kârı %14,7 artışla 899,4 milyon dolara, seyreltilmiş hisse başına kâr daha az hisseyle %21 artışla 37,51 dolara yükseldi.'),
 'ja': ('オートゾーン、売上高7.2%増の49.6億ドル　希薄化後EPSは21%増の37.51ドル',
        'オートゾーンの11月21日までの12週間の純売上高は7.2%増の49億6150万ドル、既存店売上高は全社で3.7%増、米国で3.5%増だった。営業利益は14.7%増の8億9940万ドル、希薄化後EPSは株式数の減少もあり21%増の37.51ドルとなった。'),
 'ko': ('오토존 매출 7.2% 늘어난 49억 6,000만 달러… 희석 주당순이익 21% 증가한 37.51달러',
        '오토존의 11월 21일 끝난 12주간 순매출은 7.2% 늘어난 49억 6,150만 달러였고, 동일 매장 매출은 전사 3.7%, 미국 3.5% 늘었다. 영업이익은 14.7% 늘어난 8억 9,940만 달러, 희석 주당순이익은 주식 수 감소에 힘입어 21% 늘어난 37.51달러였다.'),
 'id': ('Penjualan AutoZone naik 7,2% menjadi 4,96 miliar dolar AS dan laba dilusian per saham naik 21% menjadi 37,51 dolar AS',
        'Penjualan bersih AutoZone naik 7,2% menjadi 4.961,5 juta dolar AS dalam 12 minggu hingga 21 November, dengan penjualan toko yang sama naik 3,7% untuk seluruh perusahaan dan 3,5% di AS. Laba operasi naik 14,7% menjadi 899,4 juta dolar AS, dan laba dilusian per saham naik 21% menjadi 37,51 dolar AS berkat jumlah saham yang lebih sedikit.'),
 'vi': ('Doanh số AutoZone tăng 7,2% lên 4,96 tỷ USD, EPS pha loãng tăng 21% lên 37,51 USD',
        'Doanh số thuần của AutoZone trong 12 tuần kết thúc ngày 21/11 tăng 7,2% lên 4.961,5 triệu USD; doanh số cửa hàng so sánh tăng 3,7% toàn công ty và 3,5% tại Mỹ. Lợi nhuận hoạt động tăng 14,7% lên 899,4 triệu USD, EPS pha loãng tăng 21% lên 37,51 USD nhờ số cổ phiếu giảm.'),
 'ar': ('مبيعات أوتوزون ترتفع 7.2% إلى 4.96 مليار دولار وربحية السهم المخففة 21% إلى 37.51 دولار',
        'ارتفعت المبيعات الصافية لأوتوزون 7.2% إلى 4,961.5 مليون دولار في الأسابيع الاثني عشر المنتهية في 21 نوفمبر، ونمت المبيعات المماثلة 3.7% للشركة كلها و3.5% داخل الولايات المتحدة. وارتفع الربح التشغيلي 14.7% إلى 899.4 مليون دولار، والربحية المخففة للسهم 21% إلى 37.51 دولار مع تراجع عدد الأسهم.'),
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
