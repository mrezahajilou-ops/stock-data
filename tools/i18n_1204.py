"""4 Dec 2026: movers of 3 Dec 2026 (NSA post-quantum warning: cybersecurity and quantum rally, Strategy falls with bitcoin;
Biogen lupus Phase 3; SAIC, Victoria's Secret, Hormel and Netskope results) - headline + summary in fa, es, tr, ar.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
D = '2026-12-03'
CY = {  # ticker: (fa, es, tr, ar names, pct, close)
 'ZS': ('زی‌اسکیلر', 'Zscaler', 'Zscaler', 'زيد سكيلر', '14.3', '302.75'),
 'PANW': ('پالو آلتو نتورکس', 'Palo Alto Networks', 'Palo Alto Networks', 'بالو ألتو نتووركس', '14.2', '461.91'),
 'CRWD': ('کراوداسترایک', 'CrowdStrike', 'CrowdStrike', 'كراود سترايك', '13.5', '271.62'),
 'NET': ('کلادفلر', 'Cloudflare', 'Cloudflare', 'كلاودفلير', '13.2', '373.65'),
 'FTNT': ('فورتینت', 'Fortinet', 'Fortinet', 'فورتينت', '11.3', '164.58'),
 'SAIL': ('سیل‌پوینت', 'SailPoint', 'SailPoint', 'سيل بوينت', '17.6', '27.46'),
 'RBRK': ('روبریک', 'Rubrik', 'Rubrik', 'روبريك', '16.4', '118.74'),
 'OKTA': ('اوکتا', 'Okta', 'Okta', 'أوكتا', '10.4', '232.17'),
}
QU = {
 'IONQ': ('آیون‌کیو', 'IonQ', 'IonQ', 'آيون كيو', '20.3', '34.64'),
 'RGTI': ('ریگتی', 'Rigetti', 'Rigetti', 'ريغيتي', '16.1', '12.03'),
 'QBTS': ('دی‌ویو', 'D-Wave', 'D-Wave', 'دي ويف', '13.4', '10.64'),
}
MOVE = {}
for t, (fa, es, tr, ar, p, c) in CY.items():
    pe, ce = p.replace('.', ','), c.replace('.', ',')
    MOVE[t] = {
     'fa': (f'سهم {fa} {p}٪ بالا رفت؛ هشدار آژانس امنیت ملی آمریکا درباره‌ی رمزنگاری سهام امنیت سایبری را بالا برد',
            f'سهم {fa} پنجشنبه {p}٪ رشد کرد و به {c} دلار رسید. آژانس امنیت ملی آمریکا خواسته بود گذار به رمزنگاری مقاوم در برابر کامپیوترهای کوانتومی سریع‌تر شود و نُه شرکت بزرگ فناوری هم از این درخواست حمایت کردند.'),
     'es': (f'{es} sube un {pe}% por el aviso de la NSA sobre el cifrado poscuántico, que impulsa a la ciberseguridad',
            f'{es} subió un {pe}%, hasta {ce} dólares, el jueves, dentro de un fuerte repunte de la ciberseguridad después de que la NSA pidiera acelerar el paso al cifrado poscuántico y nueve grandes tecnológicas respaldaran el llamado.'),
     'tr': (f'{tr}, NSA’nın kuantum sonrası şifreleme uyarısıyla siber güvenlik hisseleri yükselirken %{pe} arttı',
            f'{tr} perşembe günü %{pe} yükselişle {ce} dolara çıktı. NSA kuantum sonrası şifrelemeye geçişin hızlandırılması çağrısında bulundu, dokuz büyük teknoloji şirketi de bu çağrıyı destekledi.'),
     'ar': (f'سهم {ar} يرتفع {p}% بعد تحذير وكالة الأمن القومي الأمريكية بشأن التشفير',
            f'ارتفع سهم {ar} {p}% إلى {c} دولار يوم الخميس ضمن موجة صعود لأسهم الأمن السيبراني، بعد أن دعت وكالة الأمن القومي الأمريكية إلى تسريع الانتقال إلى تشفير يقاوم الحواسيب الكمومية، وأيدت تسع شركات تقنية كبرى هذه الدعوة.'),
    }
for t, (fa, es, tr, ar, p, c) in QU.items():
    pe, ce = p.replace('.', ','), c.replace('.', ',')
    MOVE[t] = {
     'fa': (f'سهم {fa} {p}٪ بالا رفت؛ هشدار رمزنگاری توجه‌ها را به رایانش کوانتومی برگرداند',
            f'سهم {fa} پنجشنبه {p}٪ رشد کرد و به {c} دلار رسید. بعد از اینکه آژانس امنیت ملی آمریکا خواست گذار به رمزنگاری مقاوم در برابر کامپیوترهای کوانتومی سریع‌تر شود، سهام شرکت‌های رایانش کوانتومی همراه با سهام امنیت سایبری بالا رفتند.'),
     'es': (f'{es} sube un {pe}% porque el aviso de la NSA sobre el cifrado pone el foco en la computación cuántica',
            f'{es} subió un {pe}%, hasta {ce} dólares, el jueves: las acciones de computación cuántica se dispararon junto a las de ciberseguridad después de que la NSA pidiera acelerar el paso al cifrado poscuántico.'),
     'tr': (f'{tr}, NSA’nın şifreleme uyarısı kuantum bilişimi gündeme taşıyınca %{pe} yükseldi',
            f'{tr} perşembe günü %{pe} artışla {ce} dolara çıktı: NSA’nın kuantum sonrası şifrelemeye geçişi hızlandırma çağrısının ardından kuantum bilişim hisseleri siber güvenlik hisseleriyle birlikte yükseldi.'),
     'ar': (f'سهم {ar} يرتفع {p}% مع عودة الحوسبة الكمومية إلى الواجهة بعد تحذير بشأن التشفير',
            f'ارتفع سهم {ar} {p}% إلى {c} دولار يوم الخميس، إذ صعدت أسهم الحوسبة الكمومية مع أسهم الأمن السيبراني بعد أن دعت وكالة الأمن القومي الأمريكية إلى تسريع الانتقال إلى تشفير يقاوم الحواسيب الكمومية.'),
    }
MOVE['MSTR'] = {
 'fa': ('سهم استراتژی ۱۵.۵٪ افت کرد؛ بیت‌کوین به پایین‌ترین قیمتش در بیش از یک سال رسید',
        'سهم استراتژی پنجشنبه ۱۵.۵٪ افت کرد و به ۷۰.۹۶ دلار رسید. بیت‌کوین حدود ۱۲٪ پایین آمد و به پایین‌ترین قیمتش در بیش از یک سال رسید، چون هشدار آژانس امنیت ملی آمریکا نگرانی درباره‌ی امنیت بلندمدت رمزنگاری را بالا برد.'),
 'es': ('Strategy cae un 15,5% mientras el bitcóin toca su nivel más bajo en más de un año',
        'Strategy bajó un 15,5%, hasta 70,96 dólares, el jueves, mientras el bitcóin caía alrededor de un 12% hasta su precio más bajo en más de un año, después de que el aviso de la NSA avivara los temores sobre la seguridad de la criptografía.'),
 'tr': ('Strategy, bitcoin bir yılı aşkın sürenin en düşük seviyesine inerken %15,5 düştü',
        'Strategy perşembe günü %15,5 düşüşle 70,96 dolara geriledi. NSA uyarısı şifrelemenin uzun vadeli güvenliğine dair kaygıları artırınca bitcoin yaklaşık %12 düşerek bir yılı aşkın sürenin en düşük fiyatına indi.'),
 'ar': ('سهم استراتيجي يتراجع 15.5% مع هبوط بيتكوين إلى أدنى مستوى في أكثر من عام',
        'تراجع سهم استراتيجي 15.5% إلى 70.96 دولار يوم الخميس، مع هبوط بيتكوين نحو 12% إلى أدنى سعر في أكثر من عام، بعد أن أثار تحذير وكالة الأمن القومي الأمريكية مخاوف بشأن أمان التشفير على المدى البعيد.'),
}
MOVE['BIIB'] = {
 'fa': ('سهم بایوجن ۱۸.۷٪ بالا رفت؛ نتایج فاز سوم داروی لوپوس لیتیفیلیماب',
        'سهم بایوجن پنجشنبه ۱۸.۷٪ رشد کرد و به ۳۰۸.۲۵ دلار رسید. مطالعه‌ی فاز سوم داروی لیتیفیلیماب در لوپوس پوستی به هدف اصلی‌اش رسید، اما هر دو مطالعه در لوپوس سیستمیک به هدفشان نرسیدند.'),
 'es': ('Biogen sube un 18,7% tras los resultados de fase 3 de litifilimab en lupus',
        'Biogen subió un 18,7%, hasta 308,25 dólares, el jueves: el estudio de fase 3 de litifilimab en lupus cutáneo cumplió su objetivo principal, mientras que los dos estudios en lupus sistémico no lo lograron.'),
 'tr': ('Biogen, lupus ilacı litifilimabın faz 3 sonuçlarının ardından %18,7 yükseldi',
        'Biogen perşembe günü %18,7 artışla 308,25 dolara çıktı: litifilimabın deri lupusundaki faz 3 çalışması birincil hedefine ulaştı, sistemik lupustaki iki çalışma ise hedefini tutturamadı.'),
 'ar': ('سهم بايوجين يرتفع 18.7% بعد نتائج المرحلة الثالثة لدواء الذئبة ليتيفيليماب',
        'ارتفع سهم بايوجين 18.7% إلى 308.25 دولار يوم الخميس، إذ حققت دراسة المرحلة الثالثة لدواء ليتيفيليماب في الذئبة الجلدية هدفها الرئيسي، بينما أخفقت الدراستان في الذئبة الجهازية في تحقيق هدفهما.'),
}
MOVE['SAIC'] = {
 'fa': ('سهم اس‌ای‌آی‌سی ۱۲.۸٪ بالا رفت؛ نتایج فصل سوم و پیش‌بینی بالاتر برای کل سال',
        'سهم اس‌ای‌آی‌سی پنجشنبه ۱۲.۸٪ رشد کرد و به ۱۶۹.۱۸ دلار رسید. درآمد فصل سوم با حدود ۳.۵٪ رشد به ۱.۹۳ میلیارد دلار رسید و شرکت پیش‌بینی سال مالی ۲۰۲۷ را بالا برد.'),
 'es': ('SAIC sube un 12,8% tras sus resultados del tercer trimestre y una previsión anual más alta',
        'Science Applications International subió un 12,8%, hasta 169,18 dólares, el jueves, después de presentar ingresos trimestrales de 1.930 millones de dólares, alrededor de un 3,5% más, y elevar su guía para el ejercicio fiscal 2027.'),
 'tr': ('SAIC, üçüncü çeyrek sonuçları ve yükseltilen yıllık tahminle %12,8 yükseldi',
        'Science Applications International perşembe günü %12,8 artışla 169,18 dolara çıktı. Şirketin üçüncü çeyrek geliri yaklaşık %3,5 artışla 1,93 milyar dolar oldu ve 2027 mali yılı tahminini yükseltti.'),
 'ar': ('سهم ساك يرتفع 12.8% بعد نتائج الربع الثالث ورفع توقعات السنة',
        'ارتفع سهم شركة ساينس أبليكيشنز إنترناشونال 12.8% إلى 169.18 دولار يوم الخميس، بعد إعلان إيرادات ربعية بلغت 1.93 مليار دولار بنمو نحو 3.5%، ورفع توجيهها للسنة المالية 2027.'),
}
MOVE['VSXY'] = {
 'fa': ('سهم ویکتوریاز سیکرت ۲۸.۳٪ افت کرد؛ تعطیلی برند ادور می با وجود رشد فروش',
        'سهم ویکتوریاز سیکرت پنجشنبه ۲۸.۳٪ افت کرد و به ۶۹.۲۶ دلار رسید. فروش خالص فصل سوم ۱۱٪ رشد کرد و شرکت پیش‌بینی فروش ۲۰۲۶ را بالا برد، اما اعلام کرد کسب‌وکار ادور می را تعطیل می‌کند.'),
 'es': ("Victoria's Secret cae un 28,3% al cerrar Adore Me pese al aumento de sus ventas",
        "Victoria's Secret & Co. bajó un 28,3%, hasta 69,26 dólares, el jueves tras su tercer trimestre: las ventas netas crecieron un 11% y elevó su previsión de ventas para 2026, pero anunció el cierre de su negocio Adore Me."),
 'tr': ("Victoria's Secret, satışlar artmasına rağmen Adore Me’yi kapatma kararıyla %28,3 düştü",
        "Victoria's Secret & Co. perşembe günü %28,3 düşüşle 69,26 dolara geriledi: üçüncü çeyrek net satışları %11 arttı ve 2026 satış tahminini yükseltti, ancak Adore Me işini kapatacağını açıkladı."),
 'ar': ('سهم فيكتوريا سيكرت يتراجع 28.3% مع إغلاق علامة أدور مي رغم نمو المبيعات',
        'تراجع سهم فيكتوريا سيكرت 28.3% إلى 69.26 دولار يوم الخميس بعد نتائج الربع الثالث: نمت المبيعات الصافية 11% ورفعت الشركة توقعات مبيعات 2026، لكنها أعلنت إنهاء نشاط علامة أدور مي.'),
}
MOVE['HRL'] = {
 'fa': ('سهم هورمل فودز ۱۱.۶٪ افت کرد؛ پیش‌بینی سود سال مالی ۲۰۲۷ ناامیدکننده بود',
        'سهم هورمل فودز پنجشنبه ۱۱.۶٪ افت کرد و به ۱۹.۵۱ دلار رسید. شرکت سود تعدیل‌شده‌ی هر سهم در سال مالی ۲۰۲۷ را ۱.۳۲ تا ۱.۴۲ دلار پیش‌بینی کرد و گفت انتظار دارد شرایط مصرف‌کننده دشوار بماند.'),
 'es': ('Hormel Foods cae un 11,6% porque su previsión de beneficios para el ejercicio 2027 decepciona',
        'Hormel Foods bajó un 11,6%, hasta 19,51 dólares, el jueves tras su cuarto trimestre: prevé un BPA ajustado de 1,32 a 1,42 dólares para el ejercicio 2027 y espera un entorno de consumo complicado.'),
 'tr': ('Hormel Foods, 2027 mali yılı kâr tahmini hayal kırıklığı yaratınca %11,6 düştü',
        'Hormel Foods perşembe günü %11,6 düşüşle 19,51 dolara geriledi: dördüncü çeyrek sonuçlarıyla 2027 mali yılı için 1,32–1,42 dolar düzeltilmiş hisse başına kâr öngördü ve zorlu bir tüketici ortamı beklediğini söyledi.'),
 'ar': ('سهم هورمل فودز يتراجع 11.6% بعد توقعات أرباح مخيبة للسنة المالية 2027',
        'تراجع سهم هورمل فودز 11.6% إلى 19.51 دولار يوم الخميس بعد نتائج الربع الرابع، إذ توقعت ربحية معدّلة بين 1.32 و1.42 دولار للسهم في السنة المالية 2027 وقالت إنها تتوقع بيئة استهلاكية صعبة.'),
}
MOVE['NTSK'] = {
 'fa': ('سهم نت‌اسکوپ ۳۰.۸٪ بالا رفت؛ درآمد فصل سوم ۲۷٪ رشد کرد و از پیش‌بینی شرکت جلو زد',
        'سهم نت‌اسکوپ پنجشنبه ۳۰.۸٪ رشد کرد و به ۳۷.۰۳ دلار رسید. درآمد فصل سوم با ۲۷٪ رشد به ۲۳۳.۳ میلیون دلار رسید و نتایج در همه‌ی معیارهایی که شرکت پیش‌بینی کرده بود از پیش‌بینی جلوتر بود.'),
 'es': ('Netskope se dispara un 30,8% tras crecer un 27% en ingresos y superar su propia guía',
        'Netskope subió un 30,8%, hasta 37,03 dólares, el jueves, después de presentar ingresos del tercer trimestre de 233,3 millones de dólares, un 27% más, por encima de su propia guía en todas las métricas previstas.'),
 'tr': ('Netskope, üçüncü çeyrek geliri %27 artıp kendi tahminini aşınca %30,8 yükseldi',
        'Netskope perşembe günü %30,8 artışla 37,03 dolara çıktı: üçüncü çeyrek geliri %27 artışla 233,3 milyon dolar oldu ve sonuçlar şirketin tahmin verdiği tüm ölçütlerde beklentinin üzerinde kaldı.'),
 'ar': ('سهم نتسكوب يقفز 30.8% بعد نمو الإيرادات 27% وتجاوز توجيه الشركة',
        'قفز سهم نتسكوب 30.8% إلى 37.03 دولار يوم الخميس بعد إعلان إيرادات الربع الثالث عند 233.3 مليون دولار بنمو 27%، متجاوزة توجيه الشركة في كل المقاييس التي قدمت لها توقعات.'),
}

if __name__ == '__main__':
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['fa', 'es', 'tr', 'ar']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, by in MOVE.items():
            h, sm = by[lang]
            if lang == 'fa': h, sm = fa_num(h), fa_num(sm)
            check(lang, h + sm)
            doc.setdefault('move', {})[t] = {'d': D, 'headline': h, 'summary': sm}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, len(doc.get('move', {})))
