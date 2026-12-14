"""14 Dec 2026 run: movers of Fri 11 Dec 2026. No 11 Dec reporters had a release text, and the older missing reporters
(CHWY, AVAV, NAVN, LULU, GME, UNFI, WLY, BIRK, UEC) still have none, so there are no earnings notes this run.
Skipped as unconfirmed: MGRT, IEP, MMYT, IREN, CIFR (no identified company news or cause)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M
M.day('2026-12-11')

OIL = [{'title': 'Reuters via SRN News, Oil falls after US House vote to curb Iran war, Netanyahu ouster, 11 Dec 2026', 'url': 'https://srnnews.com/oil-falls-after-us-house-vote-to-curb-iran-war-netanyahu-ouster/'},
       {'title': 'Finviz, US airline shares rise as Brent and WTI crude prices fall more than 5% amid Middle East developments, 11 Dec 2026', 'url': 'https://finviz.com/news/432722/us-airline-shares-rise-as-brent-and-wti-crude-prices-fall-more-than-5-amid-middle-east-developments'}]

M.mv('GME', 'GameStop sinks 17.6% after filing that it may issue up to 600 million new shares',
 'GameStop fell 17.6% to $20.80 on Friday after the company said in a filing that it is considering issuing up to 600 million new shares, more than doubling its share count, partly to help fund its proposed takeover of eBay.',
 ['In a Form 8-K filed on Thursday GameStop said it may offer up to 600 million additional Class A shares. It has just over 500 million shares outstanding, so a full offering would take the count above 1.1 billion and cut existing holders’ ownership by more than half. The company said proceeds could be used for general corporate purposes, including part of the cash for an eBay acquisition, other deals, debt repayment and capital spending.',
  'Chief executive Ryan Cohen proposed buying eBay in May in a half-cash, half-stock deal, and eBay’s board rejected it within days. GameStop has since built a stake of about 43.4 million eBay shares, roughly 9.9% of the company. The filing came three days after third-quarter results in which net sales fell 9.1% to $746 million while operating income reached a record $163.7 million.'],
 src=[{'title': 'Fast Company, GameStop shares are sinking: here’s why investors are sending GME stock lower, 11 Dec 2026', 'url': 'https://fastcompany.com/91656981/gme-stock-down-today-why-gamestop-investors-are-rattled'},
      {'title': 'Proactive Investors, GameStop shares fall nearly 10% after filing to sell up to 600 million new shares, 11 Dec 2026', 'url': 'https://proactiveinvestors.com/companies/news/1103418'}],
 kind='news')

M.mv('ULCC', 'Frontier jumps 13.9% as oil falls more than 6% on hopes of an end to the Iran war',
 'Frontier Group rose 13.9% to $9.17 on Friday as airline stocks rallied after crude oil fell more than 6% to its lowest since August, following a US House vote to curb the Iran war and a change of government in Israel.',
 ['Fuel is one of the largest costs for an airline, and the war has kept oil prices high for most of the year. On Thursday the US House narrowly passed a resolution seeking to stop US military action against Iran unless Congress authorises it, and Gadi Eisenkot replaced Benjamin Netanyahu as Israel’s prime minister. Traders read both as lowering the chance of further strikes, and Brent crude fell more than 6% on Friday, Reuters reported.',
  'The whole airline group rose. As an ultra-low-cost carrier with thin margins, Frontier is among the most sensitive to fuel prices, which is why its gain was larger than those of the big network airlines.'],
 src=OIL, kind='market')

M.mv('ALK', 'Alaska Air rises 11.5% with other airlines as oil falls to its lowest since August',
 'Alaska Air Group rose 11.5% to $39.09 on Friday as airline stocks rallied after crude oil fell more than 6% to its lowest since August on hopes that the Iran war will end.',
 ['The fall in oil followed a US House vote on Thursday to curb the war and the replacement of Benjamin Netanyahu by Gadi Eisenkot as Israel’s prime minister, both of which traders saw as lowering the chance of new strikes. Jet fuel is one of an airline’s largest costs, so a lower oil price feeds directly into expected profits.',
  'Alaska, the parent of Alaska Airlines and Hawaiian Airlines, reported a third-quarter net loss of $147 million in October. There was no company announcement on Friday that explained the move beyond the sector rally.'],
 src=OIL, kind='market')

M.mv('UAL', 'United Airlines climbs 10.8% as crude oil falls more than 6% after Middle East developments',
 'United Airlines rose 10.8% to $113.19 on Friday as airline stocks rallied after crude oil fell more than 6% to its lowest since August, following a US House vote to curb the Iran war and Benjamin Netanyahu’s replacement as Israel’s prime minister.',
 ['The US House narrowly backed a resolution on Thursday seeking to stop the war unless Congress authorises hostilities, and Gadi Eisenkot’s government won approval in Israel. Analysts said both lowered the risk premium in oil, and Brent and WTI each fell more than 5% on Friday and headed for a second weekly loss.',
  'Fuel is one of the biggest costs for airlines, and the war has kept it high for most of 2026. American, Delta, Southwest and JetBlue also rose sharply on the day.'],
 src=OIL + [{'title': 'Unusual Whales, United Airlines stock jumps as oil prices slide on easing Middle East tensions, 11 Dec 2026', 'url': 'https://unusualwhales.com/news/united-airlines-stock-jumps-oil-prices-slide-2026-12-11'}],
 kind='market')

M.mv('ALGT', 'Allegiant rises 10.6% as airline stocks rally on the sharp fall in oil',
 'Allegiant Travel rose 10.6% to $95.34 on Friday as airline stocks rallied after crude oil fell more than 6% to its lowest since August on hopes that the Iran war will end.',
 ['Oil fell after the US House voted on Thursday to curb the war and Gadi Eisenkot replaced Benjamin Netanyahu as Israel’s prime minister, which traders read as lowering the chance of new strikes. Lower oil means cheaper jet fuel, one of the largest costs for an airline.',
  'Allegiant, a low-cost carrier that flies leisure travellers from smaller US cities, rose with the rest of the sector, including United, American, Delta and JetBlue; there was no company announcement on the day that explained the move.'],
 src=OIL, kind='market')

M.mv('SHOP', 'Shopify jumps 10.3% after JPMorgan names it a top internet idea for 2027',
 'Shopify rose 10.3% to $161.28 on Friday, one of the biggest gains in the Nasdaq-100, after JPMorgan named it among its top internet ideas for 2027 and as Meta’s Muse shopping agent, which checks out through Shopify’s Shop Pay, topped the iPhone app charts in the European Union.',
 ['JPMorgan picked Shopify among its best internet ideas for 2027, TIKR reported, and Morningstar raised its rating of the company’s competitive moat to wide. Wix, another platform for online stores, rose about 7%.',
  'Meta launched its Muse AI shopping agent in the EU on December 7, and by December 10 it was the most downloaded free iPhone app in all 27 EU countries. Muse completes purchases through Shop Pay, so its success brings orders to Shopify merchants. In the third quarter merchants sold $119.1 billion of goods on Shopify, up 29%. Technology stocks also rebounded on Friday after a sharp fall the day before.'],
 src=[{'title': 'TIKR, Shopify soars 10% on JPMorgan’s top 2027 pick as Meta’s Muse tops EU app charts, 11 Dec 2026', 'url': 'https://www.tikr.com/blog/shopify-soars-10-on-jpmorgans-top-2027-pick-as-metas-muse-tops-eu-app-charts'},
      {'title': 'Unusual Whales, Shopify stock jumps, among Nasdaq-100 leaders as tech rebounds, 11 Dec 2026', 'url': 'https://unusualwhales.com/news/shopify-stock-jumps-nasdaq-rebound-sales-tax-2026-12-11'}],
 kind='analyst')

M.mv('FIZZ', 'National Beverage falls 11.2% as aluminium and tariffs cut its quarterly profit by more than a quarter',
 'National Beverage fell 11.2% to $35.19 on Friday after second-quarter earnings per share fell to $0.36 from $0.49, even though net sales rose 8% to $311 million, because higher aluminium costs and tariffs cut its gross margin.',
 ['The LaCroix maker reported after the close on Thursday. Net sales for the quarter to October 31 were $310.9 million, up 8% from $288.3 million, and case volume grew 4%. Net income fell to $33.6 million from $46.4 million.',
  'The company said higher packaging costs, mainly aluminium, cut its gross margin by more than 760 basis points, and that fuel and freight costs also rose. It said recent falls in aluminium futures and price increases should improve margins in coming quarters. Cash was $127 million after a $304 million special dividend paid in July.'],
 src=[{'title': 'National Beverage, second quarter results (Business Wire), 10 Dec 2026', 'url': 'https://finviz.com/news/432593/national-beverage-corp-reports-second-quarter-volume-and-continued-sales-growth'}],
 kind='earnings')

M.mv('SSL', 'Sasol falls 10.2% as crude oil drops more than 6% on hopes of an end to the Iran war',
 'Sasol fell 10.2% to $10.59 on Friday, after opening sharply lower, as crude oil fell more than 6% to its lowest since August following a US House vote to curb the Iran war and a change of government in Israel.',
 ['The South African fuels and chemicals group makes much of its profit from turning coal and gas into liquid fuels, so its earnings rise and fall with the oil price. Its shares had more than doubled this year as the war pushed oil higher, and analysts had named a fall in oil as the main risk to the rally.',
  'The shares closed at $11.79 on Thursday and opened at $10.65 on Friday. Brent crude fell more than 6% after the US House narrowly passed a resolution to stop the war unless Congress authorises it and Gadi Eisenkot replaced Benjamin Netanyahu as Israel’s prime minister.'],
 src=OIL + [{'title': 'MarketBeat, Sasol shares gap down, 11 Dec 2026', 'url': 'https://www.marketbeat.com/instant-alerts/price-sasol-nyse-ssl-shares-gap-down-time-to-sell-2026-12-11/'},
            {'title': 'allAfrica, Sasol shares surge almost 120 percent as oil rally boosts turnaround, 7 Oct 2026', 'url': 'https://allafrica.com/stories/202610070110.html'}],
 kind='market')
print('done')
