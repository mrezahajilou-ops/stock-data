"""29 Dec 2026 run: movers of Mon 28 Dec 2026 (first session after Christmas). Three companies above $2B of market value
moved 10% or more (movers.py on the prices branch and the overnight quotes-based raw file agree): NLST +17.04%,
MAAS -16.34%, USAR +13.13%. NLST and MAAS are left out: GuruFocus reports of 28 Dec say no company news, filing or analyst
action explained either move, and no second source of that day names a cause. USAR is written: several reports of 28 Dec
tie the gain to rare-earth stocks rising after President Trump said he would let the China chip-export bill become law
without his signature. No earnings note: no company in our coverage reported after the close on 24 Dec or on 28 Dec
(Conagra reports on 6 Jan 2027, FedEx moved to a calendar year and reports in early 2027)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

M.day('2026-12-28')
M.mv('USAR', 'USA Rare Earth jumps 13.13% as rare-earth stocks rise after Trump lets the China chip-curb bill become law',
 'USA Rare Earth rose 13.13% to $6.90 on Monday, one of several rare-earth stocks that gained after President Trump said he would let a bill restricting China’s access to advanced US AI chips become law without his signature, a step that revived concern that Beijing could answer with limits on rare-earth and magnet exports.',
 ['Benzinga tied the gain to renewed US-China trade tensions that revived interest in domestic rare-earth producers, and noted that the law tightens limits on exports of advanced AI chips to China and strengthens enforcement. It cited International Energy Agency figures showing China accounted for 60% of global mined production of magnet rare earths in 2024. Critical Metals and MP Materials also rose.',
  'The company made no announcement of its own. The stock opened at $6.73, traded between $6.19 and $7.06 and closed at $6.90, against $6.10 on Thursday 24 December, while the S&P 500 fell 0.16% in a session that also weighed reports of US military strikes on Cuba. Options trading ran far above normal, with call buying dominating, GuruFocus reported.'],
 src=[{'title': 'Benzinga, Why is USA Rare Earth stock trading higher on Monday?, 28 Dec 2026', 'url': 'https://www.benzinga.com/markets/mid-cap/26/12/64451719/why-is-usa-rare-earth-stock-trading-higher-on-monday'},
      {'title': 'Pomegra, Rare earth stocks jump as China retaliation fears build, 28 Dec 2026', 'url': 'https://pomegra.io/news/rare-earth-stocks-jump-as-china-retaliation-fears-build'},
      {'title': 'The Motley Fool, Why USA Rare Earth stock is rising today while the S&P 500 falls, 28 Dec 2026', 'url': 'https://www.fool.com/investing/2026/12/28/why-usa-rare-earth-stock-is-rising-today-while-the-s-and-p-500-falls/'},
      {'title': 'GuruFocus, USAR surges 11% on options frenzy as volatility spikes, 28 Dec 2026', 'url': 'https://www.gurufocus.com/news/9273376/usar-surges-11-on-options-frenzy-as-volatility-spikes'},
      {'title': 'JKN, USA Rare Earth shares up 3.5% at $6.31 in morning trading, 28 Dec 2026', 'url': 'https://news.jkn.co.kr/editions/english/post/1204698'}],
 kind='market')
print('done')
