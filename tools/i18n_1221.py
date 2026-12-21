"""21 Dec 2026: movers of Fri 18 Dec 2026 in fa, es, tr, ar, each written on its own (BIG CHANGE: no translation between
languages). Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters;
Arabic carries no buy/sell words."""
import json, io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n_1201 import fa_num, check
DAYS = {'RGTI': '2026-12-18', 'PRAX': '2026-12-18'}
PX = {'RGTI': ('17.42', '13.21'), 'PRAX': ('13.10', '314.19')}
MOVE = {}
MOVE['RGTI'] = {
 'fa': ('سهم ریگتی با موج صعود سهام رایانش کوانتومی 17.42٪ بالا رفت',
        'سهم ریگتی کامپیوتینگ جمعه 17.42٪ رشد کرد و به 13.21 دلار رسید. خود شرکت خبری منتشر نکرده بود؛ این جهش در روزی رخ داد که سهام فناوری به‌طور گسترده بالا رفتند و دیگر شرکت‌های کوانتومی هم همراه شدند: دی‌ویو کوانتوم 11.80٪ و آیون‌کیو 11.10٪ رشد کردند. سهام این گروه اوایل دسامبر هم پس از آن‌که آژانس امنیت ملی آمریکا سازمان‌ها را به رمزنگاری مقاوم در برابر رایانه‌های کوانتومی فراخواند، بالا رفته بود.'),
 'es': ('Rigetti se dispara un 17,42% en una jornada de alzas para las cotizadas de computación cuántica',
        'Sin noticias propias, Rigetti Computing cerró el viernes en 13,21 dólares tras ganar un 17,42%, arrastrada por el tirón general de la tecnología. Todo el grupo cuántico subió: D-Wave Quantum avanzó un 11,80% e IonQ un 11,10%. A comienzos de diciembre estas acciones ya habían repuntado cuando la Agencia de Seguridad Nacional estadounidense pidió a las organizaciones migrar a cifrado poscuántico.'),
 'tr': ('Kuantum bilişim hisseleri teknoloji rallisine katıldı, Rigetti %17,42 yükseldi',
        'Teknoloji hisselerinin geniş çaplı yükseldiği cuma günü Rigetti Computing %17,42 değer kazanarak 13,21 dolardan kapandı; şirketin kendisinden bir açıklama gelmedi. D-Wave Quantum %11,80, IonQ %11,10 yükseldi. Grup, ABD Ulusal Güvenlik Ajansı’nın kurumları kuantum sonrası şifrelemeye geçmeye çağırdığı aralık başında da sert yükselmişti.'),
 'ar': ('سهم ريغيتي يقفز 17.42% مع صعود أسهم الحوسبة الكمومية في يوم مكاسب واسعة للتقنية',
        'ارتفع سهم ريغيتي كمبيوتنغ 17.42% إلى 13.21 دولار يوم الجمعة دون أي إعلان من الشركة، في يوم صعدت فيه أسهم التقنية على نطاق واسع، وتحركت معه شركات الحوسبة الكمومية الأخرى، إذ ارتفع سهم دي ويف كوانتم 11.80% وسهم آيون كيو 11.10%. وكانت أسهم هذه المجموعة قد ارتفعت في مطلع ديسمبر بعد أن دعت وكالة الأمن القومي الأمريكية المؤسسات إلى الانتقال إلى تشفير مقاوم للحواسيب الكمومية.'),
}
MOVE['PRAX'] = {
 'fa': ('سهم پرکسیس پس از انتشار نامه‌ی رد داروی صرع از سوی سازمان غذا و دارو 13.10٪ افت کرد',
        'سهم پرکسیس پرسیژن مدیسینز جمعه 13.10٪ پایین آمد و به 314.19 دلار رسید. سازمان غذا و داروی آمریکا متن نامه‌ای را منتشر کرد که در آن تأیید داروی رلوتریجین برای دو نوع نادر صرع کودکان را رد کرده بود. شرکت این رد را 15 دسامبر، کمتر از دو هفته پیش از موعد تصمیم در 27 دسامبر، اعلام کرده بود و مدیرعاملش گفت با آن مخالف است. سهم پیش از آن اعلام 388.65 دلار بود.'),
 'es': ('Praxis cae un 13,10% después de que la FDA publique la carta en la que rechaza su fármaco para la epilepsia',
        'La caída llevó a Praxis Precision Medicines a 314,19 dólares el viernes. La FDA hizo pública la carta de respuesta completa con la que denegó la aprobación de relutrigina, indicada para dos epilepsias infantiles raras. La compañía había comunicado el rechazo el 15 de diciembre, a menos de dos semanas de la fecha prevista del 27 de diciembre, y su consejero delegado dijo discrepar de la decisión. Antes del anuncio la acción cotizaba a 388,65 dólares.'),
 'tr': ('FDA epilepsi ilacının reddine ilişkin mektubu yayımlayınca Praxis %13,10 düştü',
        'Praxis Precision Medicines cuma günü %13,10 kayıpla 314,19 dolara geriledi. ABD Gıda ve İlaç Dairesi, iki nadir çocukluk çağı epilepsisi için geliştirilen relutrigine ilacını onaylamadığı tam yanıt mektubunu kamuoyuyla paylaştı. Şirket reddi 15 Aralık’ta, 27 Aralık’taki karar tarihinden iki haftadan kısa süre önce duyurmuş ve kararla aynı görüşte olmadığını söylemişti. Hisse duyurudan önce 388,65 dolardaydı.'),
 'ar': ('سهم براكسيس يهبط 13.10% بعد نشر إدارة الغذاء والدواء رسالة رفض دوائه للصرع',
        'تراجع سهم براكسيس بريسيجن ميديسنز 13.10% إلى 314.19 دولار يوم الجمعة، بعد أن نشرت إدارة الغذاء والدواء الأمريكية نص رسالة الرد الكامل التي رفضت فيها الموافقة على دواء ريلوتريجين لعلاج نوعين نادرين من صرع الأطفال. وكانت الشركة قد أعلنت الرفض في الخامس عشر من ديسمبر، قبل أقل من أسبوعين من الموعد المحدد للقرار في السابع والعشرين منه، وقال رئيسها التنفيذي إنها تعترض على القرار. وكان السهم عند 388.65 دولار قبل الإعلان.'),
}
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


if __name__ == '__main__':
    _price_check()
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['fa', 'es', 'tr', 'ar']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, by in MOVE.items():
            h, sm = by[lang]
            if lang == 'fa': h, sm = fa_num(h), fa_num(sm)
            check(lang, h + sm)
            doc.setdefault('move', {})[t] = {'d': DAYS[t], 'headline': h, 'summary': sm}
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, 'ok')
