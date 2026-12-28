"""28 Dec 2026 run: movers of Thu 24 Dec 2026 (half-day session, closed 13:00 ET; markets shut Fri 25 Dec).
Only one company above $2B of market value moved 10% or more (movers.py on the prices branch and the overnight
quotes-based raw file agree): MAAS (Maase) +18.94% to $24.30. It is left out: the reports dated 24 Dec point only to
older company news (a supply framework announced 8 Dec, a services deal behind the 2 Dec jump) and no announcement or
filing of its own on 23-24 Dec, so the cause is not confirmed by two sources of that day. No earnings note: no company in
our coverage reported after the close on 23 Dec or before the open on 24 Dec (KB Home and Paychex are done, Conagra
reports on 6 Jan 2027, FedEx moved to a calendar year and reports in early 2027)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mover_note as M

M.day('2026-12-24')
print('done: no movers with a cause of their own on 2026-12-24')
