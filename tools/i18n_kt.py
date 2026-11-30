"""KT Corp Q3 2026 (reported 10 Nov, earnings row 27 Nov): headline + takeaway in 12 languages, written natively.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re
T, D = 'KT', '2026-11-27'
L = {
 'es': ("Los ingresos de KT bajan un 1,8% y el beneficio operativo un 6,1% por un programa de recompensas a clientes y la plusvalía inmobiliaria de 2025; los ingresos por IA crecen un 9,8%",
        "Los ingresos del tercer trimestre cayeron un 1,8%, hasta 6,998 billones de wones, y el beneficio operativo un 6,1%, hasta 505.300 millones. Sin la plusvalía inmobiliaria puntual del año pasado, el beneficio operativo habría subido un 3,5%. Los ingresos por servicios móviles bajaron un 3,9% por un programa de recompensas a clientes, mientras que el negocio de transformación con IA (AX) creció un 9,8%. KT mantuvo el dividendo trimestral en 600 wones por acción."),
 'pt': ("Receita da KT recua 1,8% e lucro operacional cai 6,1% com programa de recompensas a clientes e o ganho imobiliário de 2025; receita com IA cresce 9,8%",
        "A receita do terceiro trimestre caiu 1,8%, para 6,998 trilhões de wons, e o lucro operacional 6,1%, para 505,3 bilhões de wons. Sem o ganho imobiliário pontual do ano passado, o lucro operacional teria subido 3,5%. A receita de serviços móveis caiu 3,9% por causa de um programa de recompensas a clientes, enquanto a receita de transformação com IA (AX) cresceu 9,8%. A KT manteve o dividendo trimestral em 600 wons por ação."),
 'de': ("KT: Umsatz minus 1,8 %, operativer Gewinn minus 6,1 % wegen eines Kundenbonusprogramms und eines Immobiliengewinns im Vorjahr; KI-Umsatz wächst um 9,8 %",
        "Der Umsatz im dritten Quartal sank um 1,8 % auf 6,998 Billionen Won, der operative Gewinn um 6,1 % auf 505,3 Milliarden Won. Ohne den einmaligen Immobiliengewinn des Vorjahres wäre der operative Gewinn um 3,5 % gestiegen. Der Mobilfunk-Serviceumsatz ging wegen eines Kundenbonusprogramms um 3,9 % zurück, der Umsatz mit KI-Transformation (AX) wuchs dagegen um 9,8 %. Die Quartalsdividende bleibt bei 600 Won je Aktie."),
 'fr': ("Le chiffre d’affaires de KT recule de 1,8 % et son résultat d’exploitation de 6,1 %, pénalisés par un programme de fidélité et la plus-value immobilière de 2025 ; les revenus liés à l’IA progressent de 9,8 %",
        "Le chiffre d’affaires du troisième trimestre a baissé de 1,8 %, à 6 998 milliards de wons, et le résultat d’exploitation de 6,1 %, à 505,3 milliards. Hors plus-value immobilière exceptionnelle de l’an dernier, le résultat d’exploitation aurait progressé de 3,5 %. Les revenus des services mobiles ont reculé de 3,9 % à cause d’un programme de récompenses clients, tandis que les activités de transformation par l’IA (AX) ont progressé de 9,8 %. KT maintient son dividende trimestriel à 600 wons par action."),
 'it': ("Ricavi di KT in calo dell’1,8% e utile operativo del 6,1% per un programma premi ai clienti e la plusvalenza immobiliare del 2025; i ricavi legati all’IA crescono del 9,8%",
        "I ricavi del terzo trimestre sono scesi dell’1,8%, a 6.998 miliardi di won, e l’utile operativo del 6,1%, a 505,3 miliardi. Senza la plusvalenza immobiliare una tantum dell’anno scorso, l’utile operativo sarebbe salito del 3,5%. I ricavi dai servizi mobili sono calati del 3,9% per un programma di premi ai clienti, mentre il business della trasformazione con l’IA (AX) è cresciuto del 9,8%. KT ha confermato il dividendo trimestrale a 600 won per azione."),
 'tr': ("KT’nin geliri %1,8, faaliyet kârı %6,1 düştü; müşteri ödül programı ve geçen yılki gayrimenkul kazancı baskı yaptı, yapay zekâ geliri %9,8 arttı",
        "Üçüncü çeyrekte gelir %1,8 azalarak 6,998 trilyon wona, faaliyet kârı %6,1 azalarak 505,3 milyar wona indi. Geçen yılki tek seferlik gayrimenkul kazancı hariç tutulduğunda faaliyet kârı %3,5 artmış olurdu. Mobil hizmet geliri bir müşteri ödül programı nedeniyle %3,9 geriledi; yapay zekâ dönüşümü (AX) geliri ise %9,8 büyüdü. KT çeyreklik temettüyü hisse başına 600 won’da tuttu."),
 'ja': ("KT、顧客還元策と前年の不動産売却益の反動で売上高1.8％減・営業利益6.1％減　AI関連収入は9.8％増",
        "第3四半期の売上高は前年同期比1.8％減の6兆9975億ウォン、営業利益は6.1％減の5053億ウォンだった。前年の一時的な不動産開発益を除くと、営業利益は3.5％増だった。顧客還元プログラムの影響で無線サービス収入は3.9％減った一方、AIトランスフォーメーション（AX）事業の収入は9.8％増えた。四半期配当は1株600ウォンを維持した。"),
 'ko': ("KT, 고객 보답 프로그램과 지난해 부동산 이익 기저효과로 매출 1.8%·영업이익 6.1% 감소… AI 매출은 9.8% 증가",
        "3분기 매출은 지난해보다 1.8% 줄어든 6조 9,975억 원, 영업이익은 6.1% 감소한 5,053억 원이었다. 지난해 일회성 부동산 개발 이익을 빼면 영업이익은 3.5% 늘었다. 고객 보답 프로그램 영향으로 무선 서비스 매출은 3.9% 줄었지만, AI 전환(AX) 사업 매출은 9.8% 증가했다. 분기 배당은 주당 600원을 유지했다."),
 'id': ("Pendapatan KT turun 1,8% dan laba operasi turun 6,1% akibat program hadiah pelanggan dan keuntungan properti tahun lalu; pendapatan AI tumbuh 9,8%",
        "Pendapatan kuartal ketiga turun 1,8% menjadi 6.998 triliun won dan laba operasi turun 6,1% menjadi 505,3 miliar won. Tanpa keuntungan properti sekali jalan tahun lalu, laba operasi justru naik 3,5%. Pendapatan layanan seluler turun 3,9% karena program hadiah pelanggan, sementara pendapatan transformasi AI (AX) tumbuh 9,8%. KT mempertahankan dividen kuartalan 600 won per saham."),
 'vi': ("Doanh thu KT giảm 1,8%, lợi nhuận hoạt động giảm 6,1% do chương trình tri ân khách hàng và khoản lãi bất động sản năm ngoái; doanh thu AI tăng 9,8%",
        "Doanh thu quý III giảm 1,8% xuống 6.998 nghìn tỷ won và lợi nhuận hoạt động giảm 6,1% xuống 505,3 tỷ won. Nếu loại trừ khoản lãi bất động sản một lần của năm ngoái, lợi nhuận hoạt động tăng 3,5%. Doanh thu dịch vụ di động giảm 3,9% vì chương trình tri ân khách hàng, trong khi mảng chuyển đổi AI (AX) tăng 9,8%. KT giữ cổ tức quý ở mức 600 won mỗi cổ phiếu."),
 'fa': ("درآمد کی‌تی ۱.۸ درصد و سود عملیاتی ۶.۱ درصد کم شد؛ برنامه‌ی پاداش مشتریان و سود ملکی پارسال اثر گذاشت و درآمد هوش مصنوعی ۹.۸ درصد رشد کرد",
        "درآمد فصل سوم با 1.8% کاهش به 6,998 میلیارد وون و سود عملیاتی با 6.1% کاهش به 505.3 میلیارد وون رسید. اگر سود یک‌باره‌ی پروژه‌ی ملکی پارسال را کنار بگذاریم، سود عملیاتی 3.5% بیشتر شده است. درآمد خدمات موبایل به خاطر برنامه‌ی پاداش مشتریان 3.9% افت کرد، اما درآمد بخش تحول هوش مصنوعی شرکت 9.8% رشد کرد. سود نقدی فصلی همان 600 وون برای هر سهم ماند."),
 'ar': ("إيرادات كي تي تتراجع 1.8% وأرباحها التشغيلية 6.1% بفعل برنامج مكافآت العملاء ومكسب عقاري في العام الماضي، فيما تنمو إيرادات الذكاء الاصطناعي 9.8%",
        "تراجعت إيرادات الربع الثالث 1.8% إلى 6,998 مليار وون، والأرباح التشغيلية 6.1% إلى 505.3 مليار وون. ولولا المكسب العقاري الاستثنائي في العام الماضي لارتفعت الأرباح التشغيلية 3.5%. وانخفضت إيرادات خدمات الهاتف المحمول 3.9% بسبب برنامج مكافآت العملاء، بينما نمت إيرادات أعمال التحول بالذكاء الاصطناعي 9.8%. وأبقت الشركة توزيعها الفصلي عند 600 وون للسهم."),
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
