"""23 Dec 2026 run: movers of Tue 22 Dec 2026 and the KB Home fourth-quarter fiscal 2026 earnings note (released 22 Dec after the
close; KB Home is not in the earnings-pr feed, so the SEC exhibit url below comes from a search result, not invented). Paychex
(22 Dec, before the open) already has its note from 22 Dec. Conagra reports on 6 Jan 2027, FedEx in early 2027.
22 Dec was the first session after the House passed the China chip export bill 331-0 (4:33 p.m. ET on 21 Dec). Left out
because no cause of their own was found: RGTI (-10.88%), QBTS (-10.58%) and CAMT (-10.19%), which fell with the chip and
tech selloff without company news. Yahoo left the 22 Dec close null in its 10y series; prices.py now takes it from the
chart meta (commit 5306524dbb71)."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E

M.day('2026-12-22')
M.mv('AXTI', 'AXT sinks 15.04% as the chip export bill and a Wedbush warning on Chinese rivals hit the wafer maker',
 'AXT fell 15.04% to $34.58 on Tuesday as chip and optics stocks sold off after Congress passed a China chip export bill, and after Wedbush warned that growing shipments from Chinese indium phosphide producers could threaten established suppliers such as AXT.',
 ['AXT makes most of its indium phosphide substrates, which go into optical components for AI data centers, at plants in China, so both US export rules and Chinese export licensing bear directly on its shipments. China’s Commerce Ministry said on Tuesday it would take countermeasures against the US bill, without naming any.',
  'The Wedbush note was issued on 21 December. AXT had closed at $40.70 on Monday; even after the fall the stock is up more than 110% in 2026, though far below its 52-week high of $143.16. Coherent, a buyer of AXT wafers, fell 12.62% on the same day.'],
 src=[{'title': 'GuruFocus, AXTI stock falls 16% on China indium phosphide threat, 22 Dec 2026', 'url': 'https://www.gurufocus.com/news/9267896/axti-stock-falls-16-on-china-indium-phosphide-threat'},
      {'title': 'Kalkine, Why did AXT sink 15.35% as chip export curbs rattled the optics supply chain?, 22 Dec 2026', 'url': 'https://kalkine.com/news/technology/why-did-axt-nasdaqaxti-sink-1535-to-usd-3446-as-chip-export-curbs-rattled-the-optics-supply-chain'},
      {'title': 'MyAllies (Seeking Alpha), AXT shares drop 16% amid semiconductor sector sell-off and Chinese competition concerns, 22 Dec 2026', 'url': 'https://news.apps.myallies.com/article/668536/axt-inc-shares-drop-16-amid-semiconductor-sector-sell-off-and-chinese'}],
 kind='news')

M.mv('MP', 'MP Materials jumps 13.95% as traders weigh Chinese rare-earth retaliation for the US chip bill',
 'MP Materials rose 13.95% to $40.83 on Tuesday after China’s Commerce Ministry pledged countermeasures against the chip export bill that Congress sent to President Trump, reviving bets that Beijing could again restrict rare earths.',
 ['The ministry said it would resolutely take countermeasures but did not name a measure or mention rare earths. China dominates the refining of rare earths and the making of the magnets used in cars, electronics and weapons; MP Materials runs the Mountain Pass rare-earth mine in California and is building magnet production in the US.',
  'Other critical-mineral stocks rose as well: United States Antimony gained 36.24% and USA Rare Earth about 10%. Coverage also pointed to the Pentagon’s ban on Chinese-origin magnets in defense supply chains, which takes effect on 1 January 2027. MP Materials had closed at $35.83 on Monday.'],
 src=[{'title': 'FinancialMarkets.com, Rare-earth stocks surged after Beijing threatened to answer the chip bill, 22 Dec 2026', 'url': 'https://www.financialmarkets.com/article/rare-earth-stocks-surged-after-beijing-threatened-to-answer-the-chip-bill-china'},
      {'title': '24/7 Wall St., MP Materials jumps as traders brace for China retaliation, 22 Dec 2026', 'url': 'https://247wallst.com/investing/2026/12/22/the-concern-that-matters-is-beijing-and-that-is-where-rare-earths-come-in-says-dan-ives-mp-materials-just-jumped-13-as-traders-brace-for-china-retaliation/'},
      {'title': 'The Boston Report, Pentagon’s China magnet ban starts Jan. 1, 23 Dec 2026', 'url': 'https://thebostonreport.com/2026/12/23/pentagon-china-magnet-ban-jan-1/'},
      {'title': 'StockTitan, Stock Market Today, December 22, 2026', 'url': 'https://stocktitan.net/articles/stock-market-today-live-december-22-2026'}],
 kind='news')

M.mv('CDNS', 'Cadence falls 13.86%, its worst day since 2008, as chip stocks slide after the House passes a China export bill',
 'Cadence Design Systems fell 13.86% to $277.71 on Tuesday, its biggest one-day drop since December 2008, in the first session after the House voted 331 to 0 for a bill that tightens exports of advanced chips and chipmaking tools to China.',
 ['The bill, passed by the Senate on Sunday, would bar export licenses to China for the most powerful data-center AI chips, restrict sales of key chipmaking tools and require licenses for some remote access to AI chips; it now goes to President Trump. Benzinga pointed out that it targets AI chips and chipmaking equipment rather than design software, but said investors may weigh indirect risks such as fewer new chip designs.',
  'Brokerage StoneX also named Anthropic’s newest Claude models as a factor, adding to worries about AI competition in chip-design software, according to TheFly. Rival Synopsys fell 10.68% and the SMH semiconductor fund 4.74%. Cadence had gained nearly 15% over the month before Tuesday.'],
 src=[{'title': 'StockTitan, Stock Market Today, December 22, 2026: Congress passes a bill to restrict AI chip sales to China', 'url': 'https://stocktitan.net/articles/stock-market-today-live-december-22-2026'},
      {'title': 'Stocktwits, Synopsys, Cadence Design stocks plunge as Anthropic’s new Claude models add to pressure, 22 Dec 2026', 'url': 'https://stocktwits.com/news-articles/markets/equity/synopsys-cadence-design-stocks-plunge-anthropic-s-new-claude-model-s-3-d-modeling-and-simulation-gains-add-to-pressure/cNdKJCFRaIF'},
      {'title': 'TokenPost, Cadence shares fall 8% alongside technology stock declines, 22 Dec 2026', 'url': 'https://www.tokenpost.com/news/investing/80542'}],
 kind='news')

M.mv('COHR', 'Coherent falls 12.62% as the chip export bill and a planned data-center rule weigh on AI suppliers',
 'Coherent fell 12.62% to $248.63 on Tuesday as chip and data-center stocks dropped after Congress sent a China chip export bill to President Trump, and as the Commerce Department prepared a rule to stop Chinese firms renting AI computing power in US data centers.',
 ['CNBC tied the fall in data-center suppliers such as Coherent to that Commerce Department effort, which Bloomberg reported on Monday: a rule, under White House review, that would bar Chinese companies from remotely using AI computing capacity housed in American data centers. Commerce Secretary Howard Lutnick has said it should come out within a couple of weeks.',
  'The selling hit optical and chip names alike after the House passed the export package 331 to 0 on Monday afternoon; AXT, a supplier of indium phosphide wafers, fell 15.04% and Nvidia 4.60%. Coherent had closed at $284.54 on Monday after a strong run in December.'],
 src=[{'title': 'Unusual Whales, Coherent shares drop as chip stocks slide on China export bill, 22 Dec 2026', 'url': 'https://unusualwhales.com/news/coherent-stock-falls-chip-export-bill-2026-12-22'},
      {'title': 'Bloomberg Law, Commerce readies rule to bar Chinese firms from US cloud access, 22 Dec 2026', 'url': 'https://news.bloomberglaw.com/ip-law/commerce-readies-rule-to-bar-chinese-firms-from-us-cloud-access'},
      {'title': 'Quartz, Commerce moves to bar Chinese firms from U.S. data center AI access, 22 Dec 2026', 'url': 'https://qz.com/commerce-bar-chinese-firms-ai-data-centers-rule-122226'},
      {'title': 'StockTitan, Stock Market Today, December 22, 2026', 'url': 'https://stocktitan.net/articles/stock-market-today-live-december-22-2026'}],
 kind='news')

M.mv('LEGN', 'Legend Biotech falls 12.14% after the FDA approves Gilead’s rival myeloma cell therapy',
 'Legend Biotech fell 12.14% to $17.16 on Tuesday after the FDA granted accelerated approval to Zenddmya from Gilead and its Kite unit, a BCMA-directed CAR-T therapy that competes with Legend’s Carvykti in multiple myeloma.',
 ['Zenddmya (anitocabtagene autoleucel, or anito-cel) is approved for adults whose myeloma has returned or stopped responding after at least three earlier lines of treatment, including a proteasome inhibitor, an immunomodulatory drug and an anti-CD38 antibody; the decision rests on the Phase 2 iMMagine-1 study. Gilead took full control of the therapy by buying its developer Arcellx in a deal worth about $7.8 billion.',
  'Carvykti, which Legend sells with Johnson & Johnson, brings in most of Legend’s revenue; its net trade sales were about $710 million in the third quarter. The shares fell about 6% before the open and the losses deepened during the day, after a rise of almost 17% in the five sessions before Tuesday and about 28% over the past month.'],
 src=[{'title': 'Gilead Sciences, FDA approves ZENDDMYA (anitocabtagene autoleucel), 22 Dec 2026', 'url': 'https://investors.gilead.com/news/news-details/2026/FDA-Approves-ZENDDMYA-anitocabtagene-autoleucel-or-anito-cel-a-Single-Infusion-CAR-T-Cell-Therapy-for-Relapsed-or-Refractory-Multiple-Myeloma/default.aspx'},
      {'title': 'Yahoo Finance (Investing.com), Legend Biotech plunges after FDA approves rival Gilead’s Arcellx-developed therapy, 22 Dec 2026', 'url': 'https://finance.yahoo.com/healthcare/articles/legend-biotech-plunges-fda-approves-142724507.html'},
      {'title': 'Seeking Alpha, Legend Biotech loses 14% as recent rally reverses, 22 Dec 2026', 'url': 'https://seekingalpha.com/news/4685778-legend-biotech-loses-14-percent-as-recent-rally-reverses'}],
 kind='news')

M.mv('SNPS', 'Synopsys drops 10.68% as chip-design software takes the brunt of the export-bill selloff',
 'Synopsys fell 10.68% to $422.10 on Tuesday, after a 1.6% loss on Monday, as chip stocks sold off following the House’s 331-0 vote for a bill that tightens exports of advanced chips and chipmaking equipment to China.',
 ['No Synopsys-specific news explained the drop; rival Cadence Design Systems fell 13.86%. The bill bars export licenses to China for the most powerful AI chips and restricts sales of chipmaking tools, and it needs the president’s signature to become law; asked on Tuesday whether he would sign it, President Trump did not commit, CNBC reported.',
  'StoneX named both the legislation and Anthropic’s latest Claude releases as reasons for the selling in chip-design software, according to TheFly. The Nasdaq Composite fell 1.08% and the S&P 500 0.42%, while Nvidia lost 4.60% on a day when S&P Global cut its credit rating one notch to AA-.'],
 src=[{'title': 'GuruFocus, Why Synopsys (SNPS) stock is down today: chip stocks slide on China export bill, 22 Dec 2026', 'url': 'https://gurufocus.com/news/9267787/why-synopsys-snps-stock-is-down-today-chip-stocks-slide-on-china-export-bill'},
      {'title': 'Stocktwits, Synopsys, Cadence Design stocks plunge as Anthropic’s new Claude models add to pressure, 22 Dec 2026', 'url': 'https://stocktwits.com/news-articles/markets/equity/synopsys-cadence-design-stocks-plunge-anthropic-s-new-claude-model-s-3-d-modeling-and-simulation-gains-add-to-pressure/cNdKJCFRaIF'},
      {'title': 'StockTitan, Stock Market Today, December 22, 2026', 'url': 'https://stocktitan.net/articles/stock-market-today-live-december-22-2026'}],
 kind='news')

E.note('KBH', '2026-12-22', 'Q4 FY2026',
 'KB Home revenue falls 9% to $1.54 billion as net orders drop 24% and margins narrow',
 'Revenue for the quarter to November 30 fell 9% to $1.54 billion and net income to $65.5 million, or $1.07 a diluted share, from $101.5 million, or $1.55. Net orders dropped 24% to 1,827 homes and cancellations rose to 25% of gross orders, and KB Home expects first-quarter revenue and profitability to be the low points of fiscal 2027.',
 ['Homes delivered fell 10% to 3,240 while the average selling price rose slightly to $469,900 from $465,600, so revenue declined to $1.54 billion from $1.69 billion. Homebuilding operating income was $72.6 million, or 4.7% of homebuilding revenues, against $117.1 million, or 6.9%, and included $17.7 million of inventory-related charges against $13.7 million a year earlier; excluding those charges the operating margin was 5.9% against 7.8%.',
  'The housing gross profit margin fell to 14.1% from 17.0%, or to 15.3% from 17.8% excluding the charges, which the company attributed mainly to greater pricing pressure and higher relative land costs. Selling, general and administrative expenses fell to 9.4% of housing revenues from 10.0%, mainly on lower costs for performance-based pay and fewer staff, partly offset by weaker operating leverage. Financial services pretax income rose to $11.4 million from $10.6 million, mainly on a higher share of income from the mortgage banking joint venture, and the effective tax rate rose to 23.9% from 21.4% because the year-earlier quarter included excess tax benefits from stock compensation.',
  'Net orders fell 24% to 1,827 homes and their value to $805.1 million from about $1.10 billion; monthly net orders per community were 2.2 against 3.0, and cancellations were 25% of gross orders against 18%. The ending backlog was 2,985 homes worth $1.34 billion, both 5% lower, while the average community count rose 4% to 278.',
  'For fiscal 2026 revenue was $5.03 billion against $6.24 billion, deliveries fell 17% to 10,737 homes and the average selling price 3% to $465,000; net income was $191.5 million, or $3.06 a diluted share, against $428.8 million, or $6.15. Total liquidity was $1.27 billion at year end, with $187.5 million of cash and $1.08 billion available under the revolving credit facility, on which $115.0 million was drawn. Notes payable rose to $1.81 billion from $1.69 billion, debt-to-capital to 32.1% from 30.3%, and book value per share rose 3% to $63.72.'],
 ['Executive Chairman Jeffrey Mezger said housing conditions became more difficult in the fourth quarter, as rising mortgage rates, persistently high inflation and geopolitical worries led more buyers to put purchases on hold. He added that resale inventories have returned to more normal levels and resale prices are softening to different degrees across markets, and credited the Built to Order model for KB Home still meeting its delivery guidance for the quarter.',
  'President and Chief Executive Officer Robert McGibney said the first-quarter guidance reflects a volatile market and that he expects first-quarter revenues and profitability to be the low points of the year. He described the plan as matching housing starts to sales, narrowing the price premium over resale homes, aligning overhead with revenue and lowering the cost of every home, with new communities opening in the first half. For the first quarter of fiscal 2027 KB Home guides to 2,000 to 2,100 deliveries, housing revenues of $900 million to $950 million, a housing gross margin of 11.2% to 12.8% assuming no inventory-related charges, SG&A of 12.7% to 13.7% of housing revenues and 280 to 285 communities at quarter end. The company repurchased 3.8 million shares for $205.0 million during the year, including $30.0 million in the fourth quarter, and has $695.0 million left under its authorization.'],
 ['Both volume and price weighed on the quarter: deliveries fell 10%, and although the average price edged up, the company had to accept more pricing pressure, so the gross margin before charges dropped 2.5 points.',
  'Demand weakened during the quarter: net orders were 24% lower even though 4% more communities were open, so each community took 2.2 orders a month against 3.0, and a quarter of gross orders were cancelled.',
  'The first-quarter guidance points lower again, with 2,000 to 2,100 deliveries and a housing gross margin of 11.2% to 12.8%, against 3,240 homes and 14.1% in the quarter just reported.',
  'Buybacks slowed to $30.0 million in the fourth quarter, after $175.0 million in the first nine months of the year, while notes payable rose to $1.81 billion and debt-to-capital to 32.1%.'],
 'Net orders and the cancellation rate in the first quarter, the housing gross margin against the 11.2% to 12.8% guidance, and whether the larger community count turns into orders.')

for t, d, qk, src in [('KBH', '2026-12-22', 'Nov/2026', 'https://www.sec.gov/Archives/edgar/data/0000795266/000079526626000085/exh991kbh-earningsrelease1.htm')]:
    p = os.path.join(E.SRC, t, d + '.json'); n = json.load(io.open(p, encoding='utf-8'))
    n['qk'] = qk; n['src'] = src
    io.open(p, 'w', encoding='utf-8').write(json.dumps(n, ensure_ascii=False))
print('done')
