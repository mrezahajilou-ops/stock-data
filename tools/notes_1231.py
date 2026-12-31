"""31 Dec 2026 run: movers of Wed 30 Dec 2026. Five companies above $2B of market value moved 10% or more (movers.py on the
prices branch and the overnight quotes-based raw file agree on the list and the percentages): RGC +16.34%, SIM -13.96%,
AVPT +13.49%, BB +11.66%, RBRK +10.17%.
RBRK, BB and AVPT are written (kind 'market'): Yahoo Finance, GuruFocus, TipRanks, The Motley Fool, Kalkine and The Basis
Report of 30 Dec tie the three gains to the cybersecurity rally that followed Google's disclosure of 29 Dec that code from
two Gemini AI models had been stolen; GuruFocus and Kalkine say no company release of their own came with the moves.
RGC (Regencell) is left out: no source of 30 Dec names a cause. SIM (Grupo Simec) is left out: the only reports found tie
earlier moves to its voluntary NYSE delisting plan announced in September 2026, nothing dated 30 Dec.
No earnings note: no company in our coverage reported after the close on 29 Dec or on 30 Dec (calendar branch as_of
2026-12-31T05:39Z has no entries for 29-31 Dec; Conagra 6 Jan 2027). No story-changing event for content/book/events.json.
Scope: Reza's 30 Dec yes to focus on sahamanaliz, stockanaliz and raumritter, so i18n_1231.py writes the Farsi texts only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

GOOG = {'title': 'Yahoo Finance, BlackBerry soars 12% as Google’s Gemini code theft lifts cyber stocks, 30 Dec 2026',
        'url': 'https://finance.yahoo.com/markets/stocks/articles/blackberry-soars-12-google-gemini-174730107.html'}
BASIS = {'title': 'The Basis Report, Rubrik rally outruns target as insiders sell $19M, 30 Dec 2026',
         'url': 'https://www.basisreport.com/news/rbrk-rubrik-rally-outruns-target-insider-sales'}

M.day('2026-12-30')
M.mv('RBRK', 'Rubrik jumps 10.17% to a new high as the Gemini code theft sends investors into cybersecurity stocks',
 'Rubrik rose 10.17% to $164.62 on Wednesday, a new high for the stock, as cybersecurity shares rallied after Google said a hacker had stolen code from two of its Gemini AI models over Christmas. The company issued no news of its own.',
 ['Google said on Tuesday, 29 December, that code from two Gemini models had been copied; in a filing Alphabet said an outsider used a flaw in an employee credential on 24 and 25 December to get into a standalone cloud testing system. Investors read the theft as a reason for companies to spend more on protecting and recovering their data, and moved into security software: Rubrik, BlackBerry and AvePoint each gained more than 10%, and CrowdStrike, Palo Alto Networks and Okta also rose.',
  'Rubrik sells software that protects enterprise, cloud and SaaS data and helps customers recover after cyberattacks. The shares closed at $164.62 against $149.42 on Tuesday, above their earlier 52-week high of $150.64, on a day when the S&P 500 fell 0.84% after the Fed minutes pointed to more rate increases.'],
 src=[{'title': 'GuruFocus, RBRK jumps 10% as cybersecurity rally lifts Rubrik stock, 30 Dec 2026', 'url': 'https://www.gurufocus.com/news/9275712/rbrk-jumps-10-as-cybersecurity-rally-lifts-rubrik-stock'},
      {'title': 'The Motley Fool, Why Rubrik stock crushed the market on Wednesday, 30 Dec 2026', 'url': 'https://www.fool.com/investing/2026/12/30/why-rubrik-stock-crushed-the-market-on-wednesday/'},
      GOOG, BASIS],
 kind='market')
M.mv('BB', 'BlackBerry gains 11.66% as cybersecurity stocks rally after the theft of Google Gemini code',
 'BlackBerry rose 11.66% to $14.46 on Wednesday, above its earlier 52-week high, as investors bought cybersecurity stocks after Google said code from two Gemini AI models had been stolen, and ahead of the QNX showcase at CES 2027 on 6 to 9 January.',
 ['Google disclosed on Tuesday, 29 December, that a hacker had copied code from two of its Gemini models over Christmas, and security software makers rallied the next day: Rubrik and AvePoint also rose by more than 10%. BlackBerry still sells secure communications software, but most of its growth now comes from QNX, its operating system for cars and robots.',
  'In the quarter to November QNX revenue grew 35% to a record $92.7 million, and total revenue rose 15% to $163.7 million. The shares closed at $14.46 against $12.95 on Tuesday, above the earlier 52-week high of $13.62, while the S&P 500 fell 0.84%; the stock has more than tripled in 2026.'],
 src=[GOOG,
      {'title': 'TipRanks, Why is BlackBerry stock (BB) up over 11% today?, 30 Dec 2026', 'url': 'https://www.tipranks.com/news/why-is-blackberry-stock-bb-up-over-11-today'},
      {'title': 'Kalkine, Top 5 surging stocks: Rubrik, BlackBerry, AvePoint, SentinelOne, Fastly, 30 Dec 2026', 'url': 'https://kalkine.com/news/general-news/top-5-surging-stocks-rubrik-nyserbrk-blackberry-nysebb-avepoint-nasdaqavpt-sentinelone-nyses-fastly-nasdaqfsly-which-stands-out'},
      BASIS],
 kind='market')
M.mv('AVPT', 'AvePoint rises 13.49% with data security stocks after the theft of code from Google’s Gemini models',
 'AvePoint rose 13.49% to $22.04 on Wednesday as data security and cybersecurity stocks rallied after Google said code from two Gemini AI models had been stolen. The company itself put out no news to explain the move.',
 ['Google disclosed on Tuesday, 29 December, that a hacker had copied code from two of its Gemini models over Christmas. On Wednesday investors moved into companies that protect data and recover systems after attacks: Rubrik and BlackBerry also gained more than 10%, and AvePoint moved with larger peers such as Palo Alto Networks and CrowdStrike.',
  'AvePoint makes software that helps organisations manage, govern and secure their data and their AI agents. The shares closed at $22.04 against $19.42 on Tuesday, while the S&P 500 fell 0.84% after the Fed minutes pointed to more rate increases.'],
 src=[{'title': 'GuruFocus, AvePoint (AVPT) stock is up 7.0% today: cybersecurity stocks rally, 30 Dec 2026', 'url': 'https://www.gurufocus.com/news/9275680/avepoint-avpt-stock-is-up-70-today-cybersecurity-stocks-rally'},
      {'title': 'Kalkine, Top 3 data security stocks climbing: Rubrik, Commvault, AvePoint, 30 Dec 2026', 'url': 'https://kalkine.com/news/technology/top-3-data-security-stocks-climbing-rubrik-nyserbrk-commvault-nasdaqcvlt-avepoint-nasdaqavpt-which-leads'},
      GOOG, BASIS],
 kind='market')
print('done')
