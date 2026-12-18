"""18 Dec 2026 run: movers of Thu 17 Dec 2026 and the Micron fiscal Q1 2027 earnings note (released 17 Dec after the close;
Micron is not in the earnings-pr feed, so the SEC exhibit url below comes from a search result, not invented)."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E

#MOVERS#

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
