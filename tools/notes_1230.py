"""30 Dec 2026 run: movers of Tue 29 Dec 2026. Four companies above $2B of market value moved 10% or more (movers.py on the
prices branch and the overnight quotes-based raw file agree on the list): MAAS -40.63%, PLBL -15.39%, NGL +12.35%,
IEP +10.62% (the raw file's 10.62% is right: Yahoo shows the close at $2.865; the prices branch rounds it to $2.87).
MAAS and PLBL are left out: Kalkine, Tickeron and Seeking Alpha reports of 29 Dec say no company release, filing or analyst
action came with the Maase drop, and GuruFocus of 29 Dec says the same for Polibeli. IEP is left out: no source of 29 Dec
names a cause (the Icahn unit receipt GuruFocus reported comes from the 23 Dec distribution). NGL is written: the company
announced before the open on 29 Dec the sale of its Grand Mesa Pipeline interest, and Benzinga, GuruFocus and Kalkine of
that day tie the gain to it; it is also a story-changing event (exit from crude oil logistics), so content/book/events.json
gets an entry. No earnings note: no company in our coverage reported after the close on 28 Dec or on 29 Dec (Conagra
reports on 6 Jan 2027, FedEx in early 2027)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

M.day('2026-12-29')
M.mv('NGL', 'NGL Energy Partners jumps 12.35% after selling its Grand Mesa pipeline stake and exiting crude oil logistics',
 'NGL Energy Partners rose 12.35% to $17.29 on Tuesday after it agreed to sell its interest in the Grand Mesa crude pipeline to an unnamed strategic buyer, one of four deals that together bring in about $500 million and take the partnership out of crude oil logistics.',
 ['The Grand Mesa deal covers an approximately 34% undivided interest in a 550-mile crude oil pipeline from Weld County, Colorado, to Cushing, Oklahoma, with capacity of 150,000 barrels a day, plus terminals in Weld County and Cushing. In three separate deals NGL also sold two Gulf Coast terminals and other assets; together the four sales divest substantially all of its Crude Oil Logistics segment, leaving water solutions in the Delaware, Eagle Ford and DJ basins.',
  'NGL said it will use the proceeds to repurchase about 60% of its outstanding Class D preferred units and to substantially reduce borrowings under its ABL facility, and that its full-year guidance is expected to be unchanged. Chief executive Mike Krimbill said the sale continues the move to a pure-play water solutions business. The units closed at $17.29 against $15.39 on Monday 28 December, while the S&P 500 fell 0.34%.'],
 src=[{'title': 'NGL Energy Partners (Business Wire), NGL Energy Partners LP announces sale of Grand Mesa Pipeline, 29 Dec 2026', 'url': 'https://www.financialcontent.com/article/bizwire-2026-12-29-ngl-energy-partners-lp-announces-sale-of-grand-mesa-pipeline'},
      {'title': 'Benzinga, NGL Energy exits crude oil logistics business to focus on water business, 29 Dec 2026', 'url': 'https://www.benzinga.com/trading-ideas/movers/26/12/64486777/ngl-energy-exits-crude-oil-logistics-business-to-focus-on-water-business'},
      {'title': 'GuruFocus, Why is NGL Energy Partners (NGL) stock up today? Grand Mesa Pipeline sale announced, 29 Dec 2026', 'url': 'https://www.gurufocus.com/news/9274383/why-is-ngl-energy-partners-ngl-stock-up-today-grand-mesa-pipeline-sale-announced'},
      {'title': 'Kalkine, Why is NGL Energy Partners (NYSE:NGL) climbing 8.12% on a pipeline sale today?, 29 Dec 2026', 'url': 'https://kalkine.com/news/merger-acquisitionma/why-is-ngl-energy-partners-nysengl-climbing-812-on-a-pipeline-sale-today'}],
 kind='news')
print('done')
