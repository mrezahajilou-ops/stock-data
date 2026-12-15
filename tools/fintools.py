"""More financial tools (Dec 2026): one engine for every stock site.

Each site's build calls fintools.build(...) with its language, page chrome (account bar + tabs), the left-to-right
flip (or identity for RTL sites), its shell() and write(). All words come from a string table: English below,
other languages in content/i18n_tools/<lang>.json (every key required; a missing key fails the build rather than
showing English on another language's site). Numbers, money and dates are formatted in the browser with Intl for
the site's locale.

Pages: a hub listing the tools (tools already on the site's home page are not repeated), and the calculators:
stock return (dividends reinvested), dividend income, compound interest, inflation (CPI-U), dividend and buyback
tracker, mortgage, retirement (FIRE), average cost, US capital gains tax (2026), savings goal. The site's existing
monthly-investing calculator is listed in the hub under its own URL.

Starred tools: fav_snippet() adds a star to each card of a tool grid (home page and hub); starred tools move first
and stay first (saved in the browser; key rz_fav_tools).
"""
import os, re, json, glob, html, subprocess

KEYS = ["sret", "div", "ci", "inf", "sy", "mtg", "fire", "avg", "cgt", "goal"]
ICON = {"sret": "📈", "div": "💵", "ci": "🔁", "inf": "🛒", "sy": "🏦", "mtg": "🏠", "fire": "🏖️", "avg": "⚖️", "cgt": "🧾", "goal": "🎯", "monthly": "🗓️"}
HUB_ORDER = ["sret", "div", "ci", "inf", "sy", "mtg", "fire", "avg", "cgt", "goal", "monthly"]

# ---------------------------------------------------------------------------------------------------------- English
EN = {
 "_loc": "en-US", "_dir": "ltr",
 "url_hub": "/tools/", "url_sret": "/tools/stock-return-calculator/", "url_div": "/tools/dividend-income-calculator/",
 "url_ci": "/tools/compound-interest-calculator/", "url_inf": "/tools/inflation-calculator/", "url_sy": "/tools/shareholder-yield/",
 "url_mtg": "/tools/mortgage-calculator/", "url_fire": "/tools/retirement-calculator/", "url_avg": "/tools/average-cost-calculator/",
 "url_cgt": "/tools/capital-gains-tax-calculator/", "url_goal": "/tools/savings-goal-calculator/",
 # shared
 "tab": "More tools", "new": "New", "share": "🔗 Copy a link to this result", "copied": "✅ Link copied", "edu": "Educational only, not investment advice.",
 "edu_fin": "Educational only, not financial advice.", "yr": "Yr {0}", "now": "Now", "year_n": "Year {0}", "month_n": "Month {0}",
 "optional": "optional", "fav_add": "Star this tool: it will always show first for you", "fav_rm": "Remove the star",
 "fav_on": "⭐ Starred: this tool now shows first for you", "fav_off": "Star removed", "fav_hint": "Tap ☆ on any tool to keep your favourites first",
 "back": "← Back",
 "acc_in": "Sign in", "acc_out": "Sign out", "acc_as": "Signed in as {0}", "acc_err": "Sign-in did not finish. Please try again.",
 "acc_nudge": "Sign in to keep your starred tools saved and first on every device.", "acc_google": "Sign in with Google",
 # hub
 "hub_title": "Free Financial Calculators for Investors", "hub_desc": "Free calculators for investors: stock return, dividend income, mortgage, retirement, capital gains tax, compound interest, inflation and more. No sign-up needed.",
 "hub_h1": "🧰 More financial tools", "hub_sub": "Free calculators for investors: what a stock really returned, what monthly investing grows to, mortgage payments, retirement, taxes on gains, dividend income and inflation. No sign-up needed.",
 "hub_note": "These tools are educational, not investment advice.", "home_card": "More financial tools",
 "home_card_d": "Stock return, dividend income, mortgage, retirement, inflation and more calculators.",
 "monthly_name": "Monthly investing calculator", "monthly_d": "What a fixed amount invested every month could grow to over 10, 20, 30 and 50 years.",
 # card names and one-line descriptions
 "n_sret": "Stock return calculator", "d_sret": "If you had invested in a stock up to 10 years ago, what would it be worth today, with and without dividends?",
 "n_div": "Dividend income calculator", "d_div": "How much yearly and monthly income a dividend portfolio pays, and how it grows.",
 "n_ci": "Compound interest calculator", "d_ci": "Watch savings grow with compound interest, regular deposits and time.",
 "n_inf": "Inflation calculator", "d_inf": "What a dollar from any year since 1977 is worth in today’s money.",
 "n_sy": "Dividend and buyback tracker", "d_sy": "How much cash the 500 largest US companies return to shareholders.",
 "n_mtg": "Mortgage calculator", "d_mtg": "Monthly payment with taxes and insurance, total interest and the payoff schedule, at today’s average rate.",
 "n_fire": "Retirement and FIRE calculator", "d_fire": "How much you need to retire, and the age your savings can pay for the life you want.",
 "n_avg": "Average cost calculator", "d_avg": "Your average price across several buys, profit or loss, and what buying more does to it.",
 "n_cgt": "Capital gains tax calculator", "d_cgt": "US federal tax on selling stocks, short and long term, with 2026 brackets.",
 "n_goal": "Savings goal calculator", "d_goal": "How much to save each month to reach a goal, or how long it takes.",
 # page titles and meta descriptions
 "t_sret": "Stock Return Calculator With Dividends Reinvested", "m_sret": "If you had invested in any US stock up to 10 years ago, what would it be worth today? Total return with dividends reinvested, yearly return and worst fall.",
 "t_div": "Dividend Income Calculator: Monthly Income From Dividends", "m_div": "How much dividend income would your portfolio pay each month and year? Use a stock's real yield and dividend growth, with reinvesting and monthly additions.",
 "t_ci": "Compound Interest Calculator With Monthly Deposits", "m_ci": "Free compound interest calculator: starting amount, monthly deposits, rate and years, with yearly, monthly or daily compounding and a year-by-year table.",
 "t_inf": "Inflation Calculator: US Dollar Value Since 1977 (CPI)", "m_inf": "What is a dollar from any month since 1977 worth today? US inflation calculator using the official CPI-U, with total and average yearly inflation.",
 "t_sy": "Shareholder Yield: Dividends and Buybacks of the 500 Largest US Stocks", "m_sy": "How much cash the 500 largest US companies returned to shareholders in their last fiscal year through dividends and buybacks, with dividend, buyback and shareholder yield.",
 "t_mtg": "Mortgage Calculator With Taxes and Insurance", "m_mtg": "Monthly mortgage payment with property tax, insurance, PMI and HOA, total interest and a year-by-year payoff table, starting at today's average US rate.",
 "t_fire": "Retirement Calculator: How Much Do I Need to Retire? (FIRE)", "m_fire": "How much money you need to retire with the 4% rule, and the age your savings get there, in today's dollars. Free FIRE calculator.",
 "t_avg": "Stock Average Cost Calculator: Average Down Price", "m_avg": "Average price per share across several buys, profit or loss at today's price, and how many shares to buy to average down to a target.",
 "t_cgt": "Capital Gains Tax Calculator 2026: Stocks, Short and Long Term", "m_cgt": "Estimate US federal tax on stock sales in 2026: long-term 0%, 15%, 20% brackets, short-term ordinary rates and the 3.8% NIIT, by filing status.",
 "t_goal": "Savings Goal Calculator: How Much to Save Each Month", "m_goal": "How much to save each month to reach a savings goal by a date, or how long it takes at the amount you can save, with interest.",

 # ---- stock return
 "sret_sub": "If you had invested in a stock up to 10 years ago, what would it be worth today? See the result with dividends reinvested and on price alone, with the yearly return and the worst fall along the way.",
 "sret_ticker": "Stock ticker", "sret_amt": "Amount invested ($)", "sret_once": "one-time purchase", "sret_add": "Add every month ($)",
 "sret_from": "Invested in", "sret_close": "at that month’s closing price", "sret_today": "Your investment today",
 "sret_l_div": "With dividends reinvested", "sret_l_px": "Price only", "sret_l_in": "Money put in", "sret_aria": "Value of the investment over time",
 "sret_how": "How it is calculated: prices are monthly closes, adjusted for stock splits. Dividends are estimated from each fiscal year’s cash dividends per share (paid in four equal quarterly amounts) and reinvested at the month’s closing price. Taxes, trading fees and inflation are not included, so a real account will differ slightly. Past returns do not predict future returns. This tool is educational, not investment advice.",
 "sret_none": "No price history for {0}. Try another US stock ticker.",
 "sret_head": "{0} in <b>{1}</b> in {2} is worth today", "sret_head_m": "{0} in <b>{1}</b> in {2} plus {3} a month is worth today",
 "sret_tot": "Total return <b class=\"{1}\">{0}</b>", "sret_cagr": "<b>{0}</b> a year", "sret_asof": "value on {0}",
 "sret_m_div": "With dividends reinvested", "sret_m_px": "Price only", "sret_m_got": "Dividends received", "sret_m_dd": "Worst fall along the way", "sret_m_none": "none",
 "sret_i_div": "Reinvesting dividends added {0} to the result: the {1} of dividends bought more shares, which then rose with the price and paid dividends of their own. ",
 "sret_i_nodiv": "{0} paid no dividends over this period, so the whole result comes from the share price. ",
 "sret_i_dd": "Along the way the investment fell {0} from its high (worst point {1}); holding through that fall was part of earning this return.",
 "sret_t_div": "With dividends", "sret_t_px": "Price only", "sret_t_in": "Put in", "sret_share_t": "Stock return calculator",

 # ---- dividend income
 "div_sub": "How much income would your money pay in dividends, this year and in 10, 20 or 30 years? Pick a stock to fill in its real yield and dividend growth, or type your own numbers.",
 "div_stock": "Stock (optional)", "div_ph": "e.g. KO, O, JNJ", "div_amt": "Amount invested ($)", "div_start": "starting portfolio",
 "div_add": "Add every month ($)", "div_addn": "new money each month", "div_yrs": "Years", "div_yrsn": "1 to 50",
 "div_y": "Dividend yield (%)", "div_yn": "yearly dividends ÷ price", "div_g": "Dividend growth (% a year)", "div_gn": "how fast the payout rises",
 "div_pg": "Share price growth (% a year)", "div_pgn": "excluding dividends", "div_d": "Dividends", "div_ri": "Reinvest", "div_cash": "Take as cash",
 "div_aria": "Dividend income per year", "div_leg": "Dividend income in the year",
 "div_h2": "How the dividend income is calculated",
 "div_p1": "Each month the portfolio receives one twelfth of its yearly dividend: the dividend yield you entered, applied to what you paid for the shares, with the payout per share rising by the dividend growth rate each year. Reinvested dividends buy more shares at the current price; dividends taken as cash do not grow the portfolio.",
 "div_p2": "A stock’s yield and growth come from its reports: dividends per share over the last 12 months divided by today’s price, and the average yearly change in dividends per share over the last five fiscal years. Taxes on dividends are not included. Companies can cut or stop dividends, so treat the result as an illustration, not a forecast.",
 "div_nodata": "No dividend data for {0}", "div_info": "{0} · yield {1}", "div_info_g": " · 5-yr growth {0}",
 "div_k": "Yearly dividend income in year <b>{0}</b>", "div_sub2": "about <b>{0}</b> a month · first year: {1} ({2} a month)",
 "div_m_val": "Portfolio value", "div_m_in": "Money you put in", "div_m_ri": "Dividends reinvested", "div_m_cash": "Dividends taken as cash", "div_m_yoc": "Income ÷ money put in",
 "div_i": "Your dividend income grows {0}× from the first year to year {1}", "div_i_ri": ", helped by reinvested dividends buying more shares", "div_i_m": " and by the {0} you add each month",
 "div_t_inc": "Dividend income", "div_t_mo": "Per month", "div_t_val": "Portfolio", "div_share_t": "Dividend income calculator",

 # ---- compound interest
 "ci_sub": "See how a starting amount and regular deposits grow when the interest earns interest too. Change any number and the chart and year-by-year table update.",
 "ci_p": "Starting amount ($)", "ci_c": "Deposit every month ($)", "ci_r": "Interest rate (% a year)", "ci_n": "Years", "ci_nn": "1 to 60",
 "ci_f": "Interest added", "ci_f1": "Yearly", "ci_f4": "Quarterly", "ci_f12": "Monthly", "ci_f365": "Daily",
 "ci_aria": "Growth of savings with compound interest", "ci_l_v": "Total value", "ci_l_in": "Money put in",
 "ci_th_y": "Year", "ci_th_in": "Put in", "ci_th_i": "Interest that year", "ci_th_ti": "Total interest", "ci_th_v": "Value",
 "ci_h2": "How compound interest works",
 "ci_p1": "With compound interest, the interest you earn is added to your balance and earns interest itself. The formula for a single amount is A = P × (1 + r/n)<sup>n×t</sup>, where P is the starting amount, r the yearly rate, n how many times a year interest is added and t the number of years. Monthly deposits are added at the end of each month.",
 "ci_p2": "The rule of 72 gives a quick check: divide 72 by the yearly rate to get roughly how many years it takes money to double. At 7%, that is about 10 years. Taxes and inflation are not included.",
 "ci_k": "Your money after <b>{0}</b> years", "ci_sub2": "You put in <b>{0}</b> · interest earned <b class=\"up\">{1}</b> · effective yearly rate {2}",
 "ci_i": "Interest makes up {0} of the final balance. At {1} a year, money doubles in about {2} years.",
 "ci_t_v": "Value", "ci_t_in": "Put in", "ci_t_i": "Interest", "ci_share_t": "Compound interest calculator",

 # ---- inflation
 "inf_sub": "What is a dollar from any month since 1977 worth today? Enter an amount and two dates to see how much prices rose, using the official US consumer price index (CPI-U).",
 "inf_a": "Amount ($)", "inf_from": "From", "inf_to": "To", "inf_sw": "⇄ Swap dates", "inf_latest": "latest CPI: {0}",
 "inf_aria": "What the amount buys over time", "inf_leg": "Amount needed to buy the same things",
 "inf_h2": "Where the numbers come from",
 "inf_p1": "The calculator uses the Consumer Price Index for All Urban Consumers (CPI-U, not seasonally adjusted) published monthly by the US Bureau of Labor Statistics. The value of an amount in another month is the amount × CPI in the second month ÷ CPI in the first month. The average yearly rate is the compound rate that turns one CPI value into the other over the period.",
 "inf_p2": "CPI measures the price of a typical basket of goods and services for city households. Your own inflation can differ depending on what you buy, where you live and how much you spend on rent, food or fuel.",
 "inf_k": "{0} in {1} has the same buying power as", "inf_v": "{0} in {1}",
 "inf_rose": "Prices rose <b>{0}</b>", "inf_fell": "Prices fell <b>{0}</b>", "inf_avg": " · average <b>{0}</b> a year over {1} years",
 "inf_m": "{0} in {1}", "inf_today": "today", "inf_share_t": "Inflation calculator",

 # ---- shareholder yield
 "sy_sub": "How much cash the {0} largest US companies returned to shareholders in their last fiscal year, through dividends and share buybacks, and what that is as a share of today’s market value (shareholder yield).",
 "sy_k": "Returned to shareholders by these {0} companies in their last fiscal year", "sy_parts": "dividends <b>{0}</b> · buybacks <b>{1}</b> · <b>{2}</b> of their combined market value",
 "sy_all": "All sectors", "sy_find": "Find a ticker or name", "sy_cnt": "{0} companies", "sy_fy": "FY to {0}",
 "sy_th": ["Company", "Market value", "Dividends", "Buybacks", "Total returned", "Dividend yield", "Buyback yield", "Shareholder yield"],
 "sy_h2": "How to read this table",
 "sy_p1": "Dividends and buybacks are the cash paid out in the company’s last full fiscal year, from its annual report (10-K) filed with the SEC; the year end is shown under each name. Buybacks are the gross amount spent repurchasing shares; shares issued to employees are not netted out, so a company that buys back stock mainly to offset stock-based pay can show a high buyback yield while its share count barely falls. Market value is today’s.",
 "sy_p2": "Shareholder yield = (dividends + buybacks) ÷ market value. A high figure can come from a falling share price or a one-off payout, so it says how much cash went back to owners, not whether a stock is cheap. Click a column to sort.",

 # ---- mortgage
 "mtg_sub": "Your monthly mortgage payment with principal, interest, property tax, insurance and mortgage insurance, the total interest over the loan and how the balance falls year by year.",
 "mtg_hp": "Home price ($)", "mtg_dp": "Down payment (%)", "mtg_r": "Interest rate (%)", "mtg_tm": "Loan term", "mtg_yr": "{0} yr",
 "mtg_tx": "Property tax (% a year)", "mtg_txn": "of the home price", "mtg_ins": "Home insurance ($ a year)", "mtg_hoa": "HOA fee ($ a month)",
 "mtg_pmi": "Mortgage insurance (% a year)", "mtg_pmin": "only while down payment &lt; 20%", "mtg_k": "Monthly payment",
 "mtg_aria": "Loan balance over time", "mtg_l_b": "Loan balance", "mtg_l_i": "Interest paid so far", "mtg_l_p": "Principal paid so far",
 "mtg_th": ["Year", "Principal paid", "Interest paid", "Balance left"],
 "mtg_h2": "How the payment is calculated",
 "mtg_p1": "Principal and interest use the standard fixed-rate formula: payment = L × r ÷ (1 − (1 + r)<sup>−n</sup>), where L is the loan, r the monthly rate and n the number of monthly payments. Property tax, home insurance, HOA fees and mortgage insurance are added on top. Mortgage insurance is charged while the loan is above 80% of the home price, as is usual for conventional loans.",
 "mtg_p2": "The starting rate is Freddie Mac’s latest weekly average for a 30-year and 15-year fixed mortgage (week of {0}). Your own rate depends on your credit score, down payment and lender.",
 "mtg_avg": "US average {0}-yr: {1}", "mtg_dpv": "{0} down · loan {1}",
 "mtg_s_pi": "principal &amp; interest <b>{0}</b>", "mtg_s_tax": "tax {0}", "mtg_s_ins": "insurance {0}", "mtg_s_hoa": "HOA {0}", "mtg_s_pmi": "mortgage insurance {0} for {1} years",
 "mtg_m_loan": "Loan amount", "mtg_m_int": "Total interest", "mtg_m_all": "Total of all payments", "mtg_m_off": "Payoff",
 "mtg_i": "Over {0} years you pay {1} in interest, {2} of the loan. Early payments are mostly interest: half the loan is paid off only after year {3}.",
 "mtg_t_b": "Balance", "mtg_t_i": "Interest paid", "mtg_t_p": "Principal paid", "mtg_share_t": "Mortgage calculator",

 # ---- retirement
 "fire_sub": "How much money do you need to stop working, and at what age will your savings get there? Based on the 4% rule from the Trinity study, in today’s money.",
 "fire_age": "Your age", "fire_sv": "Savings and investments now ($)", "fire_mo": "Invested every month ($)", "fire_sp": "Yearly spending in retirement ($)",
 "fire_spn": "in today’s money", "fire_ret": "Investment return (% a year)", "fire_retn": "before inflation", "fire_inf": "Inflation (% a year)",
 "fire_wr": "Withdrawal rate (%)", "fire_wrn": "4% = the classic rule", "fire_ss": "Other income in retirement ($ a year)", "fire_ssn": "e.g. Social Security, pension",
 "fire_aria": "Savings compared with the amount needed", "fire_l_v": "Your savings (in today’s money)", "fire_l_n": "Amount needed",
 "fire_h2": "How the retirement number is found",
 "fire_p1": "The amount you need is your yearly spending (minus any other retirement income) divided by the withdrawal rate: at 4%, that is 25 times what you spend. The 4% figure comes from the 1998 Trinity study of US stocks and bonds, which found that withdrawing 4% of a portfolio in the first year and raising it with inflation lasted 30 years in most historical periods. For retirements longer than 30 years many planners use 3.5% or less.",
 "fire_p2": "Everything is shown in today’s money: savings grow by the return minus inflation. Taxes, fees and changes in your spending are not included.",
 "fire_k": "You need about", "fire_have": "You already have enough to cover this spending", "fire_hit": "Your savings reach it at age <b>{0}</b>, in {1} years",
 "fire_never": "At these numbers your savings do not reach it by age 90", "fire_at": "Savings at {0}", "fire_inc": "Yearly income at age {0}",
 "fire_i": "To get there by age {0} instead, you would need to invest about {1} a month.",
 "fire_t_age": "Age {0}", "fire_t_v": "Savings", "fire_t_n": "Needed", "fire_share_t": "Retirement calculator",

 # ---- average cost
 "avg_sub": "Enter each time you bought a stock to get your average cost per share. Add today’s price to see your profit or loss, and see how many shares you would need to buy to bring your average down to a target.",
 "avg_th": ["Buy", "Shares", "Price per share ($)", "Cost", ""], "avg_addrow": "＋ Add a buy", "avg_rm": "Remove",
 "avg_stock": "Stock (optional)", "avg_ph": "e.g. NVDA", "avg_fill": "fills in today’s price", "avg_now": "Price now ($)", "avg_bp": "Next buy at ($)",
 "avg_bpn": "price of a new purchase", "avg_tg": "Target average ($)", "avg_tgn": "the average you want", "avg_k": "Average cost per share",
 "avg_h2": "How the average cost works",
 "avg_p1": "Average cost per share = total amount paid ÷ total shares owned. Buying more below your average lowers it; buying above raises it. To reach a target average T by buying at price P, you need (T × shares owned − total paid) ÷ (P − T) more shares, which only works when P is below T.",
 "avg_p2": "Brokers report cost basis the same way for this purpose; fees and commissions can be added to the price of each buy. Lowering your average does not change whether the stock itself is a good investment.",
 "avg_latest": "latest price {0}", "avg_noprice": "no price found for {0}", "avg_noq": "price not available, type it in",
 "avg_s": "{0} shares · total paid <b>{1}</b>", "avg_m_val": "Value now", "avg_m_pl": "Profit or loss", "avg_m_ret": "Return", "avg_m_be": "Price to break even",
 "avg_i_no": "A buy at {0} cannot bring the average down to {1}: the new price has to be below the target.", "avg_i_ok": "Your average is already {0}, at or below the target.",
 "avg_i_n": "To bring the average down to {0} you would need to buy {1} more shares at {2} (about {3}).", "avg_i_dbl": "Buying {0} more shares at {1} would make your average {2}.",

 # ---- capital gains tax
 "cgt_sub": "Estimate the US federal tax on selling stocks or funds at a profit in 2026: short-term gains are taxed like your salary, long-term gains (held more than a year) at 0%, 15% or 20%, plus the 3.8% net investment income tax for high earners.",
 "cgt_buy": "Bought for ($)", "cgt_buyn": "total cost, with fees", "cgt_sell": "Sold for ($)", "cgt_selln": "total proceeds", "cgt_hold": "Held for",
 "cgt_s": "1 year or less", "cgt_l": "More than 1 year", "cgt_st": "Filing status", "cgt_st_s": "Single", "cgt_st_j": "Married filing jointly", "cgt_st_h": "Head of household",
 "cgt_inc": "Other income this year ($)", "cgt_incn": "salary etc., before deductions", "cgt_ded": "Deductions ($)", "cgt_sd": "standard deduction: {0}",
 "cgt_k": "Estimated federal tax on this sale", "cgt_h2": "2026 long-term capital gains rates", "cgt_rate": "Rate", "cgt_upto": "up to {0}", "cgt_over": "over {0}",
 "cgt_p1": "Thresholds are for taxable income (after deductions) and come from IRS Revenue Procedure 2025-32. The gain sits on top of your other income, so part of it can fall in one rate and the rest in the next. The 3.8% net investment income tax applies to the part of investment income above $200,000 of modified adjusted gross income ($250,000 for joint filers). Short-term gains use the ordinary 2026 brackets, from 10% to 37%.",
 "cgt_p2": "Not included: state income tax, losses carried over from earlier years, the alternative minimum tax and the 28% rate on collectibles. A loss can offset gains and up to $3,000 of other income a year.",
 "cgt_note": "An estimate for education, not tax advice. Check with a tax professional before you file.",
 "cgt_loss": "This is a loss of <b>{0}</b>: it can offset other gains, and up to $3,000 a year of other income.", "cgt_zero": "No gain, no tax.",
 "cgt_ord": "taxed as ordinary income, top rate {0}", "cgt_at": "{0} at {1}", "cgt_niit": "{0} net investment income tax", "cgt_on": "on a gain of <b>{0}</b>",
 "cgt_m_g": "Gain", "cgt_m_t": "Tax", "cgt_m_r": "Rate on the gain", "cgt_m_k": "Kept after tax",
 "cgt_i": "Held for more than a year, the same gain would be taxed about {0}, saving {1}.",

 # ---- savings goal
 "goal_sub": "How much do you need to put away each month to reach a goal, a house deposit, a car or an emergency fund, by a date? Or, if you know what you can save, how long will it take?",
 "goal_mm": "How much each month?", "goal_mt": "How long will it take?", "goal_g": "Goal ($)", "goal_h": "Already saved ($)", "goal_y": "Years to reach it",
 "goal_m": "Saved every month ($)", "goal_r": "Interest or return (% a year)", "goal_rn": "savings account, bonds or stocks",
 "goal_aria": "Progress toward the goal", "goal_l_v": "Saved", "goal_l_in": "Money put in", "goal_l_g": "Goal",
 "goal_h2": "How it is calculated",
 "goal_p1": "Savings grow each month at one twelfth of the yearly rate (compounded monthly), and the monthly amount is added at the end of each month. The monthly amount needed is (goal − savings × (1 + r)<sup>n</sup>) × r ÷ ((1 + r)<sup>n</sup> − 1), with r the monthly rate and n the number of months.",
 "goal_p2": "For money you need within a few years, a savings account or Treasury bills are the usual choice, since stocks can fall just before you need the money. Taxes on interest are not included.",
 "goal_k_m": "Save each month", "goal_have": "You already have the goal.", "goal_for": "for {0} years to reach <b>{1}</b>",
 "goal_k_t": "Time to reach {0}", "goal_never": "more than 100 years", "goal_ym": "{0} yr {1} mo", "goal_y_only": "{0} yr", "goal_mo": "{0} months",
 "goal_around": "around <b>{0}</b>", "goal_more": "Save more each month or raise the return.",
 "goal_i": "Of the {0} at the end, {1} is money you put in and {2} is interest.", "goal_t_v": "Saved", "goal_t_in": "Put in", "goal_share_t": "Savings goal calculator",
}

EN.update({
 "cur": "Currency", "inf_cc": "Country",
 "inf_sub2": "What is money from an earlier month or year worth today? Pick a country, enter an amount and two dates, and see how much prices rose according to that country’s official consumer price index.",
 "inf_src": "Source: {0}.", "inf_yr": "Only yearly figures are published for this country, so the dates are years.",
 "src_bls": "US Bureau of Labor Statistics (CPI-U)", "src_oecd": "OECD, national consumer price index", "src_eu": "Eurostat, harmonised consumer price index (HICP)",
 "src_oecd_eu": "Eurostat (HICP) from 1996, national consumer price index (OECD) before that", "src_wb": "World Bank, consumer price index (yearly)",
 "mtg_mk": "Market", "mtg_us": "United States", "mtg_lins": "Loan insurance (% a year)", "mtg_linsn": "of the loan amount; 0 if none",
 "mtg_s_lins": "loan insurance {0}", "mtg_lrate": "Average rate on new home loans ({0}): {1} · {2}, ECB",
 "mtg_prate": "Central bank rate ({0}): {1} · {2}. Home-loan rates differ, so type the rate your bank offers.",
 "mtg_norate": "Type the rate your bank offers.",
 "n_mtg_l": "Mortgage calculator",
 "n_cgt_l": "Capital gains tax calculator",
 "cgt_sub_l": "Estimate the tax on selling US stocks at a profit in 2026 under your country’s rules, or switch to the US federal rules.",
 "cgt_k_l": "Estimated tax on this sale", "cgt_free": "{0} tax-free allowance",
 "cgt_loss_l": "This is a loss of <b>{0}</b>: no tax on this sale, and the loss can reduce taxable gains within your country’s rules.",
 "mtg_sub_l": "Your monthly home-loan payment with principal, interest and optional loan insurance, the total interest over the loan and how the balance falls year by year. Switch to the US market to add property tax, home insurance and mortgage insurance.",
 "inf_p1m": "Each country uses its official consumer price index: the US the CPI-U from the Bureau of Labor Statistics, euro-area countries the harmonised index (HICP) from Eurostat, and other countries their national index as collected by the OECD, or the World Bank’s yearly figures where no monthly series is available. The value of an amount at another date is the amount × index at the second date ÷ index at the first date, and the average yearly rate is the compound rate between the two.",
 "mtg_p3": "In the local mode, US property tax, home insurance, HOA fees and US mortgage insurance are left out, and you can add loan insurance as a yearly percentage of the loan. The starting rate is the European Central Bank’s average for new home loans in that country, or the central bank rate where no such average is published.",
})

LIST_KEYS = {"sy_th", "mtg_th", "avg_th"}

# Local markets per site language: the countries of the inflation calculator (and the local mortgage mode, first
# non-US country) and the currencies of the money tools. Stock tools always stay in US dollars.
MKT = {"en": (["us", "gb", "ca"], ["USD", "EUR", "GBP"]), "fr": (["fr"], ["EUR", "USD"]),
       "es": (["es", "mx", "co", "cl"], ["EUR", "MXN", "USD"]), "pt": (["br", "pt"], ["BRL", "EUR", "USD"]),
       "de": (["de", "at", "ch"], ["EUR", "CHF", "USD"]), "it": (["it"], ["EUR", "USD"]), "tr": (["tr"], ["TRY", "USD", "EUR"]),
       "ja": (["jp"], ["JPY", "USD"]), "ko": (["kr"], ["KRW", "USD"]), "id": (["id"], ["IDR", "USD"]), "vi": (["vn"], ["VND", "USD"]),
       "ar": (["sa", "ae", "eg"], ["SAR", "AED", "EGP", "USD"]), "fa": (["us", "de", "ca"], ["USD", "EUR", "CAD"])}
CUR_OF = {"us": "USD", "gb": "GBP", "ca": "CAD", "au": "AUD", "fr": "EUR", "de": "EUR", "at": "EUR", "it": "EUR", "es": "EUR", "pt": "EUR",
          "ie": "EUR", "ch": "CHF", "br": "BRL", "mx": "MXN", "co": "COP", "cl": "CLP", "ar": "ARS", "tr": "TRY", "jp": "JPY", "kr": "KRW",
          "id": "IDR", "vn": "VND", "sa": "SAR", "ae": "AED", "eg": "EGP"}
# rough size of one US dollar in each currency, only to scale the example amounts and input limits (never to convert results)
SC = {"USD": 1, "EUR": 1, "GBP": 1, "CHF": 1, "CAD": 1.4, "AUD": 1.5, "BRL": 5, "MXN": 20, "COP": 4000, "CLP": 900, "ARS": 1000, "TRY": 40,
      "JPY": 150, "KRW": 1400, "IDR": 16000, "VND": 25000, "SAR": 4, "AED": 4, "EGP": 50}


def nice(v):
    """Example amounts in another currency: two significant figures (10,000 dollars -> 160,000,000 rupiah)."""
    if v <= 0:
        return 0
    p = 10 ** (len(str(int(v))) - 2)
    return int(round(v / p) * p) if p >= 1 else round(v, 2)


def strings(sd, lang):
    if lang == "en":
        return dict(EN)
    p = os.path.join(sd, "content", "i18n_tools", lang + ".json")
    L = json.load(open(p, encoding="utf-8"))
    miss = [k for k in EN if k not in L]
    if miss:
        raise SystemExit("fintools: %s.json is missing %d keys, e.g. %s" % (lang, len(miss), miss[:8]))
    for k in LIST_KEYS:
        if len(L[k]) != len(EN[k]):
            raise SystemExit("fintools: %s.json %s needs %d items" % (lang, k, len(EN[k])))
    for k, v in EN.items():   # placeholders must survive translation
        if isinstance(v, str):
            for ph in set(re.findall(r"\{\d\}", v)):
                if ph not in L[k]:
                    raise SystemExit("fintools: %s.json %s lost placeholder %s" % (lang, k, ph))
    return L


# ---------------------------------------------------------------------------------------------------------- data
def _sig(x, n=5):
    return float("%.*g" % (n, x)) if x else 0


def _month(d):
    return int(d[:4]) * 12 + int(d[5:7]) - 1


def _px_all(sd):
    names = subprocess.run(["git", "-C", sd, "ls-tree", "--name-only", "origin/prices"], capture_output=True, text=True).stdout.split()
    names = [n for n in names if n.endswith(".json")]
    p = subprocess.run(["git", "-C", sd, "cat-file", "--batch"], input="".join("origin/prices:%s\n" % n for n in names).encode(), capture_output=True)
    out, buf, i = {}, p.stdout, 0
    for n in names:
        j = buf.index(b"\n", i)
        head = buf[i:j].split()
        if len(head) < 3 or head[1] != b"blob":
            i = j + 1
            continue
        size = int(head[2])
        try:
            out[n[:-5]] = json.loads(buf[j + 1:j + 1 + size])
        except Exception:
            pass
        i = j + 1 + size + 1
    return out


def _series(px, stock):
    """Monthly closes (last weekly close of the month, split-adjusted) and dividends per share by month."""
    w = px.get("w") or []
    if len(w) < 60:
        return None
    mon = {}
    for d, c in w:
        if c and c > 0:
            mon[_month(d)] = (d, c)
    m0, m1 = min(mon), max(mon)
    closes, last = [], None
    for m in range(m0, m1 + 1):
        last = mon[m][1] if m in mon else last
        closes.append(_sig(last))
    divs = {}
    ann = [a for a in (stock.get("annual") or []) if a.get("fy_end") and a.get("div_per_share")]
    for k, a in enumerate(ann):
        dps, e = a["div_per_share"], _month(a["fy_end"])
        if e in mon and dps / mon[e][1] > 0.25:      # a yield above 25% is a data error, not a dividend
            continue
        for q in (9, 6, 3, 0):
            if m0 < e - q <= m1:
                divs[e - q - m0] = divs.get(e - q - m0, 0) + dps / 4
        if k == len(ann) - 1:                       # after the last report the same rate keeps being paid, for up to a year
            for q in (3, 6, 9, 12):
                if m0 < e + q <= m1:
                    divs[e + q - m0] = divs.get(e + q - m0, 0) + dps / 4
    return {"s": mon[m0][0][:7], "a": w[-1][0], "p": closes, "d": [[i, _sig(v, 4)] for i, v in sorted(divs.items())]}


def _stocks(sd):
    for f in glob.glob(os.path.join(sd, "data", "stocks", "*.json")):
        try:
            yield os.path.basename(f)[:-5], json.load(open(f, encoding="utf-8"))
        except Exception:
            continue


def write_data(sd, out):
    """/assets/sret/<letter>.json (stock return) and /assets/sret/divs.json (dividend picker)."""
    d = os.path.join(out, "assets", "sret")
    os.makedirs(d, exist_ok=True)
    px = _px_all(sd)
    shards, divs = {}, {}
    for t, st in _stocks(sd):
        if t in px:
            s = _series(px[t], st)
            if s:
                s["n"] = st.get("name") or t
                shards.setdefault(t[0].upper() if t[0].isalpha() else "0", {})[t] = s
        mk = st.get("market") or {}
        mc, pr, ann = mk.get("mcap"), mk.get("price"), st.get("annual") or []
        dps = (st.get("ttm") or {}).get("dps") or (ann[-1].get("div_per_share") if ann else None)
        if mc and pr and dps and dps > 0 and mc >= 3e8 and not st.get("foreign") and dps / pr <= 0.15:
            a = [x.get("div_per_share") for x in ann if x.get("div_per_share")]
            g = None
            if len(a) >= 6 and a[-6] > 0 and a[-1] > 0:
                g = (a[-1] / a[-6]) ** (1 / 5) - 1
                g = round(g * 100, 1) if -0.5 < g < 0.5 else None
            divs[st.get("ticker") or t] = [round(dps / pr * 100, 2), g, st.get("name") or "", mc]
    for k, v in shards.items():
        json.dump(v, open(os.path.join(d, k + ".json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    top = {t: v[:3] for t, v in sorted(divs.items(), key=lambda kv: -kv[1][3])}
    json.dump(top, open(os.path.join(d, "divs.json"), "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    return sum(len(v) for v in shards.values()), len(top)


def cpi(sd):
    d = json.loads(subprocess.run(["git", "-C", sd, "show", "origin/housing:housing.json"], capture_output=True).stdout)
    f = d["f"]
    return ([[x[0][:7], x[1]] for x in f["CPIAUCNS"] if x[1]],
            {"r30": f["MORTGAGE30US"][-1][1], "r15": f["MORTGAGE15US"][-1][1], "d": f["MORTGAGE30US"][-1][0]})


def _housing(sd, name):
    r = subprocess.run(["git", "-C", sd, "show", "origin/housing:" + name], capture_output=True)
    try:
        return json.loads(r.stdout) if r.returncode == 0 else None
    except ValueError:
        return None


SRC_CODE = {"OECD": "oecd", "Eurostat (HICP)": "eu", "OECD + Eurostat (HICP)": "oecd_eu", "World Bank": "wb"}


def cpi_local(sd, ccs, us):
    """{cc: {"f": "M"|"Y", "s": [[ym, index]], "src": code}} for the site's countries; the US uses the BLS series (CPI-U)."""
    d = (_housing(sd, "housing_cpi.json") or {}).get("c", {})
    out = {}
    for c in ccs:
        if c == "us":
            out[c] = {"f": "M", "s": us, "src": "bls"}
        elif c in d and len(d[c]["s"]) >= 10:
            v = d[c]
            out[c] = {"f": v["f"], "s": [[k, _sig(x)] for k, x in v["s"]], "src": SRC_CODE.get(v["src"], "oecd")}
    if not out:
        out["us"] = {"f": "M", "s": us, "src": "bls"}
    return out


def mortgage_local(sd, cc):
    """The local mortgage mode: the euro-area average rate on new home loans (ECB), else the central bank rate, else none."""
    h = _housing(sd, "housing_%s.json" % cc) or {}
    rt = h.get("rates") or {}
    for key, k in (("New mortgage lending rate", "ecb"), ("Central bank policy rate", "cb")):
        v = [x for x in (rt.get(key) or []) if isinstance(x, list) and len(x) == 2 and x[1] is not None]
        if v:
            return {"cc": cc, "cur": CUR_OF[cc], "rate": v[-1][1], "d": v[-1][0], "k": k}
    return {"cc": cc, "cur": CUR_OF[cc], "rate": None, "d": "", "k": ""}


def sy_rows(sd, n=500):
    rows = []
    for t, d in _stocks(sd):
        mk, ann = d.get("market") or {}, d.get("annual") or []
        mc = mk.get("mcap")
        if not mc or d.get("foreign") or not ann:
            continue
        a = ann[-1]   # last fiscal year from the 10-K: the four-quarter sums miss quarters for some companies
        rows.append({"t": d.get("ticker") or t, "n": d.get("name") or "", "s": mk.get("sector") or "", "mc": mc,
                     "dv": max(0, a.get("dividends") or 0), "bb": max(0, a.get("buybacks") or 0), "end": a.get("fy_end") or "", "cik": d.get("cik")})
    rows.sort(key=lambda r: -r["mc"])
    seen, out = set(), []
    for r in rows:
        if r["cik"] and r["cik"] in seen:
            continue
        seen.add(r["cik"]); out.append(r)
    return out[:n]


# US federal tax, tax year 2026 (IRS Rev. Proc. 2025-32): ordinary brackets [upper limit, rate], long-term 0%/15% limits,
# standard deduction, NIIT threshold (statutory, not indexed)
TAX = {
    "s": {"b": [[12400, .10], [50400, .12], [105700, .22], [201775, .24], [256225, .32], [640600, .35], [1e18, .37]], "lt": [49450, 545500], "sd": 16100, "ni": 200000},
    "j": {"b": [[24800, .10], [100800, .12], [211400, .22], [403550, .24], [512450, .32], [768700, .35], [1e18, .37]], "lt": [98900, 613700], "sd": 32200, "ni": 250000},
    "h": {"b": [[17700, .10], [67450, .12], [105700, .22], [201750, .24], [256200, .32], [640600, .35], [1e18, .37]], "lt": [66200, 579600], "sd": 24150, "ni": 200000},
}

# Local capital gains tax on selling (US) shares, 2026, for residents of each site's countries. Amounts in local currency.
#   flat: rate r on the gain after the allowance al (DE Sparer-Pauschbetrag, KR basic deduction); hy: share of the gain
#   excluded by holding period (PT, Lei 31/2024); prog: brackets on top of other income (ES savings base, TR and ID income tax);
#   pp: Turkish cost indexation by the producer price index when the rise is 10% or more.
CGT_RULES = {
    "fr": {"t": "flat", "r": 0.314},                    # PFU 12.8% + 18.6% social charges (LFSS 2026)
    "de": {"t": "flat", "r": 0.26375, "al": 1000},      # Abgeltungsteuer 25% + Soli 5.5%; Sparer-Pauschbetrag
    "at": {"t": "flat", "r": 0.275},                    # KESt
    "ch": {"t": "flat", "r": 0},                        # private capital gains are tax-free
    "it": {"t": "flat", "r": 0.26},                     # imposta sostitutiva
    "es": {"t": "prog", "oi": 0, "br": [[6000, .19], [50000, .21], [200000, .23], [300000, .27], [1e18, .30]]},
    "pt": {"t": "flat", "r": 0.28, "hy": [0, .10, .20, .30]},
    "br": {"t": "flat", "r": 0.15},                     # Lei 14.754/2023
    "tr": {"t": "prog", "oi": 0, "pp": 1, "br": [[190000, .15], [400000, .20], [1000000, .27], [5300000, .35], [1e18, .40]]},
    "jp": {"t": "flat", "r": 0.20315},
    "kr": {"t": "flat", "r": 0.22, "al": 2500000},
    "sa": {"t": "flat", "r": 0},                        # no personal income tax on private share gains
    "ae": {"t": "flat", "r": 0},
    "id": {"t": "prog", "oi": 60000000, "br": [[60e6, .05], [250e6, .15], [500e6, .25], [5e9, .30], [1e18, .35]]},
}
CGT_SITE = {"fr": ["fr"], "de": ["de", "at", "ch"], "it": ["it"], "es": ["es"], "pt": ["br", "pt"], "tr": ["tr"], "ja": ["jp"], "ko": ["kr"], "id": ["id"], "ar": ["sa", "ae"], "fa": ["de"]}

# ---------------------------------------------------------------------------------------------------------- look
TOOL_CSS = """
#rzr .tools{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px;margin:14px 0}
#rzr .tool{display:flex;gap:12px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;text-decoration:none!important;color:var(--ink)!important}
#rzr a.tool:hover{border-color:var(--gold)}
#rzr .tool .i{font-size:22px;line-height:1.2}
#rzr .tool b{display:block;font-size:15.5px;font-weight:700}
#rzr .tool small{display:block;color:var(--mut);font-size:13px;line-height:1.6;margin-top:2px}
#rzr .pill{display:inline-block;font-size:11px;font-weight:700;border:1px solid var(--line);border-radius:999px;padding:1px 8px;margin-inline-start:6px;color:var(--mut);vertical-align:middle}
#rzr .pill.new{border-color:rgba(79,163,122,.6);color:var(--up,#4FA37A)}
#rzr .inputs{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;align-items:end}
#rzr .fld label{display:block;font-weight:700;font-size:14px;margin-bottom:6px}
#rzr .fld input,#rzr .fld select{width:100%;box-sizing:border-box;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:10px 12px;font-size:16px;font-weight:700;color:var(--ink);outline:none}
#rzr .fld input:focus,#rzr .fld select:focus{border-color:var(--gold)}
#rzr .fld .nm{font-size:12.5px;color:var(--mut);margin-top:4px;min-height:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#rzr .inputs>*{min-width:0}#rzr .fld .nm.wrap{white-space:normal;line-height:1.4}
#rzr .chips{margin-top:12px}#rzr .chip{cursor:pointer}#rzr .chip.on{border-color:var(--gold);color:var(--gold)}
#rzr .hero{text-align:center;padding:22px 14px}
#rzr .hero .k{color:var(--mut);font-size:15px}
#rzr .hero .big{font-family:var(--serif,'Fraunces',Georgia,serif);font-size:44px;font-weight:500;line-height:1.3}
#rzr .up{color:var(--up,#4FA37A)}#rzr .dn{color:var(--red,#E06B66)}
#rzr .grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:14px}
#rzr .mile{background:var(--card2,#1C2029);border-radius:14px;padding:12px 10px;text-align:center}
#rzr .mile .y{font-size:12.5px;color:var(--mut);font-weight:700}
#rzr .mile .v{font-family:var(--serif,'Fraunces',Georgia,serif);font-size:21px;margin-top:2px}
#rzr .chartwrap{position:relative}
#rzr svg{width:100%;height:auto;display:block;overflow:visible}
#rzr .tip{position:absolute;pointer-events:none;background:#000;border:1px solid var(--line);color:var(--ink);border-radius:10px;padding:7px 11px;font-size:13px;line-height:1.7;white-space:nowrap;opacity:0;transition:opacity .12s;transform:translate(-50%,-110%)}
#rzr .legend{display:flex;gap:18px;justify-content:center;flex-wrap:wrap;font-size:13.5px;margin-top:6px;color:var(--mut)}
#rzr .dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-inline-end:5px;vertical-align:middle}
#rzr .insight{font-size:15.5px;margin:14px 2px 0;padding:12px 14px;background:rgba(79,163,122,.08);border-inline-start:3px solid var(--up,#4FA37A);border-radius:10px}
#rzr .err{color:var(--red,#E06B66);font-weight:700}
#rzr .share{text-align:center;margin:18px 0 6px}
#rzr .tgl{display:inline-flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;flex-wrap:wrap}
#rzr .tgl button{border:0;background:transparent;padding:8px 14px;font-weight:700;cursor:pointer;color:var(--mut);font-size:14px}
#rzr .tgl button.on{background:var(--gold);color:#15120A}
#rzr table.yt{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}
#rzr table.yt th,#rzr table.yt td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:end;white-space:nowrap}
#rzr table.yt th:first-child,#rzr table.yt td:first-child{text-align:start}
#rzr table.yt th{color:var(--mut);font-size:12.5px;cursor:pointer;user-select:none}
#rzr table.yt th.on{color:var(--gold)}
#rzr table.yt input{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:8px 10px;color:var(--ink);font-size:15px;font-weight:700;text-align:end;width:120px}
#rzr .tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
#rzr .yt a{color:var(--ink)!important;font-weight:700;text-decoration:none!important}
#rzr .yt a:hover{color:var(--gold)!important}
#rzr .yt small{display:block;color:var(--mut);font-size:12px;font-weight:400;max-width:320px;overflow:hidden;text-overflow:ellipsis}
#rzr .fbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
#rzr .fbar select,#rzr .fbar input{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:8px 10px;color:var(--ink);font-size:14px}
#rzr .explain h2{font-size:20px;margin:6px 0 8px}#rzr .explain p{color:var(--mut);margin:0 0 10px}
@media (max-width:760px){#rzr .inputs{grid-template-columns:1fr 1fr}#rzr .grid4{grid-template-columns:repeat(2,1fr)}#rzr .hero .big{font-size:32px}
 #rzr .tools{grid-template-columns:1fr 1fr;gap:8px}#rzr .tool{flex-direction:column;gap:4px;padding:11px 10px}#rzr .tool small{display:none}#rzr .tool b{font-size:14px}}
"""


def _css(sd, flip):
    sys_path = os.path.join(sd, "gen_web.py")
    src = open(sys_path, encoding="utf-8").read()
    theme = open(os.path.join(sd, "web_src", "theme.css"), encoding="utf-8").read()
    m = re.search(r'CSS = r"""(.*?)""" \+ "\\n" \+ THEME', src, flags=re.S)
    css = ((m.group(1) if m else "") + "\n" + theme).replace("#ID", "#rzr")
    css = flip(css) if flip else css
    if flip:   # left-to-right sites: their own font instead of the Farsi one
        css = re.sub(r"@import url\('https://fonts\.googleapis\.com[^']*'\);\n?", "", css)
        css = css.replace("'Vazirmatn',Tahoma,sans-serif", "'Inter',system-ui,sans-serif")
    return css + TOOL_CSS


# Browser helpers: locale formats, one chart (lines or bars) with a hover tip, sharing.
LIB = r"""
var $=function(i){return document.getElementById(i)},LOC=L._loc;
function F(s){var a=arguments,r=String(s).replace(/\{(\d)\}/g,function(m,i){var x=a[+i+1];return /^fa/.test(LOC)&&/^[\d.]+$/.test(String(x))?Number(x).toLocaleString(LOC,{useGrouping:false,maximumFractionDigits:2}):x});
  if(L._dir==='rtl')r=r.replace(/(^|[^\d.,])(10|[3-9])(<\/b>)? (\u0633\u0646\u0629|\u0634\u0647\u0631)(?![\u0600-\u06FF])/g,function(m,p,n,b,w){return p+n+(b||'')+' '+(w==='\u0633\u0646\u0629'?'\u0633\u0646\u0648\u0627\u062A':'\u0623\u0634\u0647\u0631')});return r}
function fmt(n,d){return Number(n).toLocaleString(LOC,{minimumFractionDigits:d||0,maximumFractionDigits:d||0})}
var CUR='USD';function cfix(parts){return parts.map(function(x){return x.type==='currency'&&CSO[CUR]?CSO[CUR]:x.value}).join('')}function cdig(){try{return new Intl.NumberFormat('en',{style:'currency',currency:CUR}).resolvedOptions().maximumFractionDigits}catch(e){return 2}}
function money(v,d){d=Math.min(d||0,cdig());return cfix(new Intl.NumberFormat(LOC,{style:'currency',currency:CUR,currencyDisplay:'narrowSymbol',minimumFractionDigits:d,maximumFractionDigits:d}).formatToParts(d?v:Math.round(v)))}
function short(v){if(Math.abs(v)<1000)return money(v);return new Intl.NumberFormat(LOC,{style:'currency',currency:CUR,currencyDisplay:'narrowSymbol',notation:'compact',maximumFractionDigits:Math.abs(v)>=1e4&&String(Math.round(v)).length%3!==1?0:1}).formatToParts(v).map(function(x){return x.type==='currency'&&CSO[CUR]?CSO[CUR]:x.value}).join('')}
function pct(v,d,sign){return new Intl.NumberFormat(LOC,{style:'percent',minimumFractionDigits:d==null?1:d,maximumFractionDigits:d==null?1:d,signDisplay:sign?'exceptZero':'auto'}).format(v)}
function mlabel(y,m){return new Date(Date.UTC(y,m,15)).toLocaleDateString(LOC,{month:'short',year:'numeric',timeZone:'UTC'})}
function num(id,lo,hi){var e=$(id),v=parseFloat(e.value);if(isNaN(v))v=0;if(e.dataset.m)hi*=SC[CUR]||1;return Math.max(lo,Math.min(hi,v))}
if(/^fa/.test(LOC))(function(){var R=document.getElementById('rzr'),D='\u06F0\u06F1\u06F2\u06F3\u06F4\u06F5\u06F6\u06F7\u06F8\u06F9';if(!R||!window.MutationObserver)return;
  function fix(n){if(n.nodeType===3){if(/[0-9]/.test(n.nodeValue))n.nodeValue=n.nodeValue.replace(/[0-9]/g,function(d){return D[d]})}else if(n.nodeType===1&&!/^(SCRIPT|STYLE|INPUT|TEXTAREA)$/.test(n.tagName))for(var c=n.firstChild;c;c=c.nextSibling)fix(c)}
  new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='characterData')fix(m.target);else[].forEach.call(m.addedNodes,fix)})}).observe(R,{subtree:true,childList:true,characterData:true});fix(R)})();
function csym(c){try{var p=new Intl.NumberFormat(LOC,{style:'currency',currency:c,currencyDisplay:'narrowSymbol'}).formatToParts(0).filter(function(x){return x.type==='currency'})[0];return CSO[c]||(p?p.value:c)}catch(e){return c}}
function cname(c){try{return new Intl.DisplayNames([LOC],{type:'currency'}).of(c)}catch(e){return c}}
function rname(c){try{return new Intl.DisplayNames([LOC],{type:'region'}).of(c.toUpperCase())}catch(e){return c}}
function nice(v){if(v<=0)return 0;var p=Math.pow(10,String(Math.round(v)).length-2);return p>=1?Math.round(v/p)*p:Math.round(v*100)/100}
function relabel(){[].forEach.call(document.querySelectorAll('#rzr .fld label'),function(l){if(l.dataset.t==null)l.dataset.t=l.textContent;if(l.dataset.t.indexOf('$')>-1)l.textContent=l.dataset.t.split('$').join(csym(CUR))})}
function setcur(c,cb){var k=(SC[c]||1)/(SC[CUR]||1);if(c!==CUR)[].forEach.call(document.querySelectorAll('#rzr input[data-m]'),function(e){e.value=nice(parseFloat(e.value||0)*k)});CUR=c;relabel();
  [].forEach.call(document.querySelectorAll('#rzr-cur button'),function(b){b.classList.toggle('on',b.dataset.v===c)});if(cb)cb()}
function curbar(cb){CUR=CURS[0];var w=$('rzr-cur');if(w&&CURS.length>1){w.innerHTML=CURS.map(function(c){return '<button type="button" data-v="'+c+'">'+(csym(c)===cname(c)?'':csym(c)+' ')+cname(c)+'</button>'}).join('');
  tgl('rzr-cur',function(v){setcur(v,cb);try{localStorage.setItem('rz_cur',v)}catch(e){}})}
  var sv=null;try{sv=localStorage.getItem('rz_cur')}catch(e){}setcur(CURS[0]);if(sv&&sv!==CURS[0]&&CURS.indexOf(sv)>-1)setcur(sv)}
function miles(a){return a.map(function(x){return '<div class="mile"><div class="y">'+x[0]+'</div><div class="v">'+x[1]+'</div></div>'}).join('')}
function tgl(id,cb){[].forEach.call(document.querySelectorAll('#'+id+' button'),function(b){b.onclick=function(){[].forEach.call(document.querySelectorAll('#'+id+' button'),function(x){x.classList.toggle('on',x===b)});cb(b.dataset.v)}})}
function chart(svg,tip,pts,ser,xl,tipf,bars){
  var m=svg.parentNode.clientWidth<600,W=m?420:800,H=m?300:330,PL=m?56:70,PR=14,PT=14,PB=36,rtl=document.documentElement.dir==='rtl'||L._dir==='rtl';svg.setAttribute('viewBox','0 0 '+W+' '+H);
  var mx=0;pts.forEach(function(x){ser.forEach(function(s){mx=Math.max(mx,x[s.k])})});
  var p10=Math.pow(10,Math.floor(Math.log10(mx||1))),f=(mx||1)/p10,NS=[[1,5],[1.5,3],[2,4],[2.5,5],[3,3],[4,4],[5,5],[6,3],[8,4],[10,5]],ns=NS.filter(function(x){return x[0]>=f-1e-9})[0],top=ns[0]*p10,tk=ns[1];
  var n=Math.max(1,pts.length-(bars?0:1)),bw=bars?(W-PL-PR)/pts.length:0,X=function(k){return bars?PL+bw*(k+.5):PL+(W-PL-PR)*k/n},Y=function(v){return PT+(H-PT-PB)*(1-v/top)};
  var s='';for(var k=0;k<=tk;k++){var v=top*k/tk,y=Y(v);s+='<line x1="'+PL+'" x2="'+(W-PR)+'" y1="'+y+'" y2="'+y+'" stroke="#262B36"/><text x="'+(PL-8)+'" y="'+(y+4)+'" text-anchor="end" font-size="12" fill="#8A8F99" direction="ltr">'+short(v)+'</text>'}
  var gap=(W-PL-PR)/(m?5:9)*0.95,lx=-1e9;
  for(var k=0;k<pts.length;k++){var l=xl(k);if(l!=null&&X(k)-lx>=gap){lx=X(k);s+='<text x="'+X(k)+'" y="'+(H-PB+20)+'" text-anchor="middle" font-size="12" fill="#8A8F99">'+l+'</text>'}}
  if(bars){ser.forEach(function(sr){pts.forEach(function(x,k){var y=Y(x[sr.k]);s+='<rect x="'+(X(k)-bw*.36)+'" y="'+y+'" width="'+(bw*.72)+'" height="'+Math.max(0,Y(0)-y)+'" rx="2" fill="'+sr.c+'"/>'})})}
  else ser.forEach(function(sr){s+='<path d="'+pts.map(function(x,k){return (k?'L':'M')+X(k).toFixed(1)+','+Y(x[sr.k]).toFixed(1)}).join('')+'" fill="none" stroke="'+sr.c+'" stroke-width="'+(sr.w||2)+'"'+(sr.d?' stroke-dasharray="5 4"':'')+' stroke-linejoin="round"/>'});
  s+='<line class="hl" x1="0" x2="0" y1="'+PT+'" y2="'+Y(0)+'" stroke="#E8E4DA" opacity="0"/><circle class="hc" r="5" fill="'+ser[0].c+'" stroke="#0C0E12" stroke-width="2" opacity="0"/><rect class="hit" x="'+PL+'" y="'+PT+'" width="'+(W-PL-PR)+'" height="'+(H-PT-PB)+'" fill="transparent"/>';
  svg.innerHTML=s;var hit=svg.querySelector('.hit'),hl=svg.querySelector('.hl'),hc=svg.querySelector('.hc');
  function mv(e){var r=svg.getBoundingClientRect(),cx=e.touches?e.touches[0].clientX:e.clientX,sx=(cx-r.left)*W/r.width;
    var k=bars?Math.floor((sx-PL)/bw):Math.round((sx-PL)/(W-PL-PR)*n);k=Math.max(0,Math.min(pts.length-1,k));
    hl.setAttribute('x1',X(k));hl.setAttribute('x2',X(k));hl.setAttribute('opacity',.25);if(!bars){hc.setAttribute('cx',X(k));hc.setAttribute('cy',Y(pts[k][ser[0].k]));hc.setAttribute('opacity',1)}
    tip.innerHTML=tipf(k);tip.style.left=Math.max(90,Math.min(r.width-90,X(k)*r.width/W))+'px';tip.style.top=(Y(pts[k][ser[0].k])*r.height/H)+'px';tip.style.opacity=1}
  function out(){tip.style.opacity=0;hl.setAttribute('opacity',0);hc.setAttribute('opacity',0)}
  hit.addEventListener('mousemove',mv);hit.addEventListener('touchstart',mv,{passive:true});hit.addEventListener('touchmove',mv,{passive:true});
  hit.addEventListener('mouseleave',out);hit.addEventListener('touchend',function(){setTimeout(out,1500)})}
function share(id,title){var b=$(id);if(!b)return;b.addEventListener('click',function(){var u=location.href;
  if(navigator.share){navigator.share({title:title,url:u}).catch(function(){})}
  else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){b.textContent=L.copied})}})}
function onResize(f){var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(f,150)})}
function tickers(dl){fetch(SEARCH).then(function(r){return r.json()}).then(function(A){$(dl).innerHTML=A.filter(function(x){return x.t&&x.n}).slice(0,3000).map(function(x){return '<option value="'+String(x.t).replace(/"/g,'')+'">'+String(x.n).replace(/</g,'')+'</option>'}).join('')}).catch(function(){})}
"""

CHART = '<div class="chartwrap"><svg id="rzr-svg" viewBox="0 0 800 330" role="img" aria-label="{0}"></svg><div class="tip" id="rzr-tip"></div></div>'


def _pc(L, n):
    """A whole percentage in the site's digits (Persian digits on the Farsi site)."""
    return (str(n).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")) + "٪") if L.get("_loc", "").startswith("fa") else ("%d%%" % n)


def _f(L, k, *a):
    s = L[k]
    fa = L.get("_loc", "").startswith("fa")
    for i, v in enumerate(a):
        v = str(v)
        if fa and re.fullmatch(r"[\d.-]+", v):   # Persian digits on the Farsi site
            v = v.translate(str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫"))
        s = s.replace("{%d}" % i, v)
    return s


def fld(id_, label, inp, note="&nbsp;"):
    return f'<div class="fld"><label for="{id_}">{label}</label>{inp}<div class="nm" id="{id_}-n">{note}</div></div>'


def num_in(id_, val, step="1", lo="0", hi=None, mode="decimal", m=None):
    """m: the page's money scaler (ctx["m"]); the amount is then an example in the site's first currency and rescales with the currency."""
    if m:
        val, step = m(val), m(step)
    return (f'<input id="{id_}" type="number" min="{lo}"' + (f' max="{hi}"' if hi else "") + f' step="{step}" value="{val}" inputmode="{mode}"'
            + (' data-m="1"' if m else "") + '>')


def curfld(L, ctx):
    return (f'<div class="fld" style="grid-column:1/-1"><label>{L["cur"]}</label><div class="tgl" id="rzr-cur" style="border-radius:14px"></div></div>'
            if len(ctx["curs"]) > 1 else "")


def legend(items):
    return '<div class="legend">' + "".join(f'<span><i class="dot" style="background:{c}"></i>{t}</span>' for c, t in items) + "</div>"


def explain(L, k, extra=""):
    return f'<div class="card explain"><h2>{L[k + "_h2"]}</h2>{extra}<p>{L[k + "_p1"]}</p><p>{L[k + "_p2"]}</p></div>'


def hero(k="", big_cls="up"):
    return f'<div class="card hero"><div class="k" id="rzr-k">{k}</div><div class="big {big_cls}" id="rzr-final">—</div><div class="k" id="rzr-sub"></div></div>'


SHARE = '<div class="share"><button class="btn ghost" id="rzr-share" type="button">{0}</button></div>'


# ---------------------------------------------------------------------------------------------------------- pages
def p_sret(L, ctx):
    body = (f'<h1>{ICON["sret"]} {L["n_sret"]}</h1><p class="sub">{L["sret_sub"]}</p><div class="card"><div class="inputs">'
            + fld("rzr-t", L["sret_ticker"], '<input id="rzr-t" list="rzr-tl" value="AAPL" autocomplete="off" spellcheck="false" autocapitalize="characters"><datalist id="rzr-tl"></datalist>', "")
            + fld("rzr-amt", L["sret_amt"], num_in("rzr-amt", 10000, "100", "1", mode="numeric"), L["sret_once"])
            + fld("rzr-add", L["sret_add"], num_in("rzr-add", 0, "50", mode="numeric"), L["optional"])
            + fld("rzr-from", L["sret_from"], '<select id="rzr-from"></select>', L["sret_close"])
            + '</div><div class="chips" id="rzr-chips"></div></div>' + hero(L["sret_today"])
            + '<div class="card">' + CHART.format(L["sret_aria"]) + legend([("#4FA37A", L["sret_l_div"]), ("#C9A961", L["sret_l_px"]), ("#8A8F99", L["sret_l_in"])])
            + '<div class="grid4" id="rzr-miles"></div><div class="insight" id="rzr-ins"></div></div>' + SHARE.format(L["share"])
            + f'<p class="note">{L["sret_how"]}</p>')
    js = r"""
var tI=$('rzr-t'),aI=$('rzr-amt'),mI=$('rzr-add'),fS=$('rzr-from'),cache={},S=null,T='',pts=[];
function ym(s,i){var y=+s.slice(0,4),m=+s.slice(5,7)-1+i;return {y:y+Math.floor(m/12),m:m%12}}
function lbl(s,i){var o=ym(s,i);return mlabel(o.y,o.m)}
['AAPL','NVDA','MSFT','AMZN','KO','TSLA','JPM','O'].forEach(function(t){var c=document.createElement('span');c.className='chip';c.textContent=t;c.dataset.t=t;c.onclick=function(){tI.value=t;load()};$('rzr-chips').appendChild(c)});
tickers('rzr-tl');
function shard(t){var k=/^[A-Z]/.test(t)?t[0]:'0';if(!cache[k])cache[k]=fetch(AB+'/assets/sret/'+k+'.json').then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(){delete cache[k];return {}});return cache[k]}
function load(keep){if(typeof keep!=='string')keep=null;var t=(tI.value||'').trim().toUpperCase().replace(/\./g,'-');if(!t)return;
  shard(t).then(function(d){[].forEach.call(document.querySelectorAll('#rzr-chips .chip'),function(c){c.classList.toggle('on',c.dataset.t===t)});
    if(!d[t]){S=null;T='';$('rzr-t-n').textContent='';$('rzr-final').textContent='—';$('rzr-sub').innerHTML='<span class="err">'+F(L.sret_none,t.replace(/[^A-Z0-9-]/g,''))+'</span>';$('rzr-svg').innerHTML='';$('rzr-miles').innerHTML='';$('rzr-ins').style.display='none';return}
    if(!keep&&S&&fS.value!==''){var o0=ym(S.s,+fS.value);keep=o0.y+'-'+('0'+(o0.m+1)).slice(-2)}S=d[t];T=t;$('rzr-t-n').textContent=S.n;
    var n=S.p.length,opt='';for(var i=n-13;i>=0;i--)opt+='<option value="'+i+'">'+lbl(S.s,i)+'</option>';fS.innerHTML=opt;
    var k=null;if(keep){k=(+keep.slice(0,4)*12+(+keep.slice(5,7))-1)-(+S.s.slice(0,4)*12+(+S.s.slice(5,7))-1)}
    fS.value=(k!=null&&k>=0&&k<=n-13)?k:Math.max(0,n-1-60);calc()})}
function calc(){if(!S)return;var i0=+fS.value,A=Math.max(0,+aI.value||0),M=Math.max(0,+mI.value||0),p=S.p,n=p.length,dv={};S.d.forEach(function(x){dv[x[0]]=x[1]});
  var sh=A/p[i0],sp=A/p[i0],inv=A,divs=0;pts=[{i:i0,v:A,q:A,inv:A}];
  for(var i=i0+1;i<n;i++){if(dv[i]){var c=sh*dv[i];divs+=c;sh+=c/p[i]}if(M>0){sh+=M/p[i];sp+=M/p[i];inv+=M}pts.push({i:i,v:sh*p[i],q:sp*p[i],inv:inv})}
  var E=pts[pts.length-1],yrs=(n-1-i0)/12,peak=0,dd=0,ddAt=0;pts.forEach(function(x){var u=x.v/x.inv;if(u>peak)peak=u;var f=u/peak-1;if(f<dd){dd=f;ddAt=x.i}});
  var tot=E.v/E.inv-1,cagr=M>0?null:Math.pow(E.v/A,1/yrs)-1;
  $('rzr-k').innerHTML=M>0?F(L.sret_head_m,money(A),T,lbl(S.s,i0),money(M)):F(L.sret_head,money(A),T,lbl(S.s,i0));
  var f=$('rzr-final');f.textContent=money(E.v);f.className='big '+(E.v>=E.inv?'up':'dn');
  $('rzr-sub').innerHTML=F(L.sret_tot,pct(tot,1,1),tot>=0?'up':'dn')+(cagr!=null?' · '+F(L.sret_cagr,pct(cagr,1,1)):'')+' · '+F(L.sret_asof,new Date(S.a+'T12:00:00Z').toLocaleDateString(LOC,{day:'numeric',month:'short',year:'numeric'}));
  $('rzr-miles').innerHTML=miles([[L.sret_m_div,money(E.v)],[L.sret_m_px,money(E.q)],[L.sret_m_got,money(divs)],[L.sret_m_dd,dd<0?pct(dd,1):L.sret_m_none]]);
  var ins='';if(divs>0&&E.v>E.q)ins=F(L.sret_i_div,money(E.v-E.q),money(divs));else if(divs===0)ins=F(L.sret_i_nodiv,T);
  if(dd<-0.2)ins+=F(L.sret_i_dd,pct(-dd,0),lbl(S.s,ddAt));$('rzr-ins').textContent=ins;$('rzr-ins').style.display=ins?'':'none';
  draw();try{var o2=ym(S.s,i0);history.replaceState(null,'','#'+T+'~'+o2.y+'-'+('0'+(o2.m+1)).slice(-2)+'~'+A+(M?'~'+M:''))}catch(e){}}
function draw(){var o=ym(S.s,pts[0].i);chart($('rzr-svg'),$('rzr-tip'),pts,[{k:'v',c:'#4FA37A',w:3},{k:'q',c:'#C9A961'},{k:'inv',c:'#8A8F99',d:1}],
  function(k){var y=ym(S.s,pts[k].i);return y.m===0?String(y.y):(pts.length<25?lbl(S.s,pts[k].i):null)},
  function(k){var x=pts[k];return '<b>'+lbl(S.s,x.i)+'</b><br>'+L.sret_t_div+': <b>'+money(x.v)+'</b><br>'+L.sret_t_px+': '+money(x.q)+'<br>'+L.sret_t_in+': '+money(x.inv)})}
tI.addEventListener('change',function(){load()});tI.addEventListener('keydown',function(e){if(e.key==='Enter')load()});
[aI,mI].forEach(function(x){x.addEventListener('input',calc)});fS.addEventListener('change',calc);share('rzr-share',L.sret_share_t);
var h=decodeURIComponent(location.hash.slice(1)).split('~'),keep=null;
if(h[0]&&/^[A-Za-z0-9-]{1,8}$/.test(h[0])){tI.value=h[0].toUpperCase();if(/^\d{4}-\d{2}$/.test(h[1]||''))keep=h[1];if(+h[2]>0)aI.value=+h[2];if(+h[3]>0)mI.value=+h[3]}
load(keep);onResize(function(){if(S)draw()});
"""
    return body, js


def p_div(L, ctx):
    body = (f'<h1>{ICON["div"]} {L["n_div"]}</h1><p class="sub">{L["div_sub"]}</p><div class="card"><div class="inputs">'
            + fld("rzr-t", L["div_stock"], f'<input id="rzr-t" list="rzr-tl" placeholder="{L["div_ph"]}" autocomplete="off" spellcheck="false"><datalist id="rzr-tl"></datalist>', "")
            + fld("rzr-amt", L["div_amt"], num_in("rzr-amt", 50000, "1000", mode="numeric"), L["div_start"])
            + fld("rzr-add", L["div_add"], num_in("rzr-add", 500, "50", mode="numeric"), L["div_addn"])
            + fld("rzr-yrs", L["div_yrs"], num_in("rzr-yrs", 20, "1", "1", "50", "numeric"), L["div_yrsn"])
            + fld("rzr-y", L["div_y"], num_in("rzr-y", 3.5, "0.1", "0", "20"), L["div_yn"])
            + fld("rzr-g", L["div_g"], num_in("rzr-g", 5, "0.5", "-20", "30"), L["div_gn"])
            + fld("rzr-pg", L["div_pg"], num_in("rzr-pg", 4, "0.5", "-20", "30"), L["div_pgn"])
            + f'<div class="fld"><label>{L["div_d"]}</label><div class="tgl" id="rzr-ri"><button type="button" data-v="1" class="on">{L["div_ri"]}</button><button type="button" data-v="0">{L["div_cash"]}</button></div><div class="nm">&nbsp;</div></div>'
            + '</div><div class="chips" id="rzr-chips"></div></div>' + hero()
            + '<div class="card">' + CHART.format(L["div_aria"]) + legend([("#4FA37A", L["div_leg"])])
            + '<div class="grid4" id="rzr-miles"></div><div class="insight" id="rzr-ins"></div></div>' + SHARE.format(L["share"])
            + explain(L, "div") + f'<p class="note">{L["edu"]}</p>')
    js = r"""
var D={},ri=1,pts=[];
(function(){var h0=decodeURIComponent(location.hash.slice(1));if(/^[A-Za-z0-9.-]{1,8}$/.test(h0))$('rzr-t').value=h0.toUpperCase()})();
['KO','O','JNJ','PEP','PG','VZ','ABBV','MSFT'].forEach(function(t){var c=document.createElement('span');c.className='chip';c.textContent=t;c.dataset.t=t;c.onclick=function(){$('rzr-t').value=t;pick()};$('rzr-chips').appendChild(c)});
fetch(AB+'/assets/sret/divs.json').then(function(r){return r.json()}).then(function(d){D=d;var o='';for(var t in d)o+='<option value="'+t+'">'+d[t][2].replace(/</g,'')+'</option>';$('rzr-tl').innerHTML=o;if($('rzr-t').value)pick()}).catch(function(){});
function pick(){var t=($('rzr-t').value||'').trim().toUpperCase(),x=D[t];[].forEach.call(document.querySelectorAll('#rzr-chips .chip'),function(c){c.classList.toggle('on',c.dataset.t===t)});
  if(!x){$('rzr-t-n').textContent=t?F(L.div_nodata,t.replace(/[^A-Z0-9.-]/g,'')):'';calc();return}
  $('rzr-t-n').textContent=F(L.div_info,x[2],pct(x[0]/100,2))+(x[1]!=null?F(L.div_info_g,pct(x[1]/100,1)):'');$('rzr-y').value=x[0];if(x[1]!=null)$('rzr-g').value=x[1];calc()}
tgl('rzr-ri',function(v){ri=+v;calc()});
function calc(){var A=num('rzr-amt',0,1e10),M=num('rzr-add',0,1e8),N=Math.round(num('rzr-yrs',1,50)),Y=num('rzr-y',0,20)/100,G=num('rzr-g',-20,30)/100,PG=num('rzr-pg',-20,30)/100;
  var price=1,dps=Y,sh=A,inv=A,rm=Math.pow(1+PG,1/12)-1,first=0;pts=[];
  for(var y=1;y<=N;y++){var inc=0;for(var m=0;m<12;m++){price*=1+rm;var d=sh*dps/12;inc+=d;if(ri)sh+=d/price;sh+=M/price;inv+=M}if(y===1)first=inc;pts.push({y:y,inc:inc,val:sh*price,inv:inv});dps*=1+G}
  var E=pts[N-1];$('rzr-k').innerHTML=F(L.div_k,N);$('rzr-final').textContent=money(E.inc);$('rzr-sub').innerHTML=F(L.div_sub2,money(E.inc/12),money(first),money(first/12));
  $('rzr-miles').innerHTML=miles([[L.div_m_val,money(E.val)],[L.div_m_in,money(E.inv)],[ri?L.div_m_ri:L.div_m_cash,money(pts.reduce(function(a,x){return a+x.inc},0))],[L.div_m_yoc,pct(E.inv?E.inc/E.inv:0,1)]]);
  var ins=first>0?F(L.div_i,fmt(E.inc/first,1),N)+(ri?L.div_i_ri:'')+(M>0?F(L.div_i_m,money(M)):'')+'.':'';$('rzr-ins').textContent=ins;$('rzr-ins').style.display=ins?'':'none';
  chart($('rzr-svg'),$('rzr-tip'),pts,[{k:'inc',c:'#4FA37A'}],function(k){return F(L.yr,pts[k].y)},function(k){var x=pts[k];return '<b>'+F(L.year_n,x.y)+'</b><br>'+L.div_t_inc+': <b>'+money(x.inc)+'</b><br>'+L.div_t_mo+': '+money(x.inc/12)+'<br>'+L.div_t_val+': '+money(x.val)},1)}
['rzr-amt','rzr-add','rzr-yrs','rzr-y','rzr-g','rzr-pg'].forEach(function(i){$(i).addEventListener('input',calc)});
$('rzr-t').addEventListener('change',pick);$('rzr-t').addEventListener('keydown',function(e){if(e.key==='Enter')pick()});share('rzr-share',L.div_share_t);calc();onResize(calc);
"""
    return body, js


def p_ci(L, ctx):
    body = (f'<h1>{ICON["ci"]} {L["n_ci"]}</h1><p class="sub">{L["ci_sub"]}</p><div class="card"><div class="inputs">' + curfld(L, ctx)
            + fld("rzr-p", L["ci_p"], num_in("rzr-p", 10000, 100, mode="numeric", m=ctx["m"]))
            + fld("rzr-c", L["ci_c"], num_in("rzr-c", 300, 50, mode="numeric", m=ctx["m"]))
            + fld("rzr-r", L["ci_r"], num_in("rzr-r", 7, "0.1", "0", "50"))
            + fld("rzr-n", L["ci_n"], num_in("rzr-n", 25, "1", "1", "60", "numeric"), L["ci_nn"])
            + f'</div><div style="margin-top:14px" class="fld"><label>{L["ci_f"]}</label><div class="tgl" id="rzr-f">'
            + "".join(f'<button type="button" data-v="{v}"' + (' class="on"' if v == 12 else "") + f'>{L["ci_f%d" % v]}</button>' for v in (1, 4, 12, 365))
            + '</div></div></div>' + hero()
            + '<div class="card">' + CHART.format(L["ci_aria"]) + legend([("#4FA37A", L["ci_l_v"]), ("#8A8F99", L["ci_l_in"])]) + '<div class="insight" id="rzr-ins"></div></div>'
            + '<div class="card"><div class="tw"><table class="yt"><thead><tr>' + "".join(f"<th>{L[k]}</th>" for k in ("ci_th_y", "ci_th_in", "ci_th_i", "ci_th_ti", "ci_th_v"))
            + '</tr></thead><tbody id="rzr-tb"></tbody></table></div></div>' + SHARE.format(L["share"]) + explain(L, "ci") + f'<p class="note">{L["edu"]}</p>')
    js = r"""
var FQ=12,pts=[];tgl('rzr-f',function(v){FQ=+v;calc()});
function calc(){var P=num('rzr-p',0,1e10),C=num('rzr-c',0,1e8),R=num('rzr-r',0,50)/100,N=Math.round(num('rzr-n',1,60));
  var mg=Math.pow(1+R/FQ,FQ/12)-1,v=P,inv=P,ti=0;pts=[{y:0,v:P,inv:P,i:0,ti:0}];
  for(var y=1;y<=N;y++){var iy=0;for(var m=0;m<12;m++){var it=v*mg;iy+=it;v+=it+C;inv+=C}ti+=iy;pts.push({y:y,v:v,inv:inv,i:iy,ti:ti})}
  var E=pts[N],eff=Math.pow(1+R/FQ,FQ)-1;$('rzr-k').innerHTML=F(L.ci_k,N);$('rzr-final').textContent=money(E.v);
  $('rzr-sub').innerHTML=F(L.ci_sub2,money(E.inv),money(E.ti),pct(eff,2));
  var ins=R>0&&E.v>0?F(L.ci_i,pct(E.ti/E.v,0),pct(R,1),fmt(Math.log(2)/Math.log(1+eff),1)):'';$('rzr-ins').textContent=ins;$('rzr-ins').style.display=ins?'':'none';
  $('rzr-tb').innerHTML=pts.slice(1).map(function(x){return '<tr><td>'+x.y+'</td><td>'+money(x.inv)+'</td><td>'+money(x.i)+'</td><td>'+money(x.ti)+'</td><td><b>'+money(x.v)+'</b></td></tr>'}).join('');
  chart($('rzr-svg'),$('rzr-tip'),pts,[{k:'v',c:'#4FA37A',w:3},{k:'inv',c:'#8A8F99',d:1}],function(k){return k?F(L.yr,k):L.now},function(k){var x=pts[k];return '<b>'+F(L.year_n,x.y)+'</b><br>'+L.ci_t_v+': <b>'+money(x.v)+'</b><br>'+L.ci_t_in+': '+money(x.inv)+'<br>'+L.ci_t_i+': '+money(x.ti)})}
['rzr-p','rzr-c','rzr-r','rzr-n'].forEach(function(i){$(i).addEventListener('input',calc)});share('rzr-share',L.ci_share_t);curbar(calc);calc();onResize(calc);
"""
    return body, js


def p_inf(L, ctx):
    ccs = ctx["inf_cc"]
    sel = ""
    if len(ccs) > 1:
        sel = (f'<div class="fld"><label for="rzr-cc">{L["inf_cc"]}</label><select id="rzr-cc">'
               + "".join(f'<option value="{c}" data-cur="{CUR_OF[c]}">{"" if L["_dir"] == "rtl" else c.upper()}</option>' for c in ccs) + '</select><div class="nm" id="rzr-cc-n">&nbsp;</div></div>')
    body = (f'<h1>{ICON["inf"]} {L["n_inf"]}</h1><p class="sub">{L["inf_sub" if ccs == ["us"] else "inf_sub2"]}</p><div class="card"><div class="inputs">' + sel
            + fld("rzr-a", L["inf_a"], num_in("rzr-a", 100, "1"))
            + fld("rzr-fy", L["inf_from"], '<select id="rzr-fy"></select>')
            + fld("rzr-ty", L["inf_to"], '<select id="rzr-ty"></select>', "")
            + f'<div class="fld"><label>&nbsp;</label><button class="btn ghost" id="rzr-sw" type="button" style="width:100%">{L["inf_sw"]}</button><div class="nm">&nbsp;</div></div>'
            + '</div></div>' + hero() + '<div class="card">' + CHART.format(L["inf_aria"]) + legend([("#C9A961", L["inf_leg"])])
            + '<div class="grid4" id="rzr-miles"></div><p class="note" id="rzr-src"></p></div>' + SHARE.format(L["share"])
            + (explain(L, "inf") if ccs == ["us"] else f'<div class="card explain"><h2>{L["inf_h2"]}</h2><p>{L["inf_p1m"]}</p><p>{L["inf_p2"]}</p></div>'))
    js = r"""
var D={},CC=__CC0__,S,C,Y,last;D[CC]=__CPI0__;
var SRC={bls:L.src_bls,oecd:L.src_oecd,eu:L.src_eu,oecd_eu:L.src_oecd_eu,wb:L.src_wb};
function lb(i){var s=C[i][0];return Y?new Date(Date.UTC(+s.slice(0,4),6,1)).toLocaleDateString(LOC,{year:'numeric',timeZone:'UTC'}):mlabel(+s.slice(0,4),+s.slice(5,7)-1)}
function load(cc){S=D[cc];C=S.s;Y=S.f==='Y';last=C.length-1;var c0=CUR;CUR=$('rzr-cc')?$('rzr-cc').selectedOptions[0].dataset.cur:CURS[0];relabel();
  if(c0!==CUR)$('rzr-a').value=nice(parseFloat($('rzr-a').value||0)*(SC[CUR]||1)/(SC[c0]||1));var o='';for(var i=last;i>=0;i--)o+='<option value="'+i+'">'+lb(i)+'</option>';$('rzr-fy').innerHTML=o;$('rzr-ty').innerHTML=o;
  $('rzr-ty').value=last;$('rzr-fy').value=Math.max(0,last-(Y?20:240));$('rzr-ty-n').textContent=F(L.inf_latest,lb(last));
  $('rzr-src').textContent=F(L.inf_src,SRC[S.src]||S.src)+(Y?' '+L.inf_yr:'')}
function pick(cc,cb){if(D[cc]){load(cc);cb&&cb();return}fetch(AB+'/assets/cpi/'+cc+'.json').then(function(r){return r.json()}).then(function(d){D[cc]=d;load(cc);cb&&cb()}).catch(function(){})}
if($('rzr-cc')){[].forEach.call($('rzr-cc').options,function(o){o.textContent=rname(o.value)});$('rzr-cc').onchange=function(){pick(this.value,calc)}}
load(CC);
var h=location.hash.slice(1).split('~');function hash(){if(h.length>=3){var f0=C.findIndex(function(x){return x[0]===h[1]}),t0=C.findIndex(function(x){return x[0]===h[2]});if(+h[0]>=0)$('rzr-a').value=+h[0];if(f0>=0)$('rzr-fy').value=f0;if(t0>=0)$('rzr-ty').value=t0}}
function calc(){var A=num('rzr-a',0,1e15),f=+$('rzr-fy').value,t=+$('rzr-ty').value,r=C[t][1]/C[f][1],yrs=Math.abs(t-f)/(Y?1:12),v=A*r;
  $('rzr-k').innerHTML=F(L.inf_k,money(A,A%1?2:0),lb(f));$('rzr-final').textContent=F(L.inf_v,money(v,v<1000?2:0),lb(t));
  var up=Math.max(C[t][1],C[f][1])/Math.min(C[t][1],C[f][1])-1,later=t>=f?C[t][1]>=C[f][1]:C[f][1]>=C[t][1],avg=yrs>0?Math.pow(1+up,1/yrs)-1:0;
  $('rzr-sub').innerHTML=F(later?L.inf_rose:L.inf_fell,pct(up,1))+(yrs>=1?F(L.inf_avg,pct(avg,2),fmt(yrs,yrs%1?1:0)):'');
  var a=Math.min(f,t),b=Math.max(f,t),pts=[];for(var i=a;i<=b;i++)pts.push({i:i,v:A*C[i][1]/C[f][1]});
  var step=Math.max(1,Math.round(pts.length/240)),P=pts.filter(function(x,k){return k%step===0||k===pts.length-1});
  chart($('rzr-svg'),$('rzr-tip'),P,[{k:'v',c:'#C9A961',w:3}],function(k){return C[P[k].i][0].slice(0,4)},function(k){return '<b>'+lb(P[k].i)+'</b><br>'+money(P[k].v,2)});
  var dec=[];for(var y=+C[0][0].slice(0,4);y<=+C[last][0].slice(0,4);y+=10){var j=C.findIndex(function(x){return x[0]===y+(Y?'-12':'-01')});if(j>=0)dec.push(j)}
  var u=nice(100*(SC[CUR]||1));$('rzr-miles').innerHTML=dec.slice(-4).map(function(j){return '<div class="mile"><div class="y">'+F(L.inf_m,money(u),lb(j))+'</div><div class="v">'+money(u*C[last][1]/C[j][1])+'</div><div class="y">'+L.inf_today+'</div></div>'}).join('');
  try{history.replaceState(null,'','#'+A+'~'+C[f][0]+'~'+C[t][0]+(CC!==(($('rzr-cc')||{}).value||CC)?'~'+$('rzr-cc').value:''))}catch(e){}}
$('rzr-a').addEventListener('input',calc);$('rzr-fy').onchange=calc;$('rzr-ty').onchange=calc;
$('rzr-sw').onclick=function(){var x=$('rzr-fy').value;$('rzr-fy').value=$('rzr-ty').value;$('rzr-ty').value=x;calc()};share('rzr-share',L.inf_share_t);
if(h[3]&&$('rzr-cc')&&D[h[3]]===undefined&&[].some.call($('rzr-cc').options,function(o){return o.value===h[3]})){$('rzr-cc').value=h[3];pick(h[3],function(){hash();calc()})}else{hash();calc()}onResize(calc);
""".replace("__CPI0__", json.dumps(ctx["cpi0"], separators=(",", ":"))).replace("__CC0__", json.dumps(ccs[0]))
    return body, js


def p_sy(L, ctx):
    rows = ctx["sy"]
    tdv = sum(r["dv"] for r in rows); tbb = sum(r["bb"] for r in rows); tmc = sum(r["mc"] for r in rows)
    trs = ""
    for r in rows:
        t = html.escape(r["t"]); y1, y2 = r["dv"] / r["mc"], r["bb"] / r["mc"]
        trs += (f'<tr data-s="{html.escape(r["s"])}"><td><a href="{ctx["stock_url"](r["t"])}">{t}</a><small>{html.escape(r["n"])} · {_f(L, "sy_fy", r["end"][:7])}</small></td>'
                + "".join(f'<td data-v="{v:.6g}" data-f="{f}"></td>' for v, f in ((r["mc"], "b"), (r["dv"], "b"), (r["bb"], "b"), (r["dv"] + r["bb"], "b"), (y1, "p"), (y2, "p"), (y1 + y2, "P")))
                + "</tr>")
    secs = sorted({r["s"] for r in rows if r["s"]})
    sec_lab = ctx.get("sector_label") or (lambda s, _l=ctx.get("lang"): sector_name(s, _l))
    body = (f'<h1>{ICON["sy"]} {L["n_sy"]}</h1><p class="sub">{_f(L, "sy_sub", len(rows))}</p>'
            f'<div class="card hero"><div class="k">{_f(L, "sy_k", len(rows))}</div><div class="big up" data-v="{tdv + tbb:.6g}" data-f="b"></div>'
            f'<div class="k" id="rzr-parts" data-a="{tdv:.6g}" data-b="{tbb:.6g}" data-c="{(tdv + tbb) / tmc:.6g}"></div></div>'
            f'<div class="card"><div class="fbar"><select id="rzr-sec" aria-label="{L["sy_th"][0]}"><option value="">{L["sy_all"]}</option>'
            + "".join(f'<option value="{html.escape(s)}">{html.escape(sec_lab(s))}</option>' for s in secs)
            + f'</select><input id="rzr-q" placeholder="{L["sy_find"]}" aria-label="{L["sy_find"]}"><span class="note" id="rzr-cnt"></span></div>'
            f'<div class="tw"><table class="yt" id="rzr-tbl"><thead><tr>' + "".join(f"<th>{h}</th>" for h in L["sy_th"]) + f'</tr></thead><tbody>{trs}</tbody></table></div></div>'
            + explain(L, "sy") + f'<p class="note">{L["edu"]}</p>')
    js = r"""
function cell(td){var v=+td.dataset.v,f=td.dataset.f;td.innerHTML=f==='b'?short(v):f==='P'?'<b>'+pct(v,2)+'</b>':pct(v,2)}
[].forEach.call(document.querySelectorAll('#rzr [data-f]'),cell);var pa=$('rzr-parts');pa.innerHTML=F(L.sy_parts,short(+pa.dataset.a),short(+pa.dataset.b),pct(+pa.dataset.c,1));
var tb=$('rzr-tbl').tBodies[0],rows=[].slice.call(tb.rows),col=-1,desc=true,H=[].slice.call($('rzr-tbl').tHead.rows[0].cells),lab=H.map(function(h){return h.textContent});
function apply(){var s=$('rzr-sec').value,q=($('rzr-q').value||'').trim().toLowerCase(),n=0;rows.forEach(function(r){var ok=(!s||r.dataset.s===s)&&(!q||r.cells[0].textContent.toLowerCase().indexOf(q)>-1);r.style.display=ok?'':'none';if(ok)n++});$('rzr-cnt').textContent=F(L.sy_cnt,fmt(n))}
function sort(c){if(c===col)desc=!desc;else{col=c;desc=c!==0}
  rows.sort(function(a,b){if(c===0){var x=a.cells[0].textContent,y=b.cells[0].textContent;return desc?y.localeCompare(x):x.localeCompare(y)}var x=+a.cells[c].dataset.v,y=+b.cells[c].dataset.v;return desc?y-x:x-y});
  rows.forEach(function(r){tb.appendChild(r)});H.forEach(function(th,i){th.classList.toggle('on',i===c);th.textContent=lab[i]+(i===c?(desc?' ▾':' ▴'):'')})}
H.forEach(function(th,i){th.onclick=function(){sort(i)}});$('rzr-sec').onchange=apply;$('rzr-q').oninput=apply;sort(7);apply();
"""
    return body, js


def p_mtg(L, ctx):
    mr, ml, m = ctx["mr"], ctx["mloc"], ctx["m"]
    def w(cls, h):   # US-only / local-only fields
        return h.replace('<div class="fld">', f'<div class="fld {cls}">', 1)
    mk = ""
    if ml:
        mk = (f'<div style="margin-bottom:14px" class="fld"><label>{L["mtg_mk"]}</label><div class="tgl" id="rzr-mk"><button type="button" data-v="l" class="on">{"" if L["_dir"] == "rtl" else ml["cc"].upper()}</button>'
              f'<button type="button" data-v="us">{L["mtg_us"]}</button></div></div>')
    r0 = (ml["rate"] if ml["rate"] is not None else "") if ml else mr["r30"]
    body = (f'<h1>{ICON["mtg"]} {L["n_mtg_l" if ml else "n_mtg"]}</h1><p class="sub">{L["mtg_sub_l" if ml else "mtg_sub"]}</p><div class="card">{mk}<div class="inputs">'
            + fld("rzr-hp", L["mtg_hp"], num_in("rzr-hp", 420000, 5000, mode="numeric", m=m))
            + fld("rzr-dp", L["mtg_dp"], num_in("rzr-dp", 20, "1", "0", "100"), "")
            + (fld("rzr-r", L["mtg_r"], num_in("rzr-r", r0, "0.01", "0", "60"), "").replace('<div class="fld">', '<div class="fld" style="grid-column:span 2">', 1).replace('class="nm"', 'class="nm wrap"') if ml
               else fld("rzr-r", L["mtg_r"], num_in("rzr-r", r0, "0.01", "0", "60"), ""))
            + f'<div class="fld"{' style="grid-column:span 2"' if ml else ''}><label>{L["mtg_tm"]}</label><div class="tgl" id="rzr-tm">'
            + "".join(f'<button type="button" data-v="{v}"' + (' class="on"' if v == (25 if ml else 30) else "") + f'>{_f(L, "mtg_yr", v)}</button>' for v in ((15, 20, 25, 30) if ml else (15, 20, 30)))
            + '</div><div class="nm">&nbsp;</div></div>'
            + w("us", fld("rzr-tx", L["mtg_tx"], num_in("rzr-tx", 1.1, "0.05", "0", "5"), L["mtg_txn"]))
            + w("us", fld("rzr-ins", L["mtg_ins"], num_in("rzr-ins", 1800, 100, mode="numeric", m=m)))
            + w("us", fld("rzr-hoa", L["mtg_hoa"], num_in("rzr-hoa", 0, 10, mode="numeric", m=m)))
            + w("us", fld("rzr-pmi", L["mtg_pmi"], num_in("rzr-pmi", 0.5, "0.05", "0", "3"), L["mtg_pmin"]))
            + (w("loc", fld("rzr-li", L["mtg_lins"], num_in("rzr-li", 0, "0.05", "0", "3"), L["mtg_linsn"])) if ml else "")
            + '</div></div>' + hero(L["mtg_k"])
            + '<div class="card">' + CHART.format(L["mtg_aria"]) + legend([("#C9A961", L["mtg_l_b"]), ("#E06B66", L["mtg_l_i"]), ("#4FA37A", L["mtg_l_p"])])
            + '<div class="grid4" id="rzr-miles"></div><div class="insight" id="rzr-ins2"></div></div>'
            + '<div class="card"><div class="tw"><table class="yt"><thead><tr>' + "".join(f"<th>{h}</th>" for h in L["mtg_th"]) + '</tr></thead><tbody id="rzr-tb"></tbody></table></div></div>'
            + SHARE.format(L["share"])
            + f'<div class="card explain"><h2>{L["mtg_h2"]}</h2><p>{L["mtg_p1"]}</p><p>{_f(L, "mtg_p2", ctx["date"](mr["d"]))}</p>' + (f'<p>{L["mtg_p3"]}</p>' if ml else "") + '</div>' + f'<p class="note">{L["edu_fin"]}</p>')
    js = (r"""
var R={r15:__R15__,r30:__R30__},ML=__ML__,MD=ML?'l':'us',TM=ML?25:30,pts=[],rT=false;
function mode(v){MD=v;[].forEach.call(document.querySelectorAll('#rzr .fld.us'),function(e){e.style.display=MD==='us'?'':'none'});
  [].forEach.call(document.querySelectorAll('#rzr .fld.loc'),function(e){e.style.display=MD==='l'?'':'none'});
  setcur(MD==='l'?ML.cur:'USD');if(!rT){var a=MD==='l'?ML.rate:us();if(a!=null)$('rzr-r').value=a}avgn()}
function us(){return TM<=15?R.r15:R.r30}
function avgn(){var t='';if(MD==='l'){t=ML.rate==null?L.mtg_norate:F(ML.k==='ecb'?L.mtg_lrate:L.mtg_prate,rname(ML.cc),pct(ML.r/100,2),mlabel(+ML.d.slice(0,4),+ML.d.slice(5,7)-1))}else{t=F(L.mtg_avg,TM<=15?15:30,pct(us()/100,2))}$('rzr-r-n').textContent=t}
if(ML){CUR=ML.cur;$('rzr-mk').querySelector('button').textContent=rname(ML.cc);tgl('rzr-mk',function(v){mode(v);calc()});mode('l')}else avgn();
tgl('rzr-tm',function(v){TM=+v;var a=MD==='us'?us():null;if(a&&!rT)$('rzr-r').value=a;avgn();calc()});$('rzr-r').addEventListener('input',function(){rT=true});
function calc(){if($('rzr-r').value===''){$('rzr-final').textContent='—';$('rzr-sub').textContent=L.mtg_norate;return}var US=MD==='us',HP=num('rzr-hp',0,1e9),DP=num('rzr-dp',0,100)/100,rate=num('rzr-r',0,60)/100,TX=US?num('rzr-tx',0,5)/100:0,INS=US?num('rzr-ins',0,1e6):0,HOA=US?num('rzr-hoa',0,1e5):0,PMI=US?num('rzr-pmi',0,3)/100:0,LI=!US&&$('rzr-li')?num('rzr-li',0,3)/100:0;
  var Ln=HP*(1-DP),n=TM*12,r=rate/12,pi=Ln<=0?0:r>0?Ln*r/(1-Math.pow(1+r,-n)):Ln/n;$('rzr-dp-n').textContent=F(L.mtg_dpv,money(HP*DP),money(Ln));
  var bal=Ln,ti=0,tp=0,tpmi=0,pm=0,fp=0,rows='';pts=[{y:0,b:Ln,i:0,p:0}];
  for(var y=1;y<=TM;y++){var yi=0,yp=0;for(var m=0;m<12;m++){var it=bal*r,pr=Math.min(bal,pi-it);if(bal>HP*0.8&&PMI>0){var c=Ln*PMI/12;tpmi+=c;pm++;if(!fp)fp=c}bal-=pr;yi+=it;yp+=pr}
    ti+=yi;tp+=yp;pts.push({y:y,b:Math.max(0,bal),i:ti,p:tp});rows+='<tr><td>'+y+'</td><td>'+money(yp)+'</td><td>'+money(yi)+'</td><td>'+money(Math.max(0,bal))+'</td></tr>'}
  var tax=HP*TX/12,ins=INS/12,li=Ln*LI/12;$('rzr-final').textContent=money(pi+tax+ins+HOA+fp+li);
  $('rzr-sub').innerHTML=(US?[F(L.mtg_s_pi,money(pi)),F(L.mtg_s_tax,money(tax)),F(L.mtg_s_ins,money(ins))].concat(HOA?[F(L.mtg_s_hoa,money(HOA))]:[]).concat(fp?[F(L.mtg_s_pmi,money(fp),fmt(pm/12,1))]:[])
    :[F(L.mtg_s_pi,money(pi))].concat(li?[F(L.mtg_s_lins,money(li))]:[])).join(' · ');
  $('rzr-miles').innerHTML=miles([[L.mtg_m_loan,money(Ln)],[L.mtg_m_int,money(ti)],[L.mtg_m_all,money(pi*n+(tax+ins+HOA+li)*n+tpmi)],[L.mtg_m_off,String(new Date().getFullYear()+TM)]]);
  var half=pts.findIndex(function(x){return x.p>=Ln/2});$('rzr-ins2').textContent=Ln>0?F(L.mtg_i,TM,money(ti),pct(ti/Ln,0),half):'';$('rzr-tb').innerHTML=rows;
  chart($('rzr-svg'),$('rzr-tip'),pts,[{k:'b',c:'#C9A961',w:3},{k:'i',c:'#E06B66'},{k:'p',c:'#4FA37A'}],function(k){return k?F(L.yr,k):L.now},function(k){var x=pts[k];return '<b>'+F(L.year_n,x.y)+'</b><br>'+L.mtg_t_b+': <b>'+money(x.b)+'</b><br>'+L.mtg_t_i+': '+money(x.i)+'<br>'+L.mtg_t_p+': '+money(x.p)})}
['rzr-hp','rzr-dp','rzr-r','rzr-tx','rzr-ins','rzr-hoa','rzr-pmi','rzr-li'].forEach(function(i){if($(i))$(i).addEventListener('input',calc)});share('rzr-share',L.mtg_share_t);calc();onResize(calc);
""").replace("__R30__", str(mr["r30"])).replace("__R15__", str(mr["r15"])).replace("__ML__", json.dumps(ml and {"cc": ml["cc"], "cur": ml["cur"], "rate": ml["rate"], "r": ml["rate"], "d": ml["d"], "k": ml["k"]}))
    return body, js


def p_fire(L, ctx):
    body = (f'<h1>{ICON["fire"]} {L["n_fire"]}</h1><p class="sub">{L["fire_sub"]}</p><div class="card"><div class="inputs">' + curfld(L, ctx)
            + fld("rzr-age", L["fire_age"], num_in("rzr-age", 30, "1", "16", "80", "numeric"))
            + fld("rzr-sv", L["fire_sv"], num_in("rzr-sv", 40000, 1000, mode="numeric", m=ctx["m"]))
            + fld("rzr-mo", L["fire_mo"], num_in("rzr-mo", 1500, 100, mode="numeric", m=ctx["m"]))
            + fld("rzr-sp", L["fire_sp"], num_in("rzr-sp", 50000, 1000, mode="numeric", m=ctx["m"]), L["fire_spn"])
            + fld("rzr-ret", L["fire_ret"], num_in("rzr-ret", 7, "0.5", "0", "20"), L["fire_retn"])
            + fld("rzr-inf", L["fire_inf"], num_in("rzr-inf", 3, "0.1", "0", "15"))
            + fld("rzr-wr", L["fire_wr"], num_in("rzr-wr", 4, "0.1", "2", "8"), L["fire_wrn"])
            + fld("rzr-ss", L["fire_ss"], num_in("rzr-ss", 0, 1000, mode="numeric", m=ctx["m"]), L["fire_ssn"])
            + '</div></div>' + hero(L["fire_k"])
            + '<div class="card">' + CHART.format(L["fire_aria"]) + legend([("#4FA37A", L["fire_l_v"]), ("#C9A961", L["fire_l_n"])])
            + '<div class="grid4" id="rzr-miles"></div><div class="insight" id="rzr-ins"></div></div>' + SHARE.format(L["share"]) + explain(L, "fire") + f'<p class="note">{L["edu_fin"]}</p>')
    js = r"""
var pts=[];
function calc(){var age=Math.round(num('rzr-age',16,80)),S=num('rzr-sv',0,1e10),M=num('rzr-mo',0,1e8),SP=num('rzr-sp',0,1e8),R=num('rzr-ret',0,20)/100,I=num('rzr-inf',0,15)/100,WR=num('rzr-wr',2,8)/100,SS=num('rzr-ss',0,1e8);
  var need=Math.max(0,SP-SS)/WR,real=(1+R)/(1+I)-1,rm=Math.pow(1+real,1/12)-1,v=S,hit=v>=need?age:null;pts=[{a:age,v:S,n:need}];
  for(var y=1;y<=90-age;y++){for(var m=0;m<12;m++)v=v*(1+rm)+M;pts.push({a:age+y,v:v,n:need});if(hit==null&&v>=need)hit=age+y}
  pts=pts.slice(0,Math.min(pts.length-1,Math.max(10,(hit!=null?hit-age:60)+5))+1);
  $('rzr-final').textContent=money(need);$('rzr-sub').innerHTML=hit!=null?(hit===age?L.fire_have:F(L.fire_hit,hit,hit-age)):L.fire_never;
  var at=function(a){var x=pts.filter(function(p){return p.a===a})[0];return x?money(x.v):'—'},E=pts[pts.length-1];
  $('rzr-miles').innerHTML=miles([[F(L.fire_at,50),at(50)],[F(L.fire_at,60),at(60)],[F(L.fire_at,67),at(67)],[F(L.fire_inc,E.a),money(E.v*WR+SS)]]);
  var ins='';if(hit==null||hit-age>5){var tgt=hit==null?age+25:hit-5,yrs=tgt-age,g=Math.pow(1+rm,yrs*12),n2=yrs>0?(need-S*g)/(rm?(g-1)/rm:yrs*12):0;if(yrs>0&&n2>M)ins=F(L.fire_i,tgt,money(n2))}
  $('rzr-ins').textContent=ins;$('rzr-ins').style.display=ins?'':'none';
  chart($('rzr-svg'),$('rzr-tip'),pts,[{k:'v',c:'#4FA37A',w:3},{k:'n',c:'#C9A961',d:1}],function(k){return F(L.fire_t_age,pts[k].a)},function(k){var x=pts[k];return '<b>'+F(L.fire_t_age,x.a)+'</b><br>'+L.fire_t_v+': <b>'+money(x.v)+'</b><br>'+L.fire_t_n+': '+money(x.n)})}
['rzr-age','rzr-sv','rzr-mo','rzr-sp','rzr-ret','rzr-inf','rzr-wr','rzr-ss'].forEach(function(i){$(i).addEventListener('input',calc)});share('rzr-share',L.fire_share_t);curbar(calc);calc();onResize(calc);
"""
    return body, js


def p_avg(L, ctx):
    body = (f'<h1>{ICON["avg"]} {L["n_avg"]}</h1><p class="sub">{L["avg_sub"]}</p>'
            '<div class="card"><div class="tw"><table class="yt" id="rzr-buys"><thead><tr>' + "".join(f"<th>{h}</th>" for h in L["avg_th"])
            + f'</tr></thead><tbody></tbody></table></div><div style="margin-top:10px"><button class="btn ghost" id="rzr-addrow" type="button">{L["avg_addrow"]}</button></div></div>'
            '<div class="card"><div class="inputs">'
            + fld("rzr-t", L["avg_stock"], f'<input id="rzr-t" list="rzr-tl" placeholder="{L["avg_ph"]}" autocomplete="off" spellcheck="false"><datalist id="rzr-tl"></datalist>', L["avg_fill"])
            + fld("rzr-now", L["avg_now"], '<input id="rzr-now" type="number" min="0" step="0.01" inputmode="decimal">')
            + fld("rzr-bp", L["avg_bp"], '<input id="rzr-bp" type="number" min="0" step="0.01" inputmode="decimal">', L["avg_bpn"])
            + fld("rzr-tg", L["avg_tg"], '<input id="rzr-tg" type="number" min="0" step="0.01" inputmode="decimal">', L["avg_tgn"])
            + '</div></div>' + hero(L["avg_k"], "").replace('id="rzr-final"', 'id="rzr-final" style="color:var(--gold)"')
            + '<div class="card"><div class="grid4" id="rzr-miles"></div><div class="insight" id="rzr-ins"></div></div>'
            + explain(L, "avg") + f'<p class="note">{L["edu"]}</p>')
    js = r"""
var tb=$('rzr-buys').tBodies[0],Q=null;
function row(s,p){var tr=document.createElement('tr');tr.innerHTML='<td></td><td><input type="number" min="0" step="any" inputmode="decimal" value="'+(s||'')+'"></td><td><input type="number" min="0" step="any" inputmode="decimal" value="'+(p||'')+'"></td><td></td><td><button type="button" class="btn ghost" style="padding:4px 10px" aria-label="'+L.avg_rm+'">✕</button></td>';
  [].forEach.call(tr.querySelectorAll('input'),function(i){i.addEventListener('input',calc)});tr.querySelector('button').onclick=function(){if(tb.rows.length>1){tr.remove();calc()}};tb.appendChild(tr);calc()}
$('rzr-addrow').onclick=function(){row()};row(50,182.4);row(30,141.1);row(20,118.75);tickers('rzr-tl');
function pick(){var t=($('rzr-t').value||'').trim().toUpperCase();if(!t)return;
  var go=function(){var p=Q&&Q[t];if(p){$('rzr-now').value=p;$('rzr-t-n').textContent=F(L.avg_latest,money(p,2))}else $('rzr-t-n').textContent=F(L.avg_noprice,t.replace(/[^A-Z0-9.-]/g,''));calc()};
  if(Q)go();else fetch(QUOTES+'?v='+Math.floor(Date.now()/9e5)).then(function(r){return r.json()}).then(function(d){Q={};var q=d.q||{};for(var k in q){var v=q[k];Q[k]=Array.isArray(v)?v[0]:v}go()}).catch(function(){$('rzr-t-n').textContent=L.avg_noq})}
$('rzr-t').addEventListener('change',pick);$('rzr-t').addEventListener('keydown',function(e){if(e.key==='Enter')pick()});
function calc(){var sh=0,cost=0,i=0;[].forEach.call(tb.rows,function(tr){i++;var a=tr.querySelectorAll('input'),s=parseFloat(a[0].value)||0,p=parseFloat(a[1].value)||0;tr.cells[0].textContent='#'+i;tr.cells[3].textContent=s&&p?money(s*p,2):'';sh+=s;cost+=s*p});
  var avg=sh?cost/sh:0,now=parseFloat($('rzr-now').value)||0,bp=parseFloat($('rzr-bp').value)||0,tg=parseFloat($('rzr-tg').value)||0;
  $('rzr-final').textContent=sh?money(avg,2):'—';$('rzr-sub').innerHTML=F(L.avg_s,fmt(sh,sh%1?4:0),money(cost,2));
  var pl=now?sh*now-cost:null,cl=function(v,t){return '<span class="'+(v>=0?'up':'dn')+'">'+t+'</span>'};
  $('rzr-miles').innerHTML=miles([[L.avg_m_val,now?money(sh*now,2):'—'],[L.avg_m_pl,pl==null?'—':cl(pl,(pl>0?'+':'')+money(pl,2))],[L.avg_m_ret,pl==null||!cost?'—':cl(pl,pct(pl/cost,2,1))],[L.avg_m_be,sh?money(avg,2):'—']]);
  var ins='';if(bp&&tg&&sh){if(bp>=tg)ins=F(L.avg_i_no,money(bp,2),money(tg,2));else if(tg>=avg)ins=F(L.avg_i_ok,money(avg,2));else{var n=Math.ceil((tg*sh-cost)/(bp-tg));ins=F(L.avg_i_n,money(tg,2),fmt(n),money(bp,2),money(n*bp))}}
  else if(bp&&sh)ins=F(L.avg_i_dbl,fmt(sh,0),money(bp,2),money((cost+sh*bp)/(2*sh),2));$('rzr-ins').textContent=ins;$('rzr-ins').style.display=ins?'':'none'}
['rzr-now','rzr-bp','rzr-tg'].forEach(function(i){$(i).addEventListener('input',calc)});calc();
"""
    return body, js


def p_cgt(L, ctx):
    m = ctx["usd"]
    rows = "".join(f"<tr><td>{r}</td>" + "".join(f"<td>{c}</td>" for c in cs) + "</tr>" for r, cs in (
        (_pc(L, 0), [_f(L, "cgt_upto", m(TAX[s]["lt"][0])) for s in "sjh"]),
        (_pc(L, 15), [m(TAX[s]["lt"][0] + 1) + " – " + m(TAX[s]["lt"][1]) for s in "sjh"]),
        (_pc(L, 20), [_f(L, "cgt_over", m(TAX[s]["lt"][1])) for s in "sjh"])))
    loc = ctx["cgt_loc"]   # [(cc, rules, texts)]
    lm = ctx["m"]
    def w(cls, h, span=False):
        return h.replace('<div class="fld">', f'<div class="fld {cls}"' + (' style="grid-column:span 2"' if span else '') + '>', 1)
    mk, lf, lx = "", "", ""
    if loc:
        mk = (f'<div style="margin-bottom:14px" class="fld"><label>{L["mtg_mk"]}</label><div class="tgl" id="rzr-mk">'
              + "".join(f'<button type="button" data-v="{c}"' + (' class="on"' if k == 0 else "") + f'>{"" if L["_dir"] == "rtl" else c.upper()}</button>' for k, (c, _, _) in enumerate(loc))
              + f'<button type="button" data-v="us">{L["mtg_us"]}</button></div></div>')
        for c, ru, tx in loc:
            f = tx.get("f", {})
            if "al" in ru:
                lf += w("loc c-" + c, fld("rzr-al-" + c, f["al"][0], num_in("rzr-al-" + c, ru["al"], 100, mode="numeric"), f["al"][1]))
            if "oi" in ru:
                lf += w("loc c-" + c, fld("rzr-oi-" + c, f["oi"][0], num_in("rzr-oi-" + c, ru["oi"], 1000, mode="numeric"), f["oi"][1]))
            if "hy" in ru:
                lf += w("loc c-" + c, fld("rzr-hy-" + c, f["hy"][0], f'<select id="rzr-hy-{c}">' + "".join(f'<option value="{k}">{o}</option>' for k, o in enumerate(f["hy"][1])) + '</select>'))
            if "pp" in ru:
                lf += w("loc c-" + c, fld("rzr-pp-" + c, f["pp"][0], num_in("rzr-pp-" + c, 0, "0.1", "0", "1000"), f["pp"][1]))
            lx += (f'<div class="card explain loc c-{c}"><h2>{tx["h"]}</h2>' + "".join(f"<p>{x}</p>" for x in tx["p"]) + '</div>')
    body = (f'<h1>{ICON["cgt"]} {L["n_cgt_l" if loc else "n_cgt"]}</h1><p class="sub">{L["cgt_sub_l" if loc else "cgt_sub"]}</p><div class="card">{mk}<div class="inputs">'
            + fld("rzr-buy", L["cgt_buy"], num_in("rzr-buy", 10000, 100, m=lm if loc else None), L["cgt_buyn"])
            + fld("rzr-sell", L["cgt_sell"], num_in("rzr-sell", 25000, 100, m=lm if loc else None), L["cgt_selln"])
            + lf
            + f'<div class="fld us"><label>{L["cgt_hold"]}</label><div class="tgl" id="rzr-hold"><button type="button" data-v="s">{L["cgt_s"]}</button><button type="button" data-v="l" class="on">{L["cgt_l"]}</button></div><div class="nm">&nbsp;</div></div>'
            + w("us", fld("rzr-st", L["cgt_st"], f'<select id="rzr-st"><option value="s">{L["cgt_st_s"]}</option><option value="j">{L["cgt_st_j"]}</option><option value="h">{L["cgt_st_h"]}</option></select>'))
            + w("us", fld("rzr-inc", L["cgt_inc"], num_in("rzr-inc", 85000, "1000", mode="numeric"), L["cgt_incn"]))
            + w("us", fld("rzr-ded", L["cgt_ded"], '<input id="rzr-ded" type="number" min="0" step="100" inputmode="numeric">', ""))
            + '</div></div>' + hero(L["cgt_k_l" if loc else "cgt_k"], "dn")
            + '<div class="card"><div class="grid4" id="rzr-miles"></div><div class="insight" id="rzr-ins"></div></div>'
            + lx + f'<div class="card explain us"><h2>{L["cgt_h2"]}</h2><div class="tw"><table class="yt"><thead><tr><th>{L["cgt_rate"]}</th><th>{L["cgt_st_s"]}</th><th>{L["cgt_st_j"]}</th><th>{L["cgt_st_h"]}</th></tr></thead><tbody>{rows}</tbody></table></div>'
            + f'<p style="margin-top:12px">{L["cgt_p1"]}</p><p>{L["cgt_p2"]}</p></div><p class="note">{L["cgt_note"]}</p>')
    js = r"""
var TX=__TAX__,HD='l',LC=__LOC__,MK=LC.length?LC[0].c:'us';tgl('rzr-hold',function(v){HD=v;calc()});
function pr(r){var v=Math.round(r*1e5),d=v%10?3:v%100?2:v%1000?1:0;return pct(r,d)}
function mkt(v){MK=v;var c=LC.filter(function(x){return x.c===v})[0];[].forEach.call(document.querySelectorAll('#rzr .us'),function(e){e.style.display=v==='us'?'':'none'});
  [].forEach.call(document.querySelectorAll('#rzr .loc'),function(e){e.style.display=e.classList.contains('c-'+v)?'':'none'});setcur(c?c.cur:'USD');calc()}
if(LC.length){CUR=LC[0].cur;[].forEach.call(document.querySelectorAll('#rzr-mk button'),function(b){if(b.dataset.v!=='us')b.textContent=rname(b.dataset.v)});tgl('rzr-mk',mkt)}
function local(c,B,S){var R=c.r,G,tax=0,parts=[],k=c.c,pp=$('rzr-pp-'+k);if(pp){var p=num('rzr-pp-'+k,0,1000)/100;if(p>=0.1)B=B*(1+p)}G=S-B;
  if(G<=0){$('rzr-final').textContent=money(0);$('rzr-sub').innerHTML=G<0?F(L.cgt_loss_l,money(-G)):L.cgt_zero;$('rzr-miles').innerHTML='';$('rzr-ins').style.display='none';return}
  if(R.t==='flat'){var al=$('rzr-al-'+k)?Math.min(G,num('rzr-al-'+k,0,1e12)):0,ex=R.hy?R.hy[+$('rzr-hy-'+k).value]:0,tb=(G-al)*(1-ex);tax=tb*R.r;
    if(al>0)parts.push(F(L.cgt_free,money(al)));parts.push(F(L.cgt_at,money(tb),pr(R.r)))}
  else{var base=$('rzr-oi-'+k)?num('rzr-oi-'+k,0,1e15):0;tax=ordTax(base+G,R.br)-ordTax(base,R.br);var lo=0;
    R.br.forEach(function(b){var a=Math.max(0,Math.min(base+G,b[0])-Math.max(base,lo));if(a>0)parts.push(F(L.cgt_at,money(a),pr(b[1])));lo=b[0]})}
  $('rzr-final').textContent=money(tax);$('rzr-sub').innerHTML=F(L.cgt_on,money(G))+(parts.length?' · '+parts.join(' · '):'');
  $('rzr-miles').innerHTML=miles([[L.cgt_m_g,money(G)],[L.cgt_m_t,money(tax)],[L.cgt_m_r,pct(tax/G,1)],[L.cgt_m_k,money(S-tax)]]);$('rzr-ins').style.display='none'}
function ordTax(ti,br){var t=0,lo=0;for(var i=0;i<br.length;i++){var hi=br[i][0];if(ti>lo)t+=(Math.min(ti,hi)-lo)*br[i][1];lo=hi}return t}
function marg(ti,br){for(var i=0;i<br.length;i++)if(ti<=br[i][0])return br[i][1];return br[br.length-1][1]}
function lt(base,G,T){var a0=Math.max(0,Math.min(base+G,T.lt[0])-base),a15=Math.max(0,Math.min(base+G,T.lt[1])-Math.max(base,T.lt[0]));return [a0,a15,G-a0-a15]}
function calc(){if(MK!=='us'){local(LC.filter(function(x){return x.c===MK})[0],num('rzr-buy',0,1e12),num('rzr-sell',0,1e12));return}
  var T=TX[$('rzr-st').value],B=num('rzr-buy',0,1e12),S=num('rzr-sell',0,1e12),INC=num('rzr-inc',0,1e12),dv=$('rzr-ded').value,D=dv===''?T.sd:num('rzr-ded',0,1e12);
  $('rzr-ded-n').textContent=F(L.cgt_sd,money(T.sd));var G=S-B,base=Math.max(0,INC-D),tax=0,parts=[];
  if(G<=0){$('rzr-final').textContent=money(0);$('rzr-sub').innerHTML=G<0?F(L.cgt_loss,money(-G)):L.cgt_zero;$('rzr-miles').innerHTML='';$('rzr-ins').style.display='none';return}
  if(HD==='s'){tax=ordTax(base+G,T.b)-ordTax(base,T.b);parts.push(F(L.cgt_ord,pct(marg(base+G,T.b),0)))}
  else{var a=lt(base,G,T);tax=a[1]*.15+a[2]*.2;[[a[0],0],[a[1],.15],[a[2],.2]].forEach(function(x){if(x[0]>0)parts.push(F(L.cgt_at,money(x[0]),pct(x[1],0)))})}
  var niit=Math.max(0,Math.min(G,INC+G-T.ni))*.038;tax+=niit;if(niit>0)parts.push(F(L.cgt_niit,money(niit)));
  $('rzr-final').textContent=money(tax);$('rzr-sub').innerHTML=F(L.cgt_on,money(G))+' · '+parts.join(' · ');
  $('rzr-miles').innerHTML=miles([[L.cgt_m_g,money(G)],[L.cgt_m_t,money(tax)],[L.cgt_m_r,pct(tax/G,1)],[L.cgt_m_k,money(S-tax)]]);
  var ins='';if(HD==='s'){var b=lt(base,G,T),lv=b[1]*.15+b[2]*.2+niit;if(tax-lv>1)ins=F(L.cgt_i,money(lv),money(tax-lv))}$('rzr-ins').textContent=ins;$('rzr-ins').style.display=ins?'':'none'}
[].forEach.call(document.querySelectorAll('#rzr input'),function(e){e.addEventListener('input',calc)});[].forEach.call(document.querySelectorAll('#rzr select'),function(e){e.onchange=calc});
if(LC.length)mkt(MK);else calc();
""".replace("__TAX__", json.dumps(TAX)).replace("__LOC__", json.dumps([{"c": c, "cur": CUR_OF[c], "r": ru} for c, ru, _ in loc]))
    return body, js


def p_goal(L, ctx):
    body = (f'<h1>{ICON["goal"]} {L["n_goal"]}</h1><p class="sub">{L["goal_sub"]}</p><div class="card">'
            f'<div style="margin-bottom:14px" class="fld"><div class="tgl" id="rzr-md"><button type="button" data-v="m" class="on">{L["goal_mm"]}</button><button type="button" data-v="t">{L["goal_mt"]}</button></div></div><div class="inputs">' + curfld(L, ctx)
            + fld("rzr-g", L["goal_g"], num_in("rzr-g", 60000, 500, mode="numeric", m=ctx["m"]))
            + fld("rzr-h", L["goal_h"], num_in("rzr-h", 5000, 500, mode="numeric", m=ctx["m"]))
            + fld("rzr-y", L["goal_y"], num_in("rzr-y", 5, "0.5", "0.5", "50")).replace('<div class="fld">', '<div class="fld" id="rzr-fy">', 1)
            + fld("rzr-m", L["goal_m"], num_in("rzr-m", 800, 50, mode="numeric", m=ctx["m"])).replace('<div class="fld">', '<div class="fld" id="rzr-fm" style="display:none">', 1)
            + fld("rzr-r", L["goal_r"], num_in("rzr-r", 4, "0.1", "0", "20"), L["goal_rn"])
            + '</div></div>' + hero()
            + '<div class="card">' + CHART.format(L["goal_aria"]) + legend([("#4FA37A", L["goal_l_v"]), ("#8A8F99", L["goal_l_in"]), ("#C9A961", L["goal_l_g"])])
            + '<div class="insight" id="rzr-ins"></div></div>' + SHARE.format(L["share"]) + explain(L, "goal") + f'<p class="note">{L["edu_fin"]}</p>')
    js = r"""
var MD='m',pts=[];tgl('rzr-md',function(v){MD=v;$('rzr-fy').style.display=MD==='m'?'':'none';$('rzr-fm').style.display=MD==='t'?'':'none';calc()});
function calc(){var G=num('rzr-g',0,1e12),H=num('rzr-h',0,1e12),r=num('rzr-r',0,20)/100/12,M,n;
  if(MD==='m'){n=Math.round(num('rzr-y',0.5,50)*12);var g=Math.pow(1+r,n);M=Math.max(0,r>0?(G-H*g)*r/(g-1):(G-H)/n)}
  else{M=num('rzr-m',0,1e9);var v=H;n=0;while(v<G&&n<1200){v=v*(1+r)+M;n++}if(v<G)n=null}
  pts=[{k:0,v:H,i:H,g:G}];var v2=H,inv=H,N=n==null?600:n;for(var k=1;k<=N;k++){v2=v2*(1+r)+M;inv+=M;if(k%(N>120?12:1)===0||k===N)pts.push({k:k,v:v2,i:inv,g:G})}
  if(MD==='m'){$('rzr-k').innerHTML=L.goal_k_m;$('rzr-final').textContent=money(H>=G?0:M);$('rzr-sub').innerHTML=H>=G?L.goal_have:F(L.goal_for,fmt(n/12,n%12?1:0),money(G))}
  else{$('rzr-k').innerHTML=F(L.goal_k_t,money(G));$('rzr-final').textContent=n==null?L.goal_never:(n>=12?(n%12?F(L.goal_ym,Math.floor(n/12),n%12):F(L.goal_y_only,n/12)):F(L.goal_mo,n));
    var d=new Date();if(n!=null)d.setMonth(d.getMonth()+n);$('rzr-sub').innerHTML=n==null?L.goal_more:F(L.goal_around,d.toLocaleDateString(LOC,{month:'long',year:'numeric'}))}
  var E=pts[pts.length-1],earned=E.v-E.i;$('rzr-ins').textContent=earned>1?F(L.goal_i,money(E.v),money(E.i),money(earned)):'';$('rzr-ins').style.display=earned>1?'':'none';
  chart($('rzr-svg'),$('rzr-tip'),pts,[{k:'v',c:'#4FA37A',w:3},{k:'i',c:'#8A8F99',d:1},{k:'g',c:'#C9A961',d:1}],function(k){var m=pts[k].k;return m%12===0?(m?F(L.yr,m/12):L.now):null},function(k){var x=pts[k];return '<b>'+F(L.month_n,x.k)+'</b><br>'+L.goal_t_v+': <b>'+money(x.v)+'</b><br>'+L.goal_t_in+': '+money(x.i)})}
['rzr-g','rzr-h','rzr-y','rzr-m','rzr-r'].forEach(function(i){$(i).addEventListener('input',calc)});share('rzr-share',L.goal_share_t);curbar(calc);calc();onResize(calc);
"""
    return body, js


PAGES = {"sret": p_sret, "div": p_div, "ci": p_ci, "inf": p_inf, "sy": p_sy, "mtg": p_mtg, "fire": p_fire, "avg": p_avg, "cgt": p_cgt, "goal": p_goal}


# ---------------------------------------------------------------------------------------------------------- stars
def fav_snippet(sel, L):
    t = json.dumps({"add": L["fav_add"], "rm": L["fav_rm"], "on": L["fav_on"], "off": L["fav_off"], "hint": L["fav_hint"]}, ensure_ascii=False)
    root = sel.split()[0]
    css = (f"{sel}>a.tool{{position:relative}}"
           f"{sel} .fav{{position:absolute;top:6px;inset-inline-end:6px;width:30px;height:30px;display:flex;align-items:center;justify-content:center;"
           f"border:0;background:transparent;font-size:18px;line-height:1;cursor:pointer;color:var(--mut);border-radius:50%;padding:0;z-index:2}}"
           f"{sel} .fav:hover{{background:rgba(201,169,97,.12);color:var(--gold)}}{sel} .fav.on{{color:var(--gold)}}"
           f"{sel}>a.tool.faved{{border-color:rgba(201,169,97,.55)}}{sel}>a.tool>span:not(.i){{padding-inline-end:24px}}"
           f"{root} .favhint{{font-size:12.5px;color:var(--mut);margin:-4px 0 8px}}"
           ".rzfav-toast{position:fixed;left:0;right:0;margin:0 auto;width:fit-content;bottom:86px;background:#000;color:#E8E4DA;border:1px solid #C9A961;"
           "border-radius:12px;padding:9px 16px;font:600 14px system-ui,sans-serif;z-index:9999;opacity:0;transition:opacity .2s;pointer-events:none;max-width:90vw;text-align:center}")
    js = r"""(function(){var T=__T__,K='rz_fav_tools',g=document.querySelector('__SEL__');if(!g)return;
function get(){try{return JSON.parse(localStorage.getItem(K)||'[]')}catch(e){return []}}
function put(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
var orig=[].slice.call(g.querySelectorAll(':scope>a.tool'));
function key(a){return (a.getAttribute('href')||'').replace(/[?#].*$/,'')}
function toast(m){var d=document.querySelector('.rzfav-toast');if(!d){d=document.createElement('div');d.className='rzfav-toast';document.body.appendChild(d)}d.textContent=m;d.style.opacity=1;clearTimeout(d._t);d._t=setTimeout(function(){d.style.opacity=0},2200)}
function paint(){var f=get(),on=orig.filter(function(a){return f.indexOf(key(a))>-1}).sort(function(a,b){return f.indexOf(key(a))-f.indexOf(key(b))}),off=orig.filter(function(a){return f.indexOf(key(a))<0});
  on.concat(off).forEach(function(a){g.appendChild(a);var s=a.querySelector('.fav'),o=f.indexOf(key(a))>-1;a.classList.toggle('faved',o);s.classList.toggle('on',o);s.textContent=o?'★':'☆';s.title=o?T.rm:T.add;s.setAttribute('aria-label',s.title);s.setAttribute('aria-pressed',o)})}
orig.forEach(function(a){var s=document.createElement('button');s.type='button';s.className='fav';
  s.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();var f=get(),k=key(a),i=f.indexOf(k);if(i>-1){f.splice(i,1);toast(T.off)}else{f.push(k);toast(T.on)}put(f);paint();nudge();
    try{window.rzAcc&&window.rzAcc.push()}catch(x){}try{window.rzE&&window.rzE('fav',k,i>-1?'off':'on')}catch(x){}});a.appendChild(s)});
var h=document.createElement('p');h.className='favhint';g.parentNode.insertBefore(h,g);
function nudge(){var A=window.rzAcc;if(!A||A.me()){h.style.display=get().length?'none':'';h.textContent=T.hint;return}
  h.style.display='';h.innerHTML='';var b=document.createElement('a');b.href='#';b.textContent=A.T.acc_in;b.style.cssText='font-weight:700;color:var(--gold)';b.onclick=function(e){e.preventDefault();A.login()};
  h.appendChild(document.createTextNode(A.T.acc_nudge+' '));h.appendChild(b)}
h.textContent=T.hint;if(get().length)nudge();
window.addEventListener('rzfav',function(){paint();nudge()});
paint()})();"""
    return "<style>" + css + "</style><script>" + js.replace("__T__", t).replace("__SEL__", sel) + "</script>"


AUTH = "https://auth.stockanaliz.com"


def acct_snippet(L):
    """Sign-in button in the page's shortcut bar (.acctbar or .sa-qk) on every page: signed out shows "Sign in",
    signed in shows the person's picture or initial with a check mark. Sign-in is Google, through the rz-events worker
    (popup, or a full-page redirect when popups are blocked). Starred tools are synced to the account."""
    t = json.dumps({k: L[k] for k in ("acc_in", "acc_out", "acc_as", "acc_err", "acc_nudge", "acc_google")}, ensure_ascii=False)
    hl = L["_loc"].split("-")[0]
    css = (".rzacc{display:inline-flex;align-items:center;gap:6px;cursor:pointer}"
           ".rzacc img{width:20px;height:20px;border-radius:50%;object-fit:cover}"
           ".rzacc .ini{width:20px;height:20px;border-radius:50%;background:#C9A961;color:#15120A;font-weight:800;font-size:11px;display:inline-flex;align-items:center;justify-content:center}"
           ".rzacc .ok{color:#4FA37A;font-weight:800}.rzacc.out{border-color:rgba(79,163,122,.55)!important}"
           ".rzacc-menu{position:absolute;z-index:9999;background:#0C0E12;border:1px solid #262B36;border-radius:12px;padding:10px 12px;font:14px system-ui,sans-serif;color:#E8E4DA;box-shadow:0 8px 30px rgba(0,0,0,.5)}"
           ".rzacc-menu button{margin-top:8px;background:transparent;border:1px solid #262B36;color:#E8E4DA;border-radius:999px;padding:5px 12px;cursor:pointer}")
    js = r"""(function(){var T=__T__,A='__AUTH__',HL='__HL__',UK='rz_user',FK='rz_fav_tools';
function me(){try{return JSON.parse(localStorage.getItem(UK)||'null')}catch(e){return null}}
function setMe(u){try{u?localStorage.setItem(UK,JSON.stringify(u)):localStorage.removeItem(UK)}catch(e){}}
function favs(){try{return JSON.parse(localStorage.getItem(FK)||'[]')}catch(e){return []}}
function setFavs(a){try{localStorage.setItem(FK,JSON.stringify(a))}catch(e){}try{window.dispatchEvent(new Event('rzfav'))}catch(e){}}
function api(p,body){var u=me();if(!u)return Promise.reject(0);return fetch(A+p,{method:body?'POST':'GET',headers:Object.assign({'X-RZ-User':u.t},body?{'Content-Type':'application/json'}:{}),body:body?JSON.stringify(body):undefined}).then(function(r){if(r.status===401){setMe(null);paint();throw 0}return r.json()})}
function sync(){return api('/u/me').then(function(d){var l=favs(),m=l.slice();(d.favs||[]).forEach(function(k){if(m.indexOf(k)<0)m.push(k)});
  if(JSON.stringify(m)!==JSON.stringify(l))setFavs(m);if(JSON.stringify(m)!==JSON.stringify(d.favs||[]))api('/u/favs',{favs:m}).catch(function(){})}).catch(function(){})}
window.rzAcc={me:me,push:function(){if(me())api('/u/favs',{favs:favs()}).catch(function(){})},login:login,T:T};
function login(){var u=A+'/auth/start?o='+encodeURIComponent(location.origin)+'&hl='+HL,w=null;
  try{w=window.open(u,'rzauth','width=480,height=640')}catch(e){}if(!w){try{sessionStorage.setItem('rz_back',location.pathname+location.search)}catch(e){}location.href=u}}
function got(d){if(d&&d.ok!==false&&d.t){setMe({t:d.t,e:d.e,n:d.n,p:d.p});paint();sync()}else if(d){alert(T.acc_err)}}
window.addEventListener('message',function(ev){if(ev.origin===A&&ev.data&&ev.data.type==='rz-auth')got(ev.data)});
var hm=location.hash.match(/^#rzauth=(.*)$/);if(hm){var raw=decodeURIComponent(hm[1]);try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
  var bk=null;try{bk=sessionStorage.getItem('rz_back');sessionStorage.removeItem('rz_back')}catch(e){}
  if(raw!=='0'){try{got(JSON.parse(raw))}catch(e){}}if(bk&&bk!==location.pathname+location.search)location.replace(bk)}
var bar=null,btn=null;
function paint(){bar=bar||document.querySelector('.acctbar')||document.querySelector('.sa-qk');if(!bar)return;
  if(!btn){btn=document.createElement(bar.classList.contains('sa-qk')?'button':'a');btn.className=(bar.classList.contains('sa-qk')?'sa-back':'qk')+' rzacc';if(btn.tagName==='A')btn.href='#';
    var home=bar.querySelector('.qhome')||bar.querySelector('a[href="/"]');
    if(home&&home.nextSibling)bar.insertBefore(btn,home.nextSibling);else bar.appendChild(btn);
    btn.addEventListener('click',function(e){e.preventDefault();var u=me();if(!u){login();return}menu()})}
  var u=me();btn.classList.toggle('out',!u);
  if(u){var nm=(u.n||u.e||'?').trim(),ini=nm.charAt(0).toUpperCase();btn.title=T.acc_as.replace('{0}',u.e||nm);btn.setAttribute('aria-label',btn.title);
    btn.innerHTML=(u.p?'<img src="'+String(u.p).replace(/"/g,'')+'" alt="" referrerpolicy="no-referrer">':'<span class="ini">'+ini.replace(/</g,'')+'</span>')+'<span class="ok">✓</span>'}
  else{btn.title=T.acc_google;btn.setAttribute('aria-label',T.acc_google);btn.innerHTML='👤 '+T.acc_in}}
function menu(){var old=document.querySelector('.rzacc-menu');if(old){old.remove();return}var u=me(),r=btn.getBoundingClientRect(),m=document.createElement('div');m.className='rzacc-menu';
  m.style.top=(r.bottom+window.scrollY+6)+'px';m.style.left=Math.max(8,Math.min(window.innerWidth-260,r.left+window.scrollX))+'px';
  m.innerHTML='<div>'+T.acc_as.replace('{0}','<b>'+String(u.e||'').replace(/</g,'')+'</b>')+'</div><button type="button">'+T.acc_out+'</button>';
  m.querySelector('button').onclick=function(){setMe(null);m.remove();paint()};document.body.appendChild(m);
  setTimeout(function(){document.addEventListener('click',function c(e){if(!m.contains(e.target)&&e.target!==btn){m.remove();document.removeEventListener('click',c)}})},0)}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){paint();if(me())sync()});else{paint();if(me())sync()}
(function(){var n=0,t=setInterval(function(){var a=document.querySelector('.acctbar');if(a&&bar!==a){if(btn)btn.remove();btn=null;bar=a;paint()}if(++n>40)clearInterval(t)},500)})();
})();"""
    return "<style>" + css + "</style><script>" + js.replace("__T__", t).replace("__AUTH__", AUTH).replace("__HL__", hl) + "</script>"


def home_card(L):
    return (f'<a class="tool" href="{L["url_hub"]}"><span class="i">🧰</span><span><b>{L["home_card"]}</b><small>{L["home_card_d"]}</small></span></a>')



# Dec 2026: sector names in the site's own language (the shareholder-yield filter showed the English data values)
_SECT_K = ['Basic Materials', 'Consumer Discretionary', 'Consumer Staples', 'Energy', 'Finance', 'Health Care', 'Industrials', 'Real Estate', 'Technology', 'Telecommunications', 'Utilities', 'Miscellaneous']
_SECT = {
    'ar': ['المواد الأساسية', 'السلع الكمالية', 'السلع الأساسية', 'الطاقة', 'المال', 'الرعاية الصحية', 'الصناعة', 'العقار', 'التكنولوجيا', 'الاتصالات', 'المرافق', 'أخرى'],
    'fa': ['مواد اولیه', 'کالاهای غیرضروری', 'کالاهای اساسی', 'انرژی', 'مالی', 'سلامت', 'صنعتی', 'املاک', 'فناوری', 'مخابرات', 'خدمات عمومی', 'سایر'],
    'es': ['Materiales básicos', 'Consumo discrecional', 'Consumo básico', 'Energía', 'Finanzas', 'Salud', 'Industria', 'Inmobiliario', 'Tecnología', 'Telecomunicaciones', 'Servicios públicos', 'Otros'],
    'pt': ['Materiais básicos', 'Consumo discricionário', 'Consumo básico', 'Energia', 'Finanças', 'Saúde', 'Indústria', 'Imobiliário', 'Tecnologia', 'Telecomunicações', 'Utilidades públicas', 'Outros'],
    'fr': ['Matériaux de base', 'Consommation discrétionnaire', 'Consommation de base', 'Énergie', 'Finance', 'Santé', 'Industrie', 'Immobilier', 'Technologie', 'Télécommunications', 'Services aux collectivités', 'Autres'],
    'it': ['Materiali di base', 'Beni voluttuari', 'Beni di prima necessità', 'Energia', 'Finanza', 'Sanità', 'Industria', 'Immobiliare', 'Tecnologia', 'Telecomunicazioni', 'Servizi di pubblica utilità', 'Altro'],
    'de': ['Grundstoffe', 'Zyklischer Konsum', 'Basiskonsum', 'Energie', 'Finanzen', 'Gesundheit', 'Industrie', 'Immobilien', 'Technologie', 'Telekommunikation', 'Versorger', 'Sonstige'],
    'tr': ['Temel malzemeler', 'İsteğe bağlı tüketim', 'Temel tüketim', 'Enerji', 'Finans', 'Sağlık', 'Sanayi', 'Gayrimenkul', 'Teknoloji', 'Telekomünikasyon', 'Kamu hizmetleri', 'Diğer'],
    'id': ['Bahan dasar', 'Konsumen non-primer', 'Konsumen primer', 'Energi', 'Keuangan', 'Kesehatan', 'Industri', 'Properti', 'Teknologi', 'Telekomunikasi', 'Utilitas', 'Lainnya'],
    'vi': ['Nguyên vật liệu', 'Tiêu dùng không thiết yếu', 'Tiêu dùng thiết yếu', 'Năng lượng', 'Tài chính', 'Y tế', 'Công nghiệp', 'Bất động sản', 'Công nghệ', 'Viễn thông', 'Tiện ích', 'Khác'],
    'ja': ['素材', '一般消費財', '生活必需品', 'エネルギー', '金融', 'ヘルスケア', '資本財', '不動産', 'テクノロジー', '通信', '公益', 'その他'],
    'ko': ['소재', '경기소비재', '필수소비재', '에너지', '금융', '헬스케어', '산업재', '부동산', '기술', '통신', '유틸리티', '기타'],
}


def sector_name(s, lang):
    v = _SECT.get(lang)
    return v[_SECT_K.index(s)] if v and s in _SECT_K else s


# ---------------------------------------------------------------------------------------------------------- build
def build(sd, out, lang, chrome_html, flip, shell, write, site, monthly_url, stock_url, brand="",
          search="/assets/search.json", quotes="https://rz-events.mreza-hajilou.workers.dev/c/quotes.json", sector_label=None, feature="returns", extra_head=None, assets_base=""):
    """Writes the hub and the tool pages. Returns {"bodies": {url: body}, "sitemap": [urls], "L": strings}."""
    L = strings(sd, lang)
    n_sret, n_div = write_data(sd, out)
    cp, mr = cpi(sd)
    loc = L["_loc"]

    def usd(v):   # whole dollars in the site's locale, built in Python for static text
        s = f"{int(round(v)):,}"
        if loc.split("-")[0] in ("de", "it", "id", "vi", "tr", "pt", "es"):
            s = s.replace(",", ".")
        elif loc.startswith("fr"):
            s = s.replace(",", " ")
        if loc.startswith("fa"):
            return "$" + s.translate(str.maketrans("0123456789,", "۰۱۲۳۴۵۶۷۸۹٬"))
        return ("$" + s) if loc.split("-")[0] in ("en", "ja", "ko", "pt", "es", "tr", "id") else (s + " $")

    def date(d):
        import datetime
        y, m, dd = map(int, d.split("-"))
        return f"{y}-{m:02d}-{dd:02d}"

    ccs, curs = MKT.get(lang, MKT["en"])
    cpis = cpi_local(sd, ccs, cp)
    ccs = [c for c in ccs if c in cpis]
    d = os.path.join(out, "assets", "cpi"); os.makedirs(d, exist_ok=True)
    for c in ccs:
        json.dump(cpis[c], open(os.path.join(d, c + ".json"), "w"), separators=(",", ":"))
    c0 = next((c for c in MKT.get(lang, MKT["en"])[0] if c != "us"), None) if lang != "en" else None
    ctx = {"cpi": cp, "mr": mr, "sy": sy_rows(sd), "stock_url": stock_url, "usd": usd, "date": date, "sector_label": sector_label, "lang": lang,
           "inf_cc": ccs, "cpi0": cpis[ccs[0]], "curs": curs, "m": (lambda v, k=SC[curs[0]]: nice(v * k)),
           "mloc": mortgage_local(sd, c0) if c0 else None,
           "cgt_loc": [(c, CGT_RULES[c], L["cgt_loc"][c]) for c in CGT_SITE.get(lang, []) if c in L.get("cgt_loc", {})]}
    css = _css(sd, flip)
    jsL = json.dumps({k: v for k, v in L.items() if isinstance(v, str)}, ensure_ascii=False)
    pre = (f"var L={jsL},SEARCH={json.dumps(search)},QUOTES={json.dumps(quotes)},CURS={json.dumps(curs)},"
           f"AB={json.dumps(assets_base)},CSO={json.dumps(L.get('_csym', {}), ensure_ascii=False)},SC={json.dumps({c: SC[c] for c in set(curs) | {CUR_OF[x] for x in ccs} | ({ctx['mloc']['cur']} if ctx['mloc'] else set()) | {'USD'}})};" + LIB)
    dr = L["_dir"]
    bodies, smap = {}, []
    suffix = (" | " + brand) if brand else ""
    for k in KEYS:
        b, js = PAGES[k](L, ctx)
        try:   # full guide under the calculator (15 Dec 2026): stock-data/tools/toolguide.py, content/toolguide/<lang>.json
            import sys as _s; _d = os.path.dirname(os.path.abspath(__file__))
            if _d not in _s.path: _s.path.insert(0, _d)
            import toolguide
            g_html, g_ld = toolguide.guide(sd, lang, k, ctx, L, site)
        except Exception as _ge:
            print("toolguide failed:", k, _ge); g_html, g_ld = "", []
        body = f'<div id="rzr" dir="{dr}"><style>{css}</style>{chrome_html}{b}{g_html}<script>(function(){{{pre}{js}}})();</script></div>'
        u = L["url_" + k]
        schema = [{"@context": "https://schema.org", "@type": "Dataset" if k == "sy" else "WebApplication", "name": L["n_" + k], "url": site + u,
                   **({} if k == "sy" else {"applicationCategory": "FinanceApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}})}] + g_ld
        write(u, shell(u, L["t_" + k] + suffix, L["m_" + k], body, feature, "", schema))
        bodies[u] = body; smap.append(u)
    # hub
    cards = ""
    for k in HUB_ORDER:
        if k == "monthly":
            if monthly_url:
                cards += f'<a class="tool" href="{monthly_url}"><span class="i">{ICON[k]}</span><span><b>{L["monthly_name"]}</b><small>{L["monthly_d"]}</small></span></a>'
            continue
        cards += (f'<a class="tool" href="{L["url_" + k]}"><span class="i">{ICON[k]}</span><span><b>{L["n_" + k]}<span class="pill new">{L["new"]}</span></b>'
                  f'<small>{L["d_" + k]}</small></span></a>')
    hb = (f'<h1>{L["hub_h1"]}</h1><p class="sub">{L["hub_sub"]}</p><div class="tools">{cards}</div><p class="note">{L["hub_note"]}</p>')
    body = f'<div id="rzr" dir="{dr}"><style>{css}</style>{chrome_html}{hb}{fav_snippet("#rzr .tools", L)}</div>'
    u = L["url_hub"]
    write(u, shell(u, L["hub_title"] + suffix, L["hub_desc"], body, feature, "", [{"@context": "https://schema.org", "@type": "CollectionPage", "name": L["home_card"], "url": site + u}]))
    bodies[u] = body; smap.insert(0, u)
    print(f"fintools[{lang}]: {len(smap)} pages, {n_sret} stocks with price history, {n_div} dividend payers, CPI to {cp[-1][0]}, 30-yr mortgage {mr['r30']}%")
    return {"bodies": bodies, "sitemap": smap, "L": L}
