"""22 Dec 2026 run: movers of Mon 21 Dec 2026. No new earnings notes: Paychex reports before the open on 22 Dec, Conagra on
6 Jan 2027, KB Home after the close on 22 Dec; FedEx now reports on a calendar year. Left out because no cause was found:
COCO (-12.32%, no company news; it gave back Friday's analyst-driven gain) and MBX (-11.48%, no company news). None of the
new Nasdaq-100 members in our data moved 10% or more (GM +7.44%); Anthropic is not yet in our price data."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

M.day('2026-12-21')
M.mv('VKTX', 'Viking Therapeutics falls 27.72% after AbbVie licenses a rival obesity drug instead',
 'Viking Therapeutics fell 27.72% to $28.03 on Monday after AbbVie agreed to license an experimental obesity drug from China’s Guangdong Raynovent Biotech, cooling the takeover hopes that had lifted Viking earlier in December.',
 ['Viking’s shares had risen earlier in the month on speculation that AbbVie wanted to acquire the company for its obesity candidate VK2735. Instead, AbbVie took the rights outside Greater China to Raynovent’s RAY1225, a GLP-1/GIP drug, paying $150 million at signing with up to $2.05 billion more in milestone payments plus royalties.',
  'Viking had closed at $38.78 on Friday, after a gain of about 48% over the previous month. The company has no approved product; Phase 3 results for injectable VK2735 are expected in the second half of 2027.'],
 src=[{'title': 'Yahoo Finance (Proactive), Viking Therapeutics plunges 21% as AbbVie obesity deal dents takeover hopes, 21 Dec 2026', 'url': 'https://finance.yahoo.com/healthcare/articles/viking-therapeutics-plunges-21-abbvie-144200185.html'},
      {'title': 'Yahoo Finance (GuruFocus), Why Viking Therapeutics shares are plunging today, 21 Dec 2026', 'url': 'https://finance.yahoo.com/healthcare/articles/why-viking-therapeutics-shares-plunging-181243682.html'},
      {'title': 'The Company Chronicle, Viking sinks 28% as AbbVie pays $150 million upfront for a rival obesity drug from China, 21 Dec 2026', 'url': 'https://thecompanychronicle.com/story/viking-falls-abbvie-raynovent-obesity-deal-december-21-2026'}],
 kind='news')

M.mv('ASTS', 'AST SpaceMobile jumps 16.75% as the AT&T, T-Mobile and Verizon venture picks it as first satellite partner',
 'AST SpaceMobile rose 16.75% to $32.83 on Monday after the joint venture of AT&T, T-Mobile and Verizon, set up to remove mobile dead zones in the US, chose it as its first strategic direct-to-device satellite partner.',
 ['The partnership is an agreement in principle and still needs definitive contracts; it is not exclusive. Commercial service is targeted for 2027, subject to satellite launches and regulatory approvals. The shares reached $35.46 during the day, 26.1% above Friday’s close of $28.12.',
  'About 54.7 million shares traded, roughly three times the usual volume. Even after the jump the stock remains more than 50% lower than at the start of 2026.'],
 src=[{'title': 'Yahoo Finance (Investing.com), AST SpaceMobile shares leap on AT&T, T-Mobile, Verizon satellite partnership, 21 Dec 2026', 'url': 'https://finance.yahoo.com/markets/stocks/articles/ast-spacemobile-shares-leap-t-144340455.html'},
      {'title': 'Seeking Alpha, AST SpaceMobile surges on satellite partnership with major U.S. wireless carriers, 21 Dec 2026', 'url': 'https://seekingalpha.com/news/4685231-ast-spacemobile-surges-on-satellite-partnership-with-major-u-s-wireless-carriers'},
      {'title': '24/7 Wall St., AST SpaceMobile stock jumps 26% after AT&T, Verizon and T-Mobile pick it as their satellite partner, 21 Dec 2026', 'url': 'https://247wallst.com/investing/2026/12/21/ast-spacemobile-stock-jumps-26-after-att-verizon-and-t-mobile-pick-it-as-their-satellite-partner/'}],
 kind='news')

M.mv('RIVN', 'Rivian rises 10.26% as car stocks rally on a Goldman Sachs industry outlook',
 'Rivian Automotive rose 10.26% to $13.86 on Monday, its fourth gain in a row, as car makers including General Motors and Ford climbed after Goldman Sachs forecast a 20% rise in global auto industry operating profit in 2027.',
 ['Rivian itself released no news on the day, and the Goldman Sachs note did not single it out. Coverage also pointed to continued interest in Rivian’s self-driving plans, including its robotaxi work with Uber, and to the broad rise in the market.',
  'Rivian had closed at $12.57 on Friday. About 45.6 million shares changed hands, roughly 50% more than the 30-day average of 30.6 million, as the stock reached its highest level since November.'],
 src=[{'title': 'Benzinga, Rivian stock surges after strong profit forecast, 21 Dec 2026', 'url': 'https://www.benzinga.com/trading-ideas/movers/26/12/64355551/rivian-stock-surges-after-strong-profit-forecast'},
      {'title': 'The Motley Fool, Stock Market Today, Dec. 21: Rivian jumps amid autonomy and Santa Claus rally optimism', 'url': 'https://www.fool.com/coverage/stock-market-today/2026/12/21/stock-market-today-dec-21-rivian-jumps-amid-autonomy-and-santa-claus-rally-optimism/'},
      {'title': 'aktiencheck.de, Rivian stock jumps: what is behind the auto rally, 21 Dec 2026', 'url': 'https://aktiencheck.de/en/artikel/rivian-aktie-springt-auto-rally-goldman-sachs-21-12-2026'}],
 kind='news')

M.mv('ONDS', 'Ondas rises 10.04% as its Army counter-drone contract keeps lifting the stock',
 'Ondas rose 10.04% to $5.15 on Monday, extending a rally that began after its DZYNE Technologies unit won a US Army counter-drone contract worth up to $500 million.',
 ['The Army awarded the contract on 17 December; it runs through December 2029 and the $500 million is a ceiling, not guaranteed revenue. The first order covers Dronebuster systems. On Monday Oppenheimer called the award a major win for the company.',
  'Ondas had closed at $4.68 on Friday, and the shares had touched a 52-week low of $3.48 on 16 December. About 67 million shares traded on Monday. Even after the recent rise, the stock is down more than 45% in 2026.'],
 src=[{'title': 'Benzinga, What’s going on with Ondas stock Monday?, 21 Dec 2026', 'url': 'https://www.benzinga.com/trading-ideas/movers/26/12/64330941/whats-going-on-with-ondas-stock-monday-2'},
      {'title': '24/7 Wall St., Ondas jumps 11% as Oppenheimer calls the Army’s DZYNE counter-drone pick a massive win, 21 Dec 2026', 'url': 'https://247wallst.com/investing/2026/12/21/ondas-jumps-11-as-oppenheimer-calls-the-armys-dzyne-counter-drone-pick-a-massive-win-putting-it-on-track-to-snap-a-three-month-losing-streak/'},
      {'title': 'TIKR, Ondas soars 17% in a week on an Army counter-drone contract, 19 Dec 2026', 'url': 'https://www.tikr.com/blog/ondas-soars-17-in-a-week-on-an-army-counter-drone-contract-as-hegseth-says-drone-buying-is-moving-in-weeks'}],
 kind='news')
print('done')
