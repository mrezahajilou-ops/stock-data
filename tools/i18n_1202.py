"""2 Dec 2026: CRDO (reported 1 Dec) headline + takeaway in 12 languages, and full-depth sections
(results, mgmt, view, watch) for KT, LI, BZ, VIPS in ja, ko, id - written natively, same facts as the English notes.
Farsi uses Latin digits here and is converted to Persian digits on save; Farsi and Arabic carry no Latin letters."""
import json, io, os, re

EARN = {'CRDO': {
 'es': ("Credo duplica sus ingresos hasta un récord de 540 millones de dólares por la demanda de cables para IA y prevé unos 650 millones",
        "Los ingresos crecieron un 101,5%, hasta un récord de 540,2 millones de dólares en el trimestre cerrado el 31 de octubre, por encima de los 525–535 millones previstos, y el BPA ajustado se duplicó hasta 1,36 dólares desde 0,67. El margen bruto contable bajó al 63,9% desde el 67,5%. Para el tercer trimestre Credo prevé ingresos de 645–655 millones, cerca de un 20% más que en este trimestre."),
 'pt': ("Credo dobra a receita para o recorde de US$ 540 milhões com a demanda por cabos para IA e projeta cerca de US$ 650 milhões",
        "A receita cresceu 101,5%, para o recorde de US$ 540,2 milhões no trimestre encerrado em 31 de outubro, acima da projeção de US$ 525–535 milhões, e o lucro ajustado por ação dobrou, para US$ 1,36, ante US$ 0,67. A margem bruta contábil caiu para 63,9%, de 67,5%. Para o terceiro trimestre, a Credo projeta receita de US$ 645–655 milhões, cerca de 20% acima deste trimestre."),
 'de': ("Credo verdoppelt den Umsatz dank KI-Kabeln auf Rekord von 540 Mio. $ und erwartet rund 650 Mio. $",
        "Der Umsatz stieg im Quartal bis 31. Oktober um 101,5 % auf den Rekordwert von 540,2 Mio. $ und lag über der eigenen Prognose von 525–535 Mio. $; der bereinigte Gewinn je Aktie verdoppelte sich von 0,67 $ auf 1,36 $. Die Bruttomarge nach US-GAAP sank von 67,5 % auf 63,9 %. Für das dritte Quartal rechnet Credo mit 645–655 Mio. $ Umsatz, rund 20 % mehr als im abgelaufenen Quartal."),
 'fr': ("Credo double son chiffre d’affaires, à un record de 540 M$, grâce aux câbles pour l’IA, et vise environ 650 M$",
        "Le chiffre d’affaires a bondi de 101,5 %, à un record de 540,2 M$ au trimestre clos le 31 octobre, au-dessus de la fourchette prévue de 525–535 M$, et le BPA ajusté a doublé, de 0,67 $ à 1,36 $. La marge brute comptable a reculé à 63,9 %, contre 67,5 %. Pour le troisième trimestre, Credo prévoit 645–655 M$ de chiffre d’affaires, environ 20 % de plus que ce trimestre."),
 'it': ("Credo raddoppia i ricavi al record di 540 milioni di dollari grazie ai cavi per l’IA e prevede circa 650 milioni",
        "I ricavi sono saliti del 101,5%, al record di 540,2 milioni di dollari nel trimestre chiuso il 31 ottobre, sopra la previsione di 525–535 milioni, e l’utile rettificato per azione è raddoppiato a 1,36 dollari da 0,67. Il margine lordo contabile è sceso al 63,9% dal 67,5%. Per il terzo trimestre Credo prevede ricavi di 645–655 milioni, circa il 20% in più rispetto a questo trimestre."),
 'tr': ("Credo, yapay zekâ kablolarına talep sayesinde gelirini ikiye katlayarak 540 milyon dolarla rekor kırdı ve yaklaşık 650 milyon dolar öngördü",
        "Gelir, 31 Ekim’de sona eren çeyrekte %101,5 artışla 540,2 milyon dolarlık rekora ulaştı ve 525–535 milyon dolarlık beklentiyi aştı; düzeltilmiş hisse başına kâr 0,67 dolardan 1,36 dolara çıkarak ikiye katlandı. Muhasebe esaslı brüt marj %67,5’ten %63,9’a geriledi. Credo üçüncü çeyrek için 645–655 milyon dolar gelir bekliyor; bu, bu çeyreğin yaklaşık %20 üzerinde."),
 'ja': ("クレド、AI向けケーブル需要で売上高が倍増し過去最高の5.40億ドル　次四半期は約6.5億ドルを予想",
        "10月31日までの四半期の売上高は前年同期比101.5％増の5.402億ドルと過去最高で、会社予想の5.25億〜5.35億ドルを上回った。調整後1株利益は0.67ドルから1.36ドルへ倍増した。会計基準の売上総利益率は67.5％から63.9％に低下した。第3四半期の売上高は6.45億〜6.55億ドルと、今四半期を約20％上回る水準を見込む。"),
 'ko': ("크레도, AI 케이블 수요로 매출 두 배 늘어 사상 최대 5억 4,000만 달러… 다음 분기 약 6억 5,000만 달러 전망",
        "10월 31일로 끝난 분기 매출은 101.5% 늘어난 5억 4,020만 달러로 사상 최대를 기록하며 회사 전망치 5억 2,500만~5억 3,500만 달러를 넘었고, 조정 주당순이익은 0.67달러에서 1.36달러로 두 배가 됐다. 회계 기준 매출총이익률은 67.5%에서 63.9%로 낮아졌다. 크레도는 3분기 매출을 이번 분기보다 약 20% 많은 6억 4,500만~6억 5,500만 달러로 제시했다."),
 'id': ("Credo gandakan pendapatan ke rekor US$540 juta berkat permintaan kabel AI dan proyeksikan sekitar US$650 juta",
        "Pendapatan naik 101,5% menjadi rekor US$540,2 juta pada kuartal yang berakhir 31 Oktober, di atas proyeksi US$525–535 juta, dan laba per saham yang disesuaikan berlipat dua menjadi US$1,36 dari US$0,67. Margin kotor akuntansi turun menjadi 63,9% dari 67,5%. Untuk kuartal ketiga Credo memproyeksikan pendapatan US$645–655 juta, sekitar 20% di atas kuartal ini."),
 'vi': ("Credo tăng gấp đôi doanh thu lên mức kỷ lục 540 triệu USD nhờ nhu cầu cáp cho AI, dự báo khoảng 650 triệu USD",
        "Doanh thu quý kết thúc ngày 31/10 tăng 101,5% lên mức kỷ lục 540,2 triệu USD, vượt dự báo 525–535 triệu USD của công ty, lợi nhuận điều chỉnh trên mỗi cổ phiếu tăng gấp đôi từ 0,67 USD lên 1,36 USD. Biên lợi nhuận gộp theo chuẩn kế toán giảm từ 67,5% xuống 63,9%. Credo dự báo doanh thu quý III đạt 645–655 triệu USD, cao hơn khoảng 20% so với quý này."),
 'fa': ("کرِدو با تقاضای کابل‌های هوش مصنوعی درآمدش را دو برابر کرد و به رکورد 540 میلیون دلار رساند؛ برای فصل بعد حدود 650 میلیون پیش‌بینی می‌کند",
        "درآمد فصل منتهی به 31 اکتبر با 101.5% رشد به رکورد 540.2 میلیون دلار رسید و از پیش‌بینی 525 تا 535 میلیون دلاری شرکت بالاتر بود؛ سود تعدیل‌شده‌ی هر سهم هم از 0.67 به 1.36 دلار رسید و دو برابر شد. حاشیه‌ی سود ناخالص حسابداری از 67.5% به 63.9% کم شد. کرِدو برای فصل سوم درآمد 645 تا 655 میلیون دلار پیش‌بینی کرده که حدود 20% بیشتر از این فصل است."),
 'ar': ("كريدو تضاعف إيراداتها إلى مستوى قياسي عند 540 مليون دولار بفضل الطلب على كابلات الذكاء الاصطناعي وتتوقع نحو 650 مليون دولار",
        "ارتفعت الإيرادات 101.5% إلى مستوى قياسي عند 540.2 مليون دولار في الربع المنتهي في 31 أكتوبر، فوق توجيه الشركة بين 525 و535 مليون دولار، وتضاعف ربح السهم المعدل إلى 1.36 دولار من 0.67 دولار. وتراجع الهامش الإجمالي المحاسبي إلى 63.9% من 67.5%. وتتوقع كريدو للربع الثالث إيرادات بين 645 و655 مليون دولار، أي نحو 20% فوق هذا الربع."),
}}

FULL = {}
FULL['ja'] = {
 'KT': dict(
  results=["営業収益は前年同期比1.8％減の6兆9975億ウォンだったが、第2四半期比では4.8％増えた。端末販売を除くサービス収益は0.7％減の5兆8809億ウォン。営業利益は6.1％減の5053億ウォン（約3.72億ドル）、純利益は17.5％減の3673億ウォン。EBITDAは5.0％減の1兆4283億ウォンで、マージンは0.7ポイント低い20.4％だった。",
           "減益の多くは比較対象の影響だ。前年同期には不動産開発事業の一時的な利益が含まれていた。これを除くと営業利益は3.5％増、純利益は7.1％減となる。本業の通信では、顧客還元プログラムの影響で無線サービス収益が3.9％減った一方、端末加入者に占める5Gの比率は83.5％に達した。グループ会社も寄与し、KTクラウドはデータセンターとクラウドで成長を続け、KTエステートの売上高は39.1％増、ネット銀行のKバンクは純利益が倍以上（119％増）になった。数値は監査人のレビュー前のK-IFRS速報値。"],
  mgmt=["閔恵炳（ミン・ヘビョン）最高財務責任者は、四半期の結果について顧客感謝プログラム、前年の不動産利益による高い比較水準、労組との団体交渉の結果を反映したと説明した。無線収益は新型フラッグシップ機と上位料金プランへの移行に支えられ8月から徐々に回復しており、顧客被害に関する苦情は第1四半期から60％減ったという。",
        "経営陣はAIとデータセンターの法人向け案件を強調した。AX（AI転換）収益は四半期で9.8％、1〜9月で11.9％増え、2028年までに2025年比で少なくとも倍増を目指す。2028年目標には自己資本利益率9〜10％、営業利益率9％以上も含まれる。1株600ウォンの四半期配当を決め、期中に大規模な自社株買いを終えた。"],
  view=["成長より立て直しの四半期だ。前年同期が不動産利益でかさ上げされていたため、見出しの減益幅は実態より悪く見える。同じ条件で比べれば営業利益はわずかに増えている。本当の課題はモバイルで、顧客還元プログラムがサービス収益を4％近く押し下げた。",
        "明るい材料は従来の通信事業の外にある。データセンターとクラウド、不動産、そしてKバンクだ。2028年までにAI関連収益を倍増させる目標はこの組み合わせへの賭けだが、新事業はまだ、1〜9月に20.5兆ウォンを売り上げたグループの中では小さな部分にとどまる。",
        "米国上場株（ADR1株は普通株0.5株）の魅力は、固定の四半期配当と自社株買いという株主還元にある。11月27日の16.78ドルで、ADRは過去12カ月利益の約9倍だった。第4四半期にモバイル収益が本当に反転するかどうかが、今回が底だったかを決める。"],
  watch="第4四半期の無線サービス収益とARPU、還元プログラム後の解約率、データセンター受注とAX収益、賃金合意後の人件費、2027年の株主還元計画。"),
 'LI': dict(
  results=["納車台数は7.2％増の9万9964台、売上高は5.4％増の288億元（43億ドル）で、うち自動車販売は4.7％増の271億元だった。売上総利益率は前年同期の16.3％、第2四半期の11.0％から16.7％に改善し、車両の粗利率も第2四半期の9.4％から15.3％に回復した。営業費用が2.3％減ったため、営業損失は6.996億元、営業利益率はマイナス2.4％まで縮小した。",
           "純損失は半減して3.097億元（4620万ドル）、非GAAPの純損失は1.129億元に減った。米国預託株式（ADS）1株当たりの希薄化後損失は0.32元（0.05ドル）。営業キャッシュフローは32億元、フリーキャッシュフローは20億元（2.926億ドル）で、前年同期のマイナス89億元から大きく改善した。現金・投資は882億元（132億ドル）あり、10億ドルの自社株買いを続けた。"],
  mgmt=["李想（リー・シアン）会長兼CEOは、MACH M100チップから聯山電池までの自社技術が競争力を高め、製品を改善し、供給網を強くしており、それが四半期の納車増につながったと述べた。",
        "李鉄（リー・ティエ）CFOは、業界全体のコスト圧力の中でも売上総利益率が改善を続け、製品構成の改善、自社技術による効率化、経費管理によってフリーキャッシュフローが黒字に転じたと説明した。第4四半期は納車11万〜11.5万台（0.7〜5.3％増）、売上高317億〜331億元（10.1〜15.1％増）を見込む。"],
  view=["中国の自動車市場の激しい競争で大きな赤字に陥った上半期の後、今四半期ははっきりした回復を示した。利益率は前年並みに戻り、赤字は大幅に縮小し、キャッシュフローは黒字化した。株価は当日11％上がった。",
        "ただし成長は控えめだ。納車台数は前年をわずかに上回る程度で、第4四半期の見通しは台数で最大5％増にとどまる。安価な競合がひしめく市場だ。強みはバランスシートで、時価総額約120億ドルに対し現金約130億ドルを持つため、投資家は自動車事業そのものにほとんど値段を付けていない。",
        "株価売上高倍率は1倍未満と割安に見えるが、まだ黒字ではない。新モデルと自社チップで利益率と成長を取り戻し、海外展開を進められるかが鍵で、中国の値下げ競争が再び激しくなれば今回の回復が消えるリスクがある。"],
  watch="11万〜11.5万台の見通しに対する第4四半期の納車台数、車両粗利率、新モデルの投入、自社株買いのペース。"),
 'BZ': dict(
  results=["売上高は11.7％増の24.16億元（3.604億ドル）、月間平均アクティブユーザーは14.4％増の7300万人、過去12カ月の有料法人顧客は5.9％増の720万社だった。営業利益は23％増の8.448億元、調整後営業利益は19.1％増の10.76億元で、利益率はさらに拡大した。",
           "純損益は2.492億元（3720万ドル）の赤字で、前年同期は7.754億元の黒字だった。主因は2026年1月に上場した企業への出資の公正価値が下がったことで、関連する税効果が一部を相殺した。こうした項目と株式報酬を除く調整後純利益は12.3％増の10.65億元、ADS1株当たり2.34元（0.35ドル）だった。"],
  mgmt=["創業者で会長兼CEOの趙鵬（ジョナサン・ペン・ジャオ）氏は、ブルーカラー労働者、中小企業、地方都市の利用者が成長をけん引し、マッチングのアルゴリズムにAIを使うことで求職者と採用側の組み合わせの精度が上がったと述べた。新たな5億ドルの自社株買いは長期成長への取締役会の自信を示すという。",
        "王文蓓（ワン・ウェンベイ）副CFOは、売上高と営業利益率がともに上がったと説明した。2026年初めから自社株買いと配当で5.3億ドル超を株主に還元した。第4四半期の売上高は21.9億〜22.3億元（5.3〜7.3％増）を見込む。"],
  view=["BOSS直聘は、低迷する中国の雇用市場でもブルーカラーと地方都市の利用者を取り込んで成長し、その成長を利益率の向上につなげている。営業利益は売上高の約2倍の速さで伸びた。純損失は投資の会計上の影響で、本業の状況を示すものではない。",
        "株価は自社株買いも追い風に当日12.6％上がった。時価総額約72億ドルに対し、現金・預金・短期投資は約200億元（30億ドル）あり、年間の調整後利益を上回る額を株主に返している。",
        "第4四半期の5〜7％増収見通しは12％からはっきり減速しており、中国企業の採用姿勢の慎重さを映す。15.24ドルの株価は年換算の調整後利益の約11倍で、成長の鈍化と中国のネット企業に伴う規制リスクを織り込んだ控えめな水準だ。"],
  watch="21.9億〜22.3億元の見通しに対する第4四半期の売上高、有料法人顧客数、営業利益率、新たな自社株買いのペース。"),
 'VIPS': dict(
  results=["純売上高は214億元から204億元（30億ドル）に減り、流通総額（GMV）も431億元から422億元に縮んだが、実店舗の杉杉アウトレットのGMVは11.7％増えた。アクティブ顧客は4010万人から3830万人、注文件数は1.664億件から1.518億件に減った。売上総利益率は22.9％を維持した。",
           "株主帰属の純利益は12億元から11億元（1.572億ドル）に減り、希薄化後ADS1株当たり2.21元（0.33ドル）だった。非GAAP純利益は13億元（1.879億ドル）、ADS1株当たり2.64元（0.39ドル）で、前年同期は2.98元だった。四半期の営業キャッシュフローはマイナス18億元で、年初来3億ドルのADSを買い戻した。"],
  mgmt=["沈亜（エリック・シェン）会長兼CEOは、複雑な小売環境の中で規律ある運営を続け、価値の高い中核ブランドに品ぞろえを絞り込み、中核の「スーパーVIP」会員の高い定着率と堅調な伸びを保ったと述べた。今後は商品の差別化をさらに進め、AIで効率を高めるという。",
        "王倩（マーク・ワン）CFOは、結果は想定どおりで、需要が厳しい中でも中核の収益性は安定していたと説明し、通年の株主還元方針の一環として約3.379億ドルの特別配当を発表した。第4四半期の売上高は292億〜309億元、約5〜10％の減収を見込む。"],
  view=["中国有数のディスカウント小売のヴィップショップは縮小している。顧客も注文も売上高も減り、第4四半期の見通しはさらに大きな減少を示す。最も忠実な会員に絞ることで利益率を守っているが、消費が弱く大手プラットフォームとの競争が激しい市場での守りの戦略だ。",
        "株価を支えているのは株主還元だ。今年の自社株買い3億ドルと特別配当を合わせると、約63億ドルの時価総額の約10％に当たり、決算後に株価は3.3％上がった。",
        "13.10ドルの株価は過去12カ月利益の約4倍で、減少が続く前提の水準だ。中国の消費が回復すれば株価は素早く上がりうるが、縮小が続けば、これほどの現金還元をいつまで続けられるかが試される。"],
  watch="5〜10％減という見通しに対する第4四半期の売上高、アクティブ顧客数、営業キャッシュフロー、2027年の株主還元の規模。"),
}
FULL['ko'] = {
 'KT': dict(
  results=["영업수익은 6조 9,975억 원으로 1년 전보다 1.8% 줄었지만 2분기보다는 4.8% 늘었다. 단말 판매를 뺀 서비스 수익은 0.7% 감소한 5조 8,809억 원이었다. 영업이익은 6.1% 줄어든 5,053억 원(약 3억 7,200만 달러), 순이익은 17.5% 줄어든 3,673억 원이었다. EBITDA는 5.0% 감소한 1조 4,283억 원으로 마진은 0.7%포인트 낮은 20.4%였다.",
           "감소의 상당 부분은 기저 효과다. 1년 전 실적에는 부동산 개발 사업의 일회성 이익이 들어 있었다. 이를 빼면 영업이익은 3.5% 늘고 순이익은 7.1% 줄었다. 본업인 통신에서는 고객 보답 프로그램 영향으로 무선 서비스 수익이 3.9% 줄었고, 휴대폰 가입자 중 5G 비중은 83.5%에 이르렀다. 그룹사도 힘을 보탰다. KT클라우드는 데이터센터와 클라우드에서 성장을 이어갔고, KT에스테이트 매출은 39.1% 늘었으며, 인터넷은행 케이뱅크는 순이익이 두 배 넘게(119%) 늘었다. 수치는 감사인 검토 전 K-IFRS 잠정치다."],
  mgmt=["민혜병 최고재무책임자는 이번 분기에 고객 감사 프로그램, 지난해 부동산 이익에 따른 높은 기저, 노조와의 단체교섭 결과가 반영됐다고 설명했다. 무선 수익은 새 플래그십 단말과 고가 요금제 전환에 힘입어 8월부터 점차 회복하고 있으며, 고객 피해 관련 민원은 1분기보다 60% 줄었다고 말했다.",
        "경영진은 AI와 데이터센터 기업 간 거래 수주를 강조했다. AX 매출은 분기 기준 9.8%, 1~9월 누적 11.9% 늘었고, KT는 2028년까지 2025년 대비 최소 두 배로 키우는 것이 목표다. 2028년 목표에는 자기자본이익률 9~10%, 영업이익률 9% 이상도 들어 있다. 주당 600원의 분기 배당을 결정했고 분기 중 대규모 자사주 매입을 마쳤다."],
  view=["성장보다는 정비의 분기다. 1년 전 분기가 부동산 이익으로 부풀려져 있었기 때문에 표면상의 감소 폭은 실제 사업보다 나빠 보인다. 같은 기준으로 보면 영업이익은 소폭 늘었다. 진짜 압박은 모바일로, 고객 보답 프로그램이 서비스 수익을 4% 가까이 깎았다.",
        "밝은 부분은 기존 통신 본업 밖에 있다. 데이터센터와 클라우드, 부동산, 케이뱅크다. 2028년까지 AI 관련 매출을 두 배로 키우겠다는 목표가 바로 이 조합에 거는 것이지만, 새 사업은 1~9월 매출 20조 5,000억 원을 올린 그룹에서 아직 작은 비중이다.",
        "미국 상장 주식(ADR 1주는 보통주 0.5주)의 매력은 고정 분기 배당과 자사주 매입이라는 주주환원이었다. 11월 27일 16.78달러 기준 ADR은 최근 12개월 이익의 약 9배에 거래됐다. 4분기에 모바일 수익이 실제로 돌아서는지가 이번 분기가 바닥이었는지를 가른다."],
  watch="4분기 무선 서비스 수익과 ARPU, 보답 프로그램 이후 해지율, 데이터센터 수주와 AX 매출, 임금 합의 이후 인건비, 2027년 주주환원 계획."),
 'LI': dict(
  results=["인도 대수는 7.2% 늘어난 9만 9,964대, 총매출은 5.4% 늘어난 288억 위안(43억 달러)이었고 그중 차량 판매가 4.7% 늘어난 271억 위안이었다. 매출총이익률은 1년 전 16.3%, 2분기 11.0%에서 16.7%로 개선됐고, 차량 마진도 2분기 9.4%에서 15.3%로 회복했다. 영업비용이 2.3% 줄어 영업손실은 6억 9,960만 위안, 영업이익률 마이너스 2.4%로 좁혀졌다.",
           "순손실은 절반으로 줄어 3억 970만 위안(4,620만 달러), 비GAAP 순손실은 1억 1,290만 위안이었다. 미국예탁주식(ADS) 1주당 희석 손실은 0.32위안(0.05달러)이었다. 영업현금흐름은 32억 위안, 잉여현금흐름은 20억 위안(2억 9,260만 달러)으로 1년 전 마이너스 89억 위안에서 크게 좋아졌다. 현금과 투자자산은 882억 위안(132억 달러)이며 10억 달러 규모의 자사주 매입을 이어갔다."],
  mgmt=["리샹 회장 겸 최고경영자는 MACH M100 칩부터 롄산 배터리까지 자체 기술이 경쟁력을 높이고 제품을 개선하며 공급망을 탄탄하게 만들고 있고, 그것이 이번 분기 인도 증가로 이어졌다고 말했다.",
        "리톄 최고재무책임자는 업계 전반의 원가 압박 속에서도 매출총이익률이 계속 개선됐고, 제품 구성 개선, 자체 기술의 효율, 비용 관리 덕분에 잉여현금흐름이 플러스로 돌아섰다고 설명했다. 4분기에는 인도 11만~11만 5,000대(0.7~5.3% 증가), 매출 317억~331억 위안(10.1~15.1% 증가)을 예상한다."],
  view=["중국 자동차 시장의 치열한 경쟁으로 큰 손실을 낸 상반기 이후, 이번 분기는 뚜렷한 회복을 보여 줬다. 마진은 지난해 수준으로 돌아왔고 손실은 크게 줄었으며 현금흐름은 플러스로 전환했다. 주가는 당일 11% 올랐다.",
        "다만 성장은 크지 않다. 인도 대수는 지난해를 조금 웃도는 수준이고, 4분기 전망은 대수 기준 최대 5% 증가에 그친다. 저가 경쟁자가 넘치는 시장이다. 강점은 재무구조로, 시가총액 약 120억 달러에 현금이 약 130억 달러여서 투자자들은 자동차 사업 자체에는 거의 값을 매기지 않고 있다.",
        "주가매출비율은 1배 미만으로 싸 보이지만 회사는 아직 흑자가 아니다. 새 모델과 자체 칩이 마진과 성장을 되살리고 해외 진출이 성과를 내는지가 관건이며, 중국의 가격 전쟁이 다시 격해지면 이번 분기의 회복이 지워질 위험이 있다."],
  watch="11만~11만 5,000대 전망 대비 4분기 인도 대수, 차량 마진, 신모델 출시, 자사주 매입 속도."),
 'BZ': dict(
  results=["매출은 11.7% 늘어난 24억 1,600만 위안(3억 6,040만 달러), 월평균 활성 사용자는 14.4% 늘어난 7,300만 명, 최근 12개월 유료 기업 고객은 5.9% 늘어난 720만 곳이었다. 영업이익은 23% 늘어난 8억 4,480만 위안, 조정 영업이익은 19.1% 늘어난 10억 7,600만 위안으로 마진이 다시 넓어졌다.",
           "회사는 2억 4,920만 위안(3,720만 달러)의 순손실을 냈다. 1년 전에는 7억 7,540만 위안의 순이익이었다. 주된 원인은 2026년 1월 상장한 회사 지분의 공정가치 하락이며, 관련 세금 효과가 일부를 상쇄했다. 이런 항목과 주식보상을 뺀 조정 순이익은 12.3% 늘어난 10억 6,500만 위안, ADS 1주당 2.34위안(0.35달러)이었다."],
  mgmt=["창업자이자 회장 겸 최고경영자인 자오펑은 블루칼라 노동자, 중소기업, 중소 도시 사용자가 성장을 이끌었고, 매칭 알고리즘에 AI를 활용해 구직자와 채용 담당자 간 연결의 정확도가 높아졌다고 말했다. 새 5억 달러 자사주 매입은 장기 성장에 대한 이사회의 자신감을 보여 준다고 했다.",
        "왕원베이 부최고재무책임자는 매출과 영업이익률이 함께 올랐다고 설명했다. 2026년 초부터 자사주 매입과 배당으로 5억 3,000만 달러 넘게 주주에게 돌려줬다. 4분기 매출은 21억 9,000만~22억 3,000만 위안(5.3~7.3% 증가)을 예상한다."],
  view=["BOSS즈핀은 부진한 중국 고용 시장에서도 블루칼라와 중소 도시 사용자를 끌어들이며 성장하고 있고, 그 성장을 더 높은 마진으로 바꾸고 있다. 영업이익이 매출보다 약 두 배 빠르게 늘었다. 순손실은 투자 자산의 회계 효과로, 본업 상태와는 관계가 없다.",
        "주가는 자사주 매입에 힘입어 당일 12.6% 올랐다. 시가총액 약 72억 달러에 비해 현금·예금·단기투자가 약 200억 위안(30억 달러)이며, 연간 조정 이익보다 많은 금액을 주주에게 돌려주고 있다.",
        "4분기 매출 증가율 전망 5~7%는 12%에서 뚜렷하게 둔화한 것으로, 중국 기업들의 신중한 채용을 반영한다. 15.24달러 주가는 연환산 조정 이익의 약 11배로, 성장 둔화와 중국 인터넷 플랫폼의 규제 위험을 반영한 낮은 수준이다."],
  watch="21억 9,000만~22억 3,000만 위안 전망 대비 4분기 매출, 유료 기업 고객 수, 영업이익률, 새 자사주 매입 속도."),
 'VIPS': dict(
  results=["순매출은 214억 위안에서 204억 위안(30억 달러)으로 줄었고 총거래액(GMV)도 431억 위안에서 422억 위안으로 감소했지만, 오프라인 매장인 산산 아웃렛의 GMV는 11.7% 늘었다. 활성 고객은 4,010만 명에서 3,830만 명으로, 주문 건수는 1억 6,640만 건에서 1억 5,180만 건으로 줄었다. 매출총이익률은 22.9%를 유지했다.",
           "주주 귀속 순이익은 12억 위안에서 11억 위안(1억 5,720만 달러)으로 줄었고 희석 ADS 1주당 2.21위안(0.33달러)이었다. 비GAAP 순이익은 13억 위안(1억 8,790만 달러), ADS 1주당 2.64위안(0.39달러)으로 1년 전 2.98위안보다 낮았다. 분기 영업현금흐름은 마이너스 18억 위안이었고, 연초 이후 3억 달러어치 ADS를 다시 사들였다."],
  mgmt=["에릭 선 회장 겸 최고경영자는 복잡한 소매 환경 속에서 규율 있게 운영하며 가치 높은 핵심 브랜드 중심으로 상품을 다듬었고, 핵심 슈퍼 VIP 회원의 높은 유지율과 꾸준한 성장을 이어갔다고 말했다. 앞으로 상품 차별화를 더 강화하고 AI로 효율을 높이겠다고 했다.",
        "마크 왕 최고재무책임자는 실적이 예상에 부합했고 어려운 수요 속에서도 핵심 수익성은 안정적이었다고 설명하며, 연간 주주환원 약속의 일환으로 약 3억 3,790만 달러의 특별배당을 발표했다. 4분기 매출은 292억~309억 위안으로 약 5~10% 감소를 예상한다."],
  view=["중국의 대표적 할인 소매업체인 비핍숍은 줄어들고 있다. 고객도 주문도 매출도 감소했고, 4분기 전망은 더 큰 감소를 가리킨다. 가장 충성도 높은 회원에 집중해 마진을 지키고 있지만, 소비가 약하고 대형 플랫폼과 경쟁이 치열한 시장에서의 방어 전략이다.",
        "주가를 받치는 것은 주주에게 돌려주는 현금이다. 올해 3억 달러 자사주 매입과 특별배당을 합치면 약 63억 달러 시가총액의 약 10%이며, 실적 발표 뒤 주가는 3.3% 올랐다.",
        "13.10달러 주가는 최근 12개월 이익의 약 4배로, 감소가 이어진다는 전제를 깔고 있다. 중국 소비가 살아나면 주가는 빠르게 오를 수 있지만, 축소가 계속되면 이만큼의 현금을 언제까지 돌려줄 수 있을지가 시험대에 오른다."],
  watch="5~10% 감소 전망 대비 4분기 매출, 활성 고객 수, 영업현금흐름, 2027년 주주환원 규모."),
}
FULL['id'] = {
 'KT': dict(
  results=["Pendapatan usaha turun 1,8% dari setahun sebelumnya menjadi KRW6.997,5 miliar, meski naik 4,8% dibanding kuartal kedua. Pendapatan jasa, di luar penjualan ponsel, turun tipis 0,7% menjadi KRW5.880,9 miliar. Laba usaha turun 6,1% menjadi KRW505,3 miliar (sekitar US$372 juta) dan laba bersih turun 17,5% menjadi KRW367,3 miliar. EBITDA turun 5,0% menjadi KRW1.428,3 miliar, dengan margin 20,4%, turun 0,7 poin persentase.",
           "Sebagian besar penurunan adalah efek pembanding: setahun lalu laporan memuat keuntungan sekali waktu dari proyek pengembangan properti. Tanpa itu, laba usaha naik 3,5% dan laba bersih turun 7,1%. Di bisnis inti telekomunikasi, pendapatan layanan seluler turun 3,9% akibat program hadiah pelanggan, sementara porsi 5G di antara pelanggan ponsel mencapai 83,5%. Unit grup ikut membantu: KT Cloud terus tumbuh di pusat data dan cloud, penjualan KT Estate melonjak 39,1%, dan bank digital Kbank melipatgandakan laba bersihnya (naik 119%). Angka ini adalah estimasi K-IFRS yang belum ditinjau auditor."],
  mgmt=["Direktur keuangan Min Hye-byung mengatakan kuartal ini mencerminkan program apresiasi pelanggan, basis tinggi dari keuntungan properti tahun lalu, dan hasil perundingan bersama dengan serikat pekerja. Menurutnya pendapatan seluler pulih bertahap sejak Agustus berkat ponsel unggulan baru dan pelanggan yang beralih ke paket premium, dan keluhan soal kerugian pelanggan turun 60% dibanding kuartal pertama.",
        "Manajemen menyoroti daftar proyek korporat di bidang AI dan pusat data. Pendapatan AX tumbuh 9,8% dalam kuartal ini dan 11,9% dalam sembilan bulan pertama, dan KT menargetkan setidaknya menggandakannya pada 2028 dari level 2025. Target 2028 juga mencakup imbal hasil ekuitas 9–10% dan margin usaha minimal 9%. KT mengumumkan dividen kuartalan KRW600 per saham dan menuntaskan pembelian kembali saham dalam jumlah besar selama kuartal ini."],
  view=["Ini kuartal perbaikan, bukan pertumbuhan. Penurunan di judul tampak lebih buruk dari kondisi bisnisnya, karena kuartal tahun lalu terangkat oleh keuntungan properti; dengan basis yang sebanding, laba usaha sedikit naik. Titik tekanan sebenarnya ada di seluler, tempat program hadiah pelanggan memangkas pendapatan jasa hampir 4%.",
        "Titik terang ada di luar bisnis telekomunikasi lama: pusat data dan cloud, properti, serta Kbank. Kombinasi inilah yang dipertaruhkan manajemen lewat target menggandakan pendapatan terkait AI pada 2028, tetapi untuk saat ini bisnis baru masih bagian kecil dari grup yang membukukan pendapatan KRW20,5 triliun dalam sembilan bulan pertama.",
        "Bagi saham yang tercatat di AS (satu ADR mewakili setengah saham biasa), daya tariknya ada pada imbal hasil pemegang saham: dividen kuartalan tetap dan pembelian kembali saham. Di harga US$16,78 pada 27 November, ADR diperdagangkan sekitar 9 kali laba dua belas bulan terakhir. Apakah pendapatan seluler benar-benar berbalik di kuartal keempat akan menentukan apakah kuartal ini titik terendah."],
  watch="Pendapatan layanan seluler dan ARPU di kuartal keempat, tingkat pelanggan berhenti setelah program hadiah, pesanan pusat data dan pendapatan AX, biaya tenaga kerja setelah kesepakatan upah, serta rencana imbal hasil pemegang saham 2027."),
 'LI': dict(
  results=["Pengiriman naik 7,2% menjadi 99.964 kendaraan dan total pendapatan naik 5,4% menjadi RMB28,8 miliar (US$4,3 miliar), dengan penjualan kendaraan naik 4,7% menjadi RMB27,1 miliar. Margin kotor membaik menjadi 16,7% dari 16,3% setahun sebelumnya dan 11,0% di kuartal kedua, dan margin kendaraan pulih ke 15,3% dari 9,4% di kuartal kedua. Beban operasional turun 2,3%, sehingga rugi usaha menyempit menjadi RMB699,6 juta, margin usaha minus 2,4%.",
           "Rugi bersih turun separuh menjadi RMB309,7 juta (US$46,2 juta) dan rugi bersih non-GAAP turun menjadi RMB112,9 juta; rugi dilusian per American depositary share (ADS) RMB0,32 (US$0,05). Arus kas operasi RMB3,2 miliar dan arus kas bebas RMB2,0 miliar (US$292,6 juta), dibanding minus RMB8,9 miliar setahun sebelumnya. Li Auto memegang kas dan investasi RMB88,2 miliar (US$13,2 miliar) dan melanjutkan pembelian kembali saham dalam program senilai US$1,0 miliar."],
  mgmt=["Ketua dan CEO Li Xiang mengatakan teknologi buatan sendiri, dari cip MACH M100 hingga baterai Lianshan, memperkuat posisi bersaing perusahaan, memperbaiki produk dan membuat rantai pasok lebih tangguh, yang tecermin dalam pengiriman yang lebih kuat pada kuartal ini.",
        "Direktur keuangan Li Tie mengatakan margin kotor terus membaik meski ada tekanan biaya di seluruh industri dan arus kas bebas berbalik positif, berkat bauran produk yang lebih baik, efisiensi dari teknologi sendiri, dan disiplin operasional. Untuk kuartal keempat Li Auto memperkirakan 110.000–115.000 pengiriman, naik 0,7%–5,3%, dan pendapatan RMB31,7–33,1 miliar, naik 10,1%–15,1%."],
  view=["Setelah semester pertama yang sulit, ketika persaingan ketat di pasar mobil Tiongkok membuat Li Auto merugi besar, kuartal ini menunjukkan pemulihan yang jelas: margin kembali ke level tahun lalu, rugi jauh lebih kecil, dan arus kas berbalik positif. Sahamnya melonjak 11% pada hari itu.",
        "Namun pertumbuhannya sederhana. Pengiriman hanya sedikit di atas tahun lalu dan proyeksi kuartal keempat menyiratkan pertumbuhan unit paling tinggi 5%, di pasar yang penuh pesaing berharga lebih murah. Kekuatan Li Auto ada pada neracanya: kas sekitar US$13 miliar dibanding nilai pasar sekitar US$12 miliar berarti investor membayar sangat sedikit untuk bisnis mobilnya sendiri.",
        "Sahamnya tampak murah terhadap penjualan, di bawah 1 kali pendapatan, tetapi perusahaan masih belum untung. Skenario positif bergantung pada model baru dan cip buatan sendiri yang memulihkan margin dan pertumbuhan, serta ekspansi ke luar negeri; risikonya, perang harga di Tiongkok memanas lagi dan menghapus pemulihan kuartal ini."],
  watch="Pengiriman kuartal keempat dibanding proyeksi 110.000–115.000, margin kendaraan, peluncuran model baru, dan laju pembelian kembali saham."),
 'BZ': dict(
  results=["Pendapatan naik 11,7% menjadi RMB2,416 miliar (US$360,4 juta), rata-rata pengguna aktif bulanan tumbuh 14,4% menjadi 73,0 juta, dan pelanggan perusahaan berbayar selama dua belas bulan terakhir naik 5,9% menjadi 7,2 juta. Laba usaha naik 23% menjadi RMB844,8 juta dan laba usaha yang disesuaikan naik 19,1% menjadi RMB1,076 miliar, sehingga margin kembali melebar.",
           "Perusahaan membukukan rugi bersih RMB249,2 juta (US$37,2 juta), dibanding laba bersih RMB775,4 juta setahun sebelumnya, terutama karena turunnya nilai wajar kepemilikannya di sebuah perusahaan yang melantai di bursa pada Januari 2026, yang sebagian diimbangi manfaat pajak terkait. Laba bersih yang disesuaikan, tanpa pos semacam itu dan kompensasi berbasis saham, naik 12,3% menjadi RMB1,065 miliar, atau RMB2,34 (US$0,35) per ADS."],
  mgmt=["Pendiri, ketua dan CEO Jonathan Peng Zhao mengatakan pertumbuhan berlanjut, didorong pekerja kerah biru, usaha kecil dan menengah, serta pengguna di kota-kota yang lebih kecil, dan pemakaian AI dalam algoritma pencocokan meningkatkan ketepatan pertemuan antara pencari kerja dan perekrut. Menurutnya pembelian kembali saham baru senilai US$500 juta menunjukkan keyakinan dewan pada pertumbuhan jangka panjang.",
        "Wakil direktur keuangan Wenbei Wang mengatakan pendapatan dan margin usaha sama-sama naik. Sejak awal 2026 perusahaan telah mengembalikan lebih dari US$530 juta kepada pemegang saham lewat pembelian kembali saham dan dividen. Untuk kuartal keempat perusahaan memperkirakan pendapatan RMB2,19–2,23 miliar, naik 5,3%–7,3%."],
  view=["BOSS Zhipin terus tumbuh di pasar kerja Tiongkok yang lesu dengan menarik pengguna dari pekerjaan kerah biru dan kota-kota kecil, dan mengubah pertumbuhan itu menjadi margin yang lebih tinggi: laba usaha tumbuh sekitar dua kali lebih cepat dari pendapatan. Rugi bersihnya adalah efek akuntansi dari sebuah investasi dan tidak mencerminkan bisnis inti.",
        "Sahamnya naik 12,6% pada hari itu, terbantu pembelian kembali saham. Perusahaan memiliki sekitar RMB20 miliar, atau US$3 miliar, dalam bentuk kas, deposito dan investasi jangka pendek, dibanding nilai pasar sekitar US$7,2 miliar, dan mengembalikan lebih dari laba tahunan yang disesuaikan kepada pemegang saham.",
        "Proyeksi pertumbuhan pendapatan 5–7% di kuartal keempat jelas melambat dari 12%, mencerminkan perusahaan Tiongkok yang berhati-hati merekrut. Di harga US$15,24 sahamnya diperdagangkan sekitar 11 kali laba disesuaikan yang disetahunkan, kelipatan sederhana yang sudah memperhitungkan pertumbuhan lebih lambat dan risiko regulasi platform internet Tiongkok."],
  watch="Pendapatan kuartal keempat dibanding proyeksi RMB2,19–2,23 miliar, jumlah pelanggan perusahaan berbayar, margin usaha, dan laju pembelian kembali saham yang baru."),
 'VIPS': dict(
  results=["Total pendapatan bersih turun menjadi RMB20,4 miliar (US$3,0 miliar) dari RMB21,4 miliar, dan nilai transaksi bruto (GMV) turun menjadi RMB42,2 miliar dari RMB43,1 miliar, meski GMV gerai fisik Shan Shan Outlets naik 11,7%. Pelanggan aktif turun menjadi 38,3 juta dari 40,1 juta dan pesanan menjadi 151,8 juta dari 166,4 juta. Margin kotor bertahan di 22,9%.",
           "Laba bersih yang diatribusikan kepada pemegang saham turun menjadi RMB1,1 miliar (US$157,2 juta) dari RMB1,2 miliar, atau RMB2,21 (US$0,33) per ADS dilusian, dan laba bersih non-GAAP menjadi RMB1,3 miliar (US$187,9 juta), atau RMB2,64 (US$0,39) per ADS dibanding RMB2,98. Arus kas operasi minus RMB1,8 miliar pada kuartal ini, dan perusahaan telah membeli kembali ADS senilai US$300 juta sepanjang tahun ini."],
  mgmt=["Ketua dan CEO Eric Shen mengatakan Vipshop melalui lingkungan ritel yang rumit dengan eksekusi disiplin, menyempurnakan barang dagangannya di sekitar merek inti bernilai tinggi dan menjaga retensi tinggi serta pertumbuhan solid di antara anggota inti Super VIP. Ia mengatakan perusahaan akan makin membedakan barang dagangannya dan memakai AI untuk meningkatkan efisiensi.",
        "Direktur keuangan Mark Wang mengatakan hasilnya sesuai perkiraan, dengan profitabilitas inti yang stabil di tengah permintaan yang menantang, dan mengumumkan dividen khusus sekitar US$337,9 juta sebagai bagian dari komitmen imbal hasil pemegang saham setahun penuh. Untuk kuartal keempat Vipshop memperkirakan pendapatan RMB29,2–30,9 miliar, turun sekitar 5%–10%."],
  view=["Vipshop, salah satu peritel diskon terkemuka di Tiongkok, sedang menyusut: pelanggan lebih sedikit, pesanan lebih sedikit, dan pendapatan lebih rendah, dengan proyeksi kuartal keempat yang menunjuk penurunan lebih tajam. Perusahaan menjaga margin dengan fokus pada anggota paling setia, tetapi itu strategi bertahan di pasar konsumen yang lemah dengan persaingan ketat dari platform yang lebih besar.",
        "Yang menopang saham adalah kas yang dikembalikan kepada pemegang saham. Pembelian kembali saham US$300 juta tahun ini ditambah dividen khusus setara sekitar 10% dari nilai pasar sekitar US$6,3 miliar, dan sahamnya naik 3,3% setelah laporan.",
        "Di harga US$13,10 Vipshop diperdagangkan sekitar 4 kali laba dua belas bulan terakhir. Harga itu mengasumsikan penurunan berlanjut; pemulihan belanja konsumen Tiongkok bisa mengangkatnya dengan cepat, sementara penyusutan lebih jauh akan menguji berapa lama perusahaan bisa terus membagikan kas sebanyak ini."],
  watch="Pendapatan kuartal keempat dibanding proyeksi penurunan 5–10%, jumlah pelanggan aktif, arus kas operasi, dan besarnya imbal hasil pemegang saham 2027."),
}

FA_DIG = str.maketrans('0123456789%', '۰۱۲۳۴۵۶۷۸۹٪')
def fa_num(s):
    s = re.sub(r'(?<=\d),(?=\d{3})', '٬', s)
    s = re.sub(r'(?<=\d)\.(?=\d)', '٫', s)
    return s.translate(FA_DIG)

def check(lang, s):
    if lang in ('fa', 'ar'):
        assert not re.search(r'[A-Za-z]', s), (lang, s[:80])
    if lang == 'ar':
        assert not re.search('[پچژگک]', s), (lang, s[:80])
    if lang in ('es', 'tr', 'pt', 'de', 'fr', 'it', 'id', 'vi', 'ja', 'ko'):
        assert not re.search('[؀-ۿ]', s), lang

if __name__ == '__main__':
    SD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for lang in ['es', 'pt', 'de', 'fr', 'it', 'tr', 'ja', 'ko', 'id', 'vi', 'fa', 'ar']:
        p = os.path.join(SD, 'content', 'i18n_notes', lang + '.json')
        doc = json.load(io.open(p, encoding='utf-8'))
        for t, by in EARN.items():
            h, tk = by[lang]
            if lang == 'fa': h, tk = fa_num(h), fa_num(tk)
            check(lang, h + tk)
            doc['earn'][t] = {'d': '2026-12-01', 'headline': h, 'takeaway': tk}
        for t, sec in FULL.get(lang, {}).items():
            assert len(sec['results']) >= 2 and len(sec['mgmt']) >= 2 and len(sec['view']) >= 3 and sec['watch'], (lang, t)
            check(lang, json.dumps(sec, ensure_ascii=False))
            doc['earn'][t].update(sec)
        io.open(p, 'w', encoding='utf-8').write(json.dumps(doc, ensure_ascii=False, indent=1))
        print(lang, len(doc['earn']), sum('results' in v for v in doc['earn'].values()))
