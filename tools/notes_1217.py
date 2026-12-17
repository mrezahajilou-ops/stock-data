"""17 Dec 2026 run: movers of Wed 16 Dec 2026 (Xenon on its Phase 3 depression data, Oruka on the day of its upsized share sale),
the GRAIL move of Tue 15 Dec 2026 (skipped on 16 Dec as unconfirmed; now confirmed: the FDA approval release came at about 11:22 a.m. ET,
during the session, together with a price cut and a lower 2026 revenue-growth outlook), and the Lennar fiscal Q4 2026 earnings note
(released 16 Dec; Lennar is not in the earnings-pr feed, so the SEC exhibit url below comes from a search result, not invented).
Not checked as movers: GRAL and HEI have no 16 Dec close in the price data, and movers.py lists only XENE and ORKA for 16 Dec."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E

M.day('2026-12-15')
M.mv('GRAL', 'GRAIL falls 11.2% as the FDA approval of Galleri comes with a price cut and a lower growth outlook',
 'GRAIL fell 11.2% to $87.00 on Tuesday after announcing during the session that the FDA had approved its Galleri multi-cancer blood test, while also cutting the test’s self-pay price to $799 from $949 and lowering its 2026 revenue-growth outlook.',
 ['The FDA approved Galleri as the first and only approved multi-cancer detection test, for screening adults aged 50 and older who are not being evaluated for suspected cancer. In the same release, published at about 11:22 a.m. ET, GRAIL cut the self-pay price on Galleri.com by 16% to $799, effective immediately, and said it now expects 2026 screening revenue to grow at least 15% from 2025, reflecting the price reductions. On its November call the company had guided to Galleri revenue growth of 17% to 21%.',
  'GRAIL also said it expects to sell at least 239,000 tests in 2026, at least 28.5% more than in 2025, and kept its forecast of cash burn of no more than $300 million for the year. The shares were down about 4% in early afternoon and about 9% by 3 p.m. ET, and closed at $87.00 against $97.96 on Monday. Galleri is the company’s main product.'],
 src=[{'title': 'GRAIL, FDA approves GRAIL’s Galleri as the first and only approved multi-cancer detection test, 15 Dec 2026', 'url': 'https://grail.com/press-releases/fda-approves-grails-galleri-as-the-first-and-only-approved-multi-cancer-detection-test/'},
      {'title': 'Stock Analysis, FDA approves Grail’s Galleri as first multi-cancer blood test as company cuts price and growth outlook, 15 Dec 2026', 'url': 'https://stockanalysis.com/news/fda-approves-grail-galleri-cancer-blood-test/'}],
 kind='news')

M.day('2026-12-16')
M.mv('XENE', 'Xenon Pharmaceuticals jumps 24.9% after its depression drug meets the main goal of a Phase 3 trial',
 'Xenon Pharmaceuticals rose 24.9% to $52.86 on Wednesday after reporting before the open that its pill azetukalner met the primary goal of the Phase 3 X-NOVA2 trial in major depressive disorder, cutting depression scores by 3.94 points more than placebo at week six.',
 ['In X-NOVA2, 357 adults with major depressive disorder were randomly assigned to 20 mg of azetukalner once a day or to placebo. After six weeks, scores on the 17-item Hamilton Depression Rating Scale had fallen by 12.28 points on the drug against 8.33 on placebo, a difference of 3.94 points (p=0.00000052). The drug was also ahead at the first week, by 3.22 points, and on measures of anhedonia and overall illness severity. An earlier Phase 2 study, X-NOVA, had missed statistical significance on its main depression scale.',
  'Dizziness was reported by 24.9% of patients on azetukalner against 4.0% on placebo, and 19.8% stopped treatment because of side effects against 1.7%; no serious side effects were judged to be related to the drug. Xenon plans to meet the FDA in the first quarter of 2027 to agree next steps in depression, while azetukalner is already under FDA review for focal seizures. The results came out at 7 a.m. ET, and the shares had closed at $42.33 on Tuesday.'],
 src=[{'title': 'Xenon Pharmaceuticals, positive topline data from Phase 3 X-NOVA2 trial of azetukalner in major depressive disorder (GlobeNewswire), 16 Dec 2026', 'url': 'https://www.globenewswire.com/news-release/2026/12/16/3422469/33485/en/xenon-announces-positive-topline-data-from-phase-3-x-nova2-trial-of-azetukalner-in-major-depressive-disorder.html'},
      {'title': 'Unusual Whales, Xenon Pharmaceuticals jumps 20.5% premarket after positive depression trial data, 16 Dec 2026', 'url': 'https://unusualwhales.com/news/xenon-pharmaceuticals-stock-azetukalner-depression-trial-data-2026-12-16'}],
 kind='news')

M.mv('ORKA', 'Oruka Therapeutics climbs 15.6% as it prices an upsized $800 million share sale after strong psoriasis data',
 'Oruka Therapeutics rose 15.6% to $121.75 on Wednesday, the day it priced an upsized share sale of 8 million shares at $100 each, raising $800 million before costs against the $500 million first planned, two days after one-year data for its psoriasis antibody ORKA-001.',
 ['Oruka said the offering was increased to $800 million from an earlier target of $500 million, with underwriters holding a 30-day option to buy another 1.2 million shares at the same price, which would take gross proceeds to about $920 million. The deal is expected to close on or around 17 December. Reports on the day by Benzinga and Insider Monkey linked the rise in the shares to the upsized sale; the stock touched $123.79 during the session.',
  'The raise followed Monday’s 52-week results from the Phase 2a EVERLAST-A trial, in which 89% of patients whose skin had fully cleared stayed clear for a year without further doses, a sign that ORKA-001 might be given once a year. Oruka has moved the start of Phase 3 trials forward to the first quarter of 2027. The shares had risen 16.3% on Monday and slipped 3.7% to $105.29 on Tuesday before Wednesday’s gain.'],
 src=[{'title': 'Benzinga, Oruka Therapeutics stock surges: what’s going on?, 16 Dec 2026', 'url': 'https://www.benzinga.com/trading-ideas/movers/26/12/64219825/oruka-therapeutics-stock-surges-whats-going-on'},
      {'title': 'Insider Monkey, Oruka Therapeutics (ORKA) soars to new high after this multi-million-dollar move, 16 Dec 2026', 'url': 'https://www.insidermonkey.com/news/oruka-therapeutics-orka-soars-to-new-high-after-this-multi-million-dollar-move-1879191/'}],
 kind='news')

E.note('LEN', '2026-12-16', 'Q4 FY2026',
 'Lennar’s quarterly profit falls to $14 million as deliveries drop 16% and the home-sales margin shrinks to 12.2%',
 'Lennar’s net earnings fell to $14 million, or $0.06 a share, in the fiscal fourth quarter to November 30, from $490 million a year earlier; excluding inventory impairments and losses on technology investments, EPS was $0.79. Deliveries fell 16% and new orders 20%, the home-sales gross margin was 12.2%, and Lennar expects about 11% in the first quarter of fiscal 2027.',
 ['Total revenues fell to $7.6 billion from $9.4 billion. Revenues from home sales dropped 17% to $7.34 billion as deliveries fell 16% to 19,448 homes and the average sales price slipped to $378,000 from $386,000. New orders fell 20% to 15,954 homes, worth $5.78 billion at an average of $362,000. Net earnings were $14 million, or $0.06 a diluted share, against $490 million, or $1.93; excluding $163 million of inventory impairments and $66 million of mark-to-market losses on technology investments, EPS was $0.79 against $2.03.',
  'The gross margin on home sales fell to 12.2%, or 14.4% before impairments, from 17.0%, and selling, general and administrative costs rose to 10.1% of home-sales revenue from 7.9%. Financial Services earned $66 million against $134 million, Multifamily lost $6 million against a $44 million loss, and the Lennar Other segment lost $85 million against earnings of $61 million.',
  'For fiscal 2026, net earnings were $832 million, or $3.44 a share, and $4.53 excluding adjustments, against $8.06 on the same basis a year earlier. Revenues fell to $30.3 billion from $34.2 billion, new orders 8% to 77,097 homes and deliveries 6% to 77,670. Lennar bought back 10 million shares for $940 million and paid $484 million of dividends. Homebuilding cash ended the year at $1.29 billion, down from $3.44 billion, and homebuilding debt was 16.6% of total capital, with nothing drawn on the $3.795 billion revolving credit facility.'],
 ['Stuart Miller, now executive chairman, chief executive and president, said the fourth-quarter results reflect a market that continued to deteriorate materially, and that in a housing market that weakened throughout the year Lennar stayed with its strategy of steady production. He said incentives were held below the previous year’s level, at 12.9% of revenues.',
  'For the first quarter of fiscal 2027 Lennar expects about 16,000 new orders, about 15,500 deliveries at an average price of about $350,000, a home-sales gross margin of about 11%, SG&A of about 11% of home-sales revenue and Financial Services earnings of about $70 million. For the full year it expects about 70,000 deliveries, its only full-year figure.'],
 ['The quarter shows the cost of Lennar’s choice to keep building and selling through a weak market: deliveries held near 19,500 homes, but the average price fell and incentives stayed high, so the home-sales margin dropped almost five percentage points from a year earlier, and impairments took it lower still.',
  'The guidance points to further pressure before any recovery. A first-quarter margin of about 11% and an average price of about $350,000 are both below the fourth quarter, and about 70,000 deliveries in fiscal 2027 would be roughly 10% fewer than the 77,670 of fiscal 2026.',
  'The balance sheet absorbed a year of buybacks and dividends worth $1.4 billion on falling earnings: homebuilding cash dropped by about $2.15 billion, and Lennar issued $600 million of new notes in October, although debt to capital stayed at 16.6% and the revolving facility is undrawn. The results were released on 16 December, and the conference call is at 11 a.m. ET on 17 December.'],
 'The first-quarter gross margin against the guided 11%, the level of incentives, and whether new orders stabilise near 16,000.')

for t, d, qk, src in [('LEN', '2026-12-16', 'Nov/2026', 'https://www.sec.gov/Archives/edgar/data/0000920760/000162828026079770/ex991-20261130x8kq4.htm')]:
    p = os.path.join(E.SRC, t, d + '.json'); n = json.load(io.open(p, encoding='utf-8'))
    n['qk'] = qk; n['src'] = src
    io.open(p, 'w', encoding='utf-8').write(json.dumps(n, ensure_ascii=False))
print('done')
