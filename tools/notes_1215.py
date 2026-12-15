"""15 Dec 2026 run: movers of Mon 14 Dec 2026, and the Oracle fiscal Q2 2027 earnings note (reported 14 Dec after the close).
The older missing reporters (CHWY, AVAV, NAVN, LULU, GME, UNFI, WLY, BIRK, UEC, FIZZ) still have no release text.
Skipped as unconfirmed: USAR, MGRT, MAAS, TSAT (no identified company news or cause on 14 Dec)."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M, earnings_note as E
M.day('2026-12-14')

M.mv('ORKA', 'Oruka Therapeutics jumps 16.3% after one-year psoriasis data support once-a-year dosing',
 'Oruka Therapeutics rose 16.3% to $109.37 on Monday after 52-week results from its Phase 2a EVERLAST-A trial showed that most patients whose skin had cleared kept clear skin for a year without further doses of ORKA-001.',
 ['Of the patients whose skin was completely clear at week 28 and who received no further active doses, 25 of 28, or 89%, still had completely clear skin at week 52. Among all patients first assigned to ORKA-001, 71% had completely clear skin at week 52 and 90% had at least a 90% improvement in disease severity. The company reported no serious or severe side effects between weeks 28 and 52 and said the results support dosing as rarely as once a year.',
  'The trial enrolled 84 patients with moderate-to-severe plaque psoriasis. Oruka plans to start Phase 3 testing in the first quarter of 2027. The shares opened about 11% higher, traded as high as about $119 during the day, a new 52-week high, and closed up 16.3% from Friday’s $94.07.'],
 src=[{'title': 'BioPharma Dive, Oruka psoriasis drug shows potential for once-yearly dosing, 14 Dec 2026', 'url': 'https://www.biopharmadive.com/news/oruka-psoriasis-drug-long-term-results-everlast-skyrizi/877202/'},
      {'title': 'Proactive Investors, Oruka Therapeutics climbs on psoriasis trial results, 14 Dec 2026', 'url': 'https://www.proactiveinvestors.com/companies/news/1103507/oruka-therapeutics-climbs-20-psoriasis-trial-results-1103507.html'}],
 kind='news')

M.mv('SLS', 'SELLAS falls 14.5% after early leukemia data for SLS009 despite an 89% response rate in a small subgroup',
 'SELLAS Life Sciences fell 14.5% to $14.15 on Monday after reporting preliminary Phase 2 data for its leukemia drug SLS009, reversing an early gain even though the drug combination showed higher response rates than the control group.',
 ['In newly diagnosed patients with TP53-mutated acute myeloid leukaemia, 8 of 9 patients on SLS009 combined with azacitidine and venetoclax responded, 89%, against 4 of 10, or 40%, in the control group. Across all 39 evaluable patients the response rate was 75% against 63%. The company reported no high-grade non-blood side effects related to SLS009.',
  'The subgroup was small and the results are preliminary. The shares had risen sharply since November, when SELLAS reported that its leukaemia vaccine extended survival in a late-stage trial and then raised $172.5 million at $13 a share. They had closed at $16.56 on Friday.'],
 src=[{'title': 'Seeking Alpha, SELLAS Life Sciences drops 10% as preliminary Phase 2 data show 89% response rate, 14 Dec 2026', 'url': 'https://seekingalpha.com/news/4682207-sellas-life-sciences-drops-10-percent-as-preliminary-phase-2-data-show-89-percent-response'},
      {'title': 'IBTimes, Why is SELLAS stock falling today?, 14 Dec 2026', 'url': 'https://www.ibtimes.com.au/sellas-shares-fall-after-leukemia-drug-data-1880486'}],
 kind='news')

M.mv('PRM', 'Perimeter Group rises 11.5% after S&P says it will join the S&P SmallCap 600',
 'Perimeter Group rose 11.5% to $31.50 on Monday after S&P Dow Jones Indices said on Friday evening that the company will replace Organon in the S&P SmallCap 600 index before the open on Wednesday, 16 December.',
 ['Funds that track the index have to hold the shares by the time the change takes effect, which creates a one-off wave of demand. The announcement came after Friday’s close, when the stock ended at $28.25, and the shares rose more than 5% before the open on Monday.',
  'Perimeter, which changed its name from Perimeter Solutions in November, makes fire retardants and specialty products. It traded as high as about $33 during the day before closing up 11.5%.'],
 src=[{'title': 'Investing.com, Perimeter Group stock jumps on S&P SmallCap 600 addition, 14 Dec 2026', 'url': 'https://www.investing.com/news/stock-market-news/perimeter-group-stock-jumps-on-sp-smallcap-600-addition-93CH-5085118'},
      {'title': 'Tickeron, Why is Perimeter Group stock up today?, 14 Dec 2026', 'url': 'https://tickeron.com/blogs/why-is-perimeter-group-inc-prm-stock-up-14-34-today-63609/'}],
 kind='news')

E.note('ORCL', '2026-12-14', 'Q2 FY2027',
 'Oracle’s revenue rises 38% to $22.1 billion and cloud revenue 80%, but quarterly free cash flow is minus $24.4 billion',
 'Oracle’s revenue rose 38% to $22.09 billion in the quarter to November 30, above the roughly $21.3 billion expected, and adjusted EPS was $2.04 against $1.89 expected. Cloud infrastructure revenue grew 146%. Capital spending of $30.8 billion left free cash flow at minus $24.4 billion, and remaining performance obligations fell to $638 billion from $664 billion in August.',
 ['Revenue for the second quarter of fiscal 2027 was $22.09 billion, up 38% from $16.06 billion. Cloud revenue rose 80% to $14.33 billion: cloud infrastructure grew 146% to $10.04 billion and cloud applications 10% to $4.29 billion. Software revenue fell 4% to $5.64 billion, hardware 7% to $723 million and services 2% to $1.40 billion.',
  'GAAP operating income rose 57% to $7.43 billion, but GAAP net income fell 19% to $4.96 billion and GAAP EPS 25% to $1.58, because the year-earlier quarter included a $2.7 billion pre-tax gain from selling the Ampere stake. Adjusted EPS fell 10% to $2.04 from $2.26; Oracle says it rose 33% excluding that gain. Diluted shares rose to 3.09 billion from 2.92 billion.',
  'Operating cash flow was $6.41 billion and capital spending $30.83 billion, leaving free cash flow of minus $24.42 billion, against minus $5.40 billion in the first quarter. Over the last four quarters capital spending was $94.5 billion and free cash flow minus $43.2 billion. Remaining performance obligations were $638 billion, up $115 billion from a year earlier but down from $664 billion at the end of August.'],
 ['Oracle guides third-quarter revenue growth of 36% to 40% in dollars, cloud growth of 75% to 81% and adjusted EPS of $2.03 to $2.11. It reaffirmed fiscal 2027 revenue above $90 billion, adjusted EPS above $8.10, capital spending of $90 billion to $95 billion with a net cash outlay of about $70 billion, and free cash flow of about minus $5 billion in the second half.',
  'In the quarter Oracle raised $20 billion, about $10 billion from 86.2 million new shares at $116 and $10 billion of senior notes, and it expects to defer about $110 billion of upfront cash outlays through $40 billion of contracted customer prepayments, customer-provided hardware and other arrangements. It says it is fully funded for its fiscal 2027 to 2030 investment cycle, excluding refinancing of existing debt, and expects to return to positive free cash flow by the second half of fiscal 2028. It signed $42 billion of new cloud infrastructure contracts in the quarter, including with Google and Meta, and the quarterly dividend stays at $0.50.'],
 ['The revenue beat came almost entirely from cloud infrastructure, where Oracle delivered data-centre capacity early, including its gigawatt-scale Abilene campus. The traditional software, hardware and services businesses all shrank.',
  'The cost of that growth is in the cash flow statement: capital spending was nearly five times operating cash flow in the quarter. Oracle is funding the gap with new shares, new debt and money from customers and suppliers, which is why the share count is up almost 6% in a year.',
  'The fall in remaining performance obligations, despite $42 billion of new contracts, is the number the quarter’s $22.1 billion of revenue does not explain on its own. The shares rose more than 6% at one point in after-hours trading and were about 3.6% higher at $102.17 later in the evening.'],
 'Remaining performance obligations, the size of capital spending against operating cash flow, and whether free cash flow improves to about minus $5 billion in the second half as guided.')

for t, d, qk, src in [('ORCL', '2026-12-14', 'Nov/2026', 'https://www.sec.gov/Archives/edgar/data/1341439/000119312526495937/orcl-ex99_1.htm')]:
    p = os.path.join(E.SRC, t, d + '.json'); n = json.load(io.open(p, encoding='utf-8'))
    n['qk'] = qk; n['src'] = src
    io.open(p, 'w', encoding='utf-8').write(json.dumps(n, ensure_ascii=False))
print('done')
