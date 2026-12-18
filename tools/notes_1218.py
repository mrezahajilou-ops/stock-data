"""18 Dec 2026 run: movers of Thu 17 Dec 2026 and the Micron fiscal Q1 2027 earnings note (released 17 Dec after the close;
Micron is not in the earnings-pr feed, so the SEC exhibit url below comes from a search result, not invented)."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E

M.day('2026-12-17')
M.mv('NVDA', 'Nvidia jumps 11.75% after a report that Anthropic is seeking about $17 billion of loans to buy its chips',
 'Nvidia rose 11.75% to $137.77 on Thursday, leading a second day of gains in chip stocks, after Bloomberg reported late on Wednesday that Anthropic is in talks with lenders to raise about $17 billion to buy Nvidia chips.',
 ['According to the Bloomberg report of 16 December, which cited people familiar with the matter, Goldman Sachs, Apollo and Blackstone are discussing the financing, and it would be the first deal under the $500 billion partnership framework Nvidia announced earlier in 2026. The people said the talks are continuing and that the size and structure could still change, so the figure is not a settled commitment.',
  'Other chip stocks rose with Nvidia: AMD gained 11.60% and Arm 12.77%, and the Nasdaq Composite closed 4.14% higher, its best day since 23 November according to Bloomberg. Commerce Secretary Howard Lutnick also testified before the Senate on chips that reached China on the same day. Nvidia had closed at $123.28 on Wednesday.'],
 src=[{'title': 'Let’s Data Science, Anthropic reportedly in talks for $17B Nvidia chip debt, Bloomberg says, 16 Dec 2026', 'url': 'https://letsdatascience.com/news/anthropic-reportedly-in-talks-for-17b-nvidia-chip-debt-bloom-0bc44f4d'},
      {'title': 'JBizNews, Dow jumps 1,057 points as Nasdaq surges on chip rally, 17 Dec 2026', 'url': 'https://jbiznews.com/dow-jumps-1057-points-as-nasdaq-surges-on-chip-rally/'}],
 kind='news')

M.mv('KMX', 'CarMax climbs 13.9% after third-quarter profit beats forecasts and used-car sales rise 14%',
 'CarMax rose 13.9% to $56.29 on Thursday after reporting before the open adjusted earnings of $0.76 a share for its fiscal third quarter, against analyst estimates of about $0.40 to $0.42, as retail used-vehicle sales rose 14.4%.',
 ['Revenue rose 15.3% from a year earlier to $6.68 billion, retail used units rose 14.4% to 193,935 and comparable-store used unit sales grew 13.5%, which the company put down mainly to more competitive pricing and more vehicles available to sell. Net earnings rose to $82.4 million, or $0.58 a diluted share, from $62.2 million, or $0.43; CarMax Auto Finance income fell 17.7% to $143.8 million.',
  'CarMax also resumed share repurchases, buying 1.0 million shares for $53.7 million, with about $1.25 billion left under its authorization at 30 November. The shares were up 7.5% before the open, rose more than 16% at one point during the session and closed at $56.29 against $49.42 on Wednesday.'],
 src=[{'title': 'Investing.com, CarMax stock surges 6% on strong Q3 earnings beat, 17 Dec 2026', 'url': 'https://www.investing.com/news/earnings/carmax-stock-surges-6-on-strong-q3-earnings-beat-93CH-5092087'},
      {'title': '24/7 Wall St., CarMax surged 14% after an earnings beat, 17 Dec 2026', 'url': 'https://247wallst.com/investing/etf/2026/12/17/carmax-surged-14-after-an-earnings-beat-the-stock-makes-up-about-1-of-the-spdr-sp-retail-etf/'},
      {'title': 'MLQ.ai, CarMax jumps 6% as used-car sales rise 14% and Q3 profit tops forecasts, 17 Dec 2026', 'url': 'https://mlq.ai/news/carmax-jumps-6-as-used-car-sales-rise-14-and-q3-profit-tops-forecasts/'}],
 kind='news')


E.note('MU', '2026-12-17', 'Q1 FY2027',
 'Micron posts record revenue of $63.61 billion and guides to about $68 billion for the next quarter',
 'Micron’s revenue rose to a record $63.61 billion in the fiscal first quarter to December 3, from $54.23 billion in the previous quarter and $13.64 billion a year earlier. GAAP EPS was $41.19 and non-GAAP EPS $39.93, both above the top of the company’s own guidance, and Micron expects about $68 billion of revenue and $43.50 of non-GAAP EPS in the second quarter.',
 ['Revenue reached $63.61 billion, 17% more than the $54.23 billion of the fourth quarter of fiscal 2026 and almost five times the $13.64 billion of a year earlier. GAAP net income was $47.21 billion, or $41.19 a diluted share, against $5.24 billion, or $4.60, a year earlier; non-GAAP net income was $45.90 billion, or $39.93 a share, against $4.77. The non-GAAP gross margin was 87.0%, unchanged from the previous quarter and up from 56.8%, and the non-GAAP operating margin rose to 83.6% from 82.3% in the previous quarter.',
  'All four business units grew from the previous quarter. Cloud Memory revenue was $20.91 billion with an operating margin of 78%, Core Data Center $20.89 billion at 86%, Mobile and Client $13.49 billion at 89%, and Automotive and Embedded $8.32 billion at 83%. A year earlier the four units together brought in $13.64 billion, with operating margins between 36% and 55%.',
  'Operating cash flow was $48.25 billion and net capital spending $11.73 billion, leaving adjusted free cash flow of $36.52 billion. Cash, marketable investments and restricted cash reached $119.15 billion. Micron declared a quarterly dividend of $0.15 a share and added $36 billion to its share repurchase authorization; it made no repurchases under the program in the quarter.'],
 ['Sanjay Mehrotra, chairman and chief executive, said revenue and EPS both exceeded the high end of the guidance ranges and that Micron expects another record quarter in fiscal Q2. He pointed to manufacturing expansion in Idaho, Virginia and New York, including a new advanced packaging facility in Marcy.',
  'For the second quarter of fiscal 2027 Micron guides revenue to $68.0 billion, plus or minus $1.5 billion, a gross margin of about 87%, non-GAAP operating expenses of about $2.39 billion and non-GAAP EPS of $43.50, plus or minus $1.00; on a GAAP basis it expects EPS of $43.15, plus or minus $1.00.'],
 ['The quarter confirms how far memory pricing has moved: a gross margin of 87% is the same as in the fourth quarter, so the 17% revenue rise came with no further margin step-up, and each business unit now earns operating margins above 75%.',
  'The guidance points to further growth at a slower pace. About $68 billion would be roughly 7% more than the first quarter, against the 17% sequential rise just reported, with the margin held near 87%.',
  'The cash position has become very large: $119 billion at the end of the quarter, after $36.5 billion of adjusted free cash flow in three months. The new $36 billion buyback authorization was sized on that free cash flow, but no shares were bought back in the quarter. The shares had risen 7.24% during Thursday’s session before the results and fell about 5% in after-hours trading.'],
 'Second-quarter revenue against the guided $68 billion, whether the gross margin holds near 87%, and how much of the new buyback authorization is used.')

for t, d, qk, src in [('MU', '2026-12-17', 'Dec/2026', 'https://www.sec.gov/Archives/edgar/data/723125/000072312526000042/a2027q1ex991-pressrelease.htm')]:
    p = os.path.join(E.SRC, t, d + '.json'); n = json.load(io.open(p, encoding='utf-8'))
    n['qk'] = qk; n['src'] = src
    io.open(p, 'w', encoding='utf-8').write(json.dumps(n, ensure_ascii=False))
print('done')
