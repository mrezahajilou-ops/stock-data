"""16 Dec 2026 run: movers of Tue 15 Dec 2026, and the HEICO fiscal Q4 2026 earnings note (reported 15 Dec after the close).
Skipped as unconfirmed: SLS, MANE, ACI, WRBY, VIRT (no identified company news or cause on 15 Dec); GRAL (the FDA approved
Galleri and GRAIL cut its self-pay price to $799 on 15 Dec, but no source ties Tuesday's fall to that release or shows it came
out before the close; revisit on 16 Dec)."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E
M.day('2026-12-15')

M.mv('RLAY', 'Relay Therapeutics jumps 16.5% after vascular-anomaly data and an FDA path to possible accelerated approval',
 'Relay Therapeutics rose 16.5% to $22.81 on Tuesday after data presented on Monday evening showed its pill zovegalisib shrank lesions in 75% of patients with PIK3CA-driven vascular anomalies, and the company said an FDA meeting confirmed a potential accelerated-approval path.',
 ['In the dose-randomization group of the Phase 2 ReInspire trial, the volumetric response rate, the share of patients whose lesions shrank by a set amount on MRI scans, rose to 75%, up from 60% in the first analysis in May. In a separate expansion cohort taking 400 mg once a day, 14 of 23 patients evaluable at the 11 December cutoff, or 61%, had responded by their 12-week scans. The most common side effects were headache, nausea, fatigue and diarrhoea.',
  'Relay said its meeting with the FDA confirmed that zovegalisib could be eligible for accelerated approval in a pooled group of patients with PIK3CA-related overgrowth spectrum and lymphatic malformations, and it expects top-line registrational data by the end of 2027. The data were presented at the American Society of Hematology meeting at 4 p.m. ET on Monday, after the market had closed, so Tuesday was the first session to trade on them. The shares had closed at $19.58 on Monday.'],
 src=[{'title': 'Relay Therapeutics, updated interim zovegalisib data in vascular anomalies at ASH (Form 8-K, exhibit 99.1), 14 Dec 2026', 'url': 'https://www.sec.gov/Archives/edgar/data/0001812364/000119312526495912/rlay-ex99_1.htm'},
      {'title': 'STAT, Relay drug shrinks lesions in 75% of patients with vascular anomalies, 14 Dec 2026', 'url': 'https://www.statnews.com/2026/12/14/vascular-anomalies-blood-vessels-relay-therapeutics-zovegalisib-ash/'}],
 kind='news')

M.mv('NET', 'Cloudflare jumps 10.3% after a seven-year AI computing deal worth more than $8.6 billion',
 'Cloudflare rose 10.3% to $343.54 on Tuesday, the first session after it announced on Monday evening a seven-year agreement worth more than $8.6 billion with an unnamed leading U.S. artificial-intelligence company and raised its 2026 revenue forecast.',
 ['The agreement combines a $7.9 billion contract for CPU computing infrastructure with a commitment of more than $750 million for Cloudflare’s cloud services, an average of more than $1.2 billion a year, or roughly 40% of the $2.99 billion of revenue Cloudflare now expects for 2026. The company raised that revenue outlook to $2.993 billion to $2.994 billion from $2.963 billion to $2.964 billion.',
  'Cloudflare expects about $2.3 billion of capital spending for the deal, much of it before fees start, with delivery of the computing capacity ramping through fiscal 2027. The shares had closed 0.7% higher at $311.54 on Monday before the announcement, 18.9% below their record close of $384.01 on 4 December.'],
 src=[{'title': 'Stocktwits, NET stock soars after-hours: Cloudflare strikes $8.6B AI infrastructure deal, 14 Dec 2026', 'url': 'https://stocktwits.com/news-articles/markets/equity/net-stock-soars-after-hours-cloudflare-strikes-8-6-b-ai-infrastructure-deal-with-unnamed-firm/cN5wJFER96z'},
      {'title': 'Panabee, Cloudflare’s $8.6 billion AI deal carries $2.3 billion in planned capex, 15 Dec 2026', 'url': 'https://www.panabee.com/news/cloudflare-s-8-6-billion-ai-deal-carries-2-3-billion-in-planned-capex'}],
 kind='news')

E.note('HEI', '2026-12-15', 'Q4 FY2026',
 'HEICO’s quarterly sales rise 21% to a record $1.46 billion as electronics operating income jumps 72%',
 'HEICO’s net sales rose 21% to $1.459 billion in the fiscal fourth quarter to October 31, and net income rose 33% to $250.4 million, or $1.77 a share; both sales and net income were quarterly records. The Electronic Technologies Group grew sales 35%, 25% of it organic, and its operating margin widened to 29.6% from 23.3%. HEICO raised its semiannual dividend 8% to $0.14 and gave no numeric outlook for fiscal 2027.',
 ['Net sales for the fourth quarter of fiscal 2026 rose 21% to $1.459 billion from $1.209 billion. Operating income rose 35% to $376.9 million and the operating margin widened to 25.8% from 23.1%. Net income attributable to HEICO rose 33% to $250.4 million and diluted EPS to $1.77 from $1.33; net sales, operating income and net income were all quarterly records, according to the company. EBITDA rose 33% to $439.3 million.',
  'The Flight Support Group, HEICO’s aircraft replacement-parts, repair and specialty-products business, grew net sales 14% to $952.8 million, with organic growth of 9%, and operating income 18% to $237.3 million at a 24.9% margin. The Electronic Technologies Group grew net sales 35% to $521.0 million, 25% organically on demand for defense, other electronics, aerospace and space products, and operating income 72% to $154.3 million at a 29.6% margin.',
  'For the full fiscal year, net sales rose 21% to $5.427 billion, operating income 32% to $1.343 billion and net income 32% to $909.9 million, or $6.45 a diluted share against $4.90. Operating cash flow rose 16% to $1.087 billion; HEICO spent $1.219 billion, net of cash acquired, on acquisitions, completing seven in the year, and $78.6 million on capital expenditures. At year-end total debt was $2.44 billion and cash $236.7 million, and net debt was 1.40 times EBITDA, down from 1.60 times.'],
 ['HEICO gave no numerical guidance for fiscal 2027. Co-chief executives Eric and Victor Mendelson said they expect net sales growth in both the Flight Support and Electronic Technologies groups, supported by continuing demand for most products and contributions from recent acquisitions, and that HEICO will keep pursuing selective acquisitions.',
  'The board raised the semiannual cash dividend 8% to $0.14 a share from $0.13, payable in January 2027; it is HEICO’s 97th consecutive semiannual cash dividend since 1979. Fourth-quarter operating cash flow fell to $271.1 million from $295.3 million, which the company attributed to a one-time $76.5 million payout under its Leadership Compensation Plan and more inventory to support a growing backlog.'],
 ['Most of the quarter’s acceleration came from the Electronic Technologies Group: 25% organic growth, led by defense products, lifted its operating income 72% on 35% higher sales, and its margin rose more than six percentage points. The larger Flight Support Group’s organic growth slowed to 9% from 16% in the same quarter a year earlier, though its margin still improved.',
  'Acquisitions remain the other source of growth. HEICO spent about $1.22 billion on deals in fiscal 2026, almost twice the $630 million of the year before, yet net debt rose only to $2.20 billion from $1.95 billion, because operating cash flow of $1.087 billion paid for most of it, and leverage fell to 1.40 times EBITDA.',
  'The diluted share count barely moved, at 141.3 million against 141.1 million a year earlier, so earnings per share grew in line with net income. The release came after the close on 15 December and the conference call is at 9 a.m. ET on 16 December, so Wednesday’s session is the first to trade on the results.'],
 'Organic growth in the Flight Support Group after the slowdown to 9% in the fourth quarter, the strength of defense demand in electronics, and the size and price of new acquisitions.')

for t, d, qk, src in [('HEI', '2026-12-15', 'Oct/2026', 'https://www.sec.gov/Archives/edgar/data/46619/000004661926000023/a10312026ex991earningsrele.htm')]:
    p = os.path.join(E.SRC, t, d + '.json'); n = json.load(io.open(p, encoding='utf-8'))
    n['qk'] = qk; n['src'] = src
    io.open(p, 'w', encoding='utf-8').write(json.dumps(n, ensure_ascii=False))
print('done')
