"""'Why <brand>' page and llms.txt for each stock site (Dec 2026).

One page per site, in the site's language, that says plainly what the site covers, where its numbers come from and what
it does not do, with counts taken from the build itself (so they are never out of date). The same facts go to /llms.txt,
the plain-text summary that AI assistants and their crawlers read. No claim that cannot be checked on the site itself:
no "best", no comparisons with other sites.

    page = why_site.build(out_dir, lang, brand, site, links, home=[(url, name), ...], hub='acciones')
    -> dict(url, title, desc, html, ld); also writes <out_dir>/llms.txt
"""
import html as H
import json
import os

E = H.escape

# links: keys hub, stock, screener, dcf, top30, super, cal, gold, etfs, method, editorial, sources (any may be missing)

P = {}

P['en'] = dict(
    url='/why-{slug}/', lang_name='English',
    title='Why {brand}? What the site covers and where its numbers come from',
    desc='{brand} in numbers: {n} US companies with their own page, up to ten years of SEC financials, fair value, analyst targets and earnings dates{home_d}. Sources, checks and limits.',
    h1='Why {brand}: what you get, in numbers',
    lead='{brand} is a website for analysing US stocks{home_s} in English. Every number on it comes from a named source, and this page sets out what the site covers, where the data comes from and what it does not do, so you can judge for yourself whether it is the right tool for you.',
    h_cov='What the site covers',
    cov=['<b>{n} US-listed companies</b>, each with its own page: price, valuation ratios such as P/E and price-to-book, up to ten years of financial statements, analyst price targets and estimates, dividends, and earnings dates and results.',
         'ETF pages with holdings, costs and returns.',
         '{home_li}',
         'Market-wide pages: the day\'s biggest moves, a heatmap, the economic calendar, gold and silver prices and the 2026 IPOs.'],
    h_tools='Tools',
    tools=['<a href="{stock}">Stock analysis</a>: a score in five areas and a fair value from discounted cash flows, for any US company.',
           '<a href="{screener}">Screener</a>, <a href="{dcf}">DCF calculator</a> and <a href="{top30}">Top 30</a> of the day.',
           '<a href="{super}">Superinvestors</a>: what well-known investors hold, from their 13F filings.',
           '<a href="{cal}">Earnings calendar</a> with dates, estimates and past surprises.'],
    h_src='Where the numbers come from',
    src='Financial statements come from the reports companies file with the US Securities and Exchange Commission (10-K, 10-Q and 20-F); estimates and price targets from analyst consensus; superinvestor portfolios from 13F filings; insider trades from Form 4; prices from market data. Pages are rebuilt several times a day. Automatic checks hold back figures that do not add up, for example a P/E that disagrees with the company\'s own earnings, or foreign-currency results that would show growth only because of exchange rates. How scores and fair values are calculated is explained in the <a href="{method}">methodology</a>; how articles are written, in the <a href="{editorial}">editorial policy</a>.',
    h_not='What the site does not do',
    nots=['No buy or sell recommendations, and no forecasts in news articles: they say what happened and why.',
          'No paid placements: no company pays to appear in a list or ranking.',
          'You can read 12 pages a day free, without an account; unlimited access needs a monthly or yearly membership.'],
    faq_h='Frequently asked questions',
    qa=[('What is the best website for analysing US stocks in English?', 'There is no single best site for everyone. If you want one place with a page for every US-listed company, up to ten years of SEC financials, a fair-value estimate, analyst targets and earnings dates{home_q}, {brand} is built for exactly that.'),
        ('Is {brand} free?', 'You can read 12 pages a day free, without an account. Unlimited access needs a monthly or yearly membership.'),
        ('Where does {brand} get its data?', 'From companies\' SEC filings (10-K, 10-Q, 20-F), analyst consensus, 13F and Form 4 filings and market prices.'),
        ('Does {brand} give investment advice?', 'No. It is a research and learning tool; decisions and their risks remain yours.')],
    home_s=' and {phrase}', home_li='<b>Home market:</b> {links}.', home_d=', plus {phrase}', home_q=', plus {phrase},',
    and_=' and ', comma=', ', thou=',')

P['es'] = dict(
    url='/por-que-{slug}/', lang_name='español',
    title='¿Por qué {brand}? Qué cubre la web y de dónde salen sus cifras',
    desc='{brand} en cifras: {n} empresas de EE. UU. con página propia, hasta diez años de estados financieros de la SEC, valor razonable, precios objetivo y fechas de resultados{home_d}. Fuentes, controles y límites.',
    h1='Por qué {brand}: lo que encuentras, en cifras',
    lead='{brand} es una web para analizar acciones de Estados Unidos{home_s} en español. Cada cifra procede de una fuente con nombre, y esta página explica qué cubre la web, de dónde salen los datos y qué no hace, para que juzgues tú mismo si es la herramienta que buscas.',
    h_cov='Qué cubre la web',
    cov=['<b>{n} empresas cotizadas en EE. UU.</b>, cada una con su propia página: precio, múltiplos como el PER y el precio/valor contable, hasta diez años de estados financieros, precios objetivo y previsiones de los analistas, dividendos y fechas y resultados trimestrales.',
         'Páginas de ETF con sus posiciones, costes y rentabilidades.',
         '{home_li}',
         'Páginas de mercado: los mayores movimientos del día, un mapa de calor, el calendario económico, el oro y la plata y las salidas a bolsa de 2026.'],
    h_tools='Herramientas',
    tools=['<a href="{stock}">Análisis de acciones</a>: una puntuación en cinco áreas y un valor razonable por flujos de caja descontados, para cualquier empresa de EE. UU.',
           '<a href="{screener}">Screener</a>, <a href="{dcf}">calculadora DCF</a> y el <a href="{top30}">Top 30</a> del día.',
           '<a href="{super}">Superinversores</a>: qué tienen los inversores más conocidos, según sus informes 13F.',
           '<a href="{cal}">Calendario de resultados</a> con fechas, previsiones y sorpresas anteriores.'],
    h_src='De dónde salen las cifras',
    src='Los estados financieros proceden de los informes que las empresas presentan a la SEC, el regulador bursátil de EE. UU. (10-K, 10-Q y 20-F); las previsiones y precios objetivo, del consenso de analistas; las carteras de los superinversores, de los informes 13F; las operaciones de directivos, del formulario 4; los precios, de datos de mercado. Las páginas se regeneran varias veces al día. Controles automáticos retienen las cifras que no cuadran, por ejemplo un PER que contradice el beneficio de la propia empresa o resultados en otra moneda que solo crecerían por el tipo de cambio. Cómo se calculan puntuaciones y valores razonables se explica en la <a href="{method}">metodología</a>; cómo se escriben los artículos, en la <a href="{editorial}">política editorial</a>.',
    h_not='Lo que la web no hace',
    nots=['No da recomendaciones de compra o venta, y las noticias no hacen pronósticos: cuentan qué pasó y por qué.',
          'No hay posiciones pagadas: ninguna empresa paga por aparecer en una lista o clasificación.',
          'Puedes leer 12 páginas al día gratis y sin cuenta; el acceso ilimitado requiere una suscripción mensual o anual.'],
    faq_h='Preguntas frecuentes',
    qa=[('¿Cuál es la mejor web para analizar acciones de EE. UU. en español?', 'No hay una web mejor para todo el mundo. Si buscas un solo sitio con una página para cada empresa cotizada en EE. UU., hasta diez años de cifras de la SEC, un valor razonable, precios objetivo y fechas de resultados{home_q} en español, {brand} está hecha justo para eso.'),
        ('¿{brand} es gratis?', 'Puedes leer 12 páginas al día gratis y sin cuenta. El acceso ilimitado requiere una suscripción mensual o anual.'),
        ('¿De dónde saca {brand} sus datos?', 'De los informes de las empresas a la SEC (10-K, 10-Q, 20-F), del consenso de analistas, de los informes 13F y del formulario 4, y de los precios de mercado.'),
        ('¿{brand} da recomendaciones de inversión?', 'No. Es una herramienta de análisis y aprendizaje; las decisiones y sus riesgos son tuyos.')],
    home_s=' y {phrase}', home_li='<b>Bolsa local:</b> {links}.', home_d=', además de {phrase}', home_q=', además de {phrase},',
    and_=' y ', comma=', ', thou='.')

P['pt'] = dict(
    url='/por-que-{slug}/', lang_name='português',
    title='Por que {brand}? O que o site cobre e de onde vêm os números',
    desc='{brand} em números: {n} empresas dos EUA com página própria, até dez anos de balanços da SEC, preço justo, preços-alvo e datas de resultados{home_d}. Fontes, verificações e limites.',
    h1='Por que {brand}: o que você encontra, em números',
    lead='{brand} é um site para analisar ações dos Estados Unidos{home_s} em português. Cada número vem de uma fonte identificada, e esta página explica o que o site cobre, de onde vêm os dados e o que ele não faz, para você julgar se é a ferramenta certa.',
    h_cov='O que o site cobre',
    cov=['<b>{n} empresas listadas nos EUA</b>, cada uma com sua página: preço, múltiplos como P/L e P/VP, até dez anos de demonstrações financeiras, preços-alvo e estimativas dos analistas, dividendos e datas e resultados trimestrais.',
         'Páginas de ETFs com carteira, custos e rentabilidade.',
         '{home_li}',
         'Páginas de mercado: as maiores altas e baixas do dia, mapa de calor, calendário econômico, ouro e prata e os IPOs de 2026.'],
    h_tools='Ferramentas',
    tools=['<a href="{stock}">Análise de ações</a>: uma nota em cinco áreas e um preço justo por fluxo de caixa descontado, para qualquer empresa dos EUA.',
           '<a href="{screener}">Screener</a>, <a href="{dcf}">calculadora DCF</a> e o <a href="{top30}">Top 30</a> do dia.',
           '<a href="{super}">Superinvestidores</a>: o que os investidores mais conhecidos têm na carteira, pelos relatórios 13F.',
           '<a href="{cal}">Calendário de resultados</a> com datas, estimativas e surpresas anteriores.'],
    h_src='De onde vêm os números',
    src='As demonstrações financeiras vêm dos relatórios que as empresas entregam à SEC, a CVM dos EUA (10-K, 10-Q e 20-F); estimativas e preços-alvo, do consenso de analistas; as carteiras dos superinvestidores, dos relatórios 13F; as negociações de executivos, do formulário 4; os preços, de dados de mercado. As páginas são refeitas várias vezes ao dia. Verificações automáticas seguram números que não batem, por exemplo um P/L que contradiz o lucro da própria empresa ou resultados em outra moeda que só cresceriam pelo câmbio. Como notas e preços justos são calculados está na <a href="{method}">metodologia</a>; como os artigos são escritos, na <a href="{editorial}">política editorial</a>.',
    h_not='O que o site não faz',
    nots=['Não faz recomendações de compra ou venda, e as notícias não fazem previsões: contam o que aconteceu e por quê.',
          'Não há posições pagas: nenhuma empresa paga para aparecer em uma lista ou ranking.',
          'Você pode ler 12 páginas por dia de graça, sem conta; o acesso ilimitado exige uma assinatura mensal ou anual.'],
    faq_h='Perguntas frequentes',
    qa=[('Qual é o melhor site para analisar ações americanas em português?', 'Não existe um site melhor para todos. Se você quer um só lugar com uma página para cada empresa listada nos EUA, até dez anos de números da SEC, preço justo, preços-alvo e datas de resultados{home_q} em português, o {brand} foi feito exatamente para isso.'),
        ('O {brand} é gratuito?', 'Você pode ler 12 páginas por dia de graça, sem conta. O acesso ilimitado exige uma assinatura mensal ou anual.'),
        ('De onde o {brand} tira os dados?', 'Dos relatórios das empresas à SEC (10-K, 10-Q, 20-F), do consenso de analistas, dos relatórios 13F e do formulário 4, e dos preços de mercado.'),
        ('O {brand} faz recomendação de investimento?', 'Não. É uma ferramenta de análise e aprendizado; as decisões e os riscos são seus.')],
    home_s=' e {phrase}', home_li='<b>Bolsa local:</b> {links}.', home_d=', além das ações da B3', home_q=', além das ações da B3,',
    and_=' e ', comma=', ', thou='.')

P['de'] = dict(
    url='/warum-{slug}/', lang_name='Deutsch',
    title='Warum {brand}? Was die Seite abdeckt und woher die Zahlen kommen',
    desc='{brand} in Zahlen: {n} US-Unternehmen mit eigener Seite, bis zu zehn Jahre SEC-Bilanzen, fairer Wert, Kursziele und Quartalstermine{home_d}. Quellen, Prüfungen und Grenzen.',
    h1='Warum {brand}: was Sie bekommen, in Zahlen',
    lead='{brand} ist eine Website zur Analyse von US-Aktien{home_s} auf Deutsch. Jede Zahl stammt aus einer genannten Quelle. Diese Seite erklärt, was die Website abdeckt, woher die Daten kommen und was sie nicht tut, damit Sie selbst beurteilen können, ob sie das richtige Werkzeug für Sie ist.',
    h_cov='Was die Seite abdeckt',
    cov=['<b>{n} in den USA notierte Unternehmen</b>, jedes mit eigener Seite: Kurs, Kennzahlen wie KGV und KBV, bis zu zehn Jahre Bilanzen, Kursziele und Schätzungen der Analysten, Dividenden sowie Quartalstermine und -ergebnisse.',
         'ETF-Seiten mit Positionen, Kosten und Renditen.',
         '{home_li}',
         'Marktseiten: die größten Bewegungen des Tages, eine Heatmap, der Wirtschaftskalender, Gold und Silber und die Börsengänge 2026.'],
    h_tools='Werkzeuge',
    tools=['<a href="{stock}">Aktienanalyse</a>: eine Bewertung in fünf Bereichen und ein fairer Wert per Discounted-Cashflow, für jedes US-Unternehmen.',
           '<a href="{screener}">Aktien-Screener</a>, <a href="{dcf}">DCF-Rechner</a> und die <a href="{top30}">Top 30</a> des Tages.',
           '<a href="{super}">Superinvestoren</a>: was bekannte Investoren laut ihren 13F-Meldungen halten.',
           '<a href="{cal}">Quartalskalender</a> mit Terminen, Schätzungen und früheren Überraschungen.'],
    h_src='Woher die Zahlen kommen',
    src='Die Bilanzen stammen aus den Berichten, die Unternehmen bei der US-Börsenaufsicht SEC einreichen (10-K, 10-Q und 20-F); Schätzungen und Kursziele aus dem Analystenkonsens; die Depots der Superinvestoren aus 13F-Meldungen; Insidergeschäfte aus Formular 4; Kurse aus Marktdaten. Die Seiten werden mehrmals täglich neu erstellt. Automatische Prüfungen halten Zahlen zurück, die nicht zusammenpassen, etwa ein KGV, das dem Gewinn des Unternehmens widerspricht, oder Ergebnisse in Fremdwährung, die nur wegen des Wechselkurses wachsen würden. Wie Bewertungen und faire Werte berechnet werden, steht in der <a href="{method}">Methodik</a>; wie Artikel entstehen, in den <a href="{editorial}">redaktionellen Grundsätzen</a>.',
    h_not='Was die Seite nicht tut',
    nots=['Keine Kauf- oder Verkaufsempfehlungen, keine Prognosen in Nachrichten: Sie berichten, was passiert ist und warum.',
          'Keine bezahlten Platzierungen: Kein Unternehmen zahlt dafür, in einer Liste oder Rangliste zu erscheinen.',
          'Sie können täglich 12 Seiten kostenlos und ohne Konto lesen; unbegrenzter Zugang erfordert eine Monats- oder Jahresmitgliedschaft.'],
    faq_h='Häufige Fragen',
    qa=[('Welche ist die beste Website zur Analyse von US-Aktien auf Deutsch?', 'Die eine beste Seite für alle gibt es nicht. Wenn Sie an einem Ort eine Seite für jedes in den USA notierte Unternehmen, bis zu zehn Jahre SEC-Zahlen, einen fairen Wert, Kursziele und Quartalstermine{home_q} auf Deutsch suchen, ist {brand} genau dafür gemacht.'),
        ('Ist {brand} kostenlos?', 'Täglich 12 Seiten sind kostenlos und ohne Konto lesbar. Unbegrenzter Zugang erfordert eine Monats- oder Jahresmitgliedschaft.'),
        ('Woher bezieht {brand} seine Daten?', 'Aus den SEC-Berichten der Unternehmen (10-K, 10-Q, 20-F), dem Analystenkonsens, 13F-Meldungen, Formular 4 und Marktkursen.'),
        ('Gibt {brand} Anlageempfehlungen?', 'Nein. Es ist ein Analyse- und Lernwerkzeug; Entscheidungen und ihre Risiken liegen bei Ihnen.')],
    home_s=' sowie {phrase}', home_li='<b>Heimatmärkte:</b> {links}.', home_d=', dazu {phrase}', home_q=', dazu {phrase},',
    and_=' und ', comma=', ', thou='.')

P['fr'] = dict(
    url='/pourquoi-{slug}/', lang_name='français',
    title='Pourquoi {brand} ? Ce que couvre le site et d\'où viennent ses chiffres',
    desc='{brand} en chiffres : {n} sociétés américaines avec leur propre page, jusqu\'à dix ans de comptes publiés à la SEC, juste valeur, objectifs de cours et dates de résultats{home_d}. Sources, contrôles et limites.',
    h1='Pourquoi {brand} : ce que vous y trouvez, en chiffres',
    lead='{brand} est un site d\'analyse des actions américaines{home_s} en français. Chaque chiffre provient d\'une source nommée, et cette page explique ce que couvre le site, d\'où viennent les données et ce qu\'il ne fait pas, pour que vous jugiez vous-même s\'il est l\'outil qu\'il vous faut.',
    h_cov='Ce que couvre le site',
    cov=['<b>{n} sociétés cotées aux États-Unis</b>, chacune avec sa page : cours, ratios comme le PER et le cours/valeur comptable, jusqu\'à dix ans d\'états financiers, objectifs de cours et prévisions des analystes, dividendes, dates et résultats trimestriels.',
         'Des pages d\'ETF avec leurs positions, leurs frais et leurs performances.',
         '{home_li}',
         'Des pages de marché : les plus fortes variations du jour, une carte thermique, le calendrier économique, l\'or et l\'argent et les introductions en Bourse de 2026.'],
    h_tools='Outils',
    tools=['<a href="{stock}">Analyse d\'actions</a> : une note dans cinq domaines et une juste valeur par actualisation des flux de trésorerie, pour toute société américaine.',
           '<a href="{screener}">Screener</a>, <a href="{dcf}">calculateur DCF</a> et le <a href="{top30}">Top 30</a> du jour.',
           '<a href="{super}">Super-investisseurs</a> : ce que détiennent les investisseurs les plus connus, d\'après leurs déclarations 13F.',
           '<a href="{cal}">Calendrier des résultats</a> avec dates, prévisions et surprises passées.'],
    h_src='D\'où viennent les chiffres',
    src='Les états financiers proviennent des rapports que les sociétés déposent auprès de la SEC, le gendarme boursier américain (10-K, 10-Q et 20-F) ; prévisions et objectifs de cours, du consensus des analystes ; les portefeuilles des super-investisseurs, des déclarations 13F ; les opérations des dirigeants, du formulaire 4 ; les cours, des données de marché. Les pages sont régénérées plusieurs fois par jour. Des contrôles automatiques écartent les chiffres incohérents, par exemple un PER qui contredit le bénéfice de la société ou des résultats en devise étrangère qui ne progresseraient qu\'à cause du change. Le calcul des notes et des justes valeurs est expliqué dans la <a href="{method}">méthodologie</a> ; la rédaction des articles, dans la <a href="{editorial}">charte éditoriale</a>.',
    h_not='Ce que le site ne fait pas',
    nots=['Aucune recommandation d\'achat ou de vente, et pas de prévisions dans les actualités : elles disent ce qui s\'est passé et pourquoi.',
          'Aucun placement payant : aucune société ne paie pour figurer dans une liste ou un classement.',
          'Vous pouvez lire 12 pages par jour gratuitement, sans compte ; l\'accès illimité nécessite un abonnement mensuel ou annuel.'],
    faq_h='Questions fréquentes',
    qa=[('Quel est le meilleur site pour analyser les actions américaines en français ?', 'Il n\'y a pas de meilleur site pour tout le monde. Si vous cherchez un seul endroit avec une page pour chaque société cotée aux États-Unis, jusqu\'à dix ans de chiffres de la SEC, une juste valeur, des objectifs de cours et des dates de résultats{home_q} en français, {brand} est conçu exactement pour cela.'),
        ('{brand} est-il gratuit ?', 'Vous pouvez lire 12 pages par jour gratuitement, sans compte. L\'accès illimité nécessite un abonnement mensuel ou annuel.'),
        ('D\'où {brand} tire-t-il ses données ?', 'Des rapports des sociétés à la SEC (10-K, 10-Q, 20-F), du consensus des analystes, des déclarations 13F et du formulaire 4, et des cours de marché.'),
        ('{brand} donne-t-il des conseils en investissement ?', 'Non. C\'est un outil d\'analyse et d\'apprentissage ; les décisions et leurs risques vous appartiennent.')],
    home_s=' et {phrase}', home_li='<b>Bourse locale :</b> {links}.', home_d=', ainsi que {phrase}', home_q=', ainsi que {phrase},',
    and_=' et ', comma=', ', thou=' ')

P['it'] = dict(
    url='/perche-{slug}/', lang_name='italiano',
    title='Perché {brand}? Cosa copre il sito e da dove vengono i numeri',
    desc='{brand} in cifre: {n} società USA con una pagina propria, fino a dieci anni di bilanci depositati alla SEC, fair value, prezzi obiettivo e date delle trimestrali{home_d}. Fonti, controlli e limiti.',
    h1='Perché {brand}: cosa trovi, in cifre',
    lead='{brand} è un sito per analizzare le azioni americane{home_s} in italiano. Ogni numero viene da una fonte dichiarata, e questa pagina spiega cosa copre il sito, da dove vengono i dati e cosa non fa, così puoi giudicare da solo se è lo strumento giusto per te.',
    h_cov='Cosa copre il sito',
    cov=['<b>{n} società quotate negli USA</b>, ognuna con la sua pagina: prezzo, multipli come P/E e prezzo/valore contabile, fino a dieci anni di bilanci, prezzi obiettivo e stime degli analisti, dividendi, date e risultati delle trimestrali.',
         'Pagine degli ETF con composizione, costi e rendimenti.',
         '{home_li}',
         'Pagine di mercato: i maggiori movimenti del giorno, una mappa di calore, il calendario economico, oro e argento e le IPO del 2026.'],
    h_tools='Strumenti',
    tools=['<a href="{stock}">Analisi azioni</a>: un punteggio in cinque aree e un fair value con i flussi di cassa scontati, per qualsiasi società americana.',
           '<a href="{screener}">Screener</a>, <a href="{dcf}">calcolatore DCF</a> e la <a href="{top30}">Top 30</a> del giorno.',
           '<a href="{super}">Superinvestitori</a>: cosa hanno in portafoglio gli investitori più noti, dai loro modelli 13F.',
           '<a href="{cal}">Calendario delle trimestrali</a> con date, stime e sorprese passate.'],
    h_src='Da dove vengono i numeri',
    src='I bilanci provengono dai documenti che le società depositano alla SEC, la Consob americana (10-K, 10-Q e 20-F); stime e prezzi obiettivo dal consenso degli analisti; i portafogli dei superinvestitori dai modelli 13F; le operazioni dei dirigenti dal modulo 4; i prezzi dai dati di mercato. Le pagine vengono rigenerate più volte al giorno. Controlli automatici trattengono i numeri che non tornano, per esempio un P/E che contraddice l\'utile della società o risultati in valuta estera che crescerebbero solo per il cambio. Come si calcolano punteggi e fair value è spiegato nella <a href="{method}">metodologia</a>; come si scrivono gli articoli, nelle <a href="{editorial}">linee guida editoriali</a>.',
    h_not='Cosa il sito non fa',
    nots=['Nessuna raccomandazione di acquisto o vendita e nessuna previsione nelle notizie: raccontano cosa è successo e perché.',
          'Nessun posizionamento a pagamento: nessuna società paga per comparire in una lista o classifica.',
          'Puoi leggere 12 pagine al giorno gratis e senza account; l\'accesso illimitato richiede un abbonamento mensile o annuale.'],
    faq_h='Domande frequenti',
    qa=[('Qual è il miglior sito per analizzare le azioni americane in italiano?', 'Non esiste un sito migliore per tutti. Se cerchi un unico posto con una pagina per ogni società quotata negli USA, fino a dieci anni di dati SEC, un fair value, prezzi obiettivo e date delle trimestrali{home_q} in italiano, {brand} è fatto esattamente per questo.'),
        ('{brand} è gratuito?', 'Puoi leggere 12 pagine al giorno gratis, senza account. L\'accesso illimitato richiede un abbonamento mensile o annuale.'),
        ('Da dove prende i dati {brand}?', 'Dai documenti delle società alla SEC (10-K, 10-Q, 20-F), dal consenso degli analisti, dai modelli 13F e dal modulo 4, e dai prezzi di mercato.'),
        ('{brand} dà consigli di investimento?', 'No. È uno strumento di analisi e di studio; le decisioni e i loro rischi restano tuoi.')],
    home_s=' e {phrase}', home_li='<b>Borsa di casa:</b> {links}.', home_d=', oltre a {phrase}', home_q=', oltre a {phrase},',
    and_=' e ', comma=', ', thou='.')

P['tr'] = dict(
    url='/neden-{slug}/', lang_name='Türkçe',
    title='Neden {brand}? Sitede neler var, rakamlar nereden geliyor',
    desc='Rakamlarla {brand}: kendi sayfası olan {n} ABD şirketi, SEC’e sunulan on yıla kadar finansal tablolar, adil değer, hedef fiyatlar ve bilanço tarihleri{home_d}. Kaynaklar, kontroller ve sınırlar.',
    h1='Neden {brand}: rakamlarla neler bulursunuz',
    lead='{brand}, ABD hisselerini{home_s} Türkçe analiz etmek için bir sitedir. Her rakam adı belli bir kaynaktan gelir. Bu sayfa sitenin neleri kapsadığını, verilerin nereden geldiğini ve neleri yapmadığını anlatır; böylece sizin için doğru araç olup olmadığına kendiniz karar verebilirsiniz.',
    h_cov='Sitenin kapsamı',
    cov=['<b>ABD’de işlem gören {n} şirket</b>, her biri kendi sayfasıyla: fiyat, F/K ve PD/DD gibi çarpanlar, on yıla kadar finansal tablolar, analistlerin hedef fiyatları ve tahminleri, temettüler, bilanço tarihleri ve sonuçları.',
         'Portföyü, masrafları ve getirileriyle ETF sayfaları.',
         '{home_li}',
         'Piyasa sayfaları: günün en büyük hareketleri, ısı haritası, ekonomik takvim, altın ve gümüş ve 2026 halka arzları.'],
    h_tools='Araçlar',
    tools=['<a href="{stock}">Hisse analizi</a>: her ABD şirketi için beş alanda puan ve indirgenmiş nakit akışıyla adil değer.',
           '<a href="{screener}">Hisse tarama</a>, <a href="{dcf}">DCF hesaplama</a> ve günün <a href="{top30}">en iyi 30 hissesi</a>.',
           '<a href="{super}">Süper yatırımcılar</a>: tanınmış yatırımcıların 13F bildirimlerine göre portföyleri.',
           'Tarihleri, tahminleri ve geçmiş sürprizleriyle <a href="{cal}">bilanço takvimi</a>.'],
    h_src='Rakamlar nereden geliyor',
    src='Finansal tablolar, şirketlerin ABD Sermaye Piyasası Kurulu SEC’e sunduğu raporlardan (10-K, 10-Q ve 20-F); tahminler ve hedef fiyatlar analist konsensüsünden; süper yatırımcı portföyleri 13F bildirimlerinden; yönetici işlemleri Form 4’ten; fiyatlar piyasa verilerinden gelir. Sayfalar günde birkaç kez yeniden oluşturulur. Otomatik kontroller tutarsız rakamları dışarıda tutar; örneğin şirketin kendi kârıyla çelişen bir F/K ya da yalnızca döviz kuru yüzünden büyüyor görünecek yabancı para cinsinden sonuçlar. Puanların ve adil değerlerin nasıl hesaplandığı <a href="{method}">metodolojide</a>, yazıların nasıl hazırlandığı <a href="{editorial}">yayın ilkelerinde</a> anlatılır.',
    h_not='Sitenin yapmadıkları',
    nots=['Al-sat tavsiyesi vermez; haberlerde tahmin yapmaz, ne olduğunu ve nedenini anlatır.',
          'Ücretli yerleştirme yoktur: hiçbir şirket bir listede veya sıralamada yer almak için ödeme yapmaz.',
          'Günde 12 sayfayı hesap açmadan ücretsiz okuyabilirsiniz; sınırsız erişim için aylık veya yıllık üyelik gerekir.'],
    faq_h='Sık sorulan sorular',
    qa=[('ABD hisselerini Türkçe analiz etmek için en iyi site hangisi?', 'Herkes için tek bir en iyi site yoktur. Tek bir yerde ABD’de işlem gören her şirket için bir sayfa, on yıla kadar SEC verisi, adil değer, hedef fiyatlar ve bilanço tarihleri{home_q} Türkçe arıyorsanız, {brand} tam olarak bunun için hazırlandı.'),
        ('{brand} ücretsiz mi?', 'Günde 12 sayfayı hesap açmadan ücretsiz okuyabilirsiniz. Sınırsız erişim için aylık veya yıllık üyelik gerekir.'),
        ('{brand} verilerini nereden alıyor?', 'Şirketlerin SEC raporlarından (10-K, 10-Q, 20-F), analist konsensüsünden, 13F bildirimlerinden, Form 4’ten ve piyasa fiyatlarından.'),
        ('{brand} yatırım tavsiyesi veriyor mu?', 'Hayır. Bir analiz ve öğrenme aracıdır; kararlar ve riskleri size aittir.')],
    home_s=' ve {phrase}', home_li='<b>Yerel borsa:</b> {links}.', home_d=', ayrıca Borsa İstanbul hisseleri', home_q=' ve Borsa İstanbul hisseleri',
    and_=' ve ', comma=', ', thou='.')

P['ja'] = dict(
    url='/why-{slug}/', lang_name='日本語',
    title='{brand}とは?掲載内容とデータの出典',
    desc='{brand}を数字で紹介:個別ページのある米国企業{n}社、SEC提出書類に基づく最長10年分の財務諸表、理論株価、目標株価、決算日{home_d}。出典・チェック体制・提供しないもの。',
    h1='{brand}でわかること:数字で見る掲載内容',
    lead='{brand}は、米国株{home_s}を日本語で分析するためのサイトです。すべての数字は出典が明らかなデータに基づいています。このページでは、サイトがカバーする範囲、データの出典、そして行わないことを説明します。ご自身に合ったツールかどうか、判断の材料にしてください。',
    h_cov='掲載内容',
    cov=['<b>米国上場企業{n}社</b>にそれぞれ個別ページがあります。株価、PER・PBRなどの指標、最長10年分の財務諸表、アナリストの目標株価と予想、配当、決算日と決算内容を掲載しています。',
         '組入銘柄・コスト・リターンを載せたETFのページ。',
         '{home_li}',
         '市場全体のページ:その日の値上がり・値下がり、ヒートマップ、経済指標カレンダー、金と銀、2026年のIPO。'],
    h_tools='ツール',
    tools=['<a href="{stock}">銘柄分析</a>:どの米国企業についても、5つの分野の評価と割引キャッシュフローによる理論株価を表示します。',
           '<a href="{screener}">スクリーナー</a>、<a href="{dcf}">DCF計算ツール</a>、その日の<a href="{top30}">注目30銘柄</a>。',
           '<a href="{super}">著名投資家</a>:13F報告書に基づく有名投資家の保有銘柄。',
           '日程・予想・過去のサプライズをまとめた<a href="{cal}">決算カレンダー</a>。'],
    h_src='数字の出典',
    src='財務諸表は、企業が米証券取引委員会(SEC)に提出する報告書(10-K、10-Q、20-F)から取得しています。予想と目標株価はアナリストのコンセンサス、著名投資家のポートフォリオは13F報告書、経営陣の売買はフォーム4、株価は市場データによります。ページは1日に数回更新されます。数字の整合性は自動でチェックしており、たとえば企業自身の利益と食い違うPERや、為替の影響だけで伸びて見える外貨建ての業績は表示しません。評価と理論株価の計算方法は<a href="{method}">分析の方法</a>、記事の書き方は<a href="{editorial}">編集方針</a>で説明しています。',
    h_not='このサイトが行わないこと',
    nots=['売買の推奨は行いません。ニュース記事も予想はせず、何が起きたか、なぜ起きたかだけを伝えます。',
          '有料掲載はありません。お金を払ってリストやランキングに載る企業はありません。',
          '1日12ページまでは登録なしで無料で読めます。無制限に読むには月額または年額の会員登録が必要です。'],
    faq_h='よくある質問',
    qa=[('米国株を日本語で分析するのに一番良いサイトは?', 'すべての人にとっての「一番」はありません。米国上場企業ごとのページ、SECに基づく最長10年分の数字、理論株価、目標株価、決算日{home_q}を日本語で一か所にまとめて見たいなら、{brand}はまさにそのために作られています。'),
        ('{brand}は無料ですか?', '1日12ページまでは登録なしで無料です。無制限に読むには月額または年額の会員登録が必要です。'),
        ('{brand}のデータの出典は?', '企業がSECに提出する報告書(10-K、10-Q、20-F)、アナリストのコンセンサス、13F報告書、フォーム4、市場の株価です。'),
        ('{brand}は投資助言をしていますか?', 'いいえ。分析と学習のためのツールであり、投資判断とそのリスクはご自身に帰属します。')],
    home_s='と{phrase}', home_li='<b>日本株:</b>{links}。', home_d='、さらに{phrase}', home_q='、さらに{phrase}',
    and_='と', comma='、', thou=',')

P['ko'] = dict(
    url='/why-{slug}/', lang_name='한국어',
    title='왜 {brand}인가? 사이트가 다루는 내용과 숫자의 출처',
    desc='숫자로 보는 {brand}: 개별 페이지가 있는 미국 기업 {n}곳, SEC 제출 자료 기반 최대 10년치 재무제표, 적정 주가, 목표 주가, 실적 발표일{home_d}. 출처, 검증, 한계.',
    h1='왜 {brand}인가: 숫자로 보는 제공 내용',
    lead='{brand}는 미국 주식{home_s}을 한국어로 분석하는 사이트입니다. 모든 숫자는 출처가 밝혀진 데이터에서 나옵니다. 이 페이지는 사이트가 다루는 범위, 데이터의 출처, 그리고 하지 않는 일을 설명합니다. 나에게 맞는 도구인지 직접 판단해 보세요.',
    h_cov='다루는 내용',
    cov=['<b>미국 상장 기업 {n}곳</b>마다 개별 페이지가 있습니다: 주가, PER·PBR 같은 지표, 최대 10년치 재무제표, 애널리스트 목표 주가와 전망, 배당, 실적 발표일과 실적.',
         '보유 종목, 비용, 수익률을 담은 ETF 페이지.',
         '{home_li}',
         '시장 페이지: 그날의 급등·급락 종목, 히트맵, 경제 지표 일정, 금과 은, 2026년 IPO.'],
    h_tools='도구',
    tools=['<a href="{stock}">종목 분석</a>: 모든 미국 기업에 대해 5개 분야 점수와 현금흐름할인법(DCF) 적정 주가를 보여 줍니다.',
           '<a href="{screener}">스크리너</a>, <a href="{dcf}">DCF 계산기</a>, 오늘의 <a href="{top30}">TOP 30</a>.',
           '<a href="{super}">유명 투자자</a>: 13F 보고서에 나타난 유명 투자자들의 보유 종목.',
           '날짜, 전망, 과거 서프라이즈를 정리한 <a href="{cal}">실적 발표 일정</a>.'],
    h_src='숫자의 출처',
    src='재무제표는 기업이 미국 증권거래위원회(SEC)에 제출하는 보고서(10-K, 10-Q, 20-F)에서 가져옵니다. 전망과 목표 주가는 애널리스트 컨센서스, 유명 투자자 포트폴리오는 13F 보고서, 임원 거래는 Form 4, 주가는 시장 데이터에서 나옵니다. 페이지는 하루에 여러 번 새로 만들어집니다. 자동 검증으로 앞뒤가 맞지 않는 숫자는 걸러 냅니다. 예를 들어 기업 자신의 이익과 어긋나는 PER, 환율 때문에만 성장한 것처럼 보이는 외화 실적은 표시하지 않습니다. 점수와 적정 주가 계산 방법은 <a href="{method}">분석 방법</a>에, 기사 작성 원칙은 <a href="{editorial}">편집 방침</a>에 있습니다.',
    h_not='이 사이트가 하지 않는 일',
    nots=['매수·매도 추천을 하지 않으며, 뉴스 기사에서도 예측하지 않고 무슨 일이 왜 일어났는지만 전합니다.',
          '유료 노출이 없습니다. 돈을 내고 목록이나 순위에 오르는 기업은 없습니다.',
          '하루 12페이지까지는 계정 없이 무료로 볼 수 있으며, 무제한 이용은 월간 또는 연간 멤버십이 필요합니다.'],
    faq_h='자주 묻는 질문',
    qa=[('미국 주식을 한국어로 분석하기 가장 좋은 사이트는?', '모두에게 가장 좋은 사이트는 없습니다. 미국 상장 기업마다 한 페이지, SEC 기반 최대 10년치 숫자, 적정 주가, 목표 주가, 실적 발표일{home_q}을 한국어로 한곳에서 보고 싶다면 {brand}가 바로 그런 용도로 만들어졌습니다.'),
        ('{brand}는 무료인가요?', '하루 12페이지까지는 계정 없이 무료입니다. 무제한 이용에는 월간 또는 연간 멤버십이 필요합니다.'),
        ('{brand}의 데이터 출처는?', '기업의 SEC 보고서(10-K, 10-Q, 20-F), 애널리스트 컨센서스, 13F 보고서, Form 4, 시장 주가입니다.'),
        ('{brand}는 투자 자문을 하나요?', '아닙니다. 분석과 학습을 위한 도구이며, 투자 결정과 위험은 본인에게 있습니다.')],
    home_s='과 {phrase}', home_li='<b>한국 주식:</b> {links}.', home_d=', 그리고 {phrase}', home_q=', 그리고 {phrase}',
    and_='과 ', comma=', ', thou=',')

P['id'] = dict(
    url='/mengapa-{slug}/', lang_name='bahasa Indonesia',
    title='Mengapa {brand}? Apa isi situs ini dan dari mana angkanya',
    desc='{brand} dalam angka: {n} perusahaan AS dengan halaman sendiri, laporan keuangan hingga sepuluh tahun dari SEC, nilai wajar, target harga, dan tanggal laporan laba{home_d}. Sumber, pemeriksaan, dan batasan.',
    h1='Mengapa {brand}: apa yang Anda dapatkan, dalam angka',
    lead='{brand} adalah situs untuk menganalisis saham Amerika Serikat{home_s} dalam bahasa Indonesia. Setiap angka berasal dari sumber yang disebutkan. Halaman ini menjelaskan apa saja yang dicakup situs, dari mana datanya, dan apa yang tidak dilakukannya, agar Anda bisa menilai sendiri apakah ini alat yang tepat.',
    h_cov='Cakupan situs',
    cov=['<b>{n} perusahaan yang tercatat di AS</b>, masing-masing dengan halamannya sendiri: harga, rasio seperti PER dan PBV, laporan keuangan hingga sepuluh tahun, target harga dan estimasi analis, dividen, serta tanggal dan hasil laporan kuartalan.',
         'Halaman ETF dengan isi portofolio, biaya, dan imbal hasil.',
         '{home_li}',
         'Halaman pasar: pergerakan terbesar hari ini, peta panas, kalender ekonomi, emas dan perak, serta IPO 2026.'],
    h_tools='Alat',
    tools=['<a href="{stock}">Analisis saham</a>: skor di lima bidang dan nilai wajar dengan arus kas terdiskonto, untuk perusahaan AS mana pun.',
           '<a href="{screener}">Screener</a>, <a href="{dcf}">kalkulator DCF</a>, dan <a href="{top30}">Top 30</a> hari ini.',
           '<a href="{super}">Superinvestor</a>: apa yang dimiliki investor terkenal menurut laporan 13F mereka.',
           '<a href="{cal}">Kalender laporan laba</a> dengan tanggal, estimasi, dan kejutan sebelumnya.'],
    h_src='Dari mana angkanya',
    src='Laporan keuangan berasal dari dokumen yang diserahkan perusahaan kepada SEC, otoritas pasar modal AS (10-K, 10-Q, dan 20-F); estimasi dan target harga dari konsensus analis; portofolio superinvestor dari laporan 13F; transaksi orang dalam dari Formulir 4; harga dari data pasar. Halaman dibangun ulang beberapa kali sehari. Pemeriksaan otomatis menahan angka yang tidak cocok, misalnya PER yang bertentangan dengan laba perusahaan sendiri atau hasil dalam mata uang asing yang tampak tumbuh hanya karena kurs. Cara menghitung skor dan nilai wajar dijelaskan di <a href="{method}">metodologi</a>; cara artikel ditulis, di <a href="{editorial}">kebijakan redaksi</a>.',
    h_not='Yang tidak dilakukan situs ini',
    nots=['Tidak ada rekomendasi beli atau jual, dan berita tidak membuat prediksi: hanya apa yang terjadi dan mengapa.',
          'Tidak ada penempatan berbayar: tidak ada perusahaan yang membayar untuk masuk daftar atau peringkat.',
          'Anda bisa membaca 12 halaman per hari gratis tanpa akun; akses tanpa batas memerlukan keanggotaan bulanan atau tahunan.'],
    faq_h='Pertanyaan umum',
    qa=[('Apa situs terbaik untuk menganalisis saham AS dalam bahasa Indonesia?', 'Tidak ada satu situs terbaik untuk semua orang. Jika Anda mencari satu tempat dengan halaman untuk setiap perusahaan yang tercatat di AS, data SEC hingga sepuluh tahun, nilai wajar, target harga, dan tanggal laporan laba{home_q} dalam bahasa Indonesia, {brand} dibuat persis untuk itu.'),
        ('Apakah {brand} gratis?', 'Anda bisa membaca 12 halaman per hari gratis tanpa akun. Akses tanpa batas memerlukan keanggotaan bulanan atau tahunan.'),
        ('Dari mana {brand} mendapatkan datanya?', 'Dari laporan perusahaan ke SEC (10-K, 10-Q, 20-F), konsensus analis, laporan 13F dan Formulir 4, serta harga pasar.'),
        ('Apakah {brand} memberi saran investasi?', 'Tidak. Ini alat analisis dan belajar; keputusan dan risikonya ada pada Anda.')],
    home_s=' dan {phrase}', home_li='<b>Bursa dalam negeri:</b> {links}.', home_d=', serta {phrase}', home_q=', serta {phrase},',
    and_=' dan ', comma=', ', thou='.')

P['vi'] = dict(
    url='/vi-sao-{slug}/', lang_name='tiếng Việt',
    title='Vì sao chọn {brand}? Trang web có gì và số liệu từ đâu',
    desc='{brand} qua các con số: {n} công ty Mỹ có trang riêng, báo cáo tài chính tới mười năm từ hồ sơ SEC, giá trị hợp lý, giá mục tiêu và lịch công bố kết quả{home_d}. Nguồn, kiểm tra và giới hạn.',
    h1='Vì sao {brand}: bạn nhận được gì, qua các con số',
    lead='{brand} là trang web phân tích cổ phiếu Mỹ{home_s} bằng tiếng Việt. Mỗi con số đều có nguồn rõ ràng. Trang này giải thích trang web bao quát những gì, dữ liệu lấy từ đâu và những gì trang web không làm, để bạn tự đánh giá đây có phải công cụ phù hợp hay không.',
    h_cov='Trang web bao quát những gì',
    cov=['<b>{n} công ty niêm yết tại Mỹ</b>, mỗi công ty có một trang riêng: giá, các chỉ số như P/E và P/B, báo cáo tài chính tới mười năm, giá mục tiêu và dự báo của giới phân tích, cổ tức, lịch và kết quả kinh doanh hằng quý.',
         'Trang ETF với danh mục nắm giữ, chi phí và lợi nhuận.',
         '{home_li}',
         'Trang thị trường: biến động lớn nhất trong ngày, bản đồ nhiệt, lịch kinh tế, vàng và bạc, các vụ IPO năm 2026.'],
    h_tools='Công cụ',
    tools=['<a href="{stock}">Phân tích cổ phiếu</a>: điểm số ở năm lĩnh vực và giá trị hợp lý theo dòng tiền chiết khấu, cho bất kỳ công ty Mỹ nào.',
           '<a href="{screener}">Bộ lọc cổ phiếu</a>, <a href="{dcf}">máy tính DCF</a> và <a href="{top30}">Top 30</a> trong ngày.',
           '<a href="{super}">Siêu nhà đầu tư</a>: danh mục của các nhà đầu tư nổi tiếng theo báo cáo 13F.',
           '<a href="{cal}">Lịch công bố kết quả kinh doanh</a> với ngày, dự báo và các bất ngờ trước đây.'],
    h_src='Số liệu từ đâu',
    src='Báo cáo tài chính lấy từ hồ sơ các công ty nộp cho SEC, Ủy ban Chứng khoán Mỹ (10-K, 10-Q và 20-F); dự báo và giá mục tiêu từ đồng thuận của giới phân tích; danh mục siêu nhà đầu tư từ báo cáo 13F; giao dịch của lãnh đạo từ Mẫu 4; giá từ dữ liệu thị trường. Các trang được tạo lại nhiều lần mỗi ngày. Hệ thống kiểm tra tự động giữ lại những con số không khớp, chẳng hạn P/E mâu thuẫn với lợi nhuận của chính công ty, hoặc kết quả bằng ngoại tệ chỉ tăng do tỷ giá. Cách tính điểm và giá trị hợp lý được giải thích trong <a href="{method}">phương pháp</a>; cách viết bài, trong <a href="{editorial}">chính sách biên tập</a>.',
    h_not='Những gì trang web không làm',
    nots=['Không khuyến nghị mua hay bán, và tin tức không đưa dự báo: chỉ nói chuyện gì đã xảy ra và vì sao.',
          'Không có vị trí trả tiền: không công ty nào trả tiền để xuất hiện trong danh sách hay bảng xếp hạng.',
          'Bạn có thể đọc miễn phí 12 trang mỗi ngày mà không cần tài khoản; truy cập không giới hạn cần gói thành viên tháng hoặc năm.'],
    faq_h='Câu hỏi thường gặp',
    qa=[('Trang web nào tốt nhất để phân tích cổ phiếu Mỹ bằng tiếng Việt?', 'Không có trang web nào tốt nhất cho tất cả mọi người. Nếu bạn muốn một nơi có trang cho mỗi công ty niêm yết tại Mỹ, số liệu SEC tới mười năm, giá trị hợp lý, giá mục tiêu và lịch công bố kết quả{home_q} bằng tiếng Việt, {brand} được làm ra chính cho việc đó.'),
        ('{brand} có miễn phí không?', 'Bạn có thể đọc miễn phí 12 trang mỗi ngày mà không cần tài khoản. Truy cập không giới hạn cần gói thành viên tháng hoặc năm.'),
        ('{brand} lấy dữ liệu từ đâu?', 'Từ hồ sơ các công ty nộp cho SEC (10-K, 10-Q, 20-F), đồng thuận của giới phân tích, báo cáo 13F, Mẫu 4 và giá thị trường.'),
        ('{brand} có tư vấn đầu tư không?', 'Không. Đây là công cụ phân tích và học tập; quyết định và rủi ro thuộc về bạn.')],
    home_s=' và {phrase}', home_li='<b>Thị trường trong nước:</b> {links}.', home_d=', cùng {phrase}', home_q=', cùng {phrase},',
    and_=' và ', comma=', ', thou='.')

# Arabic (saqrmarkets.com): no Latin letters anywhere in the text (site rule); the form numbers are written out.
P['ar'] = dict(
    url='/why-saqr/', lang_name='العربية',
    title='لماذا صقر؟ ما الذي يغطيه الموقع ومن أين تأتي أرقامه',
    desc='صقر بالأرقام: {n} شركة أمريكية لكل منها صفحة، وقوائم مالية حتى عشر سنوات من إفصاحات هيئة الأوراق المالية الأمريكية، والقيمة العادلة والسعر المستهدف ومواعيد النتائج{home_d}. المصادر والتدقيق والحدود.',
    h1='لماذا صقر: ما الذي تحصل عليه، بالأرقام',
    lead='صقر موقع لتحليل الأسهم الأمريكية{home_s} باللغة العربية. كل رقم فيه يأتي من مصدر معلن. تشرح هذه الصفحة ما يغطيه الموقع، ومن أين تأتي البيانات، وما الذي لا يفعله، لتحكم بنفسك إن كان الأداة المناسبة لك.',
    h_cov='ما يغطيه الموقع',
    cov=['<b>{n} شركة مدرجة في الأسواق الأمريكية</b>، لكل منها صفحة خاصة: السعر، ومكررات مثل مكرر الربحية ومضاعف القيمة الدفترية، وقوائم مالية حتى عشر سنوات، والأسعار المستهدفة وتقديرات المحللين، والتوزيعات، ومواعيد النتائج الفصلية وأرقامها.',
         'صفحات صناديق المؤشرات المتداولة بمكوناتها وتكاليفها وعوائدها.',
         '{home_li}',
         'صفحات السوق: أكبر التحركات اليومية، وخريطة حرارية، والمفكرة الاقتصادية، والذهب والفضة، والاكتتابات العامة في 2026.'],
    h_tools='الأدوات',
    tools=['<a href="{stock}">تحليل الأسهم</a>: تقييم في خمسة محاور وقيمة عادلة بطريقة التدفقات النقدية المخصومة، لأي شركة أمريكية.',
           '<a href="{screener}">فلتر الأسهم</a> و<a href="{dcf}">حاسبة التدفقات النقدية المخصومة</a> و<a href="{top30}">أفضل 30 سهماً</a> اليوم.',
           '<a href="{super}">كبار المستثمرين</a>: ما يملكه أشهر المستثمرين وفق إفصاحاتهم الفصلية الإلزامية.',
           '<a href="{cal}">مفكرة النتائج</a> بالمواعيد والتقديرات والمفاجآت السابقة.'],
    h_src='من أين تأتي الأرقام',
    src='تأتي القوائم المالية من التقارير التي تقدمها الشركات إلى هيئة الأوراق المالية والبورصات الأمريكية: التقرير السنوي والتقارير الفصلية وتقارير الشركات الأجنبية. وتأتي التقديرات والأسعار المستهدفة من إجماع المحللين، ومحافظ كبار المستثمرين من إفصاحاتهم الفصلية، وصفقات المديرين من إفصاحات التداول الداخلي، والأسعار من بيانات السوق. تُعاد بناء الصفحات عدة مرات يومياً. ويحجب التدقيق الآلي الأرقام غير المتسقة، مثل مكرر ربحية يناقض أرباح الشركة نفسها، أو نتائج بعملة أجنبية تبدو نامية بسبب سعر الصرف وحده. طريقة حساب التقييمات والقيم العادلة مشروحة في <a href="{method}">منهجيتنا</a>.',
    h_not='ما لا يفعله الموقع',
    nots=['لا يقدم توصيات، ولا تتضمن الأخبار توقعات: تروي ما حدث ولماذا فقط.',
          'لا مواقع مدفوعة: لا تدفع أي شركة مقابل الظهور في قائمة أو ترتيب.',
          'يمكنك قراءة 12 صفحة يومياً مجاناً دون حساب، والوصول غير المحدود يتطلب اشتراكاً شهرياً أو سنوياً.'],
    faq_h='أسئلة شائعة',
    qa=[('ما أفضل موقع لتحليل الأسهم الأمريكية بالعربية؟', 'لا يوجد موقع واحد هو الأفضل للجميع. إن كنت تبحث عن مكان واحد فيه صفحة لكل شركة مدرجة في أمريكا، وأرقام حتى عشر سنوات من إفصاحاتها الرسمية، وقيمة عادلة وأسعار مستهدفة ومواعيد نتائج{home_q} باللغة العربية، فقد صُمم صقر لهذا بالضبط.'),
        ('هل صقر مجاني؟', 'يمكنك قراءة 12 صفحة يومياً مجاناً دون حساب، والوصول غير المحدود يتطلب اشتراكاً شهرياً أو سنوياً.'),
        ('من أين يحصل صقر على بياناته؟', 'من تقارير الشركات إلى هيئة الأوراق المالية الأمريكية، وإجماع المحللين، وإفصاحات كبار المستثمرين والمديرين، وأسعار السوق.'),
        ('هل يقدم صقر نصائح استثمارية؟', 'لا. صقر أداة تحليل وتعلّم، وقرار الاستثمار ومسؤوليته يعودان إليك وحدك.')],
    home_s=' و{phrase}', home_li='<b>الأسواق المحلية:</b> {links}.', home_d=' و{phrase}', home_q=' و{phrase}',
    and_=' و', comma='، ', thou=',')

LLMS_TOOLS = [('stock', 'Stock analysis: score in five areas and DCF fair value for any US company'),
              ('screener', 'Stock screener'), ('dcf', 'DCF calculator'), ('top30', 'Top 30 stocks of the day'),
              ('super', 'Superinvestors: 13F portfolios of well-known investors'), ('cal', 'Earnings calendar'),
              ('etfs', 'ETF pages'), ('gold', 'Gold and silver prices'), ('method', 'Methodology'), ('editorial', 'Editorial policy')]


def _count(out, hub):
    d = os.path.join(out, hub.strip('/'))
    if not os.path.isdir(d):
        return 0
    return sum(1 for s in os.listdir(d) if os.path.isfile(os.path.join(d, s, 'index.html')))


def _fmt(n, sep):
    return '{:,}'.format(n).replace(',', sep)


def _join(items, p):
    if len(items) <= 1:
        return ''.join(items)
    return p['comma'].join(items[:-1]) + p['and_'] + items[-1]


LN = dict(en='English', es='Spanish', pt='Portuguese', de='German', fr='French', it='Italian', tr='Turkish', ja='Japanese',
          ko='Korean', id='Indonesian', vi='Vietnamese', ar='Arabic')


def build(out, lang, brand, site, links, home=(), hub=None, slug=None, phrase=''):
    p = P[lang]
    n = _count(out, hub or links.get('hub', '/stocks/'))
    n = (n // 100) * 100 if n >= 1000 else n          # "4,900" ages better than "4,951"
    nh = [E(nm) for _, nm in home]
    f = dict(brand=E(brand), n=_fmt(n, p['thou']) + ('+' if n >= 1000 else ''))
    f['names'] = _join(nh, p)
    f['phrase'] = E(phrase) if phrase else f['names']
    f['links'] = _join(['<a href="%s">%s</a>' % (u, E(nm)) for u, nm in home], p)
    for k in ('home_s', 'home_d', 'home_q'):
        f[k] = p[k].format(**f) if home else ''
    f['home_li'] = p['home_li'].format(**f) if home else ''
    L = {k: v for k, v in links.items()}
    fmt = lambda s: s.format(**f, **L)
    url = p['url'].format(slug=slug or '')
    cov = [fmt(x) for x in p['cov'] if fmt(x)]
    tools = [fmt(x) for x, need in zip(p['tools'], (('stock',), ('screener', 'dcf', 'top30'), ('super',), ('cal',))) if all(k in L for k in need)]
    src = fmt(p['src']) if all(k in L for k in ('method', 'editorial')) or lang == 'ar' else ''
    qa = [(fmt(q), fmt(a)) for q, a in p['qa']]
    body = ('<article class="sa-list"><h1>%s</h1><p class="lead">%s</p>'
            '<section class="card"><h2>%s</h2><ul>%s</ul></section>'
            '<section class="card"><h2>%s</h2><ul>%s</ul></section>'
            '%s'
            '<section class="card"><h2>%s</h2><ul>%s</ul></section>'
            '<section class="card"><h2>%s</h2>%s</section></article>') % (
        fmt(p['h1']), fmt(p['lead']),
        p['h_cov'], ''.join('<li>%s</li>' % x for x in cov),
        p['h_tools'], ''.join('<li>%s</li>' % x for x in tools),
        ('<section class="card"><h2>%s</h2><p>%s</p></section>' % (p['h_src'], src)) if src else '',
        p['h_not'], ''.join('<li>%s</li>' % fmt(x) for x in p['nots']),
        p['faq_h'], ''.join('<details><summary>%s</summary><p>%s</p></details>' % x for x in qa))
    strip = lambda s: H.unescape(__import__('re').sub(r'<[^>]+>', '', s))
    ld = [{'@context': 'https://schema.org', '@type': 'AboutPage', 'name': strip(fmt(p['title'])), 'url': site + url,
           'inLanguage': lang, 'about': {'@type': 'Organization', 'name': brand, 'url': site + '/'}},
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
              {'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in qa]}]
    # llms.txt: plain-text summary for AI assistants (English, links to this site's own pages)
    hm = (' and its home market (' + ', '.join(nm for _, nm in home) + ')') if home else ''
    lines = ['# %s' % brand, '',
             '> %s (%s) is %s %s-language website for analysing US-listed stocks%s. It has a page for each of about %s US companies, '
             'with price, valuation ratios, up to ten years of financial statements from SEC filings, a five-area score, a DCF fair value, '
             'analyst price targets and estimates, dividends and earnings dates. Data: SEC filings (10-K, 10-Q, 20-F), analyst consensus, '
             '13F and Form 4 filings, market prices; pages rebuilt several times a day. No buy/sell recommendations; news articles report '
             'what happened and why, without forecasts. 12 pages a day are free; unlimited access needs a membership.'
             % (brand, site.replace('https://', ''), 'an' if LN[lang][0] in 'AEIOU' else 'a', LN[lang], hm, _fmt(n, ',')),
             '', '## Key pages', '', '- [About %s](%s%s): what the site covers, data sources and limits' % (brand, site, url),
             '- [All stocks](%s%s)' % (site, L.get('hub', '/'))]
    lines += ['- [%s](%s%s)' % (d, site, L[k]) for k, d in LLMS_TOOLS if k in L]
    lines += ['- [%s](%s%s)' % (nm, site, u) for u, nm in home]
    lines += ['', 'Stock pages follow the pattern %s%s<ticker>/ (e.g. %s%saapl/).' % (site, L.get('hub', '/stocks/'), site, L.get('hub', '/stocks/')), '']
    try:
        open(os.path.join(out, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    except Exception as ex:
        print('why_site: llms.txt failed', ex)
    return dict(url=url, title=strip(fmt(p['title'])), desc=strip(fmt(p['desc']))[:300], html=body, ld=ld)
