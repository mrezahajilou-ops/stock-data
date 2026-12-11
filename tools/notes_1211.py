"""11 Dec 2026 run: movers of 10 Dec 2026 and earnings notes for CIEN, COST (10 Dec) and SUNB (8 Dec)."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E
M.day('2026-12-10')

M.mv('BIRK', 'Birkenstock plunges 23.1% as it warns that American growth will slow and demand rests heavily on one clog',
 'Birkenstock fell 23.1% to $25.01 on Thursday even though fourth-quarter revenue and full-year profit came in ahead of its own targets. The company said demand in the Americas has become concentrated in its Boston clog and that growth there will slow in fiscal 2027.',
 ['The sandal maker reported before the open. Revenue for the quarter to September 30 was €610 million, up 15% in constant currency. For fiscal 2026 revenue was €2.35 billion, up 12% as reported and 15% in constant currency, and adjusted EBITDA was €728 million, ahead of the company’s own guidance. The gross margin fell 1.9 points to 57.2%.',
  'The fall came from the outlook. On the call management said American demand has become concentrated in the Boston clog and that growth in the Americas will slow in fiscal 2027, Investing.com reported. Investors read this as a sign that the brand’s fastest-growing market depends on a single product. Birkenstock said it plans to repurchase up to $200 million of shares in fiscal 2027.'],
 src=[{'title': 'Birkenstock, fiscal 2026 results press release, 10 Dec 2026', 'url': 'https://www.morningstar.com/news/pr-newswire/20261210ln16944/birkenstock-reports-fiscal-2026-results-revenue-growth-of-15-in-constant-currency-12-reported-and-adjusted-ebitda-of-eur-728-million-ahead-of-guidance-sets-fiscal-2027-targets'},
      {'title': 'Investing.com, Birkenstock Q4 2026 earnings call transcript, 10 Dec 2026', 'url': 'https://www.investing.com/news/transcripts/earnings-call-transcript-birkenstock-q4-2026-beats-forecasts-but-shares-slide-93CH-5079651'}],
 kind='earnings')

M.mv('COTY', 'Coty sinks 16.8% after Goldman Sachs downgrades it to sell over the loss of the Gucci licence',
 'Coty fell 16.8% to $3.61 on Thursday, its fifth straight decline, after Goldman Sachs cut the beauty company to sell from neutral with a $2.80 price target, citing the early return of the Gucci beauty licence and years of lost market share.',
 ['Goldman Sachs said Coty’s underlying weakness will be made worse by the exit of the Gucci licence, which Coty agreed in July to hand back to Kering by June 2027, a year early, in exchange for about $400 million. The bank estimates the exit could cut EBITDA by a mid-to-high-teens percentage in fiscal 2028, Investing.com reported.',
  'The bank’s own analysis found that Coty lost 250 basis points of aggregate market share from 2019 to 2025 even though the beauty industry grew, which it described as persistent execution problems. The downgrade came after a strong rally: the shares had risen about 83% over the previous six months before Thursday’s fall, and the wider market fell 2.9% the same day.'],
 src=[{'title': 'Investing.com, Coty downgraded to Sell at Goldman as risk/reward skews negative, 10 Dec 2026', 'url': 'https://finance.yahoo.com/markets/stocks/articles/coty-downgraded-sell-goldman-risk-155518017.html'},
      {'title': 'Insider Monkey, Coty sinks for 5th straight session, 10 Dec 2026', 'url': 'https://www.insidermonkey.com/news/coty-inc-coty-sinks-for-5th-straight-session-analyst-weighs-in-1877025/'}],
 kind='analyst')

M.mv('UEC', 'Uranium Energy falls 15.8% to a 52-week low after a wider quarterly loss and no sales',
 'Uranium Energy fell 15.8% to $5.05 on Thursday, a 52-week low, after its fiscal first-quarter loss widened to $58.0 million, or $0.12 a share, twice the loss analysts expected, in a quarter with no uranium sales.',
 ['The company reported before the open. The net loss for the quarter to October 31 was $57.97 million against $10.34 million a year earlier, and the loss per share of $0.12 compared with an analyst consensus of $0.06, according to Benzinga. Uranium Energy recorded no sales in the quarter, and held about 1.7 million pounds of uranium in inventory at October 31.',
  'Production rose 17% from a year earlier to 80,399 pounds but was below the previous quarter’s 82,744 pounds, and the company said regulatory delays have slowed its ramp-up. It expects second-quarter output of 110,000 to 125,000 pounds. Uranium Energy ended the quarter with $686 million of liquid assets, including $435 million in cash, and no debt.'],
 src=[{'title': 'Benzinga, Why is Uranium Energy stock falling Thursday?, 10 Dec 2026', 'url': 'https://www.benzinga.com/trading-ideas/movers/26/12/64046705/why-is-uranium-energy-stock-falling-thursday'},
      {'title': 'Seeking Alpha, Uranium Energy drops 16% on quarterly results, 10 Dec 2026', 'url': 'https://seekingalpha.com/news/4681244-uranium-energy-drops-16-on-quarterly-results'}],
 kind='earnings')

M.mv('VKTX', 'Viking Therapeutics jumps 15.6% for a second day of gains on unconfirmed AbbVie takeover talk',
 'Viking Therapeutics rose 15.6% to $40.39 on Thursday, on top of a 13.1% gain on Wednesday, as speculation that AbbVie might bid for the obesity-drug developer spread, even though neither company has confirmed any talks and the wider market fell 2.9%.',
 ['The speculation began on Wednesday after flight-tracking reports said AbbVie corporate jets had made trips to San Diego, where Viking is based. Several outlets picked up the reports, and the shares rose 13.1% that day to $34.95.',
  'The rally continued on Thursday even as the S&P 500 fell 2.9%. Zacks noted that the reports are speculation, and neither AbbVie nor Viking has confirmed any talks. Viking is developing treatments for obesity, a field in which large drugmakers have been paying high prices for promising candidates, which is why takeover talk moves the shares so sharply.'],
 src=[{'title': 'Zacks, VKTX stock jumps 13% on rumors of buyout interest from AbbVie, 10 Dec 2026', 'url': 'https://www.zacks.com/stock/news/3043710/vktx-stock-jumps-13-on-rumors-of-buyout-interest-from-abbvie'},
      {'title': 'OnInvest, Obesity drug developer Viking jumps 13% on AbbVie takeover speculation, 10 Dec 2026', 'url': 'https://en.oninvest.com/article/obesity-drug-developer-viking-jumps-13-on-abbvie-takeover-speculation'}],
 kind='news')

M.mv('TEM', 'Tempus AI falls 12.4% after a neutral Wells Fargo initiation and the wider sell-off in AI stocks',
 'Tempus AI fell 12.4% to $54.55 on Thursday, four times the S&P 500’s 2.9% decline, after Wells Fargo began coverage with a neutral rating on a day when high-valued AI stocks were sold after news of a paused AI data-centre project.',
 ['Wells Fargo started coverage of the cancer-testing and health-data company with a neutral rating on Thursday morning, and the shares were down about 7% shortly after the open. Tempus traded around $80 a month earlier. GuruFocus noted that there was no company announcement and that health care stocks fell 2.2% and technology 3.5% on the day.',
  'The decline deepened in the afternoon as the wider market sold off. Stocks linked to artificial intelligence were hit after Nscale, an Nvidia-backed data-centre developer, paused construction of a large West Virginia campus while it seeks financing, and investors weighed the Federal Reserve’s rate increase of the day before. The Dow fell 3.1% on the day.'],
 src=[{'title': 'Timothy Sykes, Tempus AI falls 7% after Wells Fargo’s neutral rating, 10 Dec 2026', 'url': 'https://www.timothysykes.com/news/tempus-ai-inc-tem-news-2026-12-10/'},
      {'title': 'GuruFocus, Tempus AI stock is down 12.2% today in broad market selloff, 10 Dec 2026', 'url': 'https://www.gurufocus.com/news/9251064/tempus-ai-tem-stock-is-down-122-today-in-broad-market-selloff'}],
 kind='analyst')

M.mv('CIEN', 'Ciena falls 11.6% after a $128 million inventory charge cuts its margin, despite a higher 2027 outlook',
 'Ciena fell 11.6% to $233.57 on Thursday after a $128 million inventory charge pushed its fourth-quarter gross margin and earnings below estimates, overshadowing a 33% rise in revenue, a raised fiscal 2027 outlook and a new $5 billion share buyback.',
 ['The optical networking company reported before the open. Revenue for the quarter to October 31 rose 33% to $1.80 billion, but a non-cash charge for excess and obsolete inventory, mostly in legacy routing and switching gear and the older 6500 platform, cut about 3.4 points from the gross margin. The adjusted gross margin was 41.5%, against 46.4% in the third quarter, and adjusted EPS of $1.89 was below the roughly $2.05 analysts expected.',
  'Ciena raised its fiscal 2027 targets to revenue of about $8.60 billion, plus or minus $200 million, an adjusted gross margin of about 46% and an adjusted operating margin of about 27%, citing demand for AI networking. It announced a new $5 billion buyback. The shares fell on a day when the S&P 500 lost 2.9% and stocks tied to AI data centres were sold heavily.'],
 src=[{'title': 'Ciena, fiscal Q4 2026 earnings presentation (SEC exhibit 99.2), 10 Dec 2026', 'url': 'https://www.sec.gov/Archives/edgar/data/936395/000162828026078279/ex9922026q4earningsprese.htm'},
      {'title': 'Benzinga, Ciena stock tanks after earnings miss: what an $128 million inventory charge means, 10 Dec 2026', 'url': 'https://www.benzinga.com/markets/earnings/26/12/64049227/ciena-stock-tanks-after-earnings-miss-what-an-128-million-inventory-charge-means-for-investors'}],
 kind='earnings')

M.mv('APLD', 'Applied Digital drops 10.8% as Nscale’s paused project and the Fed’s rate rise hit AI data-centre builders',
 'Applied Digital fell 10.8% to $11.64 on Thursday, taking its loss over a week to about a quarter, as AI data-centre operators were sold after Nscale paused a large project for lack of financing and the Federal Reserve raised rates the day before.',
 ['Bloomberg reported on December 9 that Nscale, a London-based AI data-centre developer backed by Nvidia, had paused construction of its West Virginia campus while it waits for financing; the project is central to its contract with Anthropic. On Thursday the news weighed on companies that, like Applied Digital, borrow heavily to build data centres and lease them to AI customers.',
  'Peers including IREN, CoreWeave, Nebius, TeraWulf and Hut 8 also fell. The Federal Reserve had raised its policy rate by a quarter point on Wednesday and signalled more increases in 2027, which raises the cost of the debt these builders rely on. The S&P 500 fell 2.9% and the Nasdaq 3.0% on the day.'],
 src=[{'title': '24/7 Wall St., Applied Digital plunges 9% as AI data center stocks get hit hard, 10 Dec 2026', 'url': 'https://247wallst.com/investing/2026/12/10/applied-digital-plunges-9-and-is-down-24-in-a-week-as-ai-data-center-stocks-get-hit-hard-on-a-rough-day-for-the-market/'},
      {'title': 'Yahoo Finance (Insider Monkey), Applied Digital is taking another hit, 10 Dec 2026', 'url': 'https://finance.yahoo.com/markets/stocks/articles/applied-digital-apld-taking-another-031637118.html'}],
 kind='market')

M.mv('SYM', 'Symbotic falls 10.2% after a SoftBank affiliate sells about $284 million of stock at a discount',
 'Symbotic fell 10.2% to $31.97 on Thursday after a SoftBank Group affiliate sold about 8.5 million shares, worth roughly $284 million, in a block trade priced at a 6% discount to Wednesday’s close, Bloomberg News reported.',
 ['The warehouse-automation company’s shares were sold late on Wednesday in an unregistered block trade. The 8.5 million shares were priced at $33.45, the bottom of the marketed range of $33.45 to $35.59, Investing.com reported citing Bloomberg. A sale by a large holder at a discount usually pressures a stock as buyers reset to the lower price.',
  'Symbotic opened lower and kept falling as the wider market sold off: the S&P 500 lost 2.9% and the Nasdaq 3.0%, with technology stocks hit by concerns about financing for AI infrastructure and by the Federal Reserve’s rate increase of the day before. The close of $31.97 was below the block-trade price.'],
 src=[{'title': 'Investing.com, Symbotic shares fall after SoftBank sells $284M stake, 10 Dec 2026', 'url': 'https://www.investing.com/news/stock-market-news/symbotic-shares-fall-after-softbank-sells-284m-stake-5080048'}],
 kind='news')

# ---------------- earnings notes ----------------
E.note('CIEN', '2026-12-10', 'Q4 FY2026',
 'Ciena’s revenue rises 33% to $1.80 billion, but a $128 million inventory charge cuts the quarter’s margin',
 'Ciena’s fourth-quarter revenue rose 33% to $1.80 billion and fiscal 2026 revenue 36% to $6.47 billion. A $128 million non-cash inventory charge cut the adjusted gross margin to 41.5% and adjusted EPS to $1.89. The company raised its fiscal 2027 target to about $8.60 billion of revenue and announced a $5 billion buyback.',
 ['Revenue for the quarter ended October 31 was $1.80 billion, up 33% from $1.35 billion a year earlier. GAAP EPS was $1.47 against $0.13, and adjusted EPS $1.89 against $0.91. The adjusted gross margin was 41.5%, down from 43.4% a year earlier and 46.4% in the third quarter, because a larger-than-expected charge for excess and obsolete inventory, mainly in routing and switching and the legacy 6500 platform, cost about 3.4 points.',
  'For fiscal 2026 revenue was $6.47 billion, up 36%, against initial guidance of about $5.7 billion. Revenue from cloud providers rose 74% and made up 49% of the total, routing and switching grew 47%, and pluggable optics revenue more than doubled. The adjusted operating margin for the year was 19.6%, up 8.4 points, and adjusted EPS $6.98, up 164%.',
  'Cash and investments were $2.6 billion at year end. Free cash flow in the quarter was $195 million against $326 million a year earlier. During the year Ciena returned about $451 million through buybacks.'],
 ['Ciena guides to fiscal 2027 revenue of about $8.60 billion, plus or minus $200 million, an adjusted gross margin of 46%, plus or minus one point, and an adjusted operating margin of 27%, plus or minus one point, with capital spending of $300 million to $350 million. For the first quarter it expects revenue of $1.85 billion, plus or minus $50 million, and an adjusted gross margin of 44% to 45%.',
  'The board approved a new $5 billion share repurchase programme on December 10. During fiscal 2026 the company also completed a $2.9 billion zero-coupon convertible bond offering.'],
 ['The fourth quarter shows a company growing fast whose reported margin was hit by a one-off charge rather than by weaker pricing. Without the roughly 3.4 points from the inventory charge, the adjusted gross margin would have been close to 45%, in line with the third quarter.',
  'The 2027 targets are the bigger number: revenue of about $8.60 billion would be about 33% above fiscal 2026, and an operating margin of 27% would be well above the 19.6% just reported. Much of that depends on cloud providers, already half of revenue, continuing to spend on AI networks.',
  'The share price fell 11.6% on the day, a reaction to the earnings miss and to a market that was selling AI-related stocks after news of a paused data-centre project. The gap between the raised outlook and the falling share price shows how much of the next year’s growth was already priced in.'],
 'Whether the gross margin returns to the mid-40s in the first quarter as guided, and how concentrated revenue becomes in a few cloud customers.')

E.note('COST', '2026-12-10', 'Q1 FY2027',
 'Costco’s first-quarter sales rise 12.7% to $74.36 billion and EPS reaches $5.66, helped by one-time tax and tariff items',
 'Costco’s net sales rose 12.7% to $74.36 billion in the 12 weeks to November 22 and diluted EPS rose to $5.66 from $4.50. The figure includes $0.73 of one-time benefits from taxes and tariff refunds; without them EPS was $4.93, according to the AP. Membership fees grew 6.2% to $1.41 billion.',
 ['Net sales for the first quarter of fiscal 2027 were $74.36 billion, up 12.7% from $65.98 billion, and total revenue including membership fees was $75.77 billion. Net income was $2.51 billion against $2.00 billion, or $5.66 per diluted share against $4.50. Selling, general and administrative expenses rose 8.1% to $6.85 billion, slower than sales.',
  'Comparable sales rose 11.0% company-wide: 12.2% in the US, 5.9% in Canada and 9.9% in other countries. Excluding gasoline prices and currency the rises were 7.7%, 8.3%, 4.8% and 7.3%. Digitally-enabled sales grew 19.6%. Membership fees rose 6.2% to $1.41 billion.',
  'EPS included three one-time items worth $0.73 in total: a $0.13 tax benefit from stock-based compensation, a $0.34 tax benefit because part of the $30-a-share special dividend goes to 401(k) plan participants, and $0.26 from refunds of IEEPA tariffs net of the part reinvested in lower prices. A year earlier a similar tax benefit added $0.16.'],
 ['Costco does not give earnings guidance and its monthly sales reports had already made most of the top line public. The release noted that the company operates 951 warehouses, 655 of them in the US and Puerto Rico. The $30-a-share special dividend shows on the balance sheet as a $13.3 billion dividend payable.',
  'The company did not publish membership renewal rates in the release. Its conference call was held at 2 p.m. Pacific time on December 10.'],
 ['The underlying quarter was solid: sales grew 12.7%, costs grew more slowly, and EPS excluding the one-time items was $4.93, about 10% above last year’s $4.50 and just above the $4.92 analysts expected according to Zacks.',
  'Much of the gap between reported and adjusted comparable sales comes from higher gasoline prices, since Costco sells fuel at many warehouses. Excluding gas and currency, US comparable sales grew 8.3%, which is the clearer measure of how many more goods members bought.',
  'Membership fees, the source of most of Costco’s profit, grew 6.2%, slower than sales. With the boost from the last fee increase fading, fee growth now depends mainly on the number of members and the mix of executive memberships.'],
 'Membership fee growth and renewal rates, and comparable sales excluding gasoline.')

E.note('SUNB', '2026-12-08', 'Q2 FY2027',
 'Sunbelt Rentals posts record revenue of $3.34 billion, up 12.8%, and raises its fiscal 2027 guidance',
 'Sunbelt Rentals’ second-quarter revenue rose 12.8% to a record $3.34 billion, rental revenue rose 13.8% and diluted EPS rose 18.4% to $1.22. Specialty rental revenue grew 25.7%. The company raised its fiscal 2027 targets to revenue growth of 10.5% to 12.5% and adjusted EBITDA of $5.15 billion to $5.27 billion.',
 ['Revenue for the quarter ended October 31 was $3.34 billion, up 12.8%, and rental revenue $3.14 billion, up 13.8%; the Reliant Asset Management (Aries) acquisition added about one point to rental growth. Operating income rose 15.4% to $788 million, a 23.6% margin, net income 15.4% to $503 million and diluted EPS 18.4% to $1.22. Adjusted EPS was $1.42, up 16.4%.',
  'Adjusted EBITDA rose 11.2% to $1.47 billion, and its margin slipped to 43.9% from 44.5% because of higher fuel costs and faster growth in ancillary revenue. North America General Tool rental revenue rose 8.6% to $1.77 billion with dollar utilisation of 48%, and North America Specialty rose 25.7% to $1.15 billion with utilisation of 79%. UK rental revenue rose 2.9% to $216 million.',
  'Net debt was $8.75 billion, 1.8 times adjusted EBITDA. In the first half cash flow from operations was $1.90 billion and free cash flow after capital spending $153 million; the company repurchased $82 million of stock, paid $430 million of dividends, opened 24 new locations and spent $830 million on six acquisitions.'],
 ['Chief executive Brendan Horgan said demand was robust across mega projects, energy, live events, industrial customers and non-construction maintenance, and that local non-residential construction markets were stable with encouraging leading indicators.',
  'The company raised its fiscal 2027 guidance to total revenue growth of 10.5% to 12.5% (from 6% to 9%), rental revenue growth of 12% to 14%, adjusted EBITDA of $5.15 billion to $5.27 billion and net rental capital spending of $2.8 billion to $3.2 billion. The board declared a quarterly dividend of $0.30 a share, payable on January 8, 2027.'],
 ['The quarter was strong across the business: double-digit revenue growth, operating margins up half a point, and earnings per share growing faster than profit as the share count fell.',
  'The specialty business is the engine. Its 25.7% rental growth, about three points of it from Aries, and utilisation of 79% compare with 8.6% growth in general tools, which is the larger but slower segment.',
  'The raised guidance comes with higher capital spending, which is why first-half free cash flow was only $153 million against $1.90 billion of operating cash flow. Leverage of 1.8 times sits inside the company’s 1x to 2x range.'],
 'Specialty rental growth, fleet utilisation and free cash flow as capital spending rises.')

for t, d, qk, src in [('CIEN', '2026-12-10', 'Oct/2026', 'https://www.sec.gov/Archives/edgar/data/936395/000162828026078279/ex9922026q4earningsprese.htm'),
                      ('COST', '2026-12-10', 'Nov/2026', 'https://www.sec.gov/Archives/edgar/data/909832/000090983226000181/costex9918-k121026.htm'),
                      ('SUNB', '2026-12-08', 'Oct/2026', 'https://www.sec.gov/Archives/edgar/data/2083785/000162828026077802/sunbeltpressrelease-q2fy27.htm')]:
    p = os.path.join(E.SRC, t, d + '.json'); n = json.load(io.open(p, encoding='utf-8'))
    n['qk'] = qk; n['src'] = src
    io.open(p, 'w', encoding='utf-8').write(json.dumps(n, ensure_ascii=False))
print('done')
