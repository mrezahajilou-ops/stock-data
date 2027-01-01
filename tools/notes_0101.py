"""1 Jan 2027 run: movers of Thu 31 Dec 2026, the last session of 2026 (US markets are closed on Fri 1 Jan 2027). Three
companies above $2B of market value moved 10% or more (movers.py on the prices branch): TGB +24.18%, HBM +13.05%,
FCX +12.53%. The overnight quotes-based raw file had FCX at +12.43% ($56.25); the regular-session close of $56.30
(+12.53%) is confirmed by The Motley Fool, Futu, The Rio Times, FinancialMarkets and StockTitan, so the FCX row of
data/movers/raw/2026-12-31.json was corrected to the prices-branch close (pct, close and mcap). TGB $7.19 (+24.18%) and HBM $20.44 (+13.05%) match StockTitan's and The Basis Report's closes.
All three are written (kind 'market'): Reuters, Benzinga, TipRanks, The Motley Fool, TIKR, FourWeekMBA, GuruFocus,
Business Upturn, StockTitan and Futu of 31 Dec tie the gains to the 15% tariff on refined copper imports (from 1 Jan 2027,
30% from 1 Jan 2028) in the proclamation President Trump signed on 30 Dec after the close.
Left out of the texts: the New York premium over London copper (Benzinga about 5%, FinancialMarkets about 7%, disputed);
the year's change in London copper (Reuters versions disagree); Freeport's "about 70% of US refined copper" (one source).
No earnings note: no company in our coverage reported after the close on 30 Dec or on 31 Dec (calendar branch as_of
2027-01-01T05:39Z has no entries up to 1 Jan; RPM 5 Jan, Conagra, STZ and JEF 6 Jan 2027).
content/book/events.json: FCX and TGB (both already produce refined copper in the US, so the tariff changes the price
their US metal competes at); HBM not added (its Arizona project Copper World is a concentrate project for 2H 2029).
Scope: Reza's 30 Dec yes to focus on sahamanaliz, stockanaliz and raumritter, so i18n_0101.py writes the Farsi texts only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

REUTERS = {'title': 'Reuters via Investing.com, Copper miners rise as Trump announces tariffs on refined copper imports, 31 Dec 2026',
           'url': 'https://www.investing.com/news/stock-market-news/copper-miners-rise-as-trump-announces-tariffs-on-refined-copper-imports-5108582'}
STITAN = {'title': 'StockTitan, Stock market today, December 31, 2026: S&P 500 falls for a fourth month in a row',
          'url': 'https://www.stocktitan.net/articles/stock-market-today-live-december-31-2026'}

M.day('2026-12-31')
M.mv('FCX', 'Freeport-McMoRan jumps 12.53% after the US puts a 15% tariff on refined copper imports',
 'Freeport-McMoRan rose 12.53% to $56.30 on Thursday, the last trading day of 2026, after President Trump put a 15% tariff on imports of refined copper from 1 January 2027. Freeport mines copper in Arizona and owns one of the two operating copper smelters in the US, so the copper it produces there is outside the new duty.',
 ['The proclamation, signed on Wednesday, 30 December, after the stock market had closed, sets the duty at 15% from 1 January 2027 and at 30% from 1 January 2028; copper ores, concentrates and scrap are excluded, and the White House described copper imports as a threat to national security. London copper rose as much as 9% during the day. Copper miners rallied while the S&P 500 fell 0.90%: Trekor Metals gained 24.18% and Hudbay Minerals 13.05%, while Southern Copper, whose mines are in Peru and Mexico, rose 4.53%.',
  'Freeport’s producing US mines include Morenci and Bagdad in Arizona; the other US smelter belongs to Rio Tinto. The shares closed at $56.30 against $50.03 on Wednesday, a gain of about $9 billion in market value, and ended the year about 30% below their record close of $79.91 on 25 August 2026.'],
 src=[{'title': 'The Motley Fool, Why Freeport-McMoRan stock crushed it on Thursday, 31 Dec 2026', 'url': 'https://www.fool.com/investing/2026/12/31/why-freeport-mcmoran-stock-crushed-it-on-thursday/'},
      REUTERS,
      {'title': 'TipRanks, Freeport-McMoRan stock (FCX) soars on Trump’s 15% tariff on refined copper imports, 31 Dec 2026', 'url': 'https://www.tipranks.com/news/freeport-mcmoran-stock-fcx-soars-on-trumps-15-tariff-on-refined-copper-imports'},
      {'title': 'FinancialMarkets, The number that decides Freeport’s payday, 31 Dec 2026', 'url': 'https://www.financialmarkets.com/article/the-number-that-decides-freeport-s-payday-the-bill-investors-cheered-xcel-s-year-21-problem'},
      STITAN],
 kind='market')
M.mv('HBM', 'Hudbay Minerals rises 13.05% as copper miners rally on the new US tariff on refined copper',
 'Hudbay Minerals rose 13.05% to $20.44 on Thursday as copper miners rallied after President Trump imposed a 15% tariff on refined copper imports from 1 January 2027, rising to 30% a year later. Copper ores, concentrates and scrap are excluded from the duty.',
 ['Hudbay mines copper and gold in Peru, Manitoba and British Columbia. In Arizona it is building Copper World, a project it shares with Mitsubishi, with first production targeted for the second half of 2029; the mine is designed to produce concentrate, and a plant for cathode, the refined form the tariff covers, is still under evaluation.',
  'The shares closed at $20.44 against $18.08 on Wednesday, while the S&P 500 fell 0.90%. Freeport-McMoRan gained 12.53% and Trekor Metals 24.18%; miners with no US copper output rose less, with Ero Copper up 4.99% and Teck Resources up 4.35%.'],
 src=[REUTERS, STITAN,
      {'title': 'Business Upturn, Metals stocks surge as mining names lead Thursday’s midday movers, 31 Dec 2026', 'url': 'https://businessupturn.com/usa/money/us-markets/metals-stocks-surge-as-mining-names-lead-thursdays-midday-movers/'},
      {'title': 'Futu, U.S. stocks close: copper miners bucked the trend, 31 Dec 2026', 'url': 'https://news.futunn.com/en/post/1008713379/us-stocks-close-the-three-major-indices-posted-a-fourth'}],
 kind='market')
M.mv('TGB', 'Trekor Metals soars 24.18% on the US copper tariff; its Arizona mine already makes cathode',
 'Trekor Metals, the copper miner formerly called Taseko Mines, rose 24.18% to $7.19 on Thursday after President Trump put a 15% tariff on refined copper imports from 1 January 2027, rising to 30% in 2028. Its Florence mine in Arizona already produces copper cathode, the refined form the tariff protects from imports.',
 ['Florence, southeast of Phoenix, recovers copper through wells and turns it into cathode on site. It produced 7.0 million pounds in the third quarter, 35% more than in the second; in October Trekor cut its 2026 target for the mine to 25 to 28 million pounds from 30 to 35 million, and it expects Florence to reach full capacity in early 2027.',
  'Most of the company’s copper still comes from the Gibraltar mine in British Columbia, which produced 34 million pounds in the third quarter. The shares closed at $7.19 against $5.79 on Wednesday, while Freeport-McMoRan and Hudbay Minerals rose more than 12% and the S&P 500 fell 0.90%.'],
 src=[{'title': 'TIKR, Trekor Metals soars as Trump’s 15% copper tariff lifts miners, 31 Dec 2026', 'url': 'https://www.tikr.com/blog/trekor-metals-soars-14-freeport-up-9-as-trumps-15-copper-tariff-lifts-miners'},
      {'title': 'GuruFocus, TGB stock jumps 26% as copper tariff lifts miners, 31 Dec 2026', 'url': 'https://www.gurufocus.com/news/9276862/tgb-stock-jumps-26-as-copper-tariff-lifts-miners'},
      {'title': 'FourWeekMBA, Why is Taseko (TGB) stock up today? Trekor and the tariff, 31 Dec 2026', 'url': 'https://fourweekmba.com/why-is-taseko-tgb-stock-up-today-dec-31/'},
      {'title': 'Trekor Metals, Trekor announces $164 million of adjusted EBITDA in third quarter, 4 Nov 2026', 'url': 'https://finviz.com/news/416253/trekor-announces-164-million-of-adjusted-ebitda-in-third-quarter'},
      STITAN],
 kind='market')
print('done')
