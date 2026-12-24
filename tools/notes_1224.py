"""24 Dec 2026 run: movers of Wed 23 Dec 2026. Only two companies above $2B of market value moved 10% or more (movers.py on
the prices branch and the overnight quotes-based raw file agree: SA +14.54%, ALM +10.30%); both had a cause of their own,
so nobody was left out. No earnings note: no company in our coverage reported after the close on 22 Dec or before the open on
23 Dec (KB Home and Paychex are done, Conagra reports on 6 Jan 2027, FedEx moved to a calendar year and reports in early 2027).
23 Dec was the last full session before Christmas: the Dow closed back above 50,000 and, near the close, the US and China
extended their trade truce by six months."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

M.day('2026-12-23')
M.mv('SA', 'Seabridge Gold jumps 14.54% after British Columbia again rules its KSM project substantially started',
 'Seabridge Gold rose 14.54% to $24.65 on Wednesday after British Columbia’s Environmental Assessment Office again designated its KSM gold-copper project in the province’s northwest as substantially started, a ruling that keeps the project’s environmental assessment certificate valid for the life of the mine.',
 ['The certificate, granted in 2014, set 29 July 2026 as the deadline for the project to be substantially started, and this is the second time the office has made the designation for KSM. Seabridge said it had continued to advance the project since the first designation and that the decision gives it the regulatory certainty it needs to continue joint-venture talks for KSM, one of the world’s largest undeveloped gold projects.',
  'Seabridge has said it is in advanced discussions with an unnamed preferred partner, and RBC Capital Markets analyst Harrison Reynolds wrote that one of the gating items for a joint venture had been cleared, MINING.COM reported; the same report said the designation faces a new legal challenge. The shares were up about 10% at $23.89 in the morning, according to GuruFocus, after closing at $21.52 on Tuesday.'],
 src=[{'title': 'Seabridge Gold (Newsfile via Yahoo Finance), Seabridge Gold’s KSM Project determined to be substantially started, 23 Dec 2026', 'url': 'https://finance.yahoo.com/markets/commodities/articles/seabridge-golds-ksm-project-determined-123000259.html'},
      {'title': 'FinancialContent (Newsfile), Seabridge Gold’s KSM Project determined to be substantially started, 23 Dec 2026', 'url': 'https://www.financialcontent.com/article/newsfile-2026-12-23-seabridge-golds-ksm-project-determined-to-be-substantially-started'},
      {'title': 'GuruFocus, Seabridge Gold (SA) jumps 10% on KSM designation, 23 Dec 2026', 'url': 'https://www.gurufocus.com/news/9269264/seabridge-gold-sa-jumps-10-on-ksm-designation'},
      {'title': 'MINING.COM, Seabridge regains KSM approval, faces new legal challenge, 23 Dec 2026', 'url': 'https://www.mining.com/seabridge-regains-ksm-approval-faces-new-legal-challenge/'},
      {'title': 'Seabridge Gold, Kerr-Sulphurets-Mitchell project page', 'url': 'https://www.seabridgegold.com/projects/kerr-sulphurets-mitchell'}],
 kind='news')

M.mv('ALM', 'Almonty Industries rises 10.30%, a third straight gain, as its Sangdong tungsten plant reaches steady state',
 'Almonty Industries rose 10.30% to $9.21 on Wednesday, its third gain in a row, after the company said the processing plant at its Sangdong tungsten mine in South Korea had run around the clock for seven consecutive days through 18 December and reached steady-state operation.',
 ['In the update, released on 21 December, Almonty said commissioning had concluded and that its concentrate was grading about 58% tungsten trioxide against a target of 60%. Sangdong is historically one of the largest and highest-grade tungsten deposits outside China, and Almonty presents itself as a supplier of conflict-free tungsten for defense and technology uses; the United States bars tungsten from China in defense procurement from 2027.',
  'The stock rose 5.06% on 21 December and 0.60% to $8.35 on 22 December. On Wednesday afternoon it was trading 15% higher at $9.61, on volume of nearly 11.8 million shares against a three-month average of 6.7 million, according to Investing.com, before closing at $9.21. Earlier in December Almonty began a Phase II build-out at Sangdong that it expects to nearly double the mine’s throughput capacity.'],
 src=[{'title': 'GuruFocus, ALM stock jumps 10% as Sangdong plant hits steady state, 23 Dec 2026', 'url': 'https://www.gurufocus.com/news/9269266/alm-stock-jumps-10-as-sangdong-plant-hits-steady-state'},
      {'title': 'Investing.com (Yahoo Finance), Almonty Industries surges as Sangdong mine hits steady-state, 23 Dec 2026', 'url': 'https://finance.yahoo.com/markets/stocks/articles/almonty-industries-surges-sangdong-mine-191238684.html'},
      {'title': 'Almonty Industries (Business Wire), Sangdong processing plant reaches steady-state operation, 21 Dec 2026', 'url': 'https://www.businesswire.com/news/home/20261221602107/en/'},
      {'title': 'Almonty Industries (Business Wire via Finviz), Almonty commences Phase II infrastructure build-out at Sangdong Tungsten Mine, 11 Dec 2026', 'url': 'https://finviz.com/news/432655/almonty-commences-phase-ii-infrastructure-build-out-at-sangdong-tungsten-mine-with-expansion-expected-to-nearly-double-throughput-capacity'},
      {'title': 'Almonty Industries, shareholder letter (Barchart)', 'url': 'https://www.barchart.com/story/news/37123724/almonty-shareholder-letter'}],
 kind='news')
print('done')
