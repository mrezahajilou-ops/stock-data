"""21 Dec 2026 run: movers of Fri 18 Dec 2026. No new earnings notes: of the 17-18 Dec reporters, Nike, Cintas, Darden and
Carnival are already covered; FedEx, Paychex, KB Home and Conagra had not reported by 21 Dec (FedEx now reports on a calendar
year). LBTYB (+22.30%) is left out: the thinly traded Liberty Global class B shares moved with no news found to explain it."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

M.day('2026-12-18')
M.mv('RGTI', 'Rigetti jumps 17.42% as quantum computing stocks rally with technology shares',
 'Rigetti Computing rose 17.42% to $13.21 on Friday, leading a rise in quantum computing stocks on a day of broad gains in technology shares; the company itself released no news.',
 ['Other quantum computing companies moved the same way: D-Wave Quantum rose 11.80% to $10.42 and IonQ 11.10% to $36.72 in our data, and Quantinuum also gained. Market coverage on the day put the rise down to the wider technology rally rather than to company announcements.',
  'The group had already climbed earlier in December, after the National Security Agency urged organizations to move to post-quantum encryption. Rigetti had closed at $11.25 on Thursday.'],
 src=[{'title': 'TIKR, IonQ soars 9%, Quantinuum and Rigetti up 14% as quantum stocks rally with tech, 18 Dec 2026', 'url': 'https://www.tikr.com/blog/ionq-soars-9-quantinuum-and-rigetti-up-14-as-quantum-stocks-rally-with-tech'},
      {'title': 'Finviz, Quantum names form bullish cup-with-handles, 8 Dec 2026', 'url': 'https://finviz.com/news/431343/quantum-names-form-bullish-cup-with-handles-stocks-to-watch'}],
 kind='news')

M.mv('PRAX', 'Praxis falls 13.10% as the FDA publishes its letter rejecting the epilepsy drug relutrigine',
 'Praxis Precision Medicines fell 13.10% to $314.19 on Friday after the FDA published the complete response letter in which it declined to approve relutrigine, the company’s drug for two rare childhood epilepsies.',
 ['Praxis had announced the rejection after the close on 15 December, less than two weeks before the original 27 December target date for a decision. Chief executive Marcio Souza said the company was surprised and deeply disappointed and disagreed with the decision.',
  'The stock had closed at $388.65 on 15 December before the announcement, and at $361.55 on Thursday 17 December. Results of the EMERALD study of relutrigine are the next step for the drug.'],
 src=[{'title': 'Stocktwits, PRAX stock set for worst day in six months as FDA details epilepsy drug rejection, 18 Dec 2026', 'url': 'https://stocktwits.com/news-articles/markets/equity/prax-stock-set-for-worst-day-in-six-months-as-fda-details-epilepsy-drug-rejection-one-analyst-says-emerald-was-always-the-bigger-prize/cNddUaCRa5q'},
      {'title': 'Finviz, Why is Praxis Precision Medicines stock tumbling today, 16 Dec 2026', 'url': 'https://finviz.com/news/434218/why-is-praxis-precision-medicines-stock-tumbling-today'},
      {'title': 'Unusual Whales, Praxis falls 22.6% after hours as FDA issues complete response letter on relutrigine, 15 Dec 2026', 'url': 'https://unusualwhales.com/news/praxis-precision-medicines-stock-falls-after-hours-fda-complete-response-letter-relutrigine-2026-12-15'}],
 kind='news')
print('done')
