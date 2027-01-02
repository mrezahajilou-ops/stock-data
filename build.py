#!/usr/bin/env python3
"""
SEC EDGAR fundamentals engine for rezahajiloubooks.com  (v2)

1. Downloads SEC's bulk companyfacts.zip (one file, all companies, all XBRL facts).
2. Downloads company_tickers.json (ticker -> CIK map).
3. For every company with a ticker, extracts up to 12 fiscal years of annual figures
   from 10-K / 20-F / 40-F filings, with tag fallbacks (US-GAAP and IFRS).
4. Computes margins, growth, FCF, ROIC, per-share data, EV multiples, quality checks, etc.
5. Writes data/stocks/<TICKER>.json (one small file per stock)
          data/index.json   (ticker, name, cik — for the search box)
          data/screener.json (one row per stock for the screener)
          data/meta.json    (build time, counts)

Data source: U.S. Securities and Exchange Commission, EDGAR XBRL APIs (public domain).
"""
import io, json, math, os, re, sys, time, zipfile, datetime as dt
from collections import defaultdict
import urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dcf_model  # noqa: E402

UA = os.environ.get("SEC_USER_AGENT", "SahamAnaliz research contact@sahamanaliz.com")
OUT = os.path.join(os.getcwd(), "data")
YEARS = 12
ANNUAL_FORMS = {"10-K", "10-K/A", "10-KT", "20-F", "20-F/A", "40-F", "40-F/A"}
LIMIT = int(os.environ.get("LIMIT", "0"))
FRESH = {int(x) for x in os.environ.get("FRESH_CIKS", "").split(",") if x.strip().isdigit()}
FRESH_OK = set()
# new holding companies that took over a listed company's ticker: CIK -> predecessor CIK with the history
PREDECESSOR = {2115436: 34088,    # ExxonMobil Holdings Corp (2026) <- Exxon Mobil Corp
               2012383: 1364742,  # BlackRock, Inc. (2024 holding company) <- BlackRock Finance, Inc. (the old BlackRock Inc.)
               1996862: 1144519,  # Bunge Global SA (2023, Switzerland) <- Bunge Ltd
               2011641: 1832433,  # Ferguson Enterprises (2024, US) <- Ferguson plc
               2134688: 96021,    # Sysco Holdings Corp (Dec 2026, Jetro deal) <- Sysco Corp
               2161815: 1001085,  # Brookfield Corporation Ltd (BN since 3 Dec 2026, corporate simplification) <- Brookfield Corp /ON/
               2154631: 1533232}  # Brookfield Renewable Partners Inc. (BEP Inc., BEP and BEPC combined 22 Dec 2026) <- Brookfield Renewable Partners L.P.
# predecessor CIKs that SEC's ticker map leaves with only notes once the successor holds the common ticker: build nothing
# for them (23 Dec 2026: Brookfield Renewable's BEPH and BEPI notes became company pages with BEP's history while BEP moved
# to BEP Inc.). Brookfield Corp's old CIK (BNH, BNJ, live since 3 Dec) is not in this set.
PRED_NOTES_ONLY = {1533232}
#  # for testing: process only N companies

# ---- concept fallbacks: first tag with data wins (per fiscal year) ----
# (kind: 'dur' = duration/flow over the year, 'inst' = instant/balance at FY end)
CONCEPTS = {
    "revenue": ("dur", [
        "us-gaap:RevenuesNetOfInterestExpense",  # banks / card issuers: total net revenue (American Express, JPMorgan)
        "us-gaap:Revenues",
        "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax",
        "us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax",
        "us-gaap:SalesRevenueNet",
        "us-gaap:SalesRevenueGoodsNet",
        "us-gaap:SalesRevenueServicesNet",
        "us-gaap:InterestAndDividendIncomeOperating",
        "ifrs-full:Revenue",
        "ifrs-full:RevenueFromContractsWithCustomers",
        "ifrs-full:RevenueAndOperatingIncome",
        "ifrs-full:RevenueFromSaleOfGoods",
        # utilities, REITs, miners, energy, healthcare (fill-only: used when the tags above are missing)
        "us-gaap:RegulatedAndUnregulatedOperatingRevenue",
        "us-gaap:RegulatedOperatingRevenue",
        "us-gaap:ElectricUtilityRevenue",
        "us-gaap:OperatingLeaseLeaseIncome",
        "us-gaap:OperatingLeasesIncomeStatementLeaseRevenue",
        "us-gaap:RealEstateRevenueNet",
        "us-gaap:RevenueMineralSales",
        "us-gaap:OilAndGasRevenue",
        "us-gaap:HealthCareOrganizationRevenue",
    ]),
    "cogs": ("dur", ["us-gaap:CostOfRevenue", "us-gaap:CostOfGoodsAndServicesSold", "us-gaap:CostOfGoodsSold",
                     "us-gaap:CostOfServices", "ifrs-full:CostOfSales"]),
    "gross_profit": ("dur", ["us-gaap:GrossProfit", "ifrs-full:GrossProfit"]),
    "op_income": ("dur", ["us-gaap:OperatingIncomeLoss", "ifrs-full:ProfitLossFromOperatingActivities"]),
    "pretax_income": ("dur", [
        "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
        "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
        "ifrs-full:ProfitLossBeforeTax"]),
    "tax": ("dur", ["us-gaap:IncomeTaxExpenseBenefit", "ifrs-full:IncomeTaxExpenseContinuingOperations"]),
    "net_income": ("dur", ["us-gaap:NetIncomeLoss", "us-gaap:NetIncomeLossAvailableToCommonStockholdersBasic",
                           "us-gaap:ProfitLoss", "ifrs-full:ProfitLossAttributableToOwnersOfParent", "ifrs-full:ProfitLoss"]),
    "eps_diluted": ("dur", ["us-gaap:EarningsPerShareDiluted", "us-gaap:EarningsPerShareBasicAndDiluted",
                            "ifrs-full:DilutedEarningsLossPerShare", "us-gaap:EarningsPerShareBasic",
                            "us-gaap:IncomeLossFromContinuingOperationsPerDilutedShare",
                            "ifrs-full:BasicAndDilutedEarningsLossPerShare", "ifrs-full:BasicEarningsLossPerShare"]),
    "shares_diluted": ("dur", ["us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding",
                               "us-gaap:WeightedAverageNumberOfShareOutstandingBasicAndDiluted",
                               "ifrs-full:WeightedAverageNumberOfDilutedSharesOutstanding",
                               "ifrs-full:AdjustedWeightedAverageShares"]),
    "eps_basic": ("dur", ["us-gaap:EarningsPerShareBasic", "us-gaap:EarningsPerShareBasicAndDiluted",
                          "ifrs-full:BasicEarningsLossPerShare", "ifrs-full:BasicAndDilutedEarningsLossPerShare"]),
    "shares_basic": ("dur", ["us-gaap:WeightedAverageNumberOfSharesOutstandingBasic",
                             "ifrs-full:WeightedAverageShares"]),
    "cfo": ("dur", ["us-gaap:NetCashProvidedByUsedInOperatingActivities",
                    "us-gaap:NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
                    "ifrs-full:CashFlowsFromUsedInOperatingActivities"]),
    "capex": ("dur", ["us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
                      "us-gaap:PaymentsToAcquirePropertyPlantAndEquipmentAndIntangibleAssets",
                      "us-gaap:PaymentsToAcquireProductiveAssets",
                      "us-gaap:PaymentsForCapitalImprovements",
                      "us-gaap:PaymentsToDevelopSoftware",
                      "us-gaap:PaymentsForSoftware",
                      "ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",
                      "us-gaap:PaymentsToAcquireOtherPropertyPlantAndEquipment",
                      "us-gaap:PaymentsForProceedsFromProductiveAssets",
                      "us-gaap:PaymentsToAcquireRealEstate",
                      "us-gaap:PaymentsToDevelopRealEstateAssets",
                      "us-gaap:PaymentsToAcquireOilAndGasPropertyAndEquipment",
                      "us-gaap:PaymentsToExploreAndDevelopOilAndGasProperties",
                      "us-gaap:PaymentsToAcquireOilAndGasProperty",
                      "ifrs-full:PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets"]),
    "sbc": ("dur", ["us-gaap:ShareBasedCompensation", "us-gaap:AllocatedShareBasedCompensationExpense",
                    "ifrs-full:AdjustmentsForSharebasedPayments"]),
    "dividends": ("dur", ["us-gaap:PaymentsOfDividendsCommonStock", "us-gaap:PaymentsOfDividends",
                          "ifrs-full:DividendsPaidClassifiedAsFinancingActivities", "us-gaap:PaymentsOfOrdinaryDividends",
                          "us-gaap:DividendsCommonStockCash", "us-gaap:DividendsCommonStock",
                          "ifrs-full:DividendsPaidToEquityHoldersOfParentClassifiedAsFinancingActivities", "ifrs-full:DividendsPaid",
                          "us-gaap:DividendsCash"]),
    "buybacks": ("dur", ["us-gaap:PaymentsForRepurchaseOfCommonStock",
                         "ifrs-full:PaymentsToAcquireOrRedeemEntitysShares", "us-gaap:PaymentsForRepurchaseOfEquity"]),
    "recv": ("inst", ["us-gaap:AccountsReceivableNetCurrent", "us-gaap:ReceivablesNetCurrent", "ifrs-full:TradeAndOtherCurrentReceivables"]),
    "inventory": ("inst", ["us-gaap:InventoryNet", "ifrs-full:Inventories"]),
    "payables": ("inst", ["us-gaap:AccountsPayableCurrent", "us-gaap:AccountsPayableTradeCurrent", "ifrs-full:TradeAndOtherCurrentPayables"]),
    "retained": ("inst", ["us-gaap:RetainedEarningsAccumulatedDeficit", "ifrs-full:RetainedEarnings"]),
    "eps_basic": ("dur", ["us-gaap:EarningsPerShareBasic", "ifrs-full:BasicEarningsLossPerShare"]),
    "debt_issued": ("dur", ["us-gaap:ProceedsFromIssuanceOfLongTermDebt", "us-gaap:ProceedsFromIssuanceOfDebt", "us-gaap:ProceedsFromIssuanceOfSeniorLongTermDebt"]),
    "debt_repaid": ("dur", ["us-gaap:RepaymentsOfLongTermDebt", "us-gaap:RepaymentsOfDebt", "us-gaap:RepaymentsOfSeniorDebt"]),
    "icf": ("dur", ["us-gaap:NetCashProvidedByUsedInInvestingActivities",
                    "us-gaap:NetCashProvidedByUsedInInvestingActivitiesContinuingOperations",
                    "ifrs-full:CashFlowsFromUsedInInvestingActivities"]),
    "fincf": ("dur", ["us-gaap:NetCashProvidedByUsedInFinancingActivities",
                      "us-gaap:NetCashProvidedByUsedInFinancingActivitiesContinuingOperations",
                      "ifrs-full:CashFlowsFromUsedInFinancingActivities"]),
    "acq": ("dur", ["us-gaap:PaymentsToAcquireBusinessesNetOfCashAcquired",
                    "ifrs-full:CashFlowsUsedInObtainingControlOfSubsidiariesOrOtherBusinessesClassifiedAsInvestingActivities"]),
    "rnd": ("dur", ["us-gaap:ResearchAndDevelopmentExpense",
                    "us-gaap:ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"]),
    "da": ("dur", ["us-gaap:DepreciationDepletionAndAmortization", "us-gaap:DepreciationAndAmortization",
                   "us-gaap:DepreciationAmortizationAndAccretionNet",
                   "ifrs-full:DepreciationAndAmortisationExpense",
                   "us-gaap:DepreciationAmortizationAndOther",
                   "ifrs-full:DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss",
                   "ifrs-full:DepreciationExpense"]),
    "interest_exp": ("dur", ["us-gaap:InterestExpense", "us-gaap:InterestExpenseNonoperating",
                             "ifrs-full:InterestExpense"]),
    # balance sheet (instant)
    "assets": ("inst", ["us-gaap:Assets", "ifrs-full:Assets"]),
    "liabilities": ("inst", ["us-gaap:Liabilities", "ifrs-full:Liabilities"]),
    "equity": ("inst", ["us-gaap:StockholdersEquity",
                        "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
                        "ifrs-full:EquityAttributableToOwnersOfParent", "ifrs-full:Equity"]),
    "cash": ("inst", ["us-gaap:CashAndCashEquivalentsAtCarryingValue",
                      "us-gaap:CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
                      "us-gaap:CashCashEquivalentsAndShortTermInvestments",
                      "ifrs-full:CashAndCashEquivalents"]),
    "st_investments": ("inst", ["us-gaap:ShortTermInvestments", "us-gaap:MarketableSecuritiesCurrent",
                                "us-gaap:AvailableForSaleSecuritiesDebtSecuritiesCurrent", "us-gaap:DebtSecuritiesCurrent",
                                "us-gaap:HeldToMaturitySecuritiesCurrent", "ifrs-full:CurrentInvestments"]),
    # long-term debt WITHOUT the current portion
    "debt_lt": ("inst", ["us-gaap:LongTermDebtNoncurrent", "us-gaap:LongTermDebtAndCapitalLeaseObligations",
                         "us-gaap:LongTermNotesPayable", "us-gaap:SeniorLongTermNotes", "us-gaap:ConvertibleDebtNoncurrent",
                         "us-gaap:UnsecuredLongTermDebt", "us-gaap:SecuredLongTermDebt", "us-gaap:OtherLongTermDebtNoncurrent",
                         "us-gaap:LongTermLineOfCredit", "ifrs-full:LongtermBorrowings",
                         "ifrs-full:NoncurrentPortionOfNoncurrentBorrowings",
                         # 23 Dec 2026, from tag_diag.json "_debt_tags" (companies whose latest year had no debt figure):
                         "us-gaap:LongTermLoansPayable", "us-gaap:ConvertibleLongTermNotesPayable", "us-gaap:OtherLongTermNotesPayable",
                         "us-gaap:OtherLoansPayableLongTerm", "us-gaap:ConvertibleSubordinatedDebtNoncurrent",
                         # 24 Dec 2026 (tag_diag "_debt_tags"): IFRS non-current notes and debt securities issued
                         "ifrs-full:NoncurrentPortionOfNoncurrentNotesAndDebenturesIssued", "ifrs-full:NoncurrentDebtInstrumentsIssued"]),
    # total debt tags (already include the current portion)
    "debt_total": ("inst", ["us-gaap:DebtLongtermAndShorttermCombinedAmount",
                            "us-gaap:LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities", "us-gaap:LongTermDebt",
                            "ifrs-full:Borrowings", "ifrs-full:NoncurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
                            "us-gaap:SeniorNotes", "us-gaap:NotesPayable", "us-gaap:ConvertibleNotesPayable",
                            "us-gaap:DebtInstrumentCarryingAmount",
                            # 23 Dec 2026 (tag_diag "_debt_tags"): totals only - partial lines such as SecuredDebt or
                            # UnsecuredDebt alone would understate debt when the company has both
                            "us-gaap:LoansPayable", "us-gaap:NotesAndLoansPayable", "us-gaap:ConvertibleDebt", "us-gaap:LineOfCredit",
                            "us-gaap:LoansPayableToBank", "us-gaap:OtherLongTermDebt",
                            # 24 Dec 2026 (tag_diag "_debt_tags" after the full build): IFRS total of notes and debentures
                            "ifrs-full:NotesAndDebenturesIssued"]),
    "debt_st": ("inst", ["us-gaap:LongTermDebtCurrent", "us-gaap:DebtCurrent", "us-gaap:ShortTermBorrowings",
                         "us-gaap:LongTermDebtAndCapitalLeaseObligationsCurrent", "ifrs-full:ShorttermBorrowings",
                         "ifrs-full:CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings", "us-gaap:CommercialPaper",
                         "us-gaap:NotesPayableCurrent", "us-gaap:ConvertibleNotesPayableCurrent", "us-gaap:LinesOfCreditCurrent",
                         # 23 Dec 2026 (tag_diag "_debt_tags")
                         "us-gaap:LoansPayableCurrent", "us-gaap:ConvertibleDebtCurrent", "us-gaap:NotesAndLoansPayableCurrent",
                         "us-gaap:ShortTermBankLoansAndNotesPayable", "us-gaap:LoansPayableToBankCurrent", "us-gaap:NotesPayableToBankCurrent",
                         "us-gaap:OtherNotesPayableCurrent", "us-gaap:OtherLoansPayableCurrent", "us-gaap:NotesPayableRelatedPartiesClassifiedCurrent",
                         "us-gaap:ShortTermNonBankLoansAndNotesPayable", "us-gaap:OtherShortTermBorrowings", "us-gaap:ConvertibleSubordinatedDebtCurrent",
                         "ifrs-full:CurrentPortionOfLongtermBorrowings",
                         # 24 Dec 2026 (tag_diag "_debt_tags"): IFRS current notes and debt securities issued
                         "ifrs-full:CurrentNotesAndDebenturesIssuedAndCurrentPortionOfNoncurrentNotesAndDebenturesIssued",
                         "ifrs-full:CurrentDebtInstrumentsIssued"]),
    "goodwill": ("inst", ["us-gaap:Goodwill", "ifrs-full:Goodwill"]),
    "intangibles": ("inst", ["us-gaap:IntangibleAssetsNetExcludingGoodwill",
                             "ifrs-full:IntangibleAssetsOtherThanGoodwill"]),
    "current_assets": ("inst", ["us-gaap:AssetsCurrent", "ifrs-full:CurrentAssets"]),
    "current_liabilities": ("inst", ["us-gaap:LiabilitiesCurrent", "ifrs-full:CurrentLiabilities"]),
    "ppe": ("inst", ["us-gaap:PropertyPlantAndEquipmentNet",
                     "us-gaap:PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization",
                     "ifrs-full:PropertyPlantAndEquipment"]),
    "op_lease": ("inst", ["us-gaap:OperatingLeaseLiability"]),
    "op_lease_nc": ("inst", ["us-gaap:OperatingLeaseLiabilityNoncurrent"]),
    "op_lease_c": ("inst", ["us-gaap:OperatingLeaseLiabilityCurrent"]),
    "dep": ("dur", ["us-gaap:Depreciation"]),
    "amort": ("dur", ["us-gaap:AmortizationOfIntangibleAssets"]),
    "liab_eq": ("inst", ["us-gaap:LiabilitiesAndStockholdersEquity", "ifrs-full:EquityAndLiabilities"]),
    "equity_total": ("inst", ["us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "ifrs-full:Equity"]),
    "costs_expenses": ("dur", ["us-gaap:CostsAndExpenses"]),
    "opex": ("dur", ["us-gaap:OperatingExpenses"]),
    "shares_out": ("inst", ["dei:EntityCommonStockSharesOutstanding", "us-gaap:CommonStockSharesOutstanding",
                            "ifrs-full:NumberOfSharesOutstanding"]),
}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def fetch(url, retries=4):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip, deflate"})
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    import gzip
                    data = gzip.decompress(data)
                return data
        except Exception as e:
            log("fetch retry", i, url, e)
            time.sleep(3 * (i + 1))
    raise RuntimeError("fetch failed " + url)


def days(a, b):
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


# ---------------- currency conversion (foreign filers -> USD) ----------------
FX_HIST = {}    # cur -> sorted list of (date, units_per_usd) (ECB reference rates)
FX_LATEST = {}  # cur -> units_per_usd (all currencies, latest)


def load_fx():
    """ECB history via frankfurter.app (no key) + latest rates for all currencies (fallback)."""
    try:
        start = (dt.date.today() - dt.timedelta(days=365 * 14)).isoformat()
        j = json.loads(fetch(f"https://api.frankfurter.app/{start}..?from=USD", retries=3))
        for d, rates in j.get("rates", {}).items():
            for c, v in rates.items():
                FX_HIST.setdefault(c.upper(), []).append((d, v))
        for c in FX_HIST:
            FX_HIST[c].sort()
        log("fx history currencies:", len(FX_HIST))
    except Exception as e:
        log("fx history failed", e)
    for url in ("https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json",
                "https://latest.currency-api.pages.dev/v1/currencies/usd.json"):
        try:
            j = json.loads(fetch(url, retries=2))
            FX_LATEST.update({k.upper(): v for k, v in j["usd"].items() if isinstance(v, (int, float)) and v > 0})
            log("fx latest currencies:", len(FX_LATEST))
            break
        except Exception as e:
            log("fx latest failed", url, e)


def fx_rate(cur, date):
    """Units of cur per 1 USD at date (nearest earlier ECB fixing, else latest rate)."""
    import bisect
    h = FX_HIST.get(cur)
    if h:
        i = bisect.bisect_right(h, (date, float("inf"))) - 1
        if i >= 0 and days(h[i][0], date) < 40:
            return h[i][1], True
    v = FX_LATEST.get(cur)
    return (v, False) if v else (None, False)


def fx_avg(cur, start, end):
    """Average rate (units of cur per 1 USD) over a reporting period, for income and cash-flow figures.
    Dec 2026: converting a whole year's revenue at the year-END rate turned exchange-rate swings into fake growth
    (Spotify 2025: +24% shown, +9.7% reported in euros; Eni: +4.6% shown, -7.5% reported). Falls back to the
    period-end rate when the history does not cover the period."""
    h = FX_HIST.get(cur)
    if h and start and end:
        import bisect
        i, j = bisect.bisect_left(h, (start, 0.0)), bisect.bisect_right(h, (end, float("inf")))
        pts = [v for _, v in h[i:j] if v]
        if len(pts) >= 20:
            return len(pts) / sum(1.0 / v for v in pts), True
    return fx_rate(cur, end)


CUR_RE = re.compile(r"^([A-Z]{3})(/shares)?$")


def annual_series(facts, tags, kind, meta=None):
    """Merge annual values across fallback tags (priority order) per fiscal-period end.
    Foreign-currency values are converted to USD at the fiscal-year-end exchange rate.
    Returns (values{end: val}, filed{end: filed_date}, history{end: [(filed, val), ...]})."""
    vals, filed, hist = {}, {}, {}
    for tag in tags:
        ns, name = tag.split(":")
        node = facts.get(ns, {}).get(name)
        if not node:
            continue
        units = node.get("units", {})
        # pick the unit with the most recent annual data: foreign filers sometimes add a USD
        # convenience translation for one old year next to their full home-currency history (SAP)
        def latest_end(u):
            return max((f.get("end", "") for f in units[u] if f.get("form") in ANNUAL_FORMS), default="")
        cands = [u for u in ("USD", "shares", "USD/shares") if u in units]
        cands += [u for u in units if CUR_RE.match(u) and CUR_RE.match(u).group(1) != "USD"]
        if not cands:
            continue
        usd = [u for u in ("USD", "shares", "USD/shares") if u in units]
        unit_key = usd[0] if usd else None
        other = [u for u in cands if u not in usd]
        if other:
            best_other = max(other, key=latest_end)
            # a foreign currency only wins when USD is missing or clearly stale (SAP: USD for one old year only);
            # never because of a single foreign-currency debt line (Oracle's yen bonds)
            if unit_key is None or (latest_end(best_other)[:4] and int(latest_end(best_other)[:4] or 0) - int(latest_end(unit_key)[:4] or 0) >= 2):
                unit_key = best_other
        cur = "USD"
        m = CUR_RE.match(unit_key)
        if m and m.group(1) != "USD":
            cur = m.group(1)
        series, h = {}, defaultdict(list)
        if kind == "dur":
            q4s, ytd9 = [], {}
            for f in units[unit_key]:
                st, en = f.get("start"), f.get("end")
                if not st or not en:
                    continue
                n = days(st, en)
                if f.get("form") in ANNUAL_FORMS and 80 <= n <= 100:
                    q4s.append(f)
                elif 255 <= n <= 290:
                    ytd9.setdefault((st, en), f)
            cands = {}
            for f in q4s:
                for (s9, e9), g in ytd9.items():
                    if abs(days(e9, f["start"])) <= 6 and 350 <= days(s9, f["end"]) <= 380:
                        rate = 1.0
                        if cur != "USD":
                            rate, _ = fx_avg(cur, s9, f["end"])
                            if not rate:
                                break
                        cands[f["end"]] = ((f["val"] + g["val"]) / rate, f["val"] / rate, g["val"] / rate, f.get("filed", ""))
                        break
        derived = set()
        for f in units[unit_key]:
            if f.get("form") not in ANNUAL_FORMS:
                continue
            end = f.get("end")
            if not end:
                continue
            if kind == "dur":
                st = f.get("start")
                if not st or not (340 <= days(st, end) <= 380):
                    continue
            fd = f.get("filed", "")
            val = f["val"]
            if cur != "USD":
                rate, exact = fx_avg(cur, f.get("start"), end) if kind == "dur" else fx_rate(cur, end)
                if not rate:
                    continue
                val = val / rate
                if meta is not None:
                    meta["currency"] = cur
                    meta["cur_last"] = max(meta.get("cur_last", ""), end)
                    if not exact:
                        meta["fx_approx"] = True
            h[end].append((fd, val))
            if meta is not None:
                meta.setdefault("forms", set()).add(f.get("form"))
            prev = series.get(end)
            if prev is None or fd >= prev[1]:  # most recently filed (restated) value wins
                series[end] = (val, fd)
        if kind == "dur":
            # fiscal years whose 10-K only tags the 4th quarter: Q4 + 9-month YTD. Some filers tag the full
            # year with a 3-month start date by mistake, so check against the prior year before adding.
            for end, (summed, q4, y9, fd) in cands.items():
                if end in series:
                    continue
                prior = [v for e, (v, _) in series.items() if 330 <= days(e, end) <= 400]
                val = summed
                if prior and prior[0]:
                    if abs(q4 / prior[0] - 1) < abs(summed / prior[0] - 1):
                        val = q4
                elif q4 > 0.6 * y9:
                    val = q4
                series[end] = (val, fd)
                h[end].append((fd, val))
        for end, (v, fd) in series.items():
            if any(abs(days(e, end)) <= 20 for e in vals):  # higher-priority tag already covers it
                continue
            vals[end], filed[end], hist[end] = v, fd, h[end]
    return vals, filed, hist


def split_factors(hist):
    """Detect stock splits from restated share counts: same period reported with an integer ratio
    in a later filing. Returns list of (first_restated_filing_date, ratio)."""
    events = []
    for end, obs in hist.items():
        obs = sorted(obs)
        for i in range(1, len(obs)):
            a, b = obs[i - 1][1], obs[i][1]
            if not a or not b:
                continue
            r = b / a
            ratio = r if r >= 1 else 1 / r
            if ratio >= 1.9 and abs(ratio - round(ratio)) / ratio < 0.03:
                events.append((obs[i][0], r))
    # merge events for the same split (within ~13 months of each other, same ratio)
    events.sort()
    merged = []
    for fd, r in events:
        if merged and abs(merged[-1][1] - r) / r < 0.05 and days(merged[-1][0], fd) < 400:
            continue
        merged.append((fd, r))
    return merged


def pick_fy_ends(all_series):
    """Fiscal-year end dates = union of ends seen on revenue/net income/assets (most reliable tags)."""
    ends = set()
    for key in ("revenue", "net_income", "assets", "cfo"):
        ends |= set(all_series.get(key, {}).keys())
    # collapse ends that are within 20 days of each other (52/53-week years) keeping the latest
    ends = sorted(ends)
    merged = []
    for e in ends:
        if merged and days(merged[-1], e) <= 20:
            merged[-1] = e
        else:
            merged.append(e)
    return merged[-YEARS:]


def fy_of(end):
    """52/53-week fiscal years that end in the first days of January belong to the previous year."""
    d = dt.date.fromisoformat(end)
    return d.year - 1 if (d.month == 1 and d.day <= 10) else d.year


QFORMS = {"10-Q", "10-Q/A", "10-K", "10-K/A", "10-KT"}


def quarterly(facts, tags, n=12, unit="USD", cand_tags=None):
    """{quarter_end: value} for the last n fiscal quarters (USD filers).
    3-month values are taken directly when tagged, otherwise derived from the year-to-date figures
    (cash-flow items are only reported YTD): Q2 = 6M - 3M, Q3 = 9M - 6M, Q4 = 12M - 9M."""
    # 9-month values filed under ANY of the tags (VSee filed its original 2025 nine months under another revenue tag
    # than the restated one): candidates for the same-basis Q4 check below, never used otherwise
    # 21 Dec 2026: revenue is built one tag at a time (q_alts), so the other tags are passed in as cand_tags; with only
    # the tag itself the old-basis nine months under the other tag was never seen and VSee's Q4 2025 stayed 10.0M
    # (FY 14.62M less the restated nine months of 4.57M; the 10-Q nine months on the 10-K basis was 10.69M)
    cum_any = defaultdict(set)
    for tag in (cand_tags or tags):
        ns, name = tag.split(":")
        for f in ((facts.get(ns, {}).get(name) or {}).get("units", {}) or {}).get(unit) or []:
            st, en = f.get("start"), f.get("end")
            if st and en and f.get("form") in QFORMS and f.get("val") is not None and 245 <= days(st, en) <= 290:
                cum_any[(st, en)].add(f["val"])
    for tag in tags:
        ns, name = tag.split(":")
        units = (facts.get(ns, {}).get(name) or {}).get("units", {})
        if unit not in units:
            continue
        direct, cum = {}, {}
        q_first = {}  # quarter end -> earliest filed 3-month value
        cum_all = defaultdict(set)  # (start, end) -> every value filed for that span (restated comparatives too)
        for f in units[unit]:
            st, en = f.get("start"), f.get("end")
            if not st or not en or f.get("form") not in QFORMS:
                continue  # proxy statements (DEF 14A) and 8-Ks sometimes repeat figures in the wrong unit
            k = days(st, en)
            fd = f.get("filed", "")
            if 80 <= k <= 115:  # 12- and 16-week quarters too (PepsiCo)
                if en not in direct or fd >= direct[en][1]:
                    direct[en] = (f["val"], fd)
                if f.get("val") is not None:
                    q_first.setdefault(en, (f["val"], fd))
                    if fd < q_first[en][1]:
                        q_first[en] = (f["val"], fd)
            if k >= 350 and not f.get("form", "").startswith("10-K"):
                continue  # a full year inside a 10-Q is a tagging error (Comfort Systems), not a YTD figure
            if 80 <= k <= 115 or 165 <= k <= 200 or 245 <= k <= 290 or 350 <= k <= 380:
                key = (st, en)
                if f.get("val") is not None:
                    cum_all[key].add(f["val"])
                if key not in cum or fd >= cum[key][1]:
                    cum[key] = (f["val"], fd)
        # 18 Dec 2026: values filed in thousands against a USD unit inside one fiscal year. Plexus tags its 10-Q
        # quarters as 980,170 (thousands) while the 10-K year is 4,032,966,000; Tigo Energy did the reverse with its
        # 10-K year (103.5 billion on quarters of about 25 million). Within a fiscal year the year must be about
        # 4/3 of its own nine months, and a quarter about a quarter of its year: where only a factor of 1,000 fixes
        # that, the unit was the error.
        _yrs = {k: cv for k, (cv, _) in cum.items() if 350 <= days(*k) <= 380 and cv and cv > 0}
        for (st, en), (v, fd) in list(cum.items()):
            if not (350 <= days(st, en) <= 380) or not v or v <= 0:
                continue
            others = [ov for k, ov in _yrs.items() if k != (st, en)]
            if not others:
                continue  # one year alone cannot tell which side carries the wrong unit
            if any(ov < 0.01 * v for ov in others):
                # another year of the same company is on the small scale: this year is the outlier (Tigo)
                n9 = [cv for (s2, e2), (cv, _) in cum.items() if s2 == st and 245 <= days(s2, e2) <= 290 and cv and cv > 0]
                if n9 and v / n9[0] > 300 and 1.0 <= v / 1000.0 / n9[0] <= 1.7:
                    cum[(st, en)] = (v / 1000.0, fd)
                continue
            for (s2, e2), (cv, f2) in list(cum.items()):
                k = days(s2, e2)
                if s2 == st and k < 300 and cv and 0 < cv < 0.01 * v and 0.5 * k / 365 <= cv * 1000.0 / v <= 2 * k / 365:
                    cum[(s2, e2)] = (cv * 1000.0, f2)
            for e2, (cv, f2) in list(direct.items()):
                if st < e2 < en and cv and 0 < cv < 0.01 * v and 0.125 <= cv * 1000.0 / v <= 0.5:
                    direct[e2] = (cv * 1000.0, f2)
        q = {en: v for en, (v, _) in direct.items()}
        annual_ends = {}
        by_start = defaultdict(list)
        for (st, en), (v, _) in cum.items():
            by_start[st].append((en, v))
            if 350 <= days(st, en) <= 380:
                annual_ends[en] = v
        derived = {}
        for st, rows in by_start.items():
            rows.sort()
            for (e0, v0), (e1, v1) in zip(rows, rows[1:]):
                if 80 <= days(e0, e1) <= 115:
                    cands = cum_all[(st, e0)] | cum_any[(st, e0)]
                    if days(st, e1) >= 350 and v1 and v1 > 0 and len(cands) > 1:
                        # Q4 = full year - 9 months. A later 10-Q can restate the prior-year 9 months (discontinued
                        # operations: Broadwind, VSee 2025) while the 10-K full year is still on the old basis; the
                        # newest 9-month figure then leaves a Q4 several times the other quarters. Use the 9-month
                        # figure on the same basis: the one whose Q4 is closest to its own average quarter.
                        def _gap(y9):
                            q4 = v1 - y9
                            if y9 <= 0 or q4 <= 0:
                                return 99.0
                            return abs(math.log(q4 / (y9 / 3)))
                        if _gap(v0) > 0.9:  # newest Q4 more than ~2.5x (or under ~0.4x) its average quarter
                            v0 = min(sorted(cands), key=_gap)
                    derived[e1] = v1 - v0
        for en, v in derived.items():
            if en not in q:
                q[en] = v
            elif en in annual_ends and annual_ends[en] and abs(q[en] / annual_ends[en] - 1) < 0.03:
                q[en] = v  # a full year tagged as the 4th quarter (L3Harris 2025)
        if q and max(q) >= (dt.date.today() - dt.timedelta(days=400)).isoformat():
            # 18 Dec 2026: two quarter ends a few days apart are one quarter after a calendar change (fuboTV:
            # 2025-06-28 and 2025-06-30); keep the one filed later
            for k1, k2 in zip(sorted(q), sorted(q)[1:]):
                if k1 in q and k2 in q and days(k1, k2) <= 15:
                    f1, f2 = (direct.get(k1) or (None, ""))[1], (direct.get(k2) or (None, ""))[1]
                    q.pop(k1 if f1 <= f2 else k2)
            # 18 Dec 2026: a new reporting entity (reverse merger: Katapult with Aaron's and CCFI, Aug 2026). The
            # newest 10-Q restates the prior-year quarter as a different company (CCFI: 443M against Katapult's 74M).
            # Quarters that filing did not restate belong to the old company: drop them rather than mix the two.
            e_new = max(direct) if direct else None
            if e_new:
                f_new = direct[e_new][1]
                yago = [e for e in direct if 350 <= days(e, e_new) <= 380]
                if yago:
                    e0 = yago[0]
                    v_now, f_now = direct[e0]
                    v_old, f_old = q_first.get(e0, (None, ""))
                    if f_now >= f_new and f_old < f_new and v_now and v_old and v_now > 0 and v_old > 0 \
                            and max(v_now / v_old, v_old / v_now) > 3:
                        q = {k: v for k, v in q.items() if k in direct and direct[k][1] >= f_new}
            ks = sorted(q)[-n:]
            out = {k: q[k] for k in ks}
            # a full year tagged as one quarter with no way to derive it: several times both neighbours
            for i in range(1, len(ks) - 1):
                a, v, b = out[ks[i - 1]], out[ks[i]], out[ks[i + 1]]
                if ks[i] in direct and ks[i] not in derived and a and b and v and a > 0 and b > 0 and v > 2.5 * max(a, b):
                    out[ks[i]] = None
            return out
    return {}


def q_direct(facts, tags, unit):
    """{quarter_end: value} of 3-month figures tagged DIRECTLY in a 10-Q (never derived from year-to-date sums, so
    never a fiscal 4th quarter), last 4 quarters. Used for diluted shares and EPS of the newest quarters while
    Yahoo's statement rows lack them (Dec 2026)."""
    for tag in tags:
        ns, name = tag.split(":")
        pts = ((facts.get(ns, {}).get(name) or {}).get("units", {})).get(unit) or []
        out = {}
        for f in pts:
            st, en = f.get("start"), f.get("end")
            if not st or not en or f.get("form") not in ("10-Q", "10-Q/A") or not 80 <= days(st, en) <= 115:
                continue
            if f.get("val") is None:
                continue
            if en not in out or f.get("filed", "") >= out[en][1]:
                out[en] = (f["val"], f.get("filed", ""))
        if out:
            return {k: out[k][0] for k in sorted(out)[-4:]}
    return {}


def latest_inst(facts, tags, after=""):
    """Most recent balance-sheet value (10-Q or 10-K), USD only: (value, end). Tags are tried in priority order;
    a lower-priority tag is only used when it is more recent than everything found so far."""
    best = (None, "")
    for tag in tags:
        ns, name = tag.split(":")
        arr = ((facts.get(ns, {}).get(name) or {}).get("units", {}) or {}).get("USD") or []
        cand = (None, "")
        for f in arr:
            if f.get("start") or f.get("form") not in QFORMS:
                continue
            en = f.get("end", "")
            if en >= after and (en > cand[1] or (en == cand[1] and f.get("filed", "") >= cand_f)):
                cand, cand_f = (f["val"], en), f.get("filed", "")
            if cand[0] is None:
                cand_f = ""
        if cand[0] is not None and (best[0] is None or days(best[1], cand[1]) > 10):
            best = cand
    return best


# revenue tags that can each be the company's TOTAL revenue (not a component): the largest one per period wins
REV_TOTAL = ["us-gaap:RevenuesNetOfInterestExpense", "us-gaap:Revenues", "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax",
             "us-gaap:SalesRevenueNet", "us-gaap:SalesRevenueGoodsNet", "us-gaap:RegulatedAndUnregulatedOperatingRevenue",
             "us-gaap:ElectricUtilityRevenue", "us-gaap:OperatingLeaseLeaseIncome", "us-gaap:OperatingLeasesIncomeStatementLeaseRevenue",
             "us-gaap:RealEstateRevenueNet", "us-gaap:HealthCareOrganizationRevenue", "ifrs-full:Revenue",
             "ifrs-full:RevenueAndOperatingIncome"]
BANK_NII, BANK_NONII = "us-gaap:InterestIncomeExpenseNet", "us-gaap:NoninterestIncome"


def revenue_max(per_tag, tops=None):
    """per_tag: list of {end: value}. Max per period end (ends within 10 days are the same period).
    tops: optional {end: gross profit + cost of revenue}, the top line as the income statement adds it up.

    One definition for the whole series. Taking the largest tag year by year is right when a high-priority tag holds
    only a component, but it breaks when a company retires a tag: Diageo's older years carry sales including excise
    duty while the newest 20-F files net sales only, and the max rule then shows a 30% collapse in revenue that never
    happened. So once the per-year winners are picked, the tag that won the most recent year is carried back over any
    year whose winner came from a tag that company has since stopped filing."""
    # 12 Dec 2026: under IFRS, "revenue and operating income" is revenue PLUS other operating income, never a total of
    # which ifrs-full:Revenue is a component. As one of the "largest wins" tags it overstated Shell's 2025 revenue
    # (273,731M against the 20-F's revenue of 266,886M). It now counts only for periods without an ifrs-full:Revenue.
    if len(per_tag) == len(REV_TOTAL):
        i_rev, i_roi = REV_TOTAL.index("ifrs-full:Revenue"), REV_TOTAL.index("ifrs-full:RevenueAndOperatingIncome")
        rv = [e for e, v in per_tag[i_rev].items() if v is not None]
        if rv and per_tag[i_roi]:
            per_tag = list(per_tag)
            per_tag[i_roi] = {e: v for e, v in per_tag[i_roi].items() if not any(abs(days(x, e)) <= 10 for x in rv)}
    out, who = {}, {}
    for i, d in enumerate(per_tag):
        for e, v in d.items():
            if v is None:
                continue
            k = next((x for x in out if abs(days(x, e)) <= 10), e)
            if out.get(k) is None or v > out[k]:
                out[k], who[k] = v, i
    # 14 Dec 2026: revenue from contracts with customers is a component of "Revenues", so it can only be larger when it
    # is counted before eliminations (Benchmark Electronics tags its intersegment-gross figure that way: Q3 2026
    # 834.1M against reported net sales of 810.9M, FY2025 2,748.7M against 2,659.1M). When the company files both for
    # the same period and the contract figure is at most 10% larger, the reported total "Revenues" is the top line.
    # (A larger gap means "Revenues" holds only a component, the case the largest-wins rule exists for.)
    if len(per_tag) == len(REV_TOTAL):
        i_rv, i_rfc = REV_TOTAL.index("us-gaap:Revenues"), REV_TOTAL.index(
            "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax")
        for k in list(out):
            if who.get(k) != i_rfc:
                continue
            rv = nearest(per_tag[i_rv], k) if per_tag[i_rv] else None
            if isinstance(rv, (int, float)) and rv > 0 and 1.0 < out[k] / rv <= 1.10 \
                    and any(abs(days(x, k)) <= 10 for x in per_tag[i_rv]):
                # 16 Dec 2026: NetApp files its Hybrid Cloud segment (2,096M) as "Revenues" next to total net revenues of
                # 2,300M (Q2 FY2027), 9.7% apart, so the rule above showed the segment as the company's revenue. When
                # gross profit plus cost of revenue add up to the contract figure and not to "Revenues", the contract
                # figure is the top line and stays.
                top = nearest(tops, k, 10) if tops else None
                if isinstance(top, (int, float)) and top > 0 and abs(top / out[k] - 1) <= 0.005 \
                        and abs(top / rv - 1) > 0.005:
                    continue
                out[k], who[k] = rv, i_rv
    forced = set()
    if not out:
        return out, forced
    last = max(out)
    cur = per_tag[who[last]]                       # the definition the company files today
    live = {i for i, d in enumerate(per_tag) if any(abs(days(x, last)) <= 10 for x in d)}
    for e in out:
        if who[e] in live or e == last:
            continue                               # that tag is still filed, so the two years are comparable
        v = nearest(cur, e)
        if v is not None and v < out[e]:
            out[e], _ = v, forced.add(e)
    return out, forced


def ttm_tags(facts, tags):
    """TTM from the first tag that has four consecutive recent quarters (companies switch tags over time)."""
    best, bi = (None, None), None
    for i, tag in enumerate(tags):
        v, e = ttm(quarterly(facts, [tag]))
        if v is not None and (best[1] is None or e > best[1]):
            best, bi = (v, e), i
    # a fallback tag won only because a preferred tag has a gap in its quarters (FCX: NetIncomeLoss missed one quarter,
    # so ProfitLoss - which includes noncontrolling interests - became the TTM net income): if a preferred tag reaches
    # the same period end through the year-to-date method, use it instead
    if bi:
        for tag in tags[:bi]:
            if tag.startswith("us-gaap:"):
                yv, ye = ttm_ytd(facts, tag)
                if yv is not None and ye == best[1]:
                    return yv, ye
        # the preferred tags only cover the period together (FCX tagged two quarters of parent net income as
        # NetIncomeLossAvailableToCommonStockholdersBasic instead of NetIncomeLoss): fill one with the other
        # only when the tags report the same number in the quarters they share (same definition; a SPAC's
        # 'available to common' includes redemption remeasurement and must not be mixed in)
        merged = {}
        for tag in tags[:bi]:
            q = {k: v for k, v in quarterly(facts, [tag]).items() if v is not None}
            shared = [k for k in q if k in merged][-4:]
            if merged and (len(shared) < 2 or any(abs(q[k] - merged[k]) > 0.01 * max(abs(merged[k]), 1) for k in shared)):
                continue
            for k, v in q.items():
                merged.setdefault(k, v)
        mv, me = ttm(merged)
        if mv is not None and me == best[1]:
            return mv, me
    return best


def ytd_tags(facts, tags, unit="USD"):
    """ttm_ytd over several tags: the one reaching the latest period end."""
    best = (None, None)
    for tag in tags:
        if not tag.startswith("us-gaap:"):
            continue
        v, e = ttm_ytd(facts, tag, unit)
        if v is not None and (best[1] is None or e > best[1]):
            best = (v, e)
    return best


def newer_ytd(cur, facts, tags, unit="USD"):
    """Keep the quarterly TTM unless it is missing or stale next to the YTD-based one (irregular quarters after a
    fiscal-year change, e.g. FedEx's four-month transition period, break the four-consecutive-quarters rule;
    ttm_ytd itself gives nothing while the YTD window mixes the old and the new calendar)."""
    v, e = cur
    yv, ye = ytd_tags(facts, tags, unit)
    if yv is not None and (e is None or days(e, ye) > 20):
        return yv, ye
    return v, e


def ttm(qs):
    """Sum of the last four quarters if they are consecutive."""
    ks = sorted(k for k, v in qs.items() if v is not None)
    if len(ks) < 4:
        return None, None
    last4 = ks[-4:]
    if not (250 <= days(last4[0], last4[-1]) <= 290):
        return None, None
    return sum(qs[k] for k in last4), last4[-1]


def ttm_ytd(facts, tag, unit="USD"):
    """(value, end) = last 10-K year + current year-to-date - prior year-to-date, every value taken from the latest
    filing that reports that period (so restated comparatives - spin-offs, corrections - are used). Independent of
    quarterly(), which differences year-to-date values from different filings."""
    ns, nm = tag.split(":")
    D, first = {}, {}
    for r in ((facts.get(ns, {}).get(nm) or {}).get("units", {}) or {}).get(unit) or []:
        if not r.get("start") or r.get("form") not in ("10-Q", "10-K", "10-Q/A", "10-K/A") or r.get("val") is None:
            continue
        k = (r["start"], r["end"])
        if k not in first or r["filed"] < first[k][1]:
            first[k] = (r["val"], r["filed"])
        if k in D and days(*k) >= 350 and D[k][2].startswith("10-K") != r["form"].startswith("10-K"):
            if r["form"].startswith("10-K"):
                D[k] = (r["val"], r["filed"], r["form"])
            continue
        if k not in D or r["filed"] > D[k][1]:
            D[k] = (r["val"], r["filed"], r["form"])
    if not D:
        return None, None
    end = max(k[1] for k in D)
    cur = [k for k in D if k[1] == end]
    if any(350 <= days(*k) <= 380 for k in cur):
        return None, None           # latest period is a full year: the annual row already is the trailing figure
    ytd = max(cur, key=lambda k: days(*k))
    L = days(*ytd)
    if L > 300:
        return None, None
    fy = [k for k in D if 350 <= days(*k) <= 380 and 0 <= days(k[1], ytd[0]) <= 12]
    if not fy:
        return None, None
    # 23 Dec 2026: fiscal-year change (FedEx moved from May to December years on 1 Jun 2026). Its first 10-Q on the
    # new calendar reports the four months Jun-Sep 2026, while the full year is the old May year with FedEx Freight
    # still in it and the prior-year comparative is a recast Jun-Sep 2025. Full year + YTD - prior YTD then mixes two
    # calendars and two bases (FedEx: net income 8.6B against 4.4B for the year, a P/E of 8.5). The year's own 10-Qs,
    # filed before its 10-K, show the year-to-date lengths of the old calendar (3/6/9 months; 16/28/40 weeks at
    # Kroger, 12/24/36 at Costco). A window that matches none of them and is no 3, 6 or 9 month window either
    # (FedEx: 4 months) gives no figure; the full year and the independent trailing figures stay the basis until
    # four quarters on the new calendar exist.
    _f10k = first.get(fy[0], (None, ""))[1]
    _old_l = [days(*k) for k, (_v, _f) in first.items() if k[0] == fy[0][0] and 80 <= days(*k) <= 300 and _f and _f10k and _f < _f10k]
    if _old_l and min(abs(L - x) for x in (91, 182, 273)) > 25 and not any(abs(x - L) <= 20 for x in _old_l):
        return None, None
    prior = [k for k in D if abs(days(k[1], end) - 365) <= 12 and abs(days(*k) - L) <= 12 and k[0] == fy[0][0]]
    pv = D[prior[0]][0] if prior else None
    if prior and D[prior[0]][1] > D[fy[0]][1]:
        # the prior-year YTD was restated after the 10-K (discontinued operations: Broadwind 2026) while the full year
        # is still on the old basis: full year + YTD - restated prior YTD mixes the two bases, so give no figure
        ov = first.get(prior[0], (None, ""))
        if ov[1] < D[fy[0]][1] and ov[0] and abs(pv - ov[0]) > 0.1 * abs(ov[0]):
            return None, None
    if pv is None:
        for lk in D:
            if lk[0] == fy[0][0] and 70 <= days(*lk) - L <= 110:
                qk = [k for k in D if k[1] == lk[1] and 80 <= days(*k) <= 100]
                if qk:
                    pv = D[lk][0] - D[qk[0]][0]
                    break
    if pv is None:
        return None, None
    return D[fy[0]][0] + D[ytd][0] - pv, end


def nearest(series, end, tol=20):
    if end in series:
        return series[end]
    for k, v in series.items():
        if abs(days(k, end)) <= tol:
            return v
    return None


def safe_div(a, b):
    try:
        if a is None or b in (None, 0):
            return None
        return a / b
    except Exception:
        return None


def r4(x):
    return None if x is None else (round(x, 4) if abs(x) < 1000 else round(x))


_KEEP = {"INC": "Inc.", "CORP": "Corp.", "CO": "Co.", "LTD": "Ltd.", "PLC": "PLC", "LLC": "LLC", "SA": "SA", "NV": "NV", "AG": "AG",
         "SE": "SE", "ADR": "ADR", "ETF": "ETF", "USA": "USA", "US": "US", "UK": "UK", "AI": "AI", "IT": "IT", "LP": "LP", "REIT": "REIT",
         "DE": "de", "/DE/": "", "/MD/": "", "/NEW/": "", "/PA/": "", "/TX/": "", "/NV/": "", "/OH/": "", "/MN/": "", "/CA/": "", "/NJ/": "", "/FL/": "", "/GA/": "", "/IN/": "", "/MA/": "", "/WA/": "", "/NY/": "", "/UT/": "", "/VA/": "", "/CT/": "", "/MI/": "", "/OK/": "", "/CO/": "", "/MO/": "", "/TN/": "", "/NC/": "", "/WI/": "", "/OR/": "", "/AZ/": "", "/IL/": ""}


_BRAND = {"NVIDIA": "NVIDIA", "JPMORGAN": "JPMorgan", "AT&T": "AT&T", "UNITEDHEALTH": "UnitedHealth", "PAYPAL": "PayPal",
          "MCDONALDS": "McDonald's", "MCDONALD'S": "McDonald's", "IBM": "IBM", "AMD": "AMD", "ASML": "ASML", "SAP": "SAP", "UBS": "UBS",
          "HSBC": "HSBC", "BP": "BP", "CVS": "CVS", "UPS": "UPS", "GE": "GE", "KKR": "KKR", "TJX": "TJX", "CSX": "CSX", "PNC": "PNC",
          "DTE": "DTE", "PPG": "PPG", "ADP": "ADP", "AMETEK": "AMETEK", "CDW": "CDW", "EQT": "EQT", "NXP": "NXP", "STMICROELECTRONICS": "STMicroelectronics",
          "EBAY": "eBay", "ETSY": "Etsy", "SOFI": "SoFi", "GOPRO": "GoPro", "LULULEMON": "Lululemon", "BIONTECH": "BioNTech", "GSK": "GSK",
          "ING": "ING", "BBVA": "BBVA", "KB": "KB", "LVMH": "LVMH", "ONEOK": "ONEOK", "CME": "CME", "ICE": "ICE", "CBRE": "CBRE", "GFL": "GFL",
          "MSCI": "MSCI", "S&P": "S&P", "T-MOBILE": "T-Mobile", "DOORDASH": "DoorDash", "LINKEDIN": "LinkedIn", "YOUTUBE": "YouTube",
          "SALESFORCE": "Salesforce", "SERVICENOW": "ServiceNow", "CROWDSTRIKE": "CrowdStrike", "DATADOG": "Datadog", "MERCADOLIBRE": "MercadoLibre",
          "AIRBNB": "Airbnb", "COINBASE": "Coinbase", "GLOBALFOUNDRIES": "GlobalFoundries", "QUALCOMM": "Qualcomm", "BIOGEN": "Biogen",
          "AUTOZONE": "AutoZone", "CARMAX": "CarMax", "DEXCOM": "DexCom", "IDEXX": "IDEXX", "KLA": "KLA", "LAM": "Lam", "MICROSOFT": "Microsoft",
          "GSCI": "GSCI", "ATS": "ATS", "IOT": "IoT", "YXTCOM": "YXT.com", "IIOT-OXYS": "IIOT-OXYS", "BGIN": "BGIN", "JRSIS": "JRSIS"}


def nice_name(n):
    """SEC titles are shouted ("TAIWAN SEMICONDUCTOR MANUFACTURING CO LTD"); make them readable. Mixed-case names stay."""
    n = re.sub(r"\s*/\s*[A-Z]{2,3}\s*/\s*", " ", str(n or "")).strip()   # "CORP/OH/", "CORP /TX/"
    n = re.sub(r"\s*/\s*[A-Z]{2,4}\s*$", "", n).strip()                  # "ATS Corp /ATS"
    n = re.sub(r"\s*\\\s*[A-Za-z]{2,3}\s*\\?\s*$", "", n).strip()        # "US BANCORP \DE\", "Inc.\DE", "BanCorp \ CA"
    # Some EDGAR titles shout only the company itself and spell the legal suffix normally
    # ("PROCTER & GAMBLE Co", "ELI LILLY & Co"), so a whole-string test let those through unread.
    # Two or more shouted words is a shouted name; one on its own is a brand that spells itself that
    # way (ONEOK, STERIS, PERRIGO) and is left alone.
    shouted = [w for w in re.findall(r"[A-Z][A-Z'&.]{2,}", n)
               if w.replace(".", "").replace(",", "") not in _KEEP]
    if (n != n.upper() and len(shouted) < 2) or not re.search(r"[A-Z]{2}", n):
        return n
    out = []
    for w in n.split():
        k = w.replace(".", "").replace(",", "")
        if k in _BRAND:
            out.append(_BRAND[k] + ("," if w.endswith(",") else ""))
        elif k in _KEEP:
            if _KEEP[k]:
                out.append(_KEEP[k])
        elif (re.fullmatch(r"[A-Z]{1,2}", k) or re.search(r"\d", w) or re.fullmatch(r"[A-Z]&[A-Z]", k)
                # a word the company itself spells with small letters (iShares, aTyr, eBay) is already
                # written the way it wants; an all-consonant shout (JBG, CXJ, ATS) and a Roman numeral
                # are initials, not a word, so both stay as they are
                or not w.isupper() or not re.search(r"[AEIOUY]", k) or re.fullmatch(r"[IVXLC]+", k)):
            out.append(w)
        else:   # capitalise every run of letters, so "(CAYMAN)" and "COMMODITY-INDEXED" come out right
            out.append(re.sub(r"[A-Za-z]+", lambda m_: m_.group(0)[0] + m_.group(0)[1:].lower(), w))
    return re.sub(r"\s+", " ", " ".join(out)).replace(" Com Inc.", ".com Inc.").replace(" Com,", ".com,").strip()


NEWLIST = {}
# 22 Dec 2026: foreign listings file F-1 / 20-F / 6-K instead of S-1 / 10-K / 10-Q (Bending Spoons had no page for six months)
NL_FORMS = ("10-Q", "10-Q/A", "10-K", "S-1", "S-1/A", "10-KT", "F-1", "F-1/A", "424B4", "424B1", "20-F", "40-F", "6-K")
NL_DUR = {"revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"],
          "op_income": ["OperatingIncomeLoss"], "net_income": ["NetIncomeLoss", "ProfitLoss"],
          "eps": ["EarningsPerShareDiluted", "EarningsPerShareBasicAndDiluted", "EarningsPerShareBasic"],
          "cfo": ["NetCashProvidedByUsedInOperatingActivities"], "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
          "rnd": ["ResearchAndDevelopmentExpense"], "shares": ["WeightedAverageNumberOfDilutedSharesOutstanding"]}
NL_INST = {"cash": ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
           "debt": ["LongTermDebt", "LongTermDebtNoncurrent", "DebtInstrumentCarryingAmount"], "equity": ["StockholdersEquity"],
           "assets": ["Assets"], "liabilities": ["Liabilities"]}


def newlist_extract(cik, entry, facts):
    """Compact quarterly facts for a listed company without a usable annual history (only 10-Qs so far)."""
    g = (facts or {}).get("us-gaap") or {}
    out = {"cik": cik, "name": entry.get("title"), "q": {}, "ytd": {}, "inst": {}}
    def pick(tags, unit):
        for tg in tags:
            arr = ((g.get(tg) or {}).get("units") or {}).get(unit)
            if arr:
                return arr
        return None
    for k, tags in NL_DUR.items():
        arr = pick(tags, "USD/shares" if k == "eps" else ("shares" if k == "shares" else "USD"))
        if not arr:
            continue
        latest = {}
        for f in arr:
            if not f.get("start") or not f.get("end") or f.get("form") not in NL_FORMS:
                continue
            key = (f["start"], f["end"])
            if key not in latest or f.get("filed", "") > latest[key].get("filed", ""):
                latest[key] = f
        for (s, e), f in latest.items():
            n = days(s, e)
            if 80 <= n <= 100:
                out["q"].setdefault(e, {"start": s})[k] = f["val"]
            elif n > 100:
                out["ytd"].setdefault(e + "|" + s, {"start": s, "end": e})[k] = f["val"]
    for k, tags in NL_INST.items():
        arr = pick(tags, "USD")
        if arr:
            f = max((x for x in arr if x.get("end")), key=lambda x: (x["end"], x.get("filed", "")), default=None)
            if f:
                out["inst"][k] = [f["end"], f["val"]]
    if len([q for q in out["q"].values() if q.get("revenue") is not None]) < 2:
        return None
    out["q"] = [dict(v, end=e) for e, v in sorted(out["q"].items())][-8:]
    out["ytd"] = sorted(out["ytd"].values(), key=lambda x: (x["end"], x["start"]))[-6:]
    return out


CUST_FUNDS = ["srt:PayablesToCustomers", "us-gaap:PayablesToCustomers"]


def dr_ratio(facts):
    """Ordinary shares per depositary receipt (ADS), as the company itself tags it in its latest filing; None if untagged.
    15 Dec 2026: Kazia (1 ADS = 500 shares) multiplied its share count about tenfold after its June 2025 year end, so the
    market's ADS count / last year's ordinary count (1/48) was read as a 1:50 ratio and every year's loss per ADS came
    out ten times too small (FY2025 -$1.22 against about -$12.2)."""
    best = None
    for f in ((facts.get("ifrs-full", {}).get("NumberOfSharesRepresentedByOneDepositaryReceipt") or {}).get("units", {}) or {}).get("pure") or []:
        if isinstance(f.get("val"), (int, float)) and (best is None or (f.get("end", ""), f.get("filed", "")) > (best.get("end", ""), best.get("filed", ""))):
            best = f
    v = best["val"] if best else None
    return float(v) if v and 1 < v <= 10000 else None



# Depositary ratios of ADRs that do not tag NumberOfSharesRepresentedByOneDepositaryReceipt, when the share-count
# guess fails. 24 Dec 2026: Toyota (1 ADS = 10 shares) has about 10% fewer shares today than its FY2026 weighted
# count, so the ADS count today / the FY2026 share count (0.090) was snapped to 1/11 and every earlier year came out
# per 11 shares: FY2025 EPS $25.97 per ADS against about $23.6 (JPY 359.56 x 10).
DR_FIX = {"TM": 10.0}
DPS_TAGS = ("CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid")


def dps_quarters(facts):
    """Dividend per share of each quarter as the company tags it (fourth quarter = year minus the first three), newest 24:
    [[start, end, value], ...] or None. Yahoo rounds recent payments to 3 decimals (AT&T 0.2775 shown as 0.278, about 100
    payers); tools/divhist.py puts the exact amount back when it rounds to Yahoo's."""
    g = facts.get("us-gaap", {})
    for tag in DPS_TAGS:
        q, yr = {}, {}
        for f in ((g.get(tag) or {}).get("units", {}) or {}).get("USD/shares") or []:
            s0, e0, v = f.get("start"), f.get("end"), f.get("val")
            if not (s0 and e0 and isinstance(v, (int, float)) and 0 < v < 1000):
                continue
            n = days(s0, e0)
            if 80 <= n <= 100:
                q[(s0, e0)] = v
            elif 350 <= n <= 380:
                yr[(s0, e0)] = v
        for (s0, e0), v in yr.items():
            inside = sorted(k for k in q if k[0] >= s0 and k[1] <= e0)
            if len(inside) == 3 and inside[-1][1] < e0 and not any(k[1] == e0 for k in q):
                v4 = round(v - sum(q[k] for k in inside), 6)
                if v4 > 0:
                    q[((dt.date.fromisoformat(inside[-1][1]) + dt.timedelta(days=1)).isoformat(), e0)] = v4
        if q:
            return [[a, b, q[(a, b)]] for a, b in sorted(q)][-24:]
    return None


def _dps_safe(facts):
    try:
        return dps_quarters(facts)
    except Exception as ex:   # an odd filing must never cost the company its record
        log("dps_q skipped:", ex)
        return None

def customer_funds(facts):
    """[{end: balance}] per tag of money held for customers (Mercado Pago wallets, broker cash). Its growth runs
    through operating cash flow but belongs to the customers, so free cash flow excludes the change (MELI: CFO
    12.1B in 2025 included +6.1B of customer balances). One dict per tag, so two definitions are never mixed."""
    out = []
    for tag in CUST_FUNDS:
        ns, nm = tag.split(":")
        s = {}
        for f in ((facts.get(ns, {}).get(nm) or {}).get("units", {}) or {}).get("USD") or []:
            if f.get("form") in QFORMS or f.get("form") in ANNUAL_FORMS:
                s.setdefault(f["end"], f["val"])
        if s:
            out.append(s)
    return out


def funds_change(cfs, end):
    """Change in customer balances over the twelve months to `end`, from the first tag that has both balances."""
    if not cfs or not end:
        return None
    try:
        prev_end = (dt.date.fromisoformat(end[:10]) - dt.timedelta(days=365)).isoformat()
    except Exception:
        return None
    for cf in cfs:
        now, prev = nearest(cf, end, 10), nearest(cf, prev_end, 20)
        if now is not None and prev is not None:
            return now - prev
    return None


def _kilo_fix(qr, rows):
    """Revenue filed 1000x too large (a value in thousands tagged as USD) in one quarter or in 10-K years.
    Tigo: Q3 2025 30.6 billion between quarters of 24-30 million; 10-K years 54 and 103.5 billion against four
    quarters of about 25 million. A quarter of a billion or more and 300x or more above the median (at least 1 million) of the others is scaled down when the
    result fits the others, otherwise dropped; a 10-K year about 1000x the sum of its four quarters is scaled down
    (margins recomputed)."""
    vals = sorted(v for v in qr.values() if v and v > 0)
    if len(vals) >= 4:
        for k, v in list(qr.items()):
            if not v or v <= 0:
                continue
            others = sorted(x for kk, x in qr.items() if kk != k and x and x > 0)
            med = others[len(others) // 2] if others else None
            if med and med >= 1e6 and v >= 1e9 and v >= 300 * med:
                qr[k] = v / 1000 if 0.2 <= v / 1000 / med <= 5 else None
    for r in rows or []:
        end, rev = r.get("fy_end"), r.get("revenue")
        if not end or not rev or rev <= 0:
            continue
        qs = [v for k, v in qr.items() if 0 <= days(k, end) < 340]
        if len(qs) != 4 or any(not v or v <= 0 for v in qs):
            continue
        if 900 <= rev / sum(qs) <= 1100:
            r["revenue"] = rev / 1000
            for mk, num_k in (("gross_margin", "gross_profit"), ("op_margin", "op_income"),
                              ("net_margin", "net_income"), ("fcf_margin", "fcf")):
                if mk in r:
                    r[mk] = r4(safe_div(r.get(num_k), r["revenue"]))
    yrs = [r for r in rows or [] if r.get("revenue") and r["revenue"] > 0]
    for r in yrs:
        others = sorted(x["revenue"] for x in yrs if x is not r)
        med = others[len(others) // 2] if len(others) >= 2 else None
        if med and med >= 1e6 and r["revenue"] >= 1e9 and r["revenue"] >= 300 * med and 0.2 <= r["revenue"] / 1000 / med <= 5:
            r["revenue"] = r["revenue"] / 1000
            for mk, num_k in (("gross_margin", "gross_profit"), ("op_margin", "op_income"),
                              ("net_margin", "net_income"), ("fcf_margin", "fcf")):
                if mk in r:
                    r[mk] = r4(safe_div(r.get(num_k), r["revenue"]))


def _basis_break(qr):
    """Reverse merger: the latest quarter and its prior-year comparative are on the new (accounting acquirer's)
    basis, the three quarters between are still the old company's. Katapult: Q3 2026 753.9M and Q3 2025 443.3M
    (CCFI) around 72-77M Katapult quarters. Both at least 3x the largest quarter between, and the quarter two years
    back not on that level (a seasonal business repeats it): drop the three and give no trailing revenue."""
    ks = sorted(qr)
    if len(ks) < 5:
        return False
    last, yago, mid = qr.get(ks[-1]), qr.get(ks[-5]), [qr.get(k) for k in ks[-4:-1]]
    if not last or not yago or any(not v or v <= 0 for v in mid) or not (300 <= days(ks[-5], ks[-1]) <= 380):
        return False
    if min(last, yago) < 3 * max(mid):
        return False
    two = qr.get(ks[-9]) if len(ks) >= 9 and 650 <= days(ks[-9], ks[-1]) <= 750 else None
    if two and two >= last / 3:
        return False
    for k in ks[-4:-1]:
        qr[k] = None
    return True



def _restated_quarter(facts, tags, end, unit="USD"):
    """(first reported, latest) value of the three-month period ending `end`, by filing date, from the first tag that
    has the period in two or more filings."""
    for tag in tags:
        if ":" not in tag:
            continue
        ns, nm = tag.split(":", 1)
        rows = [r for r in (((facts.get(ns, {}).get(nm) or {}).get("units", {}) or {}).get(unit) or [])
                if r.get("start") and r.get("end") == end and r.get("val") is not None and r.get("filed")
                and r.get("form") in ("10-Q", "10-K", "10-Q/A", "10-K/A") and 80 <= days(r["start"], r["end"]) <= 100]
        if len(rows) >= 2:
            rows.sort(key=lambda r: r["filed"])
            return rows[0]["val"], rows[-1]["val"]
    return None


def _spinoff_break(qr, facts, tags):
    """Spin-off or sale shown as discontinued operations (23 Dec 2026: Honeywell Aerospace, Aptiv EDS, IFF): the latest
    10-Q restates its prior-year comparative quarter to the smaller continuing business while the quarters between
    are still on the old, larger basis, so the four-quarter sum mixes the two (Honeywell 33.6B: three quarters with
    Aerospace, one without; Aptiv 16.7B; IFF 9.2B). Pattern: the latest quarter and its comparative agree with each
    other and with any newer-basis quarter between, at least one quarter between is 20% above them, and the filings
    confirm it - the comparative quarter's latest value is more than 15% below the value first reported for it.
    Then there is no trailing figure on one basis yet (the restated fourth quarter only comes with the next 10-K):
    give none rather than a mixed one. The quarterly table keeps the values as reported."""
    try:
        ks = sorted(k for k, v in qr.items() if v is not None)
        if len(ks) < 5:
            return False
        last, yago = qr[ks[-1]], qr[ks[-5]]
        if not last or not yago or last <= 0 or yago <= 0 or not (300 <= days(ks[-5], ks[-1]) <= 380):
            return False
        if not 0.75 <= last / yago <= 1.33:
            return False
        mid = ks[-4:-1]
        thr = 1.2 * max(last, yago)
        old = [k for k in mid if qr[k] >= thr]
        if not old or any(qr[k] <= 0 for k in mid):
            return False
        new = [last, yago] + [qr[k] for k in mid if k not in old]
        if max(new) / min(new) > 1.35 or (len(old) > 1 and max(qr[k] for k in old) / min(qr[k] for k in old) > 1.35):
            return False
        rq = _restated_quarter(facts, tags, ks[-5])
        if not rq or not rq[0] or rq[0] <= 0 or rq[1] >= 0.85 * rq[0]:
            return False
        log("spin-off basis break: no trailing revenue", ks[-5], rq[0], "->", rq[1])
        return True
    except Exception as e:
        log("spin-off check failed", repr(e)[:80])
        return False


def _derived_mix(qr, facts, tags):
    """A business sold or spun off and shown as discontinued operations, where only the derived fourth quarter mixes
    the bases (23 Dec 2026: Ziff Davis after the Connectivity sale, Certara after selling regulatory writing). The
    latest 10-Q restates the prior-year comparative quarter more than 10% down, while the fourth quarter is derived
    as the 10-K full year (old basis, with the sold business) minus the restated nine months (new basis), so it carries
    the sold business's nine months on top of its own quarter (Ziff Davis 577 against about 290 a quarter; Certara 144
    against about 97) and the four-quarter sum overstates revenue (Ziff Davis 1.42B against 1.19B continuing).
    Pattern: the comparative quarter's latest value is more than 10% below the value first reported for it, and a
    quarter between it and the latest is at least 1.3 times the average of the other four. Then there is no trailing
    figure on one basis yet (it comes with the next 10-K): give none rather than a mixed one."""
    try:
        ks = sorted(k for k, v in qr.items() if v is not None)
        if len(ks) < 5:
            return False
        last, yago = qr[ks[-1]], qr[ks[-5]]
        if not last or not yago or last <= 0 or yago <= 0 or not (300 <= days(ks[-5], ks[-1]) <= 380):
            return False
        rq = _restated_quarter(facts, tags, ks[-5])
        if not rq or not rq[0] or rq[0] <= 0 or rq[1] >= 0.9 * rq[0]:
            return False
        for k in ks[-4:-1]:
            others = [qr[j] for j in ks[-5:] if j != k and qr[j] and qr[j] > 0]
            if qr[k] and len(others) == 4 and qr[k] >= 1.3 * sum(others) / 4:
                log("restated comparative and a bumped quarter between: no trailing revenue", ks[-5], rq[0], "->", rq[1], k, qr[k])
                return True
        return False
    except Exception as e:
        log("derived-mix check failed", repr(e)[:80])
        return False

def build_company(cik, entry, facts):
    series, filed, hist = {}, {}, {}
    meta = {}
    for key, (kind, tags) in CONCEPTS.items():
        series[key], filed[key], hist[key] = annual_series(facts, tags, kind, meta if key in ("revenue", "net_income", "assets", "cfo", "equity") else {})
    # split-adjust per-share series: values taken from filings made before a split get scaled
    splits = split_factors(hist["shares_diluted"]) or split_factors(hist["shares_basic"]) \
        or [(fd, 1 / r) for fd, r in split_factors(hist["eps_diluted"])]
    if splits:
        for key, mult in (("shares_diluted", 1), ("shares_basic", 1), ("shares_out", 1), ("eps_diluted", -1), ("eps_basic", -1)):
            for end in list(series[key]):
                f = 1.0
                for fd, r in splits:
                    if filed[key].get(end, "") < fd:
                        f *= r
                if f != 1.0 and series[key][end] is not None:
                    series[key][end] = series[key][end] * f if mult == 1 else series[key][end] / f
    ends = pick_fy_ends(series)
    if len(ends) < 2 or not (series["revenue"] or series["net_income"]):
        return None

    # A filer that tags revenue in thousands against a USD unit reports a figure a thousand times too
    # large, and nothing downstream notices: Tigo Energy carried $103 billion of revenue on $78 million
    # of assets. No company sells a hundred times its own balance sheet in a year unless it is passing
    # money through (a broker, an exchange), so where dividing the whole series by a thousand brings it
    # back into a possible range, the unit was the error.
    _ra = [(v, nearest(series["assets"], e)) for e, v in series["revenue"].items()]
    _ra = [(v, A) for v, A in _ra if v and A and A > 0]
    if _ra and all(v / A > 100 for v, A in _ra) and all(v / 1000 / A < 12 for v, A in _ra):
        for e in list(series["revenue"]):
            if series["revenue"][e]:
                series["revenue"][e] = series["revenue"][e] / 1000.0
        meta["revenue_scaled"] = True
    elif _ra and any(v / A < 12 for v, A in _ra):
        # 18 Dec 2026: only some years carry the unit error (Tigo Energy 2024-2025 at 54 and 103 billion, earlier
        # years right): scale just those years, when other years of the same company show a normal ratio
        for e, v in list(series["revenue"].items()):
            A = nearest(series["assets"], e)
            if v and A and A > 0 and v / A > 100 and v / 1000 / A < 12:
                series["revenue"][e] = v / 1000.0
                meta["revenue_scaled"] = True

    # Operating cash flow of essentially zero in a year the company earned a solid profit is not a
    # result, it is a fact we failed to read: Centene showed $154M against $8.0B the year before.
    # Where the year stands alone against its own neighbours, "unknown" is the honest figure.
    for _e, _c in list(series["cfo"].items()):
        _rev, _ni = nearest(series["revenue"], _e), nearest(series["net_income"], _e)
        if _c is None or not _rev or _rev < 3e8 or _ni is None:
            continue
        if abs(_c) < 0.005 * _rev and _ni > 0.02 * _rev and any(
                abs(v) > 0.03 * (nearest(series["revenue"], e2) or 0)
                for e2, v in series["cfo"].items() if e2 != _e and v is not None):
            del series["cfo"][_e]
            meta.setdefault("cfo_dropped", []).append(_e)

    has_debt = bool(series["debt_lt"] or series["debt_st"] or series["debt_total"])
    # total revenue: a high-priority tag can hold only a component (fee income of a bank or REIT, Owl Rock's
    # "Revenues"), so take the largest total-revenue tag per year; banks: net interest income + non-interest income
    alts = [annual_series(facts, [tg], "dur", {})[0] for tg in REV_TOTAL]
    nii, nonii = annual_series(facts, [BANK_NII], "dur", {})[0], annual_series(facts, [BANK_NONII], "dur", {})[0]
    bank = {e: v + nearest(nonii, e) for e, v in nii.items() if nearest(nonii, e) is not None}
    _gp, _cg = annual_series(facts, CONCEPTS["gross_profit"][1], "dur", {})[0], annual_series(facts, CONCEPTS["cogs"][1], "dur", {})[0]
    tops = {e: v + nearest(_cg, e, 10) for e, v in _gp.items() if v is not None and nearest(_cg, e, 10) is not None}
    best, restated = revenue_max(alts, tops)
    for e, v in best.items():
        cur = nearest(series["revenue"], e)
        # restated: an older year rewritten in the definition the company files today, so it must overwrite the
        # larger retired figure rather than lose to it
        if cur is None or v > cur * 1.02 or e in restated:
            k = next((x for x in series["revenue"] if abs(days(x, e)) <= 20), e)
            series["revenue"][k] = v
    # banks: revenue = net interest income + non-interest income (gross interest income is not revenue)
    netrev = alts[0]
    for e, v in bank.items():
        k = next((x for x in series["revenue"] if abs(days(x, e)) <= 20), e)
        series["revenue"][k] = max(v, nearest(netrev, e) or 0)
    has_capex = bool(series["capex"])
    pays_div = bool(series["dividends"])
    cust = customer_funds(facts)
    rows = []
    for end in ends:
        g = lambda k: nearest(series[k], end)
        rev, ni, cfo = g("revenue"), g("net_income"), g("cfo")
        if rev is not None and ni is not None and ni > 0 and rev < 0.5 * ni:
            rev = None  # a partial revenue line (e.g. a bank's "sale of goods"), not total revenue
        capex = g("capex")
        fcf = (cfo - abs(capex)) if (cfo is not None and capex is not None) else None
        cfd = funds_change(cust, end)
        if fcf is not None and cfd and cfo and abs(cfd) > 0.05 * abs(cfo):
            fcf -= cfd   # customer money is not the company's cash
        op = g("op_income")
        if op is None and rev is not None and g("costs_expenses") is not None:
            op = rev - g("costs_expenses")
        if op is None and rev is not None and g("pretax_income") is not None and g("cogs") is not None:
            op = g("pretax_income") + (g("interest_exp") or 0)  # EBIT for companies without an operating income line
        tax, pretax = g("tax"), g("pretax_income")
        tax_rate = safe_div(tax, pretax)
        if tax_rate is None or tax_rate < 0 or tax_rate > 0.5:
            tax_rate = 0.21
        nopat = op * (1 - tax_rate) if op is not None else None
        debt_known = g("debt_lt") is not None or g("debt_st") is not None or g("debt_total") is not None
        debt = max((g("debt_lt") or 0) + (g("debt_st") or 0), g("debt_total") or 0)
        # total debt includes operating lease liabilities (as Yahoo / stockanalysis report it)
        lease = g("op_lease") if g("op_lease") is not None else (
            (g("op_lease_nc") or 0) + (g("op_lease_c") or 0) if (g("op_lease_nc") is not None or g("op_lease_c") is not None) else None)
        if lease:
            debt += lease
            debt_known = True
        ie0 = g("interest_exp")
        # assets far above equity (banks, insurers - Deutsche Bank's 20-F tags no borrowings) are not "debt-free": leave debt unknown
        if not debt and not has_debt and g("assets") and (not ie0 or (rev and ie0 <= 0.002 * rev)) \
                and (g("equity") or 0) > 0 and g("assets") <= 4 * g("equity"):
            debt, debt_known = 0.0, True  # the company never reports any borrowings: debt-free
        cash = (g("cash") or 0) + (g("st_investments") or 0)
        equity = g("equity")
        invested = (equity + debt) if equity is not None else None
        if invested is not None and invested <= 0:
            invested = None
        gp = g("gross_profit")
        if gp is None and rev is not None and g("cogs") is not None:
            gp = rev - g("cogs")
        if op is None and gp is not None and g("opex") is not None:
            op = gp - g("opex")
            nopat = op * (1 - tax_rate)
        sh_d = g("shares_diluted") or g("shares_basic")
        eps = g("eps_diluted")
        # some filers tag a loss per share as a positive number (VUZI 2016-18: EPS +1.23 on a $19M loss)
        if eps and ni and abs(ni) > 1e5 and (eps > 0) != (ni > 0):
            eps = -eps
        if not sh_d and ni and eps:
            sh_d = abs(ni / eps)
        if eps is None and ni is not None and sh_d:
            eps = ni / sh_d
        # basic EPS as filed, for the income table's "EPS (basic)" row in years the key-stats feed does not cover.
        # Only for US-dollar domestic filers: 20-F/40-F per-share values need the ADS-ratio and currency work that
        # eps_diluted gets further down. A filed value that disagrees with net income in sign, or sits far from
        # the diluted figure, is dropped rather than shown.
        eps_b = None
        if not ((meta.get("forms") or set()) & {"20-F", "20-F/A", "40-F", "40-F/A"}):
            eps_b = g("eps_basic")
            if eps_b is None and ni is not None and g("shares_basic"):
                eps_b = ni / g("shares_basic")
            if eps_b is not None and ni is not None and abs(ni) > 1e5 and (eps_b > 0) != (ni > 0):
                eps_b = None
            if eps_b is not None and eps is not None and abs(eps) > 0.05 and not (0.8 <= eps_b / eps <= 1.5):
                eps_b = None
        liab = g("liabilities")
        if liab is None and g("liab_eq") is not None:
            eqt = g("equity_total") if g("equity_total") is not None else equity
            if eqt is not None:
                liab = g("liab_eq") - eqt
        ppe = g("ppe")
        A0, L0 = g("assets"), (g("liabilities") or (g("liab_eq") - (g("equity_total") or equity or 0) if g("liab_eq") else None))
        financial = bool(A0 and L0 and L0 / A0 > 0.8)  # banks, insurers, mortgage REITs: balance sheet is mostly liabilities
        # A missing capital spending line means "never tagged", not "spends nothing". Reading it as
        # zero is right for a bank or an asset manager and wrong for anyone who owns plant: it turned
        # operating cash flow straight into "free cash flow" and overstated it by the whole capital
        # budget (a water utility whose plant is tagged as utility plant, a rental fleet, a ride-hailing
        # app). So the balance sheet has to look like a financial's before the line is read as zero.
        asset_light = financial and (ppe is None or (A0 and ppe < 0.01 * A0))
        if capex is None and not has_capex and cfo is not None and asset_light:
            capex, fcf = 0.0, cfo  # no capital spending line at all (banks, insurers, asset managers)
        da = g("da")
        if da is None and g("dep") is not None:
            da = g("dep") + (g("amort") or 0)  # depreciation and intangible amortization reported separately (AMD)
        ebitda = (op + da) if (op is not None and da is not None) else None
        ie = g("interest_exp")
        ca, cl = g("current_assets"), g("current_liabilities")
        # first filing that reported this year (hist keeps every filing; `filed` holds the latest restatement)
        fdate = min([f_[0] for k in ("revenue", "net_income", "assets", "eps_diluted") for f_ in (hist.get(k, {}).get(end) or []) if f_[0]] or [None])
        rows.append({
            "fy_end": end,
            "fy": fy_of(end),
            "filed": fdate,   # date the 10-K / 20-F was filed (when this year's figures became public)
            "revenue": rev, "gross_profit": gp, "op_income": op, "net_income": ni,
            "eps_diluted": eps, "eps_basic": eps_b, "shares_diluted": sh_d, "shares_out": g("shares_out"),
            "cfo": cfo, "capex": None if capex is None else abs(capex), "fcf": fcf,
            "sbc": g("sbc"), "dividends": g("dividends") if pays_div else (0.0 if ni is not None else None), "buybacks": g("buybacks"), "icf": g("icf"), "fincf": g("fincf"), "acq": g("acq"),
            "pretax": g("pretax_income"), "tax": g("tax"), "ppe": g("ppe"), "st_inv": g("st_investments"), "recv": g("recv"), "inventory": g("inventory"),
            "payables": g("payables"), "retained": g("retained"), "debt_issued": g("debt_issued"), "debt_repaid": g("debt_repaid"),
            "rnd": g("rnd"), "da": da, "ebitda": ebitda, "interest_exp": ie,
            "assets": g("assets"), "liabilities": liab, "equity": equity,
            "cash": cash or None, "debt": debt if debt_known else None, "net_debt": (debt - (cash or 0)) if debt_known else None,  # unknown debt is not zero debt (fake "net cash" for AVGO, DIS, banks)
            "goodwill": g("goodwill"), "intangibles": g("intangibles"),
            "current_assets": ca, "current_liabilities": cl,
            # ratios
            "gross_margin": r4(safe_div(gp, rev)),
            "op_margin": r4(safe_div(op, rev)),
            "net_margin": r4(safe_div(ni, rev)),
            "fcf_margin": r4(safe_div(fcf, rev)),
            "ebitda_margin": r4(safe_div(ebitda, rev)),
            "roic": r4(safe_div(nopat, invested)),
            "roe": r4(safe_div(ni, equity)),
            "roa": r4(safe_div(ni, g("assets"))),
            "debt_to_equity": r4(safe_div(debt, equity)),
            "current_ratio": r4(safe_div(ca, cl)),
            "interest_cov": r4(safe_div(op, ie)) if (ie and ie > 0) else None,
            "nd_ebitda": r4(safe_div(debt - cash, ebitda)) if (ebitda and ebitda > 0) else None,
            "fcf_conv": r4(safe_div(fcf, ni)) if (ni and ni > 0) else None,
            "sbc_pct": r4(safe_div(g("sbc"), rev)),
            "payout": r4(safe_div((g("dividends") or 0) + (g("buybacks") or 0), fcf)) if (fcf and fcf > 0) else None,
            "fcf_per_share": r4(safe_div(fcf, sh_d)),
            "revenue_per_share": r4(safe_div(rev, sh_d)),
            "book_value_per_share": r4(safe_div(equity, sh_d)),
            "div_per_share": r4(safe_div(g("dividends"), sh_d)) if pays_div else (0.0 if sh_d else None),
        })
    rows = [r for r in rows if r["revenue"] is not None or r["net_income"] is not None]
    dedup = {}
    for r in rows:
        dedup[r["fy"]] = r  # later fiscal-year end wins
    rows = [dedup[k] for k in sorted(dedup)]
    if len(rows) < 2:
        return None
    # growth rates
    for i, r in enumerate(rows):
        for k in ("revenue", "net_income", "fcf", "eps_diluted", "shares_diluted", "dividends"):
            prev = rows[i - 1][k] if i > 0 else None
            cur = r[k]
            r[k + "_growth"] = r4((cur - prev) / abs(prev)) if (prev not in (None, 0) and cur is not None) else None

    why = {}   # why a growth rate is empty, so every page can say so instead of showing a bare dash

    def cagr(key, n):
        name = {"revenue": "rev", "net_income": "ni", "fcf": "fcf", "eps_diluted": "eps"}[key] + "_cagr_%dy" % n
        if len(rows) <= n:
            why[name] = "short_history"      # fewer annual reports than the period (recent listing or new SEC registrant)
            return None
        a, b = rows[-1 - n][key], rows[-1][key]
        if a is None or b is None:
            why[name] = "not_reported"       # the filings carry no figure for the first or last year
            return None
        if a <= 0 or b <= 0:
            why[name] = "loss_or_negative"   # growth from or to a loss has no meaning
            return None
        return r4((b / a) ** (1 / n) - 1)

    def avg(key, n):
        vals = [r[key] for r in rows[-n:] if r[key] is not None]
        return r4(sum(vals) / len(vals)) if vals else None

    summary = {}
    for n in (1, 3, 5, 10):
        summary[f"rev_cagr_{n}y"] = cagr("revenue", n)
        summary[f"ni_cagr_{n}y"] = cagr("net_income", n)
        summary[f"fcf_cagr_{n}y"] = cagr("fcf", n)
        summary[f"eps_cagr_{n}y"] = cagr("eps_diluted", n)
        summary[f"net_margin_avg_{n}y"] = avg("net_margin", n)
        summary[f"fcf_margin_avg_{n}y"] = avg("fcf_margin", n)
        summary[f"roic_avg_{n}y"] = avg("roic", n)
        summary[f"op_margin_avg_{n}y"] = avg("op_margin", n)
        summary[f"gross_margin_avg_{n}y"] = avg("gross_margin", n)
    for n in (3, 5):
        # share count change per year (negative = buybacks shrink the count)
        a = rows[-1 - n]["shares_diluted"] if len(rows) > n else None
        b = rows[-1]["shares_diluted"]
        summary[f"sh_cagr_{n}y"] = r4((b / a) ** (1 / n) - 1) if (a and b and a > 0 and b > 0) else None
    # margin trend: latest net margin minus the average of the 3 years before it
    prev_nm = [r["net_margin"] for r in rows[-4:-1] if r["net_margin"] is not None]
    summary["nm_trend"] = r4(rows[-1]["net_margin"] - sum(prev_nm) / len(prev_nm)) \
        if (prev_nm and rows[-1]["net_margin"] is not None) else None
    prev_om = [r["op_margin"] for r in rows[-4:-1] if r["op_margin"] is not None]
    summary["om_trend"] = r4(rows[-1]["op_margin"] - sum(prev_om) / len(prev_om)) \
        if (prev_om and rows[-1]["op_margin"] is not None) else None
    summary["profit_years"] = sum(1 for r in rows[-10:] if (r["net_income"] or 0) > 0)
    summary["why"] = why
    summary["fcf_pos_years"] = sum(1 for r in rows[-10:] if (r["fcf"] or 0) > 0)
    summary["div_years"] = sum(1 for r in rows[-10:] if (r["dividends"] or 0) > 0)
    summary["years"] = len(rows)
    last = rows[-1]
    # last 12 quarters of revenue and net income (charts on the stock page); USD filers only
    qrows, ttm_rec, bs, q_sec = [], None, None, None
    # a company that moved from a foreign home-currency filing (20-F/6-K) to US 10-K reporting in USD (Summit
    # Therapeutics: UK plc until 2020) keeps its old GBP facts. When the newest foreign-currency year is 2+ years
    # behind the latest fiscal year, the company is a USD filer today: quarterly, TTM and the foreign flag follow that.
    if meta.get("currency", "USD") != "USD" and meta.get("cur_last") and days(meta["cur_last"], last["fy_end"]) > 700:
        meta["currency"] = "USD"
        meta["forms"] = (meta.get("forms") or set()) - {"20-F", "20-F/A", "40-F", "40-F/A"}
        meta.pop("fx_approx", None)
    if meta.get("currency", "USD") == "USD":
        # latest balance sheet (most recent 10-Q), used for P/B and enterprise value
        eq, e_eq = latest_inst(facts, CONCEPTS["equity"][1], last["fy_end"])
        if e_eq and e_eq > last["fy_end"]:
            near = lambda e: bool(e) and abs(days(e, e_eq)) <= 10
            c, e_c = latest_inst(facts, CONCEPTS["cash"][1], last["fy_end"])
            si, e_si = latest_inst(facts, CONCEPTS["st_investments"][1], last["fy_end"])
            dl, e_dl = latest_inst(facts, CONCEPTS["debt_lt"][1], last["fy_end"])
            ds, e_ds = latest_inst(facts, CONCEPTS["debt_st"][1], last["fy_end"])
            dt_, e_dt = latest_inst(facts, CONCEPTS["debt_total"][1], last["fy_end"])
            ls, e_ls = latest_inst(facts, CONCEPTS["op_lease"][1], last["fy_end"])
            if not near(e_ls):
                lnc, e_lnc = latest_inst(facts, CONCEPTS["op_lease_nc"][1], last["fy_end"])
                lc, e_lc = latest_inst(facts, CONCEPTS["op_lease_c"][1], last["fy_end"])
                ls, e_ls = ((lnc or 0) + ((lc or 0) if near(e_lc) else 0), e_lnc) if near(e_lnc) else (None, None)
            _da = ((dl or 0) + ((ds or 0) if near(e_ds) else 0)) if near(e_dl) else 0   # long-term + current portion
            _db = (dt_ or 0) if near(e_dt) else 0                                         # a tag that is already the total
            bs = {"end": e_eq, "equity": eq,
                  "cash": ((c or 0) if near(e_c) else 0) + ((si or 0) if near(e_si) else 0) or None,
                  "debt": max(_da, _db) if (near(e_dl) or near(e_dt)) else None}
            if not near(e_c):
                bs["cash"] = None
            if entry.get("ticker") in dcf_model.CLIENT_MONEY:
                # the company's own cash only: the combined cash tag includes restricted customer funds
                oc, e_oc = latest_inst(facts, ["us-gaap:Cash", "us-gaap:CashAndCashEquivalentsAtCarryingValue"], last["fy_end"])
                if near(e_oc) and oc:
                    bs["cash"] = oc
            for bk in ("assets", "liabilities", "goodwill", "intangibles", "current_assets", "current_liabilities", "shares_out", "ppe"):
                bv, e_bv = latest_inst(facts, CONCEPTS[bk][1], last["fy_end"])
                bs[bk] = bv if near(e_bv) else None
            if bs.get("liabilities") is None:
                le, e_le = latest_inst(facts, CONCEPTS["liab_eq"][1], last["fy_end"])
                if near(e_le) and le is not None and eq is not None:
                    bs["liabilities"] = le - eq
            # 9 Dec 2026: borrowings can never be larger than total liabilities. Neogen's 10-Q gave $1,554M of
            # "debt" against $1,217M of liabilities (two tags for the same notes added together), which put its
            # enterprise value about $780M too high. Keep the largest candidate that fits; when none fits there is
            # no figure here and the page uses the debt of the last annual balance sheet.
            if bs["debt"] and bs.get("liabilities") and bs["liabilities"] > 0 and bs["debt"] > bs["liabilities"]:
                _fit = [x for x in (_da, _db) if 0 < x <= bs["liabilities"]]
                bs["debt"] = max(_fit) if _fit else None
            if bs["debt"] is not None and near(e_ls) and ls:
                bs["debt"] += ls
        qr = quarterly(facts, CONCEPTS["revenue"][1])
        q_alts = [quarterly(facts, [tg], cand_tags=REV_TOTAL) for tg in REV_TOTAL]
        q_nii, q_non = quarterly(facts, [BANK_NII]), quarterly(facts, [BANK_NONII])
        q_bank = {e: v + q_non[e] for e, v in q_nii.items() if v is not None and q_non.get(e) is not None}
        _qgp, _qcg = quarterly(facts, CONCEPTS["gross_profit"][1]), quarterly(facts, CONCEPTS["cogs"][1])
        q_tops = {e: v + nearest(_qcg, e, 10) for e, v in _qgp.items() if v is not None and nearest(_qcg, e, 10) is not None}
        qbest, q_restated = revenue_max(q_alts, q_tops)
        for e, v in qbest.items():
            k = next((x for x in qr if abs(days(x, e)) <= 10), None)
            if k is None:
                if qr and e >= min(qr):
                    qr[e] = v
            elif qr[k] is None or v > qr[k] * 1.02 or e in q_restated:
                qr[k] = v
        for e, v in q_bank.items():
            k = next((x for x in qr if abs(days(x, e)) <= 10), e)
            qr[k] = max(v, (q_alts[0] or {}).get(e) or 0)
        qr = dict(sorted(qr.items())[-12:])
        _kilo_fix(qr, rows)
        _mixed = _basis_break(qr)
        _spin = (not _mixed) and (_spinoff_break(qr, facts, list(dict.fromkeys(CONCEPTS["revenue"][1] + REV_TOTAL)))
                                  or _derived_mix(qr, facts, list(dict.fromkeys(CONCEPTS["revenue"][1] + REV_TOTAL))))
        qn = quarterly(facts, CONCEPTS["net_income"][1])
        _qs = q_direct(facts, ["us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding",
                               "us-gaap:WeightedAverageNumberOfShareOutstandingBasicAndDiluted"], "shares")
        _qe = q_direct(facts, ["us-gaap:EarningsPerShareDiluted", "us-gaap:EarningsPerShareBasicAndDiluted"], "USD/shares")
        if _qs or _qe:
            q_sec = {k: {"sh": _qs.get(k), "eps": _qe.get(k)} for k in sorted(set(_qs) | set(_qe))[-4:]}
        for k in sorted(set(qr) | set(qn))[-12:]:
            qrows.append([k, qr.get(k), nearest(qn, k, 10) if qn else None])
        # trailing twelve months (what most sites use for P/E, P/S, P/FCF, EV/EBITDA)
        t_rev, e_rev = ttm(qr)
        if _spin:
            t_rev, e_rev = None, None
        if t_rev is None and not (_mixed or _spin):
            t_rev, e_rev = ttm_tags(facts, CONCEPTS["revenue"][1])
        t_ni, e_ni = ttm(qn)
        if t_ni is None:
            t_ni, e_ni = ttm_tags(facts, CONCEPTS["net_income"][1])
        t_cfo, e_cfo = ttm_tags(facts, CONCEPTS["cfo"][1])
        t_cap, e_cap = ttm_tags(facts, CONCEPTS["capex"][1])
        t_op, e_op = ttm_tags(facts, CONCEPTS["op_income"][1])
        if t_op is None:
            # no operating income line (Eli Lilly): EBIT = pre-tax income + interest expense
            t_pt, e_pt = ttm_tags(facts, CONCEPTS["pretax_income"][1])
            t_ie, e_ie = ttm_tags(facts, CONCEPTS["interest_exp"][1])
            if t_pt is not None:
                t_op, e_op = t_pt + (t_ie or 0), e_pt
        t_da, e_da = ttm_tags(facts, CONCEPTS["da"][1])
        if not _spin:
            t_rev, e_rev = newer_ytd((t_rev, e_rev), facts, CONCEPTS["revenue"][1])
        t_ni, e_ni = newer_ytd((t_ni, e_ni), facts, CONCEPTS["net_income"][1])
        t_cfo, e_cfo = newer_ytd((t_cfo, e_cfo), facts, CONCEPTS["cfo"][1])
        t_cap, e_cap = newer_ytd((t_cap, e_cap), facts, CONCEPTS["capex"][1])
        t_op, e_op = newer_ytd((t_op, e_op), facts, CONCEPTS["op_income"][1])
        if _spin:
            t_op, e_op = None, None     # operating income is on the same two bases as revenue
        t_da, e_da = newer_ytd((t_da, e_da), facts, CONCEPTS["da"][1])
        t_div, e_div = newer_ytd(ttm_tags(facts, CONCEPTS["dividends"][1]), facts, CONCEPTS["dividends"][1])
        t_dps, e_dps = None, None
        for tag in ("us-gaap:CommonStockDividendsPerShareDeclared", "us-gaap:CommonStockDividendsPerShareCashPaid"):
            v, e = ttm(quarterly(facts, [tag], unit="USD/shares"))
            if v is not None and e >= (dt.date.today() - dt.timedelta(days=200)).isoformat():
                t_dps, e_dps = v, e
                break
        _dv, _de = ytd_tags(facts, ["us-gaap:CommonStockDividendsPerShareDeclared", "us-gaap:CommonStockDividendsPerShareCashPaid"], "USD/shares")
        if _dv is not None and (e_dps is None or days(e_dps, _de) > 20) and _de >= (dt.date.today() - dt.timedelta(days=200)).isoformat():
            t_dps, e_dps = _dv, _de
        t_eps, e_eps = None, None
        for tag in CONCEPTS["eps_diluted"][1]:
            v, e = ttm(quarterly(facts, [tag], unit="USD/shares"))
            if v is not None:
                t_eps, e_eps = v, e
                break
        t_eps, e_eps = newer_ytd((t_eps, e_eps), facts, CONCEPTS["eps_diluted"][1], "USD/shares")
        end = e_ni or e_rev
        if end and end > last["fy_end"]:
            same = lambda e: e is not None and abs(days(e, end)) <= 10
            ttm_rec = {"end": end,
                       "revenue": t_rev if same(e_rev) else None,
                       "net_income": t_ni if same(e_ni) else None,
                       "cfo": t_cfo if same(e_cfo) else None,
                       "capex": abs(t_cap) if same(e_cap) else (0.0 if (same(e_cfo) and not series["capex"] and last["capex"] == 0) else None),
                       "op_income": t_op if same(e_op) else None,
                       "da": t_da if same(e_da) else None,
                       "dividends": abs(t_div) if same(e_div) else None,
                       "eps": t_eps if same(e_eps) else None,
                       "dps": t_dps}
            if _spin:
                # 23 Dec 2026: Yahoo's trailing sums carry the same two bases (Ziff Davis 1.42B, Certara 0.43B came back
                # through the Yahoo fill), so these lines stay empty instead of being filled from Yahoo
                ttm_rec["mixed"] = ["revenue", "gross_profit", "op_income", "rnd", "ebitda"]
            # every revenue tag's own trailing sum (one tag per window, never mixed per quarter); reconcile_per_share
            # picks the one the independent trailing revenue confirms when the per-quarter max mixed two definitions
            for key, tags in ((("rev_alts", list(dict.fromkeys(CONCEPTS["revenue"][1] + REV_TOTAL))),) if not _spin else ()) + \
                             (("ni_alts", CONCEPTS["net_income"][1]),):
                alts = {}
                for tg in tags:
                    if not tg.startswith("us-gaap:"):
                        continue
                    for how, (av, ae) in (("q", ttm(quarterly(facts, [tg]))), ("ytd", ttm_ytd(facts, tg))):
                        if av is not None and same(ae):
                            alts[tg.split(":")[-1] + "/" + how] = av
                if alts:
                    ttm_rec[key] = alts
            # the reported diluted EPS summed from the latest filings (fiscal year + YTD - prior YTD)
            ev, ee = ttm_ytd(facts, "us-gaap:EarningsPerShareDiluted", "USD/shares")
            if ev is not None and same(ee):
                ttm_rec["eps_rep"] = ev
            # the rest of the income statement / cash flow on a trailing basis (for the TTM column of the 10-year table)
            for tk in ("gross_profit", "cogs", "rnd", "sbc", "buybacks", "interest_exp", "pretax_income", "tax"):
                tv, te = newer_ytd(ttm_tags(facts, CONCEPTS[tk][1]), facts, CONCEPTS[tk][1])
                ttm_rec[tk] = (abs(tv) if tk in ("buybacks",) else tv) if (tv is not None and same(te)) else None
                if _spin and tk in ("gross_profit", "cogs", "rnd", "interest_exp", "pretax_income", "tax"):
                    ttm_rec[tk] = None   # continuing-operations lines: same mixed bases as revenue
            if ttm_rec["gross_profit"] is None and ttm_rec["cogs"] is not None and ttm_rec["revenue"] is not None:
                ttm_rec["gross_profit"] = ttm_rec["revenue"] - ttm_rec["cogs"]
            ttm_rec.pop("cogs", None)
            # diluted shares: latest quarter's weighted average (the quarterly() YTD-differencing is wrong for share
            # counts, which are averages, not flows); sanity-checked against the last annual figure
            sh_q, e_sh = None, ""
            for tag in CONCEPTS["shares_diluted"][1]:
                ns_, nm_ = tag.split(":")
                for f in ((facts.get(ns_, {}).get(nm_) or {}).get("units", {}) or {}).get("shares") or []:
                    if f.get("form") in QFORMS and f.get("start") and 80 <= days(f["start"], f.get("end", "")) <= 130 and f.get("end", "") > e_sh:
                        sh_q, e_sh = f["val"], f["end"]
            ok_sh = sh_q and same(e_sh) and last.get("shares_diluted") and 0.5 < sh_q / last["shares_diluted"] < 2
            ttm_rec["shares_diluted"] = sh_q if ok_sh else None
            ttm_rec["fcf"] = (ttm_rec["cfo"] - ttm_rec["capex"]) if (ttm_rec["cfo"] is not None and ttm_rec["capex"] is not None) else None
            _cfd = funds_change(customer_funds(facts), end)
            if ttm_rec["fcf"] is not None and _cfd and ttm_rec["cfo"] and abs(_cfd) > 0.05 * abs(ttm_rec["cfo"]):
                ttm_rec["fcf"] -= _cfd
            da_t = ttm_rec["da"] if ttm_rec["da"] is not None else last.get("da")  # D&A often only reported yearly
            ttm_rec["ebitda"] = (ttm_rec["op_income"] + da_t) if (ttm_rec["op_income"] is not None and da_t is not None) else None
    return {
        "ticker": entry["ticker"], "name": nice_name(entry["title"]), "cik": cik,
        "currency": "USD", "reported_currency": meta.get("currency", "USD"),
        "foreign": bool((meta.get("forms") or set()) & {"20-F", "20-F/A", "40-F", "40-F/A"}),
        "dr_ratio": dr_ratio(facts),
        "dps_q": _dps_safe(facts),
        "fx_approx": bool(meta.get("fx_approx")), "source": "SEC EDGAR XBRL (companyfacts)",
        "revenue_scaled": bool(meta.get("revenue_scaled")) or None,
        "cfo_dropped": (meta.get("cfo_dropped") or None),
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "latest": {k: last[k] for k in ("fy", "fy_end", "revenue", "net_income", "fcf", "eps_diluted",
                                         "shares_diluted", "shares_out", "cash", "debt", "equity",
                                         "net_margin", "fcf_margin", "roic")},
        "summary": summary,
        "annual": rows,
        "quarterly": qrows,
        "q_sec": q_sec,
        "ttm": ttm_rec,
        "bs": bs,
    }


# ---------------- market data (price, market cap, sector) ----------------
def num(x):
    try:
        return float(str(x).replace("$", "").replace(",", "").replace("%", "").strip())
    except Exception:
        return None


def load_market():
    """Last close, market cap, sector & industry for all US-listed stocks (Nasdaq screener, one request).
    Used to compute valuation ratios and scores; refreshed on every build."""
    out = {}
    url = "https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25000&download=true"
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
            "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9",
            "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"})
        j = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    j = json.loads(r.read())
                break
            except Exception as e:
                log("market data attempt", attempt + 1, e)
                if attempt == 3:
                    raise
                time.sleep(20 * (attempt + 1))
        for row in j["data"]["rows"]:
            t = row["symbol"].strip().replace("/", "-").replace("^", "-P")
            out[t] = {"price": num(row.get("lastsale")), "mcap": num(row.get("marketCap")),
                      "sector": (row.get("sector") or "").strip() or None,
                      "industry": (row.get("industry") or "").strip() or None,
                      "country": (row.get("country") or "").strip() or None,
                      "ipo": (row.get("ipoyear") or "").strip() or None}
        log("market rows:", len(out))
    except Exception as e:
        log("market data failed", e)
    if len(out) < 3000:
        # GitHub runners are refused by Nasdaq; the Cloudflare worker fetches the same screener every few minutes
        try:
            W = "https://rz-events.mreza-hajilou.workers.dev/c/"
            mk = json.loads(fetch(W + "market.json")).get("m") or {}
            qq = json.loads(fetch(W + "quotes.json")).get("q") or {}
            for t, v in mk.items():
                p = (qq.get(t) or [None])[0]
                out.setdefault(t, {"price": p, "mcap": v[0], "sector": v[1], "industry": v[2], "country": v[3], "ipo": v[4]})
            log("market data from the worker:", len(mk))
        except Exception as e:
            log("worker market data unavailable", e)
    # Never publish a build without prices: when Nasdaq refuses (403 on 2026-11-11 wiped every price, market cap
    # and sector), fall back to the last good snapshot. A good fetch refreshes the snapshot.
    cache = os.path.join(OUT, "market_cache.json")
    if len(out) >= 3000:
        try:
            with open(cache, "w") as f:
                json.dump({"as_of": dt.date.today().isoformat(), "m": out}, f, separators=(",", ":"))
        except Exception as e:
            log("market cache not written", e)
    else:
        try:
            c = json.load(open(cache))
            for t, m in (c.get("m") or {}).items():
                out.setdefault(t, m)
            log("market data from cache of", c.get("as_of"), "rows:", len(out))
        except Exception as e:
            log("market cache unavailable", e)
        if len(out) < 3000:
            sys.exit("no market data (Nasdaq refused and no cache): keeping the previous build")
    # The screener's "lastsale" can lag several days. Overlay the near-live prices from the
    # quotes branch (quotes.py, every 15 min in market hours); market cap scales with price.
    try:
        # 22 Dec 2026: the worker's cached copy had stopped at 17 Dec while the quotes branch was current, and the build
        # took the first source with enough rows, so 5,000 stocks showed a 16-17 Dec price. Read both and keep the one
        # whose newest quote is the most recent.
        q, q_best = {}, ""
        for url in ("https://rz-events.mreza-hajilou.workers.dev/c/quotes.json",
                    "https://raw.githubusercontent.com/" + os.environ.get("GITHUB_REPOSITORY", "mrezahajilou-ops/stock-data") + "/quotes/quotes.json"):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "stock-data-build"}), timeout=60) as r:
                    qq = json.loads(r.read()).get("q") or {}
                newest = max((str(v[3]) for v in qq.values() if v and len(v) > 3 and v[3]), default="")
                log("quotes source", url.split("/")[2], "rows:", len(qq), "newest:", newest)
                if len(qq) > 3000 and newest > q_best:
                    q, q_best = qq, newest
            except Exception as e:
                log("quotes source failed", url, e)
        # 2 Jan 2027: the worker's quotes keep the last sale, which can be printed seconds after 16:00 and differ from the
        # official close (FCX 56.25 against 56.30, BRK-B 581.29 against 587.01; 227 tickers on 31 Dec). Quotes from the
        # same New York session as the official closes (branch "closes", written by close_fix.py) take the close.
        try:
            url = "https://raw.githubusercontent.com/" + os.environ.get("GITHUB_REPOSITORY", "mrezahajilou-ops/stock-data") + "/closes/closes.json"
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "stock-data-build"}), timeout=60) as r:
                cj = json.loads(r.read())
            cs = dt.datetime.fromisoformat(cj["stamp"].replace("Z", "+00:00"))
            nc = 0
            for t, c in (cj.get("c") or {}).items():
                v = q.get(t)
                if not v or len(v) < 4 or not c or not c[0]:
                    continue
                try:
                    ts = dt.datetime.fromisoformat(str(v[3]).replace("Z", "+00:00"))
                    if ts.tzinfo is None:
                        ts = ts.replace(tzinfo=dt.timezone.utc)
                except Exception:
                    continue
                if ts <= cs or ts.astimezone(cs.tzinfo).date().isoformat() == cj.get("d"):
                    if abs((v[0] or 0) - c[0]) > 1e-9:
                        nc += 1
                    q[t] = [c[0], round((c[0] / c[1] - 1) * 100, 2) if c[1] else None, c[1], cj["stamp"]]
            log("official closes applied to quotes:", nc, "changed, closes of", cj.get("d"))
        except Exception as e:
            log("official closes unavailable", e)
        n = 0
        for t, v in q.items():
            m, p = out.get(t), (v[0] if v else None)
            if not m or not p or p <= 0:
                continue
            if m.get("price") and m.get("mcap"):
                m["mcap"] = m["mcap"] * p / m["price"]
            m["price"] = p
            # the trading day of that price (New York date), so pages never label a weekend date as the close
            try:
                ts = dt.datetime.fromisoformat(str(v[3]).replace("Z", "+00:00"))
                m["px_date"] = (ts - dt.timedelta(hours=5)).date().isoformat()
            except Exception:
                pass
            n += 1
        log("live quotes applied:", n)
    except Exception as e:
        log("live quotes unavailable", e)
    return out


def clamp(x, a, b):
    return max(a, min(b, x))


PEER = {}   # industry -> {"pe", "pf"} medians (exit multiples of the DCF), filled in finish()


def dcf_fair(rec, mk):
    """Fresh DCF inputs (dcf_model.block) + medium-scenario fair value of the company. Same engine as the DCF page."""
    try:
        e = EST.get(rec["ticker"]) or {}
        ind = (mk or {}).get("industry")
        blk = dcf_model.block(rec, mk, e, FX_LATEST, PEER.get(ind) or PEER.get("sector:" + str((mk or {}).get("sector"))))
    except Exception as ex:
        log("dcf block failed", rec["ticker"], repr(ex))
        return None, None
    if blk:
        rec["dcf"] = blk
    return blk, dcf_model.fair_mcap(blk)


def pts(*checks):
    """Each check is True/False/None. Score = passed checks (0-5); None = not enough data (counts as fail)."""
    return sum(1 for c in checks if c is True)


EST = {}


def load_estimates():
    """Analyst consensus (estimates.py -> branch "estimates")."""
    loc = os.environ.get("EST_FILE")
    if loc and os.path.exists(loc):
        # fast lane: the estimates file it has just refreshed (raw.githubusercontent.com caches for minutes)
        EST.update(json.load(open(loc)).get("est") or {})
        log("analyst estimates (local):", len(EST))
        return
    try:
        url = "https://raw.githubusercontent.com/" + os.environ.get("GITHUB_REPOSITORY", "mrezahajilou-ops/stock-data") + "/estimates/est.json"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "stock-data-build"}), timeout=60) as r:
            EST.update(json.loads(r.read()).get("est") or {})
        log("analyst estimates:", len(EST))
    except Exception as e:
        log("estimates unavailable", e)


def _quarters_left(e):
    """How many quarters of the fiscal year fy0 follow q0, the first quarter analysts estimate (0-3), else None."""
    try:
        m = round(days(e["q0"][:10], e["fy0"][:10]) / 91.3)
    except Exception:
        return None
    return m if 0 <= m <= 3 else None


def _aligned_year(m, a0, a1):
    """The two annual estimates weighted for the four quarters that start at q0: (m + 1) quarters of this fiscal
    year and the rest of the next one. Unlike the quarterly construction (two explicit quarters + half of next
    year) it is right whatever the season, as long as the season repeats; unlike the day-weighted figure it covers
    the same four quarters as the quarterly construction, so a fast grower is not shifted a quarter ahead."""
    if m is None or not (isinstance(a0, (int, float)) and isinstance(a1, (int, float))):
        return None
    wq = (m + 1) / 4
    return wq * a0 + (1 - wq) * a1


def _pair_share(m, qa, qb, y0, y1):
    """The share of a year that the two explicitly estimated quarters make up in the consensus itself, each
    quarter measured against the fiscal year it belongs to (0.5 = two average quarters). When the pair straddles
    the fiscal year end (m = 0: last quarter of this year + first of the next) steady growth cancels out of it."""
    if m is None or any(not isinstance(x, (int, float)) for x in (qa, qb, y0, y1)):
        return None
    if m == 0:
        return (qa / y0 + qb / y1) if (y0 > 0 and y1 > 0) else None
    return ((qa + qb) / y0) if y0 > 0 else None


def _same_quarters(rows, col, e, years):
    """The two quarters analysts estimate explicitly (q0, q1) as reported `years` back, and the two quarters that
    followed them: (pair, rest) from rows of [quarter end, ...] with the value in column col; None unless all four
    quarters are there."""
    q = [x for x in (rows or []) if isinstance(x, (list, tuple)) and len(x) > col and isinstance(x[col], (int, float))]
    if not q or not e.get("q0") or not e.get("q1"):
        return None

    def at(base, back):
        try:
            hit = [x[col] for x in q if abs(days(str(x[0])[:10], base[:10]) - back) <= 20]
        except Exception:
            return None
        return hit[-1] if hit else None
    v = [at(e["q0"], 365 * years), at(e["q1"], 365 * years), at(e["q1"], 365 * years - 91), at(e["q1"], 365 * years - 182)]
    return None if None in v else (v[0] + v[1], v[2] + v[3])


def _rev_season(rec, e, share):
    """Revenue: is the pair ahead the strong (+1) or weak (-1) half of this company's year? Returns (season, lean).
    season: a stable thing - the pair's share of its four quarters is on the same side of one half in both of the
    last two years (by 2 points or more), the two years are within 6 points of each other, the latest pair
    differs the same way from the two quarters before it (growth or decline alone fails that), and the share the
    consensus gives the coming pair (see _pair_share) is on that side too (3 points) and within 8 points of the
    history. One lumpy quarter (a milestone payment, a one-time order) fails these, and a single readable year
    is never enough (one lump can look like a season).
    lean: the weaker reading used only next to other evidence - both years on the same side by a point or more,
    with the same test against growth or decline; or, with a single readable year, that year by 8 points."""
    pairs = [_same_quarters(rec.get("quarterly"), 1, e, 1), _same_quarters(rec.get("quarterly"), 1, e, 2)]
    h = [(p[0] / (p[0] + p[1])) if (p and p[0] > 0 and p[1] > 0) else None for p in pairs]
    season = lean = 0
    if h[0] is not None and h[1] is not None:
        for sgn in (1, -1):
            if sgn * (pairs[0][0] - pairs[1][1]) > 0 and all(sgn * (x - 0.5) >= 0.01 for x in h):
                lean = sgn
                if share is not None and all(sgn * (x - 0.5) >= 0.02 for x in h) and abs(h[0] - h[1]) <= 0.06 \
                        and sgn * (share - 0.5) >= 0.03 and abs(share - (h[0] + h[1]) / 2) <= 0.08:
                    season = sgn
    else:
        one = h[0] if h[0] is not None else h[1]
        if one is not None and abs(one - 0.5) >= 0.08:
            lean = 1 if one > 0.5 else -1
    return season, lean


def _rev_season_year(qv, r0, r1, m, share, side):
    """Revenue: the aligned year figure when a confirmed season makes it the better one than the quarterly
    construction qv (off by 2% or more in the direction the season predicts), else None. Not when the two annual
    estimates are far apart (outside 0.5x-3x: a year carrying a one-time payment)."""
    yq = _aligned_year(m, r0, r1)
    if not side or share is None or not yq or yq <= 0 or r0 <= 0 or not 0.5 <= r1 / r0 <= 3:
        return None
    r = qv / yq
    return yq if ((1.02 < r <= 2.2) if side > 0 else (r < 0.98)) else None


def _next_four(m, qa, qb, y0, y1, normal):
    """The next four quarters from the two quarters analysts estimate explicitly (qa, qb) plus the two that follow
    them, taken as average quarters of the fiscal year they fall in (m = quarters of this fiscal year after qa):
    m = 0 or 1: both fall in the next fiscal year -> half of next year's estimate (avoids one-offs already booked
              in this year's figure);
    m = 2:     one falls in this year, one in the next -> a quarter of each (only when this year's estimate is a
              normal year, see _year_is_normal; otherwise half of next year as above);
    m = 3:     both are the rest of this fiscal year, so the four quarters ARE this fiscal year: its estimate.
    Until 9 Dec 2026 "half of next year" was used at every m, which for a company early in its fiscal year
    (Apple in December: fiscal 2027 just begun) counted half of the year AFTER next and overstated a grower's
    next twelve months by up to half a year of growth."""
    if any(not isinstance(x, (int, float)) for x in (qa, qb, y1)):
        return None
    if isinstance(y0, (int, float)):
        if m == 3:
            return y0
        if m == 2 and normal:
            return qa + qb + (y0 + y1) / 4
    return qa + qb + y1 / 2


def _ni_cycle(rec, e, k=2 / 3):
    """Reported net income: +1 / -1 when the pair ahead was the strong / weak half of the year in BOTH of the last
    two years (rest <= k x pair, or pair <= k x rest) and the latest pair also differs the same way from the two
    quarters before it (plain growth or decline fails that), else 0."""
    p1, p2 = _same_quarters(rec.get("quarterly"), 2, e, 1), _same_quarters(rec.get("quarterly"), 2, e, 2)
    if not p1 or not p2:
        return 0
    if all(p[0] > 0 and p[1] <= k * p[0] for p in (p1, p2)) and p2[1] <= k * p1[0]:
        return 1
    if all(p[1] > 0 and p[0] <= k * p[1] for p in (p1, p2)) and p1[0] <= k * p2[1]:
        return -1
    return 0


def _year_is_normal(e, y0, y1):
    """Is this fiscal year's EPS estimate a normal year to weight with the next one? Not when it is a loss, when
    the two years are far apart (outside 0.5x-3x: a year carrying a large gain or charge), or when a quarter of
    it that is already reported came in far from what analysts expected for it (by more than the estimate itself
    or an average quarter of next year, whichever is larger: an investment gain, a write-down - Alphabet and
    Amazon in 2026). Such a year stays out of the forward figure; the quarterly construction avoids it."""
    if not (isinstance(y0, (int, float)) and isinstance(y1, (int, float))) or y0 <= 0 or not 0.5 <= y1 / y0 <= 3:
        return False
    try:
        for x in (e.get("eh") or []):
            if len(x) > 2 and isinstance(x[1], (int, float)) and isinstance(x[2], (int, float)) \
                    and 0 <= days(str(x[0])[:10], e["fy0"][:10]) < 345 and abs(x[1] - x[2]) > max(abs(x[2]), abs(y1) / 4):
                return False
    except Exception:
        return False
    return True


def _eps_season_year(rec, e, m, qeps, rev):
    """EPS: the aligned year figure when the two quarters analysts estimate explicitly are not average ones
    because of a season, else None (the quarterly construction stays). rev = _rev_season() of the company.
    dev = how far the consensus puts the pair above or below two average quarters of its own fiscal year(s); it
    has to be 3% of a year or more. That gap counts as a season - and not as a one-off, a one-time dip in the
    coming quarter, or estimates following a falling or rising path - when
      A) the company's revenue shows that season, or
      B) the same two quarters showed the same gap a year ago on the analysts' own basis (the earnings history
         that comes with the estimates; same direction, within 40%) AND the reported figures agree: net income
         shows the season in both of the last two years (_ni_cycle), or revenue leans that way in both;
    and never when last year's quarters point the other way, when this year's estimate is not a normal year
    (_year_is_normal), or when the quarterly figure is more than 2.2x the year figure (inconsistent estimates)."""
    e0, e1 = e.get("e0"), e.get("e1")
    yq = _aligned_year(m, e0, e1)
    if not yq or yq <= 0 or not _year_is_normal(e, e0, e1):
        return None
    dev = (e["qe0"] - e0 / 4) + (e["qe1"] - (e1 if m == 0 else e0) / 4)
    if abs(dev) < 0.03 * yq or qeps > 2.2 * yq:
        return None
    side = 1 if dev > 0 else -1
    past = _same_quarters(e.get("eh"), 1, e, 1)
    gap = (past[0] - past[1]) / 2 if past else None
    if gap is not None and gap * dev <= 0:
        return None
    if rev[0] == side:
        return yq
    if gap is not None and abs(dev - gap) <= 0.4 * max(abs(dev), abs(gap)) and (rev[1] == side or _ni_cycle(rec, e) == side):
        return yq
    return None


def _est_fix(rec, e):
    """23 Dec 2026: Yahoo rolls its estimate periods unevenly after a report. Two weeks after Broadcom reported
    fiscal 2026 (year to 1 Nov 2026, adjusted EPS 11.72) its "current year" still carried the end date 31 Oct 2026
    while the EPS figure (19.75, +68.5%) was already fiscal 2027's, and its "current quarter" was still the reported
    quarter to October with the estimate from before the report. The forward figures then counted a reported
    quarter among the next four (forward P/E 16.3 instead of about 18), and the pages labelled fiscal 2027's
    estimate as fiscal 2026's. Synopsys, Ciena and Toll Brothers had rolled EPS but not yet rolled revenue.
    Returns e itself, or a copy with
      - the two estimated quarters left out when q0 is already reported (the analysts' own earnings history has
        its result, or our quarterly figures reach it): the forward figures then use the day-weighted annual
        estimates, the documented fallback;
      - when fy0 is the fiscal year of our latest annual report: EPS counts as rolled when e0 is far from what
        that year came in at on the analysts' basis (its quarters in the earnings history, both the results and
        the consensus just before the last report; outside 0.85-1.15x, 0.75-1.33x from two or three quarters),
        revenue when r0 is more than 5% away from the reported revenue. If either has rolled, fy0 / fy1 move a
        year on; a series that has not rolled moves one slot up (its fy0 figure is the finished year) so that
        both series fit the new dates."""
    if not e:
        return e
    def _d(s):
        try:
            return dt.date.fromisoformat(str(s)[:10])
        except Exception:
            return None
    out = e
    eh = [x for x in (e.get("eh") or []) if isinstance(x, (list, tuple)) and len(x) > 1 and isinstance(x[1], (int, float)) and _d(x[0])]
    q0 = _d(e.get("q0"))
    if q0:
        qd = [_d(r[0]) for r in (rec.get("quarterly") or []) if isinstance(r, (list, tuple)) and r and _d(r[0])]
        if any(abs((_d(x[0]) - q0).days) <= 20 for x in eh) or any(x >= q0 - dt.timedelta(days=20) for x in qd):
            out = dict(out, qe0=None, qe1=None, qr0=None, qr1=None)
    fy0, fy1 = _d(e.get("fy0")), _d(e.get("fy1"))
    an = rec.get("annual") or []
    la = an[-1] if an else {}
    aend = _d(la.get("fy_end"))
    if not (fy0 and aend and abs((aend - fy0).days) <= 20):
        return out
    e0, r0, rv = e.get("e0"), e.get("r0"), la.get("revenue")
    yr = [x for x in eh if fy0 - dt.timedelta(days=350) < _d(x[0]) <= fy0 + dt.timedelta(days=20)]
    e_roll = False
    if isinstance(e0, (int, float)) and e0 > 0:
        if len(yr) >= 4:
            yr = yr[-4:]
            act = sum(x[1] for x in yr)
            pre = act - yr[-1][1] + yr[-1][2] if (len(yr[-1]) > 2 and isinstance(yr[-1][2], (int, float))) else act
            e_roll = act > 0 and pre > 0 and not 0.85 <= e0 / act <= 1.15 and not 0.85 <= e0 / pre <= 1.15
        elif len(yr) >= 2:
            act = sum(x[1] for x in yr) * 4 / len(yr)
            e_roll = act > 0 and not 0.75 <= e0 / act <= 1.33
    r_roll = isinstance(r0, (int, float)) and isinstance(rv, (int, float)) and rv > 0 and not 0.95 <= r0 / rv <= 1.05
    if not (e_roll or r_roll):
        return out
    def _plus1(x):
        try:
            return x.replace(year=x.year + 1)
        except ValueError:
            return x + dt.timedelta(days=365)
    n0 = fy1 if (fy1 and 300 <= (fy1 - fy0).days <= 430) else _plus1(fy0)
    out = dict(out, fy0=n0.isoformat(), fy1=_plus1(n0).isoformat())
    if e_roll and not r_roll:
        out.update(r0=e.get("r1"), r1=None)
    elif r_roll and not e_roll:
        out.update(e0=e.get("e1"), e1=None)
    return out


def forward(rec, mk):
    """Forward multiples on the next twelve months (NTM) of analyst consensus. With quarterly estimates: the next
    four quarters (see below). Without them: the current and next fiscal year estimates weighted by how much of the
    current fiscal year is still ahead (FactSet/stockanalysis style)."""
    e_all = EST.get(rec["ticker"]) or {}
    e = _est_fix(rec, e_all)
    out = {}
    mcap, price = (mk or {}).get("mcap"), (mk or {}).get("price")
    if not e or not mcap or not price:
        return out
    today = dt.date.today()
    try:
        w = (dt.date.fromisoformat(e["fy0"]) - today).days / 365.0 if e.get("fy0") else 0.5
    except Exception:
        w = 0.5
    w = max(0.0, min(1.0, w))

    def ntm(a, b):
        if a is not None and b is not None:
            return w * a + (1 - w) * b
        return b if b is not None else a
    cur = e.get("cur") or "USD"
    fx = 1.0 if cur == "USD" else (FX_LATEST.get(cur) or None)
    eps, revn = ntm(e.get("e0"), e.get("e1")), ntm(e.get("r0"), e.get("r1"))
    # preferred: the next four quarters = the two quarters analysts estimate explicitly + the two that follow them
    # as average quarters of the fiscal year they fall in (_next_four; this keeps one-off gains already booked in
    # the current year's figure out of it).
    # 9 Dec 2026, two corrections to that construction:
    # 1. Season. Two explicit quarters are not two average ones in a seasonal business. With the strong half of
    #    the year ahead the figure overstated a year (NW Natural before the heating season: 5.6 against annual
    #    estimates of 3.1 and 3.3 -> a forward P/E of 9 for a gas utility; Intuit before tax season), with the
    #    weak half ahead it understated it (Airbnb 42.7 instead of 30, Carnival, Pool, CRH). When a season is
    #    confirmed (_eps_season_year, _rev_season) the two annual estimates, weighted for the same four quarters
    #    (_aligned_year), are used instead.
    # 2. Position in the fiscal year. The two follow-on quarters were always taken from NEXT fiscal year, also for
    #    a company early in its year, where they belong to THIS one (Apple in December: 34.0 instead of 37.3).
    # Companies already on the day-weighted figure through the older rule (quarterly figure under half of it;
    # KNF: two loss-making winter quarters ahead) stay on it unchanged.
    m_q = _quarters_left(e)
    sh_r = _pair_share(m_q, e.get("qr0"), e.get("qr1"), e.get("r0"), e.get("r1"))
    rev = _rev_season(rec, e, sh_r)
    if e.get("qe0") is not None and e.get("qe1") is not None and e.get("e1") is not None:
        qeps = _next_four(m_q, e["qe0"], e["qe1"], e.get("e0"), e["e1"], _year_is_normal(e, e.get("e0"), e["e1"]))
        if qeps is not None and (not (eps and eps > 0) or qeps / eps >= 0.5):
            eps = (_eps_season_year(rec, e, m_q, qeps, rev) if m_q in (0, 1, 2) else None) or qeps
    if e.get("qr0") and e.get("qr1") and e.get("r1"):
        r0_ = e.get("r0")
        qrev = _next_four(m_q, e["qr0"], e["qr1"], r0_, e["r1"],
                          bool(isinstance(r0_, (int, float)) and r0_ > 0 and 0.5 <= e["r1"] / r0_ <= 3))
        if qrev is not None:
            revn = (_rev_season_year(qrev, r0_, e["r1"], m_q, sh_r, rev[0]) if m_q in (0, 1, 2) else None) or qrev
    # unit sanity: an estimate labelled USD but given in the home currency (KYIV: hryvnia EPS 66 vs a $11 share)
    # shows a forward P/E near zero. No listed company trades under 1.5x forward earnings -> no forward P/E.
    if cur == "USD" and eps and eps > 0 and price / eps < 1.5:
        eps = None
    if cur == "USD":
        if eps and eps > 0:
            out["fwd_pe"] = price / eps
            out["fwd_eps"] = eps
    else:
        # foreign filers: EPS estimates are per ordinary share in the home currency, the price is per ADS in USD.
        # Yahoo's summaryDetail forward P/E is on a consistent basis (its defaultKeyStatistics one is not).
        ref_ = e.get("ref") or {}
        fpe = ref_.get("fpe") if isinstance(ref_.get("fpe"), (int, float)) else None
        feps = e.get("feps") if isinstance(e.get("feps"), (int, float)) else None
        if fpe and fpe >= 1.5:
            out["fwd_pe"] = fpe
            out["fwd_eps"] = price / fpe
        elif feps and feps > 0 and ref_.get("price") and 0.5 < price / ref_["price"] < 2 and price / feps >= 1.5:
            out["fwd_pe"] = price / feps
            out["fwd_eps"] = feps
    # 24 Dec 2026: the currency label of foreign filers' revenue estimates is not reliable (fin2.js says the same).
    # Yahoo labels Coca-Cola FEMSA's, Vale's, Embraer's, Telecom Argentina's and JinkoSolar's estimates MXN, BRL,
    # ARS and CNY while they are in dollars (KOF: 16.6bn against $15.2bn of trailing revenue), and dividing them by
    # the exchange rate gave a forward P/S of 23 for Coca-Cola FEMSA and 1,220 for Telecom Argentina. Read them as
    # dollars when only that reading lands next to the reported revenue (0.5-2.2x; home-currency reading outside 0.4-3x).
    rfx = fx
    if revn and revn > 0 and fx and fx != 1.0:
        _t, _l = rec.get("ttm") or {}, rec["annual"][-1]
        _rr = _t.get("revenue") if (_t.get("revenue") or 0) > 0 else _l.get("revenue")
        if isinstance(_rr, (int, float)) and _rr > 0 and 0.5 <= revn / _rr <= 2.2 and not 0.4 <= revn / fx / _rr <= 3:
            rfx = 1.0
    if revn and revn > 0 and rfx:
        out["fwd_ps"] = mcap / (revn / rfx)
        out["fwd_rev"] = revn / rfx
        # forward P/FCF: no consensus FCF is published, so analysts' revenue x the company's own FCF margin
        # (latest 12 months, else last fiscal year)
        t, last = rec.get("ttm") or {}, rec["annual"][-1]
        fm = (t["fcf"] / t["revenue"]) if (t.get("fcf") is not None and t.get("revenue")) else last.get("fcf_margin")
        if fm and fm > 0 and rec.get("ticker") not in dcf_model.CLIENT_MONEY:
            out["fwd_pfcf"] = mcap / (revn / rfx * fm)
    if e.get("tgt"):
        # quarter fields as published (the pages check q0 against the last reported quarter themselves); fiscal
        # years and the annual figures as corrected by _est_fix
        src_ = dict(e_all, **{k: e.get(k) for k in ("fy0", "fy1", "e0", "e1", "r0", "r1")})
        rec["analyst"] = {k: src_.get(k) for k in ("tgt", "tlo", "thi", "nt", "rec", "rm", "n", "fy0", "fy1", "e0", "e1", "r0", "r1", "cur",
                                                 "q0", "q1", "qe0", "qe1", "qr0", "qr1", "ge0", "ge1", "gq0", "gq1", "rt", "rev30", "feps")}
        rec["analyst"]["fx"] = fx   # home-currency units per USD (1 for USD)
        # per-ADS scale: Yahoo's forward EPS (USD per listed share) vs the home-currency estimate of the same year
        if cur != "USD" and e.get("feps") and eps:
            rec["analyst"]["ads"] = e["feps"] / eps
        rec["analyst"]["up"] = e["tgt"] / price - 1
        rec["analyst"]["fwd_eps"] = out.get("fwd_eps")
        rec["analyst"]["fwd_rev"] = out.get("fwd_rev")
    return out


# ---------------- Yahoo fundamentals fill-in (foreign filers / SEC XBRL gaps) ----------------
Y_FLOW = {"revenue": "TotalRevenue", "net_income": "NetIncomeCommonStockholders", "cfo": "OperatingCashFlow",
          "capex": "CapitalExpenditure", "fcf": "FreeCashFlow", "dividends": "CashDividendsPaid", "shares_diluted": "DilutedAverageShares",
          "gross_profit": "GrossProfit", "op_income": "OperatingIncome", "rnd": "ResearchAndDevelopment", "ebitda": "EBITDA"}


def _yv(ts, key, fx):
    """Latest [date, value_in_usd] of a Yahoo time-series item, or (None, None)."""
    pts = (ts or {}).get(key) or []
    if not pts:
        return None, None
    d, v, cur = pts[-1]
    if v is None:
        return None, None
    rate = 1.0 if (cur or "USD") == "USD" else fx.get((cur or "").upper())
    if not rate:
        return None, None
    return d, v / rate


def _yrow(ts, prefix, idx, fx):
    """One period (annual index idx, or the trailing item) of the Yahoo series as a {field: usd} dict."""
    out, end = {}, None
    # Yahoo's series do not all have the same length (one item may miss a year), so pick each item's point by the
    # date of the revenue point, never by list position: a position match took the wrong year or none at all, and
    # the hourly builds flipped between the two (Toyota's diluted shares and EPS came and went every hour).
    try:
        target = ((ts or {}).get(prefix + "TotalRevenue") or [])[idx][0]
    except IndexError:
        target = None
    for f, k in Y_FLOW.items():
        pts = (ts or {}).get(prefix + k) or []
        if not pts:
            continue
        if target:
            hit = [p for p in pts if p and p[0] and abs(days(p[0], target)) <= 20]
            if not hit:
                continue
            d, v, cur = hit[-1]
        else:
            try:
                d, v, cur = pts[idx]
            except IndexError:
                continue
        if v is None:
            continue
        rate = 1.0 if (cur or "USD") == "USD" else fx.get((cur or "").upper())
        if not rate:
            continue
        if f == "shares_diluted":
            out[f] = v
        elif f in ("capex", "dividends"):
            out[f] = abs(v) / rate
        else:
            out[f] = v / rate
        end = end or d
    if out.get("fcf") is None and out.get("cfo") is not None and out.get("capex") is not None:
        out["fcf"] = out["cfo"] - out["capex"]
    if out.get("net_income") is not None and out.get("shares_diluted"):
        out["eps_diluted"] = out["net_income"] / out["shares_diluted"]
    return end, out


def _prev_yahoo_shares(t, fy_end):
    """Diluted share count the previous build wrote for this ticker's Yahoo-filled fiscal year ending fy_end, or None."""
    # read the committed file through git: the workflows run a copy of this script from scripts/, and a full build
    # empties data/stocks before writing, so the file on disk is not a reliable "previous build"
    import subprocess
    try:
        prev = json.loads(subprocess.run(["git", "show", "HEAD:data/stocks/%s.json" % t], capture_output=True,
                                         timeout=30, check=True).stdout)
    except Exception:
        return None
    for a in prev.get("annual") or []:
        if a.get("fy_end") == fy_end and a.get("src") == "yahoo" and a.get("shares_diluted"):
            return a["shares_diluted"]
    return _snap_shares(t, fy_end)


_SNAP = {}


def _snap_shares(t, key):
    """Diluted share count saved on 7 Dec 2026 (data/yahoo_shares_snapshot.json) for a Yahoo-filled year (key = fiscal
    year end) or trailing period (key = "ttm:" + period end). Yahoo stopped publishing DilutedAverageShares in Dec 2026;
    without this the latest year's and the trailing EPS of foreign filers went blank. Same period only, never carried."""
    if "m" not in _SNAP:
        _SNAP["m"] = {}
        for base in (os.getcwd(), os.path.dirname(os.path.dirname(os.path.abspath(__file__))), os.path.dirname(os.path.abspath(__file__))):
            f = os.path.join(base, "data", "yahoo_shares_snapshot.json")
            if os.path.exists(f):
                try:
                    _SNAP["m"] = json.load(open(f)).get("shares") or {}
                except Exception:
                    pass
                break
    return (_SNAP["m"].get(t) or {}).get(key)


# 23 Dec 2026: industries where Yahoo's "total debt" or "cash and short-term investments" counts things that are not
# corporate debt or spare cash in our sense (deposits, repo, consolidated funds' notes, floorplan,
# insurers' investment portfolios). Berkshire Hathaway is a conglomerate and is treated like any company.
_YFIX_SKIP_IND = ("bank", "savings", "broker", "investment manager", "finance", "financial", "real estate investment trust",
                  "insur", "auto dealer", "trust")
# Captive-finance groups are not skipped: General Motors and Caterpillar already carry their finance arms' debt (as Yahoo
# and stockanalysis do), and Ford ($2.4B), PACCAR ($0.06B) and CNH ($1.6B) were the odd ones out.
_YFIX_SKIP_T = set()
# payment and payroll companies: Yahoo's cash can include the money they hold for customers
_YFIX_CASH_SKIP = {"XYZ", "INTU", "WU", "PYPL", "ADP", "PAYX", "FI", "GPN", "FIS", "PAYO", "TOST", "AFRM", "COIN", "HOOD",
                   "SOFI", "MQ", "FOUR", "RELY", "MA", "V", "AXP", "EEFT", "PAYS", "PAYC", "PCTY", "WEX", "FLYW", "DLO", "SHOP"}


def bs_from_yahoo(rec, e, mk):
    """Debt or cash far below Yahoo's figure for the same quarter: the filing uses tags the reader does not know.
    Berkshire Hathaway showed $6.3B of debt (Yahoo $130.8B: BNSF, BHE and the insurance group's notes) and $41.7B of
    cash (Yahoo $377B: the Treasury bills are not tagged as short-term investments); LKQ $1.4B of debt (Yahoo $5.1B),
    Textron $0.4B (only its finance group; Yahoo $3.8B), KLA $1.5B of cash (Yahoo $4.7B with marketable securities).
    Use Yahoo's figure when ours is below 75% (debt) / 40% (cash) of it, for the same balance-sheet date (+-10 days)."""
    t = rec.get("ticker") or ""
    ind = ((mk or {}).get("industry") or "").lower()
    sec_ = ((mk or {}).get("sector") or "").lower()
    if t in _YFIX_SKIP_T or (t not in ("BRK-A", "BRK-B") and (any(k in ind for k in _YFIX_SKIP_IND) or sec_ in ("finance", "financials", "financial services"))):
        return
    if rec.get("foreign") or (rec.get("reported_currency") or "USD") != "USD":
        return
    ts = (e or {}).get("ts") or {}
    last = rec["annual"][-1] if rec.get("annual") else {}
    sb = rec.get("bs") or {}
    end = sb.get("end") or last.get("fy_end")
    if not end:
        return
    liab = sb.get("liabilities") or last.get("liabilities")
    assets = sb.get("assets") or last.get("assets")
    # debt: Yahoo's quarterly total debt includes finance leases and lease financing obligations, which the filing tags we
    # read leave out (Caesars' VICI leases, Super Micro's revolver), so a gap of a quarter or more is ours to close
    for key, yk, lim, rat in (("debt", "quarterlyTotalDebt", liab, 0.75),
                              ("cash", "quarterlyCashCashEquivalentsAndShortTermInvestments", assets, 0.4)):
        if key == "cash" and t in _YFIX_CASH_SKIP:
            continue
        dd, yv = _yv(ts, yk, FX_LATEST)
        if not dd or not yv or yv <= 0 or abs(days(end, dd)) > 10 or (lim and yv > lim):
            continue
        cur = sb.get(key) if sb.get(key) is not None else last.get(key)
        if cur is not None and (cur >= rat * yv or yv - cur < 5e7):
            continue
        if not rec.get("bs"):
            rec["bs"] = {"end": end, "src": "annual+yahoo"}
            for k in ("equity", "cash", "debt", "assets", "liabilities"):
                rec["bs"][k] = last.get(k)
            sb = rec["bs"]
        sb[key] = yv
        sb[key + "_src"] = "yahoo"


_YPREV = {}


def _carry_yahoo(rec, ts):
    """24 Dec 2026: Yahoo's fundamentals series comes and goes between fetches, and a fast-lane rebuild can run without
    it. When that happened to Hafnia on 24 Dec, the 2025 fiscal year, the trailing twelve months and the quarterly table
    (all filled from Yahoo) left every page, and the statements tab left ten sites. The parts the previous build had
    filled from Yahoo are kept unchanged for as long as today's fetch has nothing to put in their place and SEC still
    lacks the period. 177 companies have their latest fiscal year from Yahoo (TSMC, Toyota, BHP, Sony). Returns what was kept."""
    kept = []
    try:
        import subprocess
        t = rec.get("ticker")
        last_end = rec["annual"][-1].get("fy_end") or ""
        today = dt.date.today().isoformat()
        has_year = any(d and d > last_end for d, v, cur in (ts.get("annualTotalRevenue") or []))
        has_ttm = bool(ts.get("trailingTotalRevenue") or ts.get("trailingNetIncomeCommonStockholders"))
        has_q = bool(ts.get("quarterlyTotalRevenue"))
        if not t or (has_year and has_ttm and has_q):
            return kept
        if "set" not in _YPREV:   # tickers whose previous record holds anything from Yahoo (one git call per build)
            try:
                out = subprocess.run(["git", "grep", "-l", '"yahoo"', "HEAD", "--", "data/stocks"], capture_output=True, timeout=120).stdout.decode()
                _YPREV["set"] = {x.rsplit("/", 1)[-1][:-5] for x in out.split() if x.endswith(".json")} or None
            except Exception:
                _YPREV["set"] = None
        if _YPREV["set"] is not None and t not in _YPREV["set"]:
            return kept
        try:
            prev = json.loads(subprocess.run(["git", "show", "HEAD:data/stocks/%s.json" % t], capture_output=True, timeout=30, check=True).stdout)
        except Exception:
            return kept   # new ticker, or no git here: nothing to carry
        if not has_year:
            for a in prev.get("annual") or []:
                if a.get("src") == "yahoo" and last_end < (a.get("fy_end") or "") <= today:
                    row = {k: None for k in rec["annual"][-1]}
                    row.update(a)
                    rec["annual"].append(row)
                    kept.append("fy%s" % a.get("fy"))
            if kept:
                rec["latest"] = {k: rec["annual"][-1].get(k) for k in rec["latest"]}
                rec["fx_approx"] = True
        pt = prev.get("ttm") or {}
        if (not has_ttm and not rec.get("ttm") and pt.get("src") == "yahoo" and pt.get("end") and pt["end"] <= today
                and days(rec["annual"][-1]["fy_end"], pt["end"]) >= 45):
            rec["ttm"] = pt
            kept.append("ttm")
        if not has_q and not rec.get("quarterly") and prev.get("quarterly_src") == "yahoo" and prev.get("quarterly"):
            rec["quarterly"] = prev["quarterly"]
            rec["quarterly_src"] = "yahoo"
            kept.append("quarterly")
        if kept:
            rec["yahoo_kept"] = kept
    except Exception as ex:
        print("carry_yahoo:", rec.get("ticker"), ex)
    return kept


def fill_from_yahoo(rec, e):
    """Foreign filers (20-F/40-F) have no quarterly XBRL at SEC, and SEC's feed sometimes lags a whole 10-K.
    Then the 10-year table and charts would stop a year early. Fill: (1) a trailing-12-month row and (2) missing fiscal
    years from Yahoo's fundamentals time series (same figures the DCF already uses), converted to USD, marked src=yahoo."""
    ts = (e or {}).get("ts") or {}
    if not rec.get("annual"):
        return
    _carry_yahoo(rec, ts)   # parts the previous build filled from Yahoo stay while today's fetch has nothing for them
    if not ts:
        return
    last = rec["annual"][-1]
    rev0 = last.get("revenue") or 0
    today = dt.date.today().isoformat()
    # Dec 2026: Yahoo's TotalRevenue series is gone and OperatingRevenue stands in for it (estimates.py). For some
    # companies that is a different line (AB InBev: gross of excise taxes, +39%; AerCap: leasing revenue only, -13%).
    # Check it against Yahoo's own trailing revenue from the quote summary (same provider, same currency, no FX):
    # more than 2% apart -> Yahoo's revenue is not used at all (no added year, no Yahoo TTM, no quarterly table).
    _tr = (ts.get("annualTotalRevenue") and ts.get("trailingTotalRevenue")) or []
    _ref = ((e or {}).get("ref") or {}).get("rev")
    if _tr and isinstance(_ref, (int, float)) and _ref > 0 and _tr[-1][1]:
        c = _tr[-1][1] / _ref
        if not 0.98 < c < 1.02:
            rec["yahoo_rev_mismatch"] = round(c, 3)
    rev_ok = "yahoo_rev_mismatch" not in rec
    # (2) missing fiscal years
    ann = ts.get("annualTotalRevenue") or []
    added = 0
    for i, (d, v, cur) in enumerate(ann):
        if not d or d <= last["fy_end"] or d > today or days(last["fy_end"], d) < 300:
            continue
        end, row = _yrow(ts, "annual", i, FX_LATEST)
        if not rev_ok:
            # the stand-in revenue line is a different figure: keep the year (profit, cash flow, EPS) without revenue
            row["revenue"] = None
            if row.get("net_income") is None:
                continue
        elif not row.get("revenue") or row["revenue"] <= 0 or (rev0 and not 0.3 < row["revenue"] / rev0 < 5.0):
            continue
        new = {k: None for k in last}
        new.update({"fy_end": d, "fy": int(d[:4]), "filed": None, "src": "yahoo"})
        for k in ("assets", "liabilities", "equity", "cash", "debt", "net_debt", "goodwill", "intangibles", "current_assets", "current_liabilities"):
            new[k] = last.get(k)   # balance sheet carried forward; the latest one is in rec["bs"]
        new.update(row)
        if not new.get("shares_diluted"):
            # Yahoo's share-count series comes and goes between fetches; keep the count the last build had for this
            # same fiscal year instead of blanking EPS and per-share values every other hour.
            sh0 = _prev_yahoo_shares(rec.get("ticker"), d)
            if sh0:
                new["shares_diluted"] = sh0
                if new.get("net_income") is not None:
                    new["eps_diluted"] = new["net_income"] / sh0
        r = new["revenue"]
        new["net_margin"] = safe_div(new.get("net_income"), r)
        new["fcf_margin"] = safe_div(new.get("fcf"), r)
        new["revenue_growth"] = (r / last["revenue"] - 1) if (r and last.get("revenue")) else None
        new["net_income_growth"] = (new["net_income"] / last["net_income"] - 1) if (new.get("net_income") and last.get("net_income") and last["net_income"] > 0) else None
        new["payout"] = safe_div(new.get("dividends"), new.get("net_income")) if (new.get("net_income") or 0) > 0 else None
        new["eps_diluted_growth"] = (new["eps_diluted"] / last["eps_diluted"] - 1) if (new.get("eps_diluted") and last.get("eps_diluted") and last["eps_diluted"] > 0) else None
        new["fcf_growth"] = (new["fcf"] / last["fcf"] - 1) if (new.get("fcf") and last.get("fcf") and last["fcf"] > 0) else None
        new["dividends_growth"] = (new["dividends"] / last["dividends"] - 1) if (new.get("dividends") and last.get("dividends")) else None
        new["div_per_share"] = safe_div(new.get("dividends"), new.get("shares_diluted"))
        new["fcf_per_share"] = safe_div(new.get("fcf"), new.get("shares_diluted"))
        new["revenue_per_share"] = safe_div(r, new.get("shares_diluted"))
        rec["annual"].append(new)
        last = new; rev0 = r or rev0; added += 1
    if added:
        rec["latest"] = {k: last.get(k) for k in rec["latest"]}
        rec["fx_approx"] = True
    # (1) trailing twelve months: create it when SEC has none, replace it when Yahoo has a newer quarter (a 10-Q missing
    #     from the XBRL feed), and fill single missing fields when both cover the same period
    end, row = _yrow(ts, "trailing", -1, FX_LATEST)
    t = rec.get("ttm")
    if not rev_ok and row.get("net_income") is not None:
        row["revenue"] = None   # stand-in revenue disagrees: trailing profit, cash flow and EPS only
        # 10 Dec 2026: the quote summary's trailing revenue is the old TotalRevenue figure (Novartis $57.36bn, the number
        # the page had until 7 Dec). Use it as the trailing revenue when it covers the same twelve months as this row,
        # which is checked through net income: the summary's trailing net income must equal the series' within 1%.
        # (Banks that have just reported a newer quarter in the summary, or summaries in another currency, fail the
        # check and keep the trailing revenue blank.)
        _eref = (e or {}).get("ref") or {}
        _nis = ts.get("trailingNetIncomeCommonStockholders") or []
        _ni_raw = _nis[-1][1] if _nis and _nis[-1] else None
        _cur = ((_tr[-1][2] if _tr and _tr[-1] else None) or "USD").upper()
        _rate = 1.0 if _cur == "USD" else FX_LATEST.get(_cur)
        _rni = _eref.get("ni")
        if (_rate and isinstance(_ref, (int, float)) and _ref > 0 and isinstance(_rni, (int, float)) and _ni_raw
                and abs(_rni / _ni_raw - 1) < 0.01):
            row["revenue"] = _ref / _rate
            rec["ttm_rev_from_summary"] = True
    if end and end <= today and ((row.get("revenue") and row["revenue"] > 0) or (not rev_ok and row.get("net_income") is not None)):
        yt = {"end": end, "revenue": row.get("revenue"), "net_income": row.get("net_income"), "cfo": row.get("cfo"),
              "capex": row.get("capex"), "op_income": row.get("op_income"), "da": None, "dividends": row.get("dividends"),
              "eps": row.get("eps_diluted"), "dps": safe_div(row.get("dividends"), row.get("shares_diluted")),
              "gross_profit": row.get("gross_profit"), "rnd": row.get("rnd"), "sbc": None, "buybacks": None, "interest_exp": None,
              "pretax_income": None, "tax": None, "shares_diluted": row.get("shares_diluted"), "fcf": row.get("fcf"),
              "ebitda": row.get("ebitda"), "src": "yahoo"}
        if not yt.get("shares_diluted"):
            _sh = _snap_shares(rec.get("ticker"), "ttm:" + end)
            if _sh:
                yt["shares_diluted"] = _sh
                if yt.get("net_income") is not None:
                    yt["eps"] = yt["net_income"] / _sh
        for _k in ("gross_profit", "op_income"):   # a margin outside -100%..100% (gross) / -300%..100% (operating) is a feed error
            _m = safe_div(yt.get(_k), yt["revenue"])
            if _m is not None and not (-1.0 if _k == "gross_profit" else -3.0) <= _m <= 1.0:
                yt[_k] = None
        base_rev = (t or {}).get("revenue") or rev0
        plausible = (not base_rev) or row["revenue"] is None or 0.3 < row["revenue"] / base_rev < 5.0
        if not t:
            if days(last["fy_end"], end) >= 45 and plausible:
                rec["ttm"] = yt
        elif t.get("end") and days(t["end"], end) >= 45 and plausible:
            rec["ttm"] = yt          # newer quarter than the SEC feed has
        elif t.get("end") and abs(days(t["end"], end)) <= 10:
            for k in ("revenue", "net_income", "cfo", "capex", "fcf", "dividends", "shares_diluted", "eps", "gross_profit", "op_income", "rnd", "ebitda"):
                if k == "dividends" and last.get("dividends") == 0:
                    continue   # Yahoo's dividends-paid line also counts payouts to minority partners (Intel: Mobileye/fab JVs) - not a dividend to shareholders
                if k in (t.get("mixed") or ()):
                    continue   # left empty on purpose: a sold business makes the trailing sum mix two bases (_spinoff_break/_derived_mix)
                if t.get(k) is None and yt.get(k) is not None and (k != "revenue" or not rev0 or 0.3 < yt[k] / rev0 < 5.0):
                    # 23 Dec 2026: EBITDA is operating income plus depreciation, so it cannot be below the operating income
                    # of the same twelve months (Carvana: Yahoo's trailing EBITDA $460M against $2.4B operating income).
                    if k == "ebitda" and (t.get("op_income") or 0) > 0 and yt[k] < t["op_income"]:
                        continue
                    t[k] = yt[k]
                    t.setdefault("filled", []).append(k)
            if t.get("fcf") is None and t.get("cfo") is not None and t.get("capex") is not None:
                t["fcf"] = t["cfo"] - t["capex"]
    # quarterly table (revenue, net income) when SEC has no quarterly XBRL (foreign 20-F filers report quarters only as 6-K press releases)
    if rev_ok and not rec.get("quarterly"):
        qr = {d: (v, cur) for d, v, cur in (ts.get("quarterlyTotalRevenue") or []) if d and v}
        qn = {d: (v, cur) for d, v, cur in (ts.get("quarterlyNetIncomeCommonStockholders") or []) if d and v is not None}
        rows = []
        for d in sorted(qr):
            if d > today:
                continue
            v, cur = qr[d]
            rate = 1.0 if (cur or "USD") == "USD" else FX_LATEST.get((cur or "").upper())
            if not rate or (rev0 and not 0.05 < v / rate / rev0 < 2.0):
                continue
            n = qn.get(d)
            rows.append([d, v / rate, (n[0] / rate) if n else None])
        if rows:
            rec["quarterly"] = rows[-8:]
            rec["quarterly_src"] = "yahoo"
    # 11 Dec 2026: when the stand-in revenue disagrees (no quarterly table), keep the quarterly net income on its own key
    # so the financials widget can still compare the latest quarter's profit with the same quarter a year earlier.
    # Separate key on purpose: rec["quarterly"] consumers expect a revenue in every row.
    rec.pop("quarterly_ni", None)
    if not rev_ok and not rec.get("quarterly"):
        qn_rows = []
        for d, v, cur in (ts.get("quarterlyNetIncomeCommonStockholders") or []):
            if not d or v is None or d > today:
                continue
            rate = 1.0 if (cur or "USD").upper() == "USD" else FX_LATEST.get((cur or "").upper())
            if rate:
                qn_rows.append([d, v / rate])
        if qn_rows:
            rec["quarterly_ni"] = sorted(qn_rows)[-8:]
    # EBITDA: Yahoo's trailing figure when the filings give none (IFRS filers without an operating-income tag, D&A only yearly)
    t = rec.get("ttm")
    ref = (e or {}).get("ref") or {}
    if t and t.get("ebitda") is None and isinstance(ref.get("ebitda"), (int, float)) and ref["ebitda"]:
        cur = (e or {}).get("cur") or "USD"
        rate = 1.0 if cur == "USD" else FX_LATEST.get(cur)
        if rate and t.get("revenue") and -0.5 < ref["ebitda"] / rate / t["revenue"] < 1.0 \
                and not ((t.get("op_income") or 0) > 0 and ref["ebitda"] / rate < t["op_income"]):
            t["ebitda"] = ref["ebitda"] / rate
            t.setdefault("filled", []).append("ebitda")
    # latest balance sheet
    sb = rec.get("bs") or {}
    # 23 Dec 2026: an incomplete debt tag in the newest 10-Q. American Assets Trust showed $92M of debt against $1.72B a
    # quarter earlier (Yahoo: $1.71B), Oracle $52B against $160B, Equity LifeStyle $138M against $3.37B, so pages said
    # "more cash than debt", enterprise values and fair values were far off. Debt cannot halve while total liabilities
    # and equity stay where they were; then take Yahoo's total debt for the same quarter, or else the last annual one. Real paydowns (Rocket Lab's converted notes) lower liabilities or raise equity.
    if sb and sb.get("src") != "yahoo" and sb.get("debt") is not None:
        _ld, _ll, _bl = last.get("debt"), last.get("liabilities"), sb.get("liabilities")
        _bd, _be, _le = sb["debt"], sb.get("equity"), last.get("equity")
        if _ld and _ll and _bl and 0 < _ld <= _ll and _bd < 0.5 * _ld and (_bl - _bd) > 1.5 * (_ll - _ld) + 0.1 * _ll \
                and (_ld - _bd) - max(0, _ll - _bl) - max(0, (_be or 0) - (_le or 0)) > 0.4 * _ld:
            _dd, _yd = _yv(ts, "quarterlyTotalDebt", FX_LATEST)
            if _dd and _yd and sb.get("end") and abs(days(sb["end"], _dd)) <= 10 and _yd <= _bl:
                sb["debt"], sb["debt_src"] = _yd, "yahoo"
            else:
                # the last annual figure, written here so that every reader (EV, DCF, the page texts) uses the same one
                sb["debt"], sb["debt_src"] = _ld, "annual"
    if sb and sb.get("src") != "yahoo":
        # SEC balance sheet with gaps: REITs and other co-registrants (UE, HIW) tag debt with entity-specific
        # concepts and sometimes stop tagging plain StockholdersEquity, leaving debt=None and a quarters-old
        # balance sheet. Fill the debt from Yahoo when it is as recent, and switch to Yahoo's balance sheet when
        # the SEC one is more than a quarter behind the latest reported quarter.
        dd, debt = _yv(ts, "quarterlyTotalDebt", FX_LATEST)
        tend = (rec.get("ttm") or {}).get("end") or ""
        if dd and debt is not None and sb.get("end") and days(sb["end"], dd) > 45 and dd >= tend[:10]:
            dc, cash = _yv(ts, "quarterlyCashCashEquivalentsAndShortTermInvestments", FX_LATEST)
            de, eq = _yv(ts, "quarterlyStockholdersEquity", FX_LATEST)
            if de == dd and eq:
                nb = {"end": dd, "cash": cash if dc == dd else None, "debt": debt, "equity": eq, "src": "yahoo"}
                da_, assets = _yv(ts, "quarterlyTotalAssets", FX_LATEST)
                if da_ == dd and assets:
                    nb["assets"] = assets
                    if eq:
                        nb["liabilities"] = assets - eq
                for k in ("shares_out", "goodwill", "intangibles", "ppe"):
                    if sb.get(k) is not None:
                        nb[k] = sb[k]
                rec["bs"] = nb
    if not rec.get("bs"):
        dc, cash = _yv(ts, "quarterlyCashCashEquivalentsAndShortTermInvestments", FX_LATEST)
        dd, debt = _yv(ts, "quarterlyTotalDebt", FX_LATEST)
        de, eq = _yv(ts, "quarterlyStockholdersEquity", FX_LATEST)
        d0 = max([x for x in (dc, dd, de) if x] or [None])
        if d0 and d0 > last["fy_end"]:
            # partnerships (NMM) report partners' capital, and Yahoo gives stockholders' equity as exactly 0
            rec["bs"] = {"end": d0, "cash": cash, "debt": debt, "equity": eq or None, "src": "yahoo"}
            da_, assets = _yv(ts, "quarterlyTotalAssets", FX_LATEST)
            if da_ == d0 and assets:
                rec["bs"]["assets"] = assets


# spin-offs completed after the newest filed quarter, parent keeps the ticker: ticker -> distribution date. The
# multiples stay empty while the trailing figures end before that date (see score()).
SPIN_AFTER = {"CTVA": "2026-10-01", "IP": "2026-12-07"}

# confirmed stock splits not yet in the filings, from the company's own announcement: ticker -> ratio
try:
    SPLIT_FIX = json.load(open(os.path.join(OUT, "split_fix.json")))
except Exception:
    SPLIT_FIX = {}
SPLIT_RATIOS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100]
PER_SHARE_DIV = ("eps_diluted", "fcf_per_share", "revenue_per_share", "book_value_per_share", "div_per_share")
SHARE_MUL = ("shares_diluted", "shares_basic", "shares_out")


def _split_factor(r):
    """r = market-implied shares / reported shares. A clean split ratio (or its inverse) -> that factor, else None."""
    if not r or r <= 0:
        return None
    for F in SPLIT_RATIOS:
        if abs(r / F - 1) < 0.06:
            return float(F)
        if abs(r * F - 1) < 0.06:
            return 1.0 / F
    return None


_TF = None


def _ttm_fix():
    """Reviewed per-ticker TTM corrections, applied only while the TTM still ends on the reviewed date."""
    global _TF
    if _TF is None:
        _TF = {}
        for p in ("ttm_fix.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ttm_fix.json")):
            try:
                _TF = json.load(open(p))   # the workflows copy build.py into scripts/: read from the repo root first
                break
            except Exception:
                pass
    return _TF


def reconcile_per_share(rec, mk, ref):
    """Per-share figures must agree with the market. SEC companyfacts lag stock splits (a 4:1 split after the last
    10-Q leaves share counts 4x too low and EPS 4x too high until the next filing), and quarterly EPS derived from
    year-to-date values breaks when the split falls inside the year. Two checks, both anchored on
    market cap / price (independent of the filings):
      1) reported share count off by a clean split ratio -> scale every per-share series by it;
      2) trailing EPS != trailing net income / shares -> use net income / shares (Yahoo's trailing EPS when it agrees)."""
    # dividends paid are a positive amount; some filers tag the cash outflow with a minus sign (Crown Castle, GSK,
    # Petrobras), which showed as a negative dividend per share and failed the "pays a dividend" checks
    for row in rec["annual"] + [rec.get("ttm") or {}, rec.get("latest") or {}]:
        for k in ("dividends", "div_per_share", "dps"):
            if isinstance(row.get(k), (int, float)) and row[k] < 0:
                row[k] = -row[k]
    # trailing revenue: when our figure is not the independent trailing revenue but one single SEC tag's trailing sum
    # is (within 1%), use that tag - the per-quarter maximum can mix "total revenues" with "contract revenue"
    # (Devon, Vistra) or keep a spun-off business in the old annual base (S&P Global, Honeywell)
    # Same for trailing net income: restated prior-year comparatives (CrowdStrike) are only in the latest filing.
    tt = rec.get("ttm") or {}
    eps_rep = tt.pop("eps_rep", None)
    for key, akey, rkey, tol in (("revenue", "rev_alts", "rev", 0.01), ("net_income", "ni_alts", "ni", 0.015)):
        alts = tt.pop(akey, None)
        yv = (ref or {}).get(rkey)
        cur = tt.get(key)
        if not alts or cur is None or not isinstance(yv, (int, float)) or not yv or tt.get("src") or tt.get("rolled_from"):
            continue
        if abs(cur - yv) / max(abs(yv), abs(cur)) <= tol:
            continue
        best = min(alts.values(), key=lambda v: abs(v - yv))
        if abs(best - yv) / max(abs(yv), abs(best), 1) <= tol / 2:
            tt[key] = best
            tt[key[:3] + "_src"] = "sec-tag"
    price, mcap = (mk or {}).get("price"), (mk or {}).get("mcap")
    if not price or not mcap:
        return
    implied = mcap / price
    t, last, bs = rec.get("ttm") or {}, rec["annual"][-1], rec.get("bs") or {}
    # the split test must look at a *filing-sourced* share count (Yahoo-filled counts are already post-split)
    t_filled = set(t.get("filled") or []) | ({"shares_diluted", "eps", "dps"} if t.get("src") == "yahoo" else set())
    sh_sec = (t.get("shares_diluted") if "shares_diluted" not in t_filled else None) or last.get("shares_diluted")
    sh_now = sh_sec or bs.get("shares_out")
    F = _split_factor(implied / sh_now) if sh_now else None
    if F and F != 1.0:
        # Up-C / partnership structures (Blackstone, Interactive Brokers) also show implied / reported = 2..4 without any
        # split: the market cap counts all units, EPS counts class A only. Demand a second witness - the independent
        # share count or the independent trailing EPS must move by the same factor.
        ysh, yeps = ref.get("sh"), ref.get("teps")
        e_now = (t.get("eps") if "eps" not in t_filled else None) or last.get("eps_diluted")
        w1 = isinstance(ysh, (int, float)) and ysh and 0.8 < (ysh / sh_now) / F < 1.25
        w2 = isinstance(yeps, (int, float)) and yeps and e_now and 0.8 < (e_now / yeps) / F < 1.25
        if not (w1 or w2):
            F = None
    if F and F > 1.0:
        # 16 Dec 2026: a split leaves the balance sheet as it was; a stock-for-stock merger or a large share sale does
        # not. Vivmark (Equity Residential + AvalonBay, Aug 2026) and SM Energy (+ Civitas) doubled their share counts,
        # and the test above read that as a 2:1 split and halved every past EPS. When assets and equity both grew by
        # half or more since the last annual report, the new shares are real new shares: keep the reported history.
        la, le, ba, be = last.get("assets"), last.get("equity"), bs.get("assets"), bs.get("equity")
        if la and ba and la > 0 and ba / la > 1.5 and (not (le and be and le > 0) or be / le > 1.5):
            F = None
    if F and F != 1.0:
        for row in rec["annual"] + [t, rec.get("latest") or {}]:
            skip = t_filled if row is t else set()
            for k in SHARE_MUL:
                if row.get(k) and k not in skip:
                    row[k] = row[k] * F
            for k in PER_SHARE_DIV + (("eps", "dps") if row is t else ()):
                if row.get(k) is not None and k not in skip:
                    row[k] = row[k] / F
        if bs.get("shares_out"):
            bs["shares_out"] = bs["shares_out"] * F
        rec["split_adj"] = F
        sh_now = sh_now * F
    # a trailing share count the market does not confirm is dropped (the page falls back to market cap / price)
    if t.get("shares_diluted") and not 0.75 < implied / t["shares_diluted"] < 1.33:
        t["shares_diluted"] = None
    # 2) trailing EPS vs net income / shares
    ni = t.get("net_income")
    sh = t.get("shares_diluted") or sh_now
    if ni and sh and 0.75 < implied / sh < 1.33:
        e2 = ni / sh
        ours = t.get("eps")
        yeps = ref.get("teps") if isinstance(ref.get("teps"), (int, float)) else None

        def agree(a, b, tol):
            if a is None or b is None:
                return False
            if abs(a - b) <= 0.02:
                return True
            return (a > 0) == (b > 0) and abs(a / b - 1) <= tol if b else False
        # 11 Dec 2026: Yahoo's trailing EPS can still be the previous four quarters (BP: $2.06 = the year to June
        # against $3.42 for the year to September, a P/E of 21 instead of 13). It is not a witness then.
        # 12 Dec 2026: tested first - when our own TTM block came from Yahoo, "ours" IS that stale figure and the
        # agreement test below let it through (BP stayed at 2.17).
        _stale = False
        _qn = [x for x in ((((EST.get(rec.get("ticker")) or {}).get("ts") or {}).get("quarterlyNetIncomeCommonStockholders")) or [])
               if x and x[0] and x[1] is not None]
        if yeps and len(_qn) >= 5 and all((x[2] or "USD").upper() == "USD" for x in _qn[-5:]) and _qn[-1][0] == t.get("end"):
            _prev = sum(x[1] for x in _qn[-5:-1]) / sh
            _stale = agree(_prev, yeps, 0.05) and not agree(e2, yeps, 0.05)
            # 30 Dec 2026: not stale when the SEC-filed diluted EPS of the same window confirms it. The previous four
            # quarters can land close to the current figure by chance (HUT -4.47 vs -4.60, RIVN, APG, PAYC), and NI /
            # shares on the latest share count then replaced the printed EPS (HUT -3.87 instead of -4.66)
            if _stale and eps_rep is not None and agree(eps_rep, yeps, 0.02):
                _stale = False
        if _stale:
            rec["_yeps_stale"] = True   # read (and removed) by score(): the same stale EPS must not set the P/E either
            yeps = None
            if ours is not None and not agree(ours, e2, 0.05):
                ours = None
        # the sum of the four reported quarterly EPS is authoritative (it is what the company printed); it is replaced
        # only when it is not confirmed: Yahoo's trailing EPS agrees with NI / shares instead (a split inside the window
        # mixes share bases - Amphenol), or it is missing / far from NI / shares without an independent witness
        if t.get("rolled_from") and ours and agree(ours, e2, 0.05):
            pass   # TTM was just rolled forward with a fresh quarter; the filed EPS sum and Yahoo both still end a quarter earlier
        elif eps_rep is not None and yeps is not None and not agree(ours, yeps, 0.02) and (
                agree(eps_rep, yeps, 0.02) or
                # 30 Dec 2026: Yahoo's trailing EPS for Devon alternates between 4.27 and 4.37 from one hour to the next;
                # at 4.37 the printed 4.26 lost to our 4.00 and the P/E flipped between 10.4 and 11.0 every hour. A witness
                # within 4% of the printed EPS that is at least twice as close to it as to ours still confirms it.
                (ours is not None and agree(eps_rep, yeps, 0.04) and abs(yeps - eps_rep) * 2 < abs(yeps - ours))):
            t["eps"] = eps_rep   # the printed EPS of the latest filings, confirmed by the independent figure (Devon)
            t["eps_src"] = "sec-reported"
        elif agree(ours, yeps, 0.05) or agree(ours, e2, 0.05):
            pass
        elif yeps is not None and agree(e2, yeps, 0.05):
            t["eps"] = e2
            t["eps_src"] = "ni/shares"
        elif ours is not None and agree(ours, e2, 0.30):
            pass   # share count moved inside the year (merger, buyback): the per-quarter sum is the right figure (Rocket)
        else:
            if yeps and 0.5 < yeps / e2 < 2.0 and not t.get("rolled_from") and not _stale:
                e2 = yeps   # the independent trailing diluted EPS handles dual-class / Up-C structures better than NI / shares
                # (not after a roll-forward: Yahoo's trailing EPS lags a fresh quarter by days - NVDA 2026-11-18)
            t["eps"] = e2
            t["eps_src"] = "ni/shares"
    # 7 Dec 2026: a net loss can never give positive EPS. fy + ytd - prior-ytd per-share sums go wrong when the share
    # count changed hugely inside the window (IPO: Heartflow 0.67 vs NI -79M; reverse splits), and a positive EPS then
    # printed a P/E for a loss-making company. Use NI / shares when the share count is confirmed, otherwise show none.
    ni = t.get("net_income")
    if isinstance(ni, (int, float)) and ni < 0 and isinstance(t.get("eps"), (int, float)) and t["eps"] > 0:
        sh = t.get("shares_diluted") or sh_now
        t["eps"] = ni / sh if sh and 0.75 < implied / sh < 1.33 else None
        t["eps_src"] = "ni/shares" if t["eps"] is not None else "dropped-sign"
    # 30 Nov 2026: reviewed corrections (ttm_fix.json) - trailing EPS where the SEC-filed figure and the independent
    # trailing EPS agree with each other but not with our quarterly sum (reverse splits, preferred dividends: BrightView)
    fx_ = _ttm_fix().get(rec.get("ticker"))
    if fx_ and fx_.get("end") == t.get("end") and isinstance(fx_.get("eps"), (int, float)):
        t["eps"] = fx_["eps"]
        t["eps_src"] = "sec-reviewed"
    # 14 Dec 2026: foreign filers - finish() found that the latest fiscal year's net income / shares included profit
    # that belongs to preferred shares and AT1 notes (filed diluted EPS 0.5-15% lower: Royal Bank, BMO). The trailing
    # EPS from net income / shares carries the same amount; scale it by that year's ordinary share of profit. This ran
    # inside finish() on 13 Dec, before this function had set eps_src, so it never applied.
    # The amount is close to fixed (preferred dividends and AT1 coupons), so the latest year's per-share amount is
    # taken off rather than a ratio applied: a year with low profit (Scotiabank FY2025) would otherwise over-deduct.
    _o = rec.pop("_ord_ded", None)
    _e2 = (ni / sh) if (isinstance(ni, (int, float)) and ni > 0 and sh) else None
    _fy = (rec.get("annual") or [{}])[-1].get("fy_end")
    if _o and _o > 0 and _e2 and t.get("eps_src") == "ni/shares" and isinstance(t.get("eps"), (int, float)) \
            and t["eps"] > 0 and abs(t["eps"] / _e2 - 1) < 1e-6 and _o < 0.15 * t["eps"] \
            and t.get("end") and _fy and 0 <= days(_fy, t["end"]) <= 370:
        t["eps"] = t["eps"] - _o
        t["eps_src"] = "ni/shares-ordinary"
    # dividend per share must be a per-share number (a mis-tagged total shows up as $1,170 "per share")
    for row, key in ((t, "dps"), (last, "div_per_share")):
        v = row.get(key)
        if v is not None and (v < 0 or v > 0.4 * price):
            shv = row.get("shares_diluted") or sh_now
            dv = row.get("dividends")
            row[key] = (dv / shv) if (dv and shv and dv / shv <= 0.4 * price) else None
    # last fiscal year: EPS x shares must be the year's net income (same split problem inside a 10-K year)
    if last.get("eps_diluted") and last.get("shares_diluted") and last.get("net_income") and abs(last["net_income"]) > 1e7:
        q = last["eps_diluted"] * last["shares_diluted"] / last["net_income"]
        Fq = _split_factor(q)
        if Fq and Fq != 1.0:
            last["eps_diluted"] = last["eps_diluted"] / Fq


def roll_forward(rec, rows, src):
    """A reported quarter that the filings feed does not have yet (press release, 10-Q not filed / 6-K):
    append it to the quarterly table and roll the trailing twelve months forward:
    TTM(new) = TTM(previous) - same quarter a year ago + new quarter, for revenue, net income and EPS.
    Only the next consecutive quarter is accepted, and only with a year-ago quarter to roll against.
    Cash-flow and balance-sheet figures stay at the previous period (listed in ttm["rolled_from"])."""
    q = [list(r[:3]) for r in rec.get("quarterly") or [] if r and r[0]]
    if not q or not rows:
        return 0
    n = 0
    for end, rev, ni in sorted(rows):
        if not end or not rev or rev <= 0 or end > dt.date.today().isoformat():
            continue
        last = q[-1]
        gap = days(last[0], end)
        if gap < 60 or gap > 120:
            continue
        if last[1] and not 0.5 < rev / last[1] < 2.0:
            log("roll skipped (implausible revenue)", rec["ticker"], end, rev, last)
            continue
        ya = next((r for r in q if 350 <= days(r[0], end) <= 380), None)
        t = rec.get("ttm")
        if t and t.get("end") and abs(days(t["end"], last[0])) <= 10:
            base = dict(t)
        elif not t and rec.get("annual") and abs(days(rec["annual"][-1]["fy_end"], last[0])) <= 10:
            a = rec["annual"][-1]
            base = {"end": a["fy_end"], "revenue": a.get("revenue"), "net_income": a.get("net_income"), "cfo": a.get("cfo"),
                    "capex": a.get("capex"), "op_income": a.get("op_income"), "da": a.get("da"), "dividends": a.get("dividends"),
                    "eps": a.get("eps_diluted"), "dps": a.get("div_per_share"), "gross_profit": a.get("gross_profit"),
                    "rnd": a.get("rnd"), "sbc": a.get("sbc"), "buybacks": a.get("buybacks"), "interest_exp": a.get("interest_exp"),
                    "pretax_income": None, "tax": None, "shares_diluted": a.get("shares_diluted"), "fcf": a.get("fcf"),
                    "ebitda": a.get("ebitda"), "src": "sec"}
        else:
            base = None
        q.append([end, float(rev), float(ni) if ni is not None else None])
        n += 1
        if base and ya and ya[1] and base.get("revenue"):
            nt = dict(base)
            nt["revenue"] = base["revenue"] - ya[1] + rev
            if ni is not None and ya[2] is not None and base.get("net_income") is not None:
                nt["net_income"] = base["net_income"] - ya[2] + ni
                if nt.get("shares_diluted"):
                    nt["eps"] = nt["net_income"] / nt["shares_diluted"]
                elif base.get("eps") and base["net_income"] and base["net_income"] > 0 and nt["net_income"] > 0:
                    # no share count in the TTM row: scale EPS with net income (share count barely moves in a quarter);
                    # without this the old EPS stayed and P/E was computed from last quarter's earnings (NVDA, 2026-11-18)
                    nt["eps"] = base["eps"] * nt["net_income"] / base["net_income"]
            # income-statement lines not in the release data: empty rather than mix two periods in one ratio.
            # Cash-flow lines keep the previous twelve months, dated by "cf_end", so free cash flow never turns into a
            # blank for the weeks between a press release and the 10-Q (A, ADSK, DELL, BBY - 25 Nov 2026)
            for k in ("op_income", "gross_profit", "ebitda", "rnd", "interest_exp", "pretax_income", "tax"):
                nt[k] = None
            if any(base.get(k) is not None for k in ("cfo", "fcf")):
                nt["cf_end"] = base.get("end")
            else:
                for k in ("cfo", "capex", "fcf", "da", "sbc", "dividends", "dps", "buybacks"):
                    nt[k] = None
            nt.pop("filled", None)
            nt["end"] = end
            nt["rolled_from"] = base.get("end")
            nt["src"] = src
            rec["ttm"] = nt
    if n:
        rec["quarterly"] = q[-max(8, len(rec.get("quarterly") or [])):]
        rec["fresh"] = {"q": q[-1][0], "src": src}
        log("rolled forward", rec["ticker"], src, q[-1])
    return n


def roll_from_yahoo(rec, e):
    """Reported quarters from Yahoo's earnings module (updated hours after a release), converted to USD.
    Used only when Yahoo's figure for the latest quarter we already have matches ours (same revenue definition)."""
    fq = (e or {}).get("fq") or []
    if not fq or not rec.get("quarterly"):
        return 0
    cur = ((e or {}).get("cur") or "USD").upper()
    rate = 1.0 if cur == "USD" else FX_LATEST.get(cur)
    if not rate:
        return 0
    # 24 Dec 2026: the earnings module can give a quarter's net income as exactly 0 while Yahoo's own quarterly
    # statements have the figure (Huntsman 2Q/3Q 2026: 0 against -6M and -18M; TXNM Energy: 0 against 71M and 163M),
    # and the quarterly table showed break-even quarters. A zero is read from the statements of the same quarter,
    # else left empty (a company with revenue does not earn exactly nothing).
    _qn = [x for x in (((e or {}).get("ts") or {}).get("quarterlyNetIncomeCommonStockholders") or [])
           if x and x[0] and isinstance(x[1], (int, float)) and x[1] != 0]

    def _fq_ni(d, ni):
        if ni is None:
            return None
        if ni != 0:
            return ni / rate
        m = next((x for x in _qn if abs(days(str(x[0])[:10], str(d)[:10])) <= 10), None)
        if not m:
            return None
        r2 = 1.0 if (m[2] if len(m) > 2 and m[2] else "USD").upper() == "USD" else FX_LATEST.get(str(m[2]).upper())
        return m[1] / r2 if r2 else None
    rows = [[d, v / rate, _fq_ni(d, ni)] for d, v, ni, *_ in fq if d and v]
    last = rec["quarterly"][-1]
    same = next((r for r in rows if abs(days(r[0], last[0])) <= 10), None)
    if not same or not last[1] or abs(same[1] / last[1] - 1) > 0.03:
        return 0
    return roll_forward(rec, [r for r in rows if days(last[0], r[0]) >= 60], "yahoo-q")


_PR = None
def fill_from_press(rec):
    """Quarters from company press releases (quarterly_pr.json) that no machine-readable feed has yet.
    Rows: [quarter_end, revenue_usd, net_income_usd, source]."""
    global _PR
    if _PR is None:
        try:
            _PR = json.load(open("quarterly_pr.json"))
        except Exception:
            try:
                _PR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quarterly_pr.json")))
            except Exception:
                _PR = {}
    rows = _PR.get(rec["ticker"]) or []
    if rows:
        roll_forward(rec, [[d, rv, ni] for d, rv, ni, *_ in rows], "press")



DIVY_MAX = 0.25  # above this a yield must be confirmed by a second, independent source


def div_yield(ref_y, dps, price, div_t, mcap, foreign=False):
    """Dividend yield with a cross-check.
    Sources: Yahoo forward yield (current rate / price, reflects raises and cuts), trailing dividends
    per share / price, and trailing dividends paid / market cap. A single source is trusted up to 25%;
    a higher value is used only if another source agrees within ±40% (special dividends, unit or
    currency mix-ups and stale feeds otherwise produce yields of hundreds or thousands of percent)."""
    ok = lambda v: isinstance(v, (int, float)) and v == v and v >= 0
    fwd = ref_y if ok(ref_y) else None
    tr = dps / price if ok(dps) and price else None
    paid = div_t / mcap if ok(div_t) and mcap else None
    others = [v for v in (tr, paid) if v is not None]
    def agrees(v, pool):
        return any(o > 0 and 0.6 <= v / o <= 1.4 for o in pool)
    # ADRs: Yahoo's yield often counts one payment or the ordinary-share rate (HSBC 2.2% against 4.5% paid). When the
    # two filing-based measures agree with each other and Yahoo's is far below both, the filings win. (Not the other way:
    # scrip dividends and Brazilian interest on capital leave the filed cash dividends too low - Ferrovial, Vivo.)
    if foreign and fwd and tr and paid and 0.8 <= tr / paid <= 1.25 and fwd < 0.6 * min(tr, paid) and max(tr, paid) <= DIVY_MAX:
        return (tr + paid) / 2
    for v, pool in ((fwd, others), (tr, [x for x in (fwd, paid) if x is not None]), (paid, [x for x in (fwd, tr) if x is not None])):
        if v is None:
            continue
        if v <= DIVY_MAX or agrees(v, pool):
            return v
    return None


def roll_ttm_quarters(rec):
    """The quarterly table already holds a newer quarter than the trailing twelve months (foreign filers: Yahoo's
    quarterly series moves before its 'trailing' figure, 2026-11 BIDU/HTHT/XPEV stuck on June): roll the TTM forward
    quarter by quarter, TTM(new) = TTM(base) - same quarter a year earlier + new quarter, for revenue and net income.
    Other TTM fields are left empty, as roll_forward() does, rather than mixing two periods in one column."""
    t, q = rec.get("ttm") or {}, [x for x in rec.get("quarterly") or [] if x and x[0]]
    if not t.get("end") or not t.get("revenue") or len(q) < 5:
        return 0
    i = next((k for k, x in enumerate(q) if abs(days(t["end"], x[0])) <= 10), None)
    if i is None:
        # no quarter row ends on the TTM date (fiscal-year change: Ferguson moved from July to December years in 2025,
        # so its Oct-Dec 2025 quarter is in no quarterly row and the TTM stayed on Dec 2025 while three newer quarters
        # sat in the table - 27 Nov 2026). Start from the first row one quarter after the TTM end instead.
        i = next((k - 1 for k, x in enumerate(q) if 60 <= days(t["end"], x[0]) <= 120), None)
        if i is None:
            return 0
    if i == len(q) - 1:
        return 0
    n, base = 0, dict(t)
    for x in q[i + 1:]:
        if not 60 <= days(base["end"], x[0]) <= 120:   # quarters must follow each other
            break
        ya = next((r for r in q if 350 <= days(r[0], x[0]) <= 380), None)
        if not ya or not ya[1] or not x[1] or not base.get("revenue"):
            break
        nt = dict(base)
        nt["revenue"] = base["revenue"] - ya[1] + x[1]
        if nt["revenue"] <= 0 or not 0.5 < nt["revenue"] / base["revenue"] < 2.0:
            break
        if x[2] is not None and ya[2] is not None and base.get("net_income") is not None:
            nt["net_income"] = base["net_income"] - ya[2] + x[2]
            if base.get("eps") and base["net_income"] and base["net_income"] > 0 and nt["net_income"] > 0:
                nt["eps"] = base["eps"] * nt["net_income"] / base["net_income"]
            elif nt.get("shares_diluted"):
                nt["eps"] = nt["net_income"] / nt["shares_diluted"]
        else:
            nt["net_income"] = nt["eps"] = None
        for k in ("cfo", "capex", "fcf", "op_income", "gross_profit", "ebitda", "da", "rnd", "sbc", "dividends", "dps",
                  "buybacks", "interest_exp", "pretax_income", "tax"):
            nt[k] = None
        nt.pop("filled", None)
        nt["end"], nt["rolled_from"], nt["src"] = x[0], base.get("rolled_from") or base.get("end"), "quarters"
        base = nt
        n += 1
    if n:
        rec["ttm"] = base
        rec["fresh"] = {"q": base["end"], "src": "quarters"}
        log("ttm rolled from quarterly table", rec["ticker"], base["end"], n)
    return n


def score(rec, mk, sector_pe):
    """Five 0-5 scores. Also returns the individual checks (as 1/0) so the site can explain WHY."""
    fill_from_yahoo(rec, EST.get(rec["ticker"]))
    bs_from_yahoo(rec, EST.get(rec["ticker"]), mk)
    roll_from_yahoo(rec, EST.get(rec["ticker"]))
    fill_from_press(rec)
    roll_ttm_quarters(rec)
    reconcile_per_share(rec, mk, (EST.get(rec["ticker"]) or {}).get("ref") or {})
    rec.pop("_ord_ded", None)
    rec.pop("_dr", None)
    rec.pop("dr_ratio", None)
    a, s = rec["annual"], rec["summary"]
    last = a[-1]
    prev3 = a[-4] if len(a) >= 4 else None
    rev, ni, fcf = last["revenue"], last["net_income"], last["fcf"]
    ebitda = last.get("ebitda")
    t = rec.get("ttm") or {}
    # valuation multiples on the trailing twelve months when the quarters are available
    if t.get("net_income") is not None:
        ni = t["net_income"]
    if t.get("revenue") is not None:
        rev = t["revenue"]
    if t.get("fcf") is not None:
        fcf = t["fcf"]
    if t.get("ebitda") is not None:
        ebitda = t["ebitda"]
    mcap = (mk or {}).get("mcap")
    price = (mk or {}).get("price")
    # SEC data can lag: a 10-Q missing from SEC's XBRL feed (Abbott, NextEra) or foreign filers without quarterly
    # XBRL (Shell, Toyota). Then use the independent trailing figures (Yahoo) instead of stale ones.
    ref = (EST.get(rec["ticker"]) or {}).get("ref") or {}
    e = EST.get(rec["ticker"]) or {}
    latest_end = t.get("end") or last["fy_end"]
    stale = (dt.date.today() - dt.date.fromisoformat(latest_end)).days > 135
    # the company already reported a newer quarter (earnings release) and Yahoo's trailing figures moved:
    # use them until the SEC filing arrives
    if not stale and ref and dcf_model.newer_quarter(e, latest_end):
        fx0 = 1.0 if (e.get("cur") or "USD") == "USD" else FX_LATEST.get(e.get("cur"))
        if fx0 and isinstance(ref.get("rev"), (int, float)) and rev and 0.67 < ref["rev"] / fx0 / rev < 1.6 and abs(ref["rev"] / fx0 / rev - 1) > 0.002:
            stale = True
    rec["ttm_src"] = "sec"
    if stale and ref:
        fxr = 1.0 if (e.get("cur") or "USD") == "USD" else FX_LATEST.get(e.get("cur"))
        if isinstance(ref.get("rev"), (int, float)) and ref["rev"] > 0 and fxr:
            rev = ref["rev"] / fxr
        if isinstance(ref.get("ni"), (int, float)) and fxr:
            ni = ref["ni"] / fxr
        if isinstance(ref.get("ebitda"), (int, float)) and fxr:
            ebitda = ref["ebitda"] / fxr
        rec["ttm_src"] = "yahoo"
    pe = mcap / ni if (mcap and ni and ni > 0) else None
    yeps = ref.get("teps") if isinstance(ref.get("teps"), (int, float)) else None
    pe_ni = pe
    # 9 Dec 2026: Yahoo's trailing-EPS field lags its own statements after a report. Its net income is already
    # the same twelve months as ours while the EPS still belongs to the quarter before, and that old EPS then set
    # the P/E: Marvell 45.6 on an EPS of 3.22 that still held the year-ago disposal gain (filed: 1.57, P/E 94),
    # Medtronic 23.0 on 4.07 (filed 5.20), Hormel 31.3 on 0.62 (10-K: 0.92), Central Garden 13.2 on 2.70 (10-K: 3.03).
    # A filed EPS stands when the independent net income equals ours AND price / EPS agrees with market value /
    # net income, i.e. the EPS is on the share count the market itself implies. A split inside the window fails the
    # second test and a restated spin-off the first, so both still go to the independent figure as before.
    yni = ref.get("ni") if isinstance(ref.get("ni"), (int, float)) else None
    _home = bool(not stale and not rec.get("foreign") and (e.get("cur") or "USD") == "USD" and ni and ni > 0)
    ni_same = bool(_home and yni and abs(yni / ni - 1) < 0.02)
    # The mirror of newer_quarter() above: we already hold a quarter Yahoo's trailing figures do not. Either its
    # earnings history stops a quarter before ours (Campbell's on the morning of its report), or its net income is
    # exactly our twelve months to the quarter before (UNFI). Its trailing EPS is then a quarter old by construction.
    y_behind = False
    if _home and t.get("end"):
        try:
            _eh = e.get("eh") or []
            if _eh and 20 < days(_eh[-1][0][:10], t["end"][:10]) <= 120:
                y_behind = True
            _q = [x for x in (rec.get("quarterly") or []) if isinstance(x[2], (int, float))]
            if not y_behind and yni and _q and abs(days(_q[-1][0][:10], t["end"][:10])) <= 5:
                _ya = [x for x in _q[:-1] if 350 <= days(x[0][:10], _q[-1][0][:10]) <= 380]
                _prev = ni - _q[-1][2] + _ya[-1][2] if _ya else None
                y_behind = bool(_prev and abs(yni / _prev - 1) < 0.02 and abs(yni / ni - 1) >= 0.02)
        except Exception:
            y_behind = False

    def filed_eps_stands(eps_):
        return bool((ni_same or y_behind) and pe_ni and price and isinstance(eps_, (int, float)) and eps_ > 0
                    and abs(price / eps_ / pe_ni - 1) < 0.10)
    # No trailing block: the fiscal year has just closed and the 10-K is in, so that year IS the last twelve months.
    # Only a printed EPS counts (two decimals, a whole share count); a derived one (Visa: net income / class A
    # shares) is not what the company reported.
    fy_eps = None
    if not t and not stale and not dcf_model.newer_quarter(e, last.get("fy_end")) and last.get("fy_end") \
            and days(last["fy_end"], dt.date.today().isoformat()) <= 150:
        _fe, _fs = last.get("eps_diluted"), last.get("shares_diluted")
        if isinstance(_fe, (int, float)) and _fs and abs(_fe * 100 - round(_fe * 100)) < 1e-6 \
                and float(_fs).is_integer() and filed_eps_stands(_fe):
            fy_eps = _fe
    # 12 Dec 2026: reconcile_per_share() found Yahoo's trailing EPS to be the previous four quarters (BP: 2.06 = the
    # year to June, ours 3.42 to September). It kept our EPS, but this branch still priced the P/E on the old figure
    # (20.4 instead of 12.2) and the consistency step below then rewrote the EPS row to match it.
    _yeps_stale = bool(rec.pop("_yeps_stale", False))
    if not stale and t.get("eps") and t["eps"] > 0 and price and yeps and yeps > 0 and abs(t["eps"] / yeps - 1) > 0.10 \
            and not t.get("rolled_from") and not filed_eps_stands(t["eps"]) and not _yeps_stale:
        pe = price / yeps  # our quarterly EPS disagrees with the independent figure (stock split, spin-off restatement)
        if pe_ni and not 0.2 < pe / pe_ni < 5 and rec.get("share_factor") not in (None, 1, 1000, 1e6):
            # the independent EPS can itself be on the wrong share basis right after a split (Sandisk 8:1 gave a
            # P/E of 0.09); market value / net income needs no per-share figure at all, so it decides
            pe = pe_ni
    elif not stale and t.get("eps") and t["eps"] > 0 and price:
        pe = price / t["eps"]  # price / diluted EPS of the last four quarters (as Yahoo / stockanalysis)
    elif not stale and t.get("eps") is not None and t["eps"] <= 0:
        pe = None
    elif fy_eps:
        pe = price / fy_eps
    elif isinstance(ref.get("teps"), (int, float)) and price and (stale or t.get("eps") is None):
        pe = price / ref["teps"] if ref["teps"] > 0 else None
    # 23 Dec 2026: a loss leaves no P/E. When our trailing EPS is empty, the independent trailing EPS can stay positive
    # on a stale or split-mixed share basis while the net income the multiples use is a loss: 27 loss-making companies
    # showed a P/E below 1 (APVO 0.02 beside a $25M loss, GNPX, SRXH, PARA). And a P/E below 1 that is more than
    # 5x away from market value / net income is a per-share basis error (JTAI 0.0005 against 0.84 after a reverse
    # split): market value / net income needs no per-share figure, so it decides (US filers only: an ADR's market
    # value can carry the share-count error instead).
    if pe is not None and isinstance(ni, (int, float)) and ni <= 0:
        pe = None
    elif pe is not None and pe < 1 and pe_ni and pe_ni / pe > 5 and not rec.get("foreign"):
        pe = pe_ni
    pfcf = mcap / fcf if (mcap and fcf and fcf > 0) else None
    _A, _L = last.get("assets"), last.get("liabilities")
    if pfcf and _A and _L and _L / _A > 0.85 and ni and ni > 0 and fcf > 3 * ni \
            and ((mk or {}).get("sector") in ("Finance", "Real Estate") or (last.get("cash") or 0) > 0.75 * _A):
        pfcf = None  # balance-sheet businesses (banks, insurers, Wise): operating cash flow swings with customer money
    if pfcf and pfcf < 2 and ni and ni > 0 and fcf > 5 * ni:
        pfcf = None  # land/loan sales booked as operating cash (Millrose: P/FCF 1.0 on $4.6bn "FCF" vs $0.5bn profit)
    client_money = rec.get("ticker") in dcf_model.CLIENT_MONEY
    if client_money:
        pfcf = None  # operating cash flow moves with customers' card funds (Paysign), not with the business
    ps = mcap / rev if (mcap and rev and rev > 0) else None
    if ps and ps > 1000:
        ps = None  # revenue near zero after a business sale/wind-down (GPGI: P/S 186,383) — shown as a dash
    if 'revenue' in (t.get('mixed') or ()):
        # 23 Dec 2026: the trailing revenue mixes two bases after a business sale (ZD, CERT, HON; _derived_mix and
        # _spinoff_break leave it empty), and the annual figure used instead still includes the sold business
        # (ZD: P/S 1.14 against about 1.4 on continuing revenue) - no price-to-sales until the filings line up
        ps = None
    b = rec.get("bs") or {}
    equity_now = b.get("equity") if b.get("equity") is not None else last.get("equity")
    pb = mcap / equity_now if (mcap and equity_now and equity_now > 0) else None
    eg = s.get("eps_cagr_5y") if s.get("eps_cagr_5y") is not None else s.get("ni_cagr_5y")
    peg = pe / (eg * 100) if (pe and eg and eg > 0) else None
    _, fair = dcf_fair(rec, mk)
    spe = sector_pe.get((mk or {}).get("sector"))
    debt = (b["debt"] if b.get("debt") is not None else last.get("debt")) or 0
    cash = (b["cash"] if b.get("cash") is not None else last.get("cash")) or 0
    ev = (mcap + debt - cash) if mcap else None
    ev_ebitda = ev / ebitda if (ev and ebitda and ebitda > 0) else None
    if 'ebitda' in (t.get('mixed') or ()):
        ev_ebitda = None  # same reason as P/S above: the fallback annual EBITDA includes the sold business
    _yev = ref.get("evebitda") if isinstance(ref.get("evebitda"), (int, float)) else None
    if ev_ebitda and _yev and _yev > 0 and ev_ebitda > 60 and ev_ebitda > 5 * _yev:
        # 23 Dec 2026: one-off charges inside operating income (Gilead's acquired research write-off: EBITDA $0.4B on $31B
        # of revenue, EV/EBITDA 542.7 against 14.9 on the independent figure) - a multiple like that says nothing
        ev_ebitda = None
    fcf_yield = fcf / mcap if (mcap and fcf is not None and not client_money) else None
    earn_yield = ni / mcap if (mcap and ni is not None) else None

    _spin = SPIN_AFTER.get(rec.get("ticker"))
    if _spin and ((t.get("end") or last.get("fy_end") or "")[:10]) < _spin:
        # 23 Dec 2026: a spin-off completed after the newest filed quarter (Corteva -> Vylor on 1 Oct 2026; the price fell
        # from $77.65 to about $12 the same day). The price is the remaining business, the filed figures still include the
        # business that left, so P/E 6 and P/S 0.28 were artefacts. No multiples and no fair value until a filing covers
        # the company as it is now.
        pe = pfcf = ps = ev_ebitda = peg = fair = None
        fcf_yield = earn_yield = None
        rec.pop("dcf", None)
        rec["spin_pending"] = _spin
    v_checks = [pe is not None and pe < 25,
                pe is not None and spe is not None and pe < spe,
                pfcf is not None and pfcf < 20,
                fair is not None and mcap is not None and fair > mcap,
                peg is not None and peg < 1.5] if mcap else None
    value = pts(*v_checks) if v_checks else None

    nm_hist = [r["net_margin"] for r in a[-3:] if r["net_margin"] is not None]
    f_checks = [(last.get("revenue_growth") or 0) > 0.10,
                (s.get("rev_cagr_3y") or 0) > 0.10,
                bool(nm_hist) and last["net_margin"] is not None and last["net_margin"] > sum(nm_hist) / len(nm_hist),
                (s.get("fcf_cagr_3y") or 0) > 0.10,
                bool(rev and last.get("rnd") is not None and last["rnd"] / rev > 0.05) or (last.get("revenue_growth") or 0) > 0.20]
    future = pts(*f_checks)

    p_checks = [(s.get("eps_cagr_5y") or 0) > 0.10,
                (s.get("rev_cagr_5y") or 0) > 0.08,
                (s.get("roic_avg_5y") or 0) > 0.12,
                len(a) >= 5 and all((r["net_income"] or -1) > 0 for r in a[-5:]),
                (last.get("roe") or 0) > 0.15]
    past = pts(*p_checks)

    eq = last.get("equity")
    op, ie = last.get("op_income"), last.get("interest_exp")
    h_checks = [cash >= debt or bool(eq and eq > 0 and debt / eq < 0.5),
                fcf is not None and fcf > 0,
                debt == 0 or bool(op is not None and ie and ie > 0 and op / ie > 5) or bool(op and op > 0 and not ie),
                debt == 0 or bool(fcf is not None and fcf > 0 and debt / fcf < 3),
                bool(last.get("assets")) and last.get("liabilities") is not None and last["liabilities"] / last["assets"] < 0.6]
    health = pts(*h_checks)

    divs = [r.get("dividends") for r in a[-3:]]
    sh_now, sh_3 = last.get("shares_diluted"), (prev3 or {}).get("shares_diluted")
    returned = (last.get("dividends") or 0) + (last.get("buybacks") or 0)
    c_checks = [(last.get("dividends") or 0) > 0,
                bool(sh_now and sh_3) and sh_now < sh_3 * 0.99,
                fcf is not None and fcf > 0 and 0.2 <= returned / fcf <= 1.0,
                len(divs) == 3 and all((d or 0) > 0 for d in divs),
                bool(rev and last.get("sbc") is not None and last["sbc"] / rev < 0.05)]
    capital = pts(*c_checks)

    parts = [x for x in (value, future, past, health, capital) if x is not None]
    total = round(sum(parts) / len(parts), 1) if parts else None
    div_t = t.get("dividends") if t.get("dividends") is not None else last.get("dividends")
    ref_y = ref.get("divy")
    # 23 Dec 2026: Yahoo's yield field is computed at an older price than ours (Microsoft 0.89% on 22 Dec, i.e. the
    # declared $0.98 x 4 over about $440, against today's $458.91). Its forward annual rate (estimates.py "divr", which
    # includes raises declared after the last filing) over today's price is the same measure, up to date.
    if isinstance(ref.get("divr"), (int, float)) and ref["divr"] > 0 and price and not rec.get("foreign"):
        _ry = ref["divr"] / price
        if not ref_y or 0.5 <= _ry / ref_y <= 2.0:
            ref_y = _ry
    divy = div_yield(ref_y, t.get("dps"), price, div_t, mcap, bool(rec.get("foreign")))
    buyback_y = (last.get("buybacks") or 0) / mcap if mcap else None
    checks = {"value": [int(bool(c)) for c in v_checks] if v_checks else None,
              "future": [int(bool(c)) for c in f_checks], "past": [int(bool(c)) for c in p_checks],
              "health": [int(bool(c)) for c in h_checks], "capital": [int(bool(c)) for c in c_checks]}
    scores = {"value": value, "future": future, "past": past, "health": health, "capital": capital, "total": total}
    fwd = forward(rec, mk)
    ratios = {"pe": pe, "pfcf": pfcf, "ps": ps, "pb": pb, "peg": peg, "fair_mcap": fair, "div_yield": divy,
              "fwd_pe": fwd.get("fwd_pe"), "fwd_ps": fwd.get("fwd_ps"), "fwd_pfcf": fwd.get("fwd_pfcf"),
              "buyback_yield": buyback_y, "shareholder_yield": (divy or 0) + (buyback_y or 0) if mcap else None,
              "ev": ev, "ev_ebitda": ev_ebitda, "fcf_yield": fcf_yield, "earnings_yield": earn_yield,
              "sector_pe": spe}
    if rec.get("spin_pending"):
        # the balance sheet, dividends and buybacks are also the pre-spin company's (Corteva: P/B 0.2, dividend yield 7.5%,
        # shareholder yield 28.9% against the crop-protection price) - empty until a filing covers the company as it is now
        for _k in ("pb", "div_yield", "buyback_yield", "shareholder_yield", "fcf_yield", "earnings_yield", "ev", "ev_ebitda"):
            if _k in ratios:
                ratios[_k] = None
    return scores, ratios, checks


SCREENER_COLS = ["t", "n", "sector", "industry", "price", "mcap", "pe", "pfcf", "ps", "divy",
                 "revg1", "revg5", "nm", "fm", "roic", "de",
                 "s_value", "s_future", "s_past", "s_health", "s_capital", "s_total", "rev", "cur",
                 # v2 columns
                 "revg3", "epsg5", "fcfg3", "gm", "om", "roe", "ev_ebitda", "fcf_yield", "peg", "pb",
                 "nd_ebitda", "int_cov", "sh_chg3", "sbc_pct", "nm_trend", "shy", "profit_yrs", "div_yrs",
                 "fcf_conv", "fair_up", "years",
                 # v3: analyst consensus
                 "fwd_pe", "fwd_ps", "fwd_pfcf", "tgt_up", "rm"]


def fix_mcap(recs, market):
    """Cross-check market caps with an independent source (Yahoo, via the estimates branch). The Nasdaq screener
    sometimes counts only one share class (Interactive Brokers, Blackstone) or a stale share count (after splits).
    When the share counts differ by more than 8%, use the independent share count with our price."""
    fixed = []
    for r in recs:
        t = r["ticker"]
        e_ = EST.get(t) or {}
        mk, ref = market.get(t), (e_.get("ref") or {})
        if mk and mk.get("mcap") and mk.get("price") and not ref.get("mcap") and (e_.get("cur") or "USD") != "USD" and (ref.get("pe") or 0) > 0 and (ref.get("ni") or 0) > 0 \
                and ref.get("price") and abs(ref["price"] / mk["price"] - 1) < 0.1:
            # no independent market cap (Yahoo leaves it out for some ADRs, e.g. Coca-Cola FEMSA): the P/E times the
            # net income in dollars gives one; a Nasdaq figure far off it counts ordinary shares instead of ADSs
            cur = e_.get("cur") or "USD"
            fx = 1.0 if cur == "USD" else FX_LATEST.get(cur)
            if fx:
                implied, band = ref["pe"] * ref["ni"] / fx, (0.6, 1.6)
                # 24 Dec 2026: Yahoo's P/E converts the trailing EPS at an older exchange rate than the one our net
                # income is converted at, so this product moves with the currency. The peso fell about 12% after
                # Yahoo's rate and Coca-Cola FEMSA showed $20.9bn against 210.1m ADSs x $112.67 = $23.7bn (16,806.7m
                # shares, 80 to an ADS). The newest saved diluted ADS count (Yahoo) needs no exchange rate: use it when
                # it is recent and on the same basis (within a third of the old estimate), with the usual 8% tolerance.
                _snap_shares(t, "")
                _sv = _SNAP["m"].get(t) or {}
                _k = max(_sv, key=lambda k_: k_.split(":")[-1], default=None)
                sc = _sv.get(_k) if _k else None
                try:
                    _fresh = bool(_k) and (dt.date.today() - dt.date.fromisoformat(_k.split(":")[-1][:10])).days < 460
                except ValueError:
                    _fresh = False
                if _fresh and isinstance(sc, (int, float)) and sc > 0 and 0.75 < mk["price"] * sc / implied < 1.33:
                    implied, band = mk["price"] * sc, (0.92, 1.08)
                if not band[0] < mk["mcap"] / implied < band[1]:
                    fixed.append((t, round(mk["mcap"] / implied, 2)))
                    mk["mcap"] = implied
            continue
        if not mk or not mk.get("mcap") or not mk.get("price") or not ref.get("mcap") or not ref.get("price"):
            continue
        sh_ours, sh_ref = mk["mcap"] / mk["price"], ref["mcap"] / ref["price"]
        if abs(sh_ours / sh_ref - 1) > 0.08:
            mk["mcap"] = mk["price"] * sh_ref
            fixed.append((t, round(sh_ours / sh_ref, 2)))
            continue
        # 23 Dec 2026: smaller gaps where two independent sources agree and the screener does not. The screener's
        # count was 3-6% short for Microsoft, Broadcom, Applied Materials, Lam Research and others, while Yahoo's
        # count and the share count filed on the company's last 10-K/10-Q cover agreed within 1.5%. Use Yahoo's count
        # then. Filed counts we filled from the screener itself (shares_out_src "market") are not independent.
        la = r.get("latest") or {}
        so = la.get("shares_out") if la.get("shares_out_src") != "market" else None
        try:
            fresh = bool(la.get("fy_end")) and (dt.date.today() - dt.date.fromisoformat(str(la["fy_end"])[:10])).days < 460
        except ValueError:
            fresh = False
        if so and fresh and abs(sh_ref / so - 1) < 0.015 and abs(sh_ours / so - 1) > 0.02 and abs(sh_ours / sh_ref - 1) > 0.02:
            mk["mcap"] = mk["price"] * sh_ref
            fixed.append((t, round(sh_ours / sh_ref, 3)))
        if not so:
            # No readable cover-page count (filed per share class): check against the diluted share count of the last
            # reported quarter instead. A screener count more than 4% above it while Yahoo agrees with it within 1% is
            # the screener's error (Eli Lilly: 943.5m against 893.4m diluted and 890.7m at Yahoo, so its market cap
            # was 5.9% too high). Only this direction: a count below the diluted one is normal (options, RSUs).
            tt = r.get("ttm") or {}
            sd, end = tt.get("shares_diluted"), str(tt.get("end") or "")[:10]
            try:
                recent = len(end) == 10 and (dt.date.today() - dt.date.fromisoformat(end)).days < 200
            except ValueError:
                recent = False
            if sd and recent and abs(sh_ref / sd - 1) < 0.01 and sh_ours / sd - 1 > 0.04:
                mk["mcap"] = mk["price"] * sh_ref
                fixed.append((t, round(sh_ours / sh_ref, 3)))
                continue
        # 23 Dec 2026: either direction, with or without a filed count, when Yahoo's count and the diluted share count
        # of the last reported quarter agree within 1.5% and the screener is more than 4% away from both. AMD: screener
        # 1,569m, Yahoo 1,655m, diluted 1,661m (market cap 5% too low); GE Vernova, NXP, Robinhood, TSMC's ADS count.
        tt = r.get("ttm") or {}
        sd, end = tt.get("shares_diluted"), str(tt.get("end") or "")[:10]
        try:
            recent = len(end) == 10 and (dt.date.today() - dt.date.fromisoformat(end)).days < 200
        except ValueError:
            recent = False
        if sd and recent and abs(sh_ref / sd - 1) < 0.015 and abs(sh_ours / sh_ref - 1) > 0.04 and abs(sh_ours / sd - 1) > 0.04 \
                and abs(mk["mcap"] - mk["price"] * sh_ref) > 1:
            mk["mcap"] = mk["price"] * sh_ref
            fixed.append((t, round(sh_ours / sh_ref, 3)))
    log("market caps corrected:", len(fixed), fixed[:30])


PREV_STOCKS = set()   # filled in main() before the stocks folder is cleared


def finish(recs, market):
    fix_mcap(recs, market)
    # 22 Dec 2026: reviewed corrections to the screener's sector / industry labels, applied always (None = keep).
    # The labels put engineering and construction firms in "Military/Government/Technical" and airport operators in
    # "Aerospace" (Sterling Infrastructure ranked first among "defense and aerospace stocks"), General Dynamics and
    # Huntington Ingalls in "Marine Transportation", Northrop and L3Harris in industrial machinery, GE Aerospace in
    # consumer electronics, Booking and Expedia in transportation and Colgate in consumer discretionary. Only labels
    # that already exist are used, so every site's translations and lists keep working.
    _EC, _DEF, _AERO, _TS, _TRAV = ("Engineering & Construction", "Military/Government/Technical", "Aerospace",
                                    "Transportation Services", "Hotels/Resorts")
    IND_FIX = {}
    IND_FIX.update({t: ("Industrials", _EC) for t in ("J", "ACM", "STN", "TTEK", "STRL", "FLR", "GVA", "ROAD", "FER")})
    IND_FIX.update({t: ("Industrials", _TS) for t in ("PAC", "ASR", "OMAB", "CAAP")})
    IND_FIX.update({t: ("Industrials", _DEF) for t in ("GD", "NOC", "LHX", "HII", "BWXT", "CW", "BAH")})
    IND_FIX.update({t: (None, _DEF) for t in ("LDOS", "CACI", "SAIC", "PSN", "MRCY")})
    IND_FIX.update({t: ("Industrials", _AERO) for t in ("GE", "HWM", "WWD", "HXL", "CAE", "VSEC")})
    IND_FIX.update({t: (None, _TRAV) for t in ("BKNG", "EXPE", "MMYT", "RCL", "CCL", "NCLH", "VIK")})
    IND_FIX["CL"] = ("Consumer Staples", None)
    # the largest-companies lists showed Walmart, Costco, Procter & Gamble, Visa and Mastercard as consumer discretionary,
    # Tesla as industrial and Cisco as telecom
    IND_FIX.update({t: ("Consumer Staples", None) for t in ("WMT", "COST", "PG")})
    IND_FIX.update({t: ("Finance", None) for t in ("V", "MA")})
    IND_FIX.update({"TSLA": ("Consumer Discretionary", None), "CSCO": ("Technology", None)})
    # 23 Dec 2026: more large companies the screener files under consumer discretionary: Unilever and Kimberly-Clark
    # (household goods), Ecolab and Sherwin-Williams (chemicals and coatings), Fastenal, United Rentals, FedEx, Delta,
    # RELX and Thomson Reuters (industrial services), Baker Hughes (oilfield equipment), Accenture and Fair Isaac
    # (software and IT services; FICO was compared with Visa and Mastercard) and MSCI (financial data)
    IND_FIX.update({t: ("Consumer Staples", None) for t in ("UL", "KMB")})
    IND_FIX.update({t: ("Basic Materials", None) for t in ("ECL", "SHW")})
    IND_FIX.update({t: ("Industrials", None) for t in ("FAST", "URI", "FDX", "DAL", "RELX", "TRI")})
    IND_FIX.update({"BKR": ("Energy", None), "ACN": ("Technology", None), "FICO": ("Technology", None), "MSCI": ("Finance", None)})
    for t, (sec, ind) in IND_FIX.items():
        if t in market:
            if sec:
                market[t]["sector"] = sec
            if ind:
                market[t]["industry"] = ind
    # sector median P/E (positive earners with a market cap)
    by_sector = defaultdict(list)
    for r in recs:
        mk = market.get(r["ticker"])
        ni = r["annual"][-1]["net_income"]
        if mk and mk.get("mcap") and mk.get("sector") and ni and ni > 0:
            by_sector[mk["sector"]].append(mk["mcap"] / ni)
    sector_pe = {k: sorted(v)[len(v) // 2] for k, v in by_sector.items() if len(v) >= 10}
    log("sector medians:", {k: round(v, 1) for k, v in sector_pe.items()})

    # one company can have several tickers (share classes, notes, preferred). Keep only the
    # tickers whose market cap is close to the company's main listing; drop odd instruments.
    best = defaultdict(float)
    for r in recs:
        m = (market.get(r["ticker"]) or {}).get("mcap") or 0
        best[r["cik"]] = max(best[r["cik"]], m)
    multi = defaultdict(int)
    first = {}
    for r in recs:
        multi[r["cik"]] += 1
        first.setdefault(r["cik"], r["ticker"])   # SEC usually lists a company's main common stock first
    # ...but not always (BIPH note before BIP, LUCYW warrant before LUCY): if another ticker of the
    # same company is a prefix of the chosen one and has market data, it is the real common stock.
    for r in recs:
        f = first[r["cik"]]
        t = r["ticker"]
        if t != f and f.startswith(t) and len(t) < len(f) and (market.get(t) or {}).get("mcap"):
            first[r["cik"]] = t

    def mc(t):
        return (market.get(t) or {}).get("mcap") or 0

    def keep(r):
        if multi[r["cik"]] == 1:
            return True
        ref = mc(first[r["cik"]])
        if ref:
            # main listing always stays; other classes only when their market cap matches it
            # (GOOG next to GOOGL). Notes / preferreds / warrants often carry a bogus screener
            # market cap (CCZ next to Comcast's CMCSA) and must not replace the common stock.
            lo, hi = (0.33, 3.0) if r["ticker"] in PREV_STOCKS else (0.5, 1.5)
            return r["ticker"] == first[r["cik"]] or lo * ref <= mc(r["ticker"]) <= hi * ref
        m = mc(r["ticker"])
        return best[r["cik"]] == 0 or m >= 0.5 * best[r["cik"]]

    dropped = [r["ticker"] for r in recs if not keep(r)]
    # alias every dropped ticker to the company's main listing, so a search for e.g. GOOGM
    # opens Alphabet (GOOGL) instead of "not found"
    primary = {}
    for r in recs:
        if not keep(r):
            continue
        m = mc(r["ticker"])
        if mc(first[r["cik"]]):
            primary[r["cik"]] = (first[r["cik"]], m)
        elif r["cik"] not in primary or m > primary[r["cik"]][1]:
            primary[r["cik"]] = (r["ticker"], m)
    aliases = {r["ticker"]: primary[r["cik"]][0] for r in recs if not keep(r) and r["cik"] in primary}
    alias_names = {r["ticker"]: r["name"] for r in recs if not keep(r)}
    recs = [r for r in recs if keep(r)]
    log("dropped secondary instruments:", len(dropped), dropped[:20])
    with open(os.path.join(OUT, "aliases.json"), "w") as f:
        json.dump(aliases, f, separators=(",", ":"))

    SECTOR_FIX = {"BRK-A": ("Finance", "Property-Casualty Insurers"), "BRK-B": ("Finance", "Property-Casualty Insurers"),
                  "KSPI": ("Finance", "Major Banks")}
    for t, (sec, ind) in SECTOR_FIX.items():
        if t in market and not market[t].get("sector"):
            market[t]["sector"], market[t]["industry"] = sec, ind
    PS_FIELDS = ("eps_diluted", "fcf_per_share", "revenue_per_share", "book_value_per_share", "div_per_share")
    CAND = [1e6, 1000, 100, 50, 40, 30, 25, 20, 15, 10, 8, 6, 5, 4, 3, 2, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 6, 1 / 8, 1 / 10,
            1 / 15, 1 / 20, 1 / 25, 1 / 30, 1 / 40, 1 / 50, 1 / 100, 1 / 1000]
    fixed = []
    for r in recs:
        mk = market.get(r["ticker"]) or {}
        last = r["annual"][-1]
        if not (mk.get("mcap") and mk.get("price")):
            continue
        implied = mk["mcap"] / mk["price"]   # shares (or ADS) the market price refers to
        sh = last.get("shares_diluted")
        if not sh:
            # no share count in the filings (Berkshire's class-A equivalents): use the market's for the latest year
            if last.get("net_income") is not None:
                last["shares_diluted"] = implied
                last["eps_diluted"] = r4(last["net_income"] / implied)
                for k, src in (("fcf_per_share", "fcf"), ("revenue_per_share", "revenue"), ("book_value_per_share", "equity"),
                               ("div_per_share", "dividends")):
                    last[k] = r4(safe_div(last.get(src), implied))
                fixed.append(r["ticker"])
            continue
        k = implied / sh
        n = next((c for c in CAND if abs(k / c - 1) < (0.12 if c in (1000, 1e6) else 0.06)), None) if not (0.87 <= k <= 1.15) else None
        # the depositary ratio the company tags itself wins over the guess from share counts, when the latest ordinary
        # shares outstanding / that ratio agree with the market's ADS count (share issuance since the year end cannot
        # then pose as a different ratio - Kazia, see dr_ratio())
        _dr = (r.get("dr_ratio") or DR_FIX.get(r["ticker"])) if r.get("foreign") else None
        _so = (r.get("bs") or {}).get("shares_out") or last.get("shares_out") or (sh if r["ticker"] in DR_FIX else None)
        if _dr and _so and 0.6 < implied / (_so / _dr) < 1.6:
            n, r["_dr"] = 1.0 / _dr, True
        if not r.get("foreign") and n not in (1000, 1e6):
            # US filers: share counts vs market cap are unreliable for multi-class companies (Interactive Brokers)
            # and spin-offs, so detect a stock split from EPS instead: our EPS of the last four quarters vs the
            # independent trailing EPS (Yahoo), which is restated for splits
            n = None
            te, ye = (r.get("ttm") or {}).get("eps"), ((EST.get(r["ticker"]) or {}).get("ref") or {}).get("teps")
            if te and ye and isinstance(ye, (int, float)) and ye > 0 and te > 0:
                q = te / ye
                # EPS too high by q -> share count too low by q -> multiply the share counts by q
                n = next((c for c in CAND if c not in (1000, 1e6) and abs(q / c - 1) < 0.06), None)
                # trailing EPS is a rough witness (net income moves between the two sources' windows); among the ratios
                # it allows, the share count picks the split (Sandisk's 8:1 split read as 10:1 from EPS alone)
                if n:
                    near = [c for c in CAND if c not in (1000, 1e6) and abs(q / c - 1) < 0.3]
                    n = min(near, key=lambda c: abs(math.log(k / c)))
                n = SPLIT_FIX.get(r["ticker"], n)
                # a split moves the share count by the same factor; shares issued in a merger (Kimberly-Clark / Kenvue)
                # also dilute the trailing EPS but leave the dividend per share unchanged - that is not a split
                if n and not 0.7 < k / n < 1.45:
                    n = None
                ref_ = (EST.get(r["ticker"]) or {}).get("ref") or {}
                dps_, rate_ = (r.get("ttm") or {}).get("dps"), (ref_.get("divy") or 0) * (mk.get("price") or 0)
                if n and dps_ and rate_ and 0.75 < dps_ / rate_ < 1.35:
                    n = None
        if not n:
            continue
        prev = r["annual"][-2].get("shares_diluted") if len(r["annual"]) > 1 else None
        if r.get("foreign") and n > 1 and prev and sh / prev > 1.3 and n not in (1000, 1e6):
            continue  # share count is exploding through issuance (crypto treasuries etc.), not a split
        # ADRs (one ADS = several ordinary shares) and filers that report shares in thousands:
        # restate share counts and per-share values in the units the market price is quoted in
        for row in r["annual"]:
            for f in ("shares_diluted", "shares_out"):
                if row.get(f):
                    row[f] = row[f] * n
            for f in PS_FIELDS:
                if f == "eps_diluted" and n in (1e6, 1000):
                    continue  # EPS was reported correctly, only the share count had the wrong unit
                if row.get(f) is not None:
                    row[f] = r4(row[f] / n)
        if (r.get("ttm") or {}).get("eps") is not None and n not in (1e6, 1000):
            r["ttm"]["eps"] = r["ttm"]["eps"] / n
        if (r.get("ttm") or {}).get("dps") is not None and n not in (1e6, 1000):
            r["ttm"]["dps"] = r["ttm"]["dps"] / n
        if (r.get("ttm") or {}).get("shares_diluted"):
            r["ttm"]["shares_diluted"] = r["ttm"]["shares_diluted"] * n
        if (r.get("bs") or {}).get("shares_out"):
            r["bs"]["shares_out"] = r["bs"]["shares_out"] * n
        r["share_factor"] = n
        fixed.append(r["ticker"])
    # right after a split the feed's market value can sit on the wrong share basis while the price is already
    # post-split (Sandisk 8:1: $79 a share but a $967B market value); our own restated share count fixes it
    for r in recs:
        mk = market.get(r["ticker"]) or {}
        if r.get("foreign") or not (r.get("share_factor") and mk.get("mcap") and mk.get("price")) or r["share_factor"] in (1000, 1e6):
            # ADRs: the filing counts ordinary shares, the price is per receipt - never compare the two
            continue
        sh_ = (r.get("bs") or {}).get("shares_out") or r["annual"][-1].get("shares_out") or r["annual"][-1].get("shares_diluted")
        if sh_ and not 1 / 3 < (mk["mcap"] / mk["price"]) / sh_ < 3:
            # only when it brings the P/E toward the independent one (JBS: share classes, not a split)
            ni_, rpe = (r.get("ttm") or {}).get("net_income"), ((EST.get(r["ticker"]) or {}).get("ref") or {}).get("pe")
            if ni_ and ni_ > 0 and isinstance(rpe, (int, float)) and rpe > 0:
                new_ = mk["price"] * sh_
                if abs(math.log(new_ / ni_ / rpe)) >= abs(math.log(mk["mcap"] / ni_ / rpe)):
                    continue
            mk["mcap"] = mk["price"] * sh_
            fixed.append(r["ticker"] + ":mcap")
    # foreign filers: per-share figures in the filings are per ordinary share and sometimes in the home currency;
    # restate every year per ADS / per listed share (net figure / the share count the market price refers to)
    PS_SRC = (("eps_diluted", "net_income"), ("fcf_per_share", "fcf"), ("revenue_per_share", "revenue"),
              ("book_value_per_share", "equity"), ("div_per_share", "dividends"))
    for r in recs:
        mk = market.get(r["ticker"]) or {}
        if not (mk.get("mcap") and mk.get("price")):
            continue
        implied = mk["mcap"] / mk["price"]
        last = r["annual"][-1]
        if r.get("foreign"):
            # keep each year's own share count from the filing and convert it to the listed share (ADS ratio = the share
            # count today's price refers to / the latest reported count). Overwriting every year with today's count made
            # the share history flat ("0.0%" every year) and every past EPS wrong (Sea Limited, Nov 2026).
            base = last.get("shares_diluted")
            ratio = implied / base if base else None
            if ratio and not (1 / 50 < ratio < 50):
                ratio = None
            if r.get("_dr"):
                ratio = 1.0   # already restated per ADS from the company's own depositary ratio (above)
            # 11 Dec 2026: the ratio also carries the buybacks or new shares since the last fiscal year (TD: 1,728M
            # weighted shares in FY2025 against 1,624M implied today gave 0.94 instead of 1, and every year's EPS came
            # out 6% too high - FY2025 $9.03 against the reported $8.25). Depositary ratios are simple numbers: when the
            # computed one is within 8% of one, use that number.
            if ratio:
                _std = [n for n in range(1, 21)] + [25, 30, 40, 50, 2.5, 1.5]
                _std = _std + [1.0 / n for n in _std if n != 1]
                _c = min(_std, key=lambda s: abs(math.log(ratio / s)))
                if abs(math.log(ratio / _c)) < math.log(1.08):
                    ratio = _c
            _ord = None
            for row in r["annual"]:
                own = row.get("shares_diluted")
                filed_eps = row.get("eps_diluted")   # the filed diluted EPS (per ordinary share, converted to USD)
                row["shares_diluted"] = own * ratio if (own and ratio) else (implied if row is last else None)
                sh = row["shares_diluted"]
                for k, src in PS_SRC:
                    row[k] = r4(safe_div(row.get(src), sh)) if (row.get(src) is not None and sh) else None
                # 13 Dec 2026: net income attributable to the parent also counts preferred shares, AT1 notes and other
                # equity instruments, so net income / shares overstated EPS for banks (Royal Bank FY2025: C$14.42 against
                # the filed C$14.07; BMO C$12.04 against C$11.44). When the filed diluted EPS on the same share basis is up
                # to 15% lower, it is that deduction: keep the filed figure.
                if filed_eps and own and ratio and row.get("eps_diluted"):
                    f_ = (filed_eps / ratio) / row["eps_diluted"]
                    if 0.85 <= f_ < 0.995:
                        _ded = row["eps_diluted"] - filed_eps / ratio
                        row["eps_diluted"] = r4(filed_eps / ratio)
                        if row is last:
                            _ord = f_
                            # the per-share amount that went to preferred shares / AT1 notes; taken off the trailing EPS
                            # by reconcile_per_share() (score), which sets that EPS only after this block has run
                            r["_ord_ded"] = _ded
            # (the trailing EPS gets the same deduction in reconcile_per_share(); this older step only applies if the
            # trailing EPS was already set from net income / shares before this block, which normally it is not)
            _t = r.get("ttm") or {}
            if _ord and _t.get("eps_src") == "ni/shares" and isinstance(_t.get("eps"), (int, float)) and _t["eps"] > 0 \
                    and _t.get("end") and last.get("fy_end") and 0 <= days(last["fy_end"], _t["end"]) <= 370:
                _t["eps"] = _t["eps"] * _ord
                _t["eps_src"] = "ni/shares-ordinary"
            r["per_share_basis"] = "market"
            continue
        # US filers: a stock split after the last annual report leaves the annual EPS on the old basis
        eps, ye = last.get("eps_diluted"), ((EST.get(r["ticker"]) or {}).get("ref") or {}).get("teps")
        if eps and eps > 0 and isinstance(ye, (int, float)) and ye > 0 and mk["price"] / eps < 4:
            q = eps / ye
            # the split ratio: the candidate nearest to market-implied / reported shares (annual EPS vs trailing EPS
            # is only a rough witness - Booking's 25:1 split looked like 15:1 from EPS alone), else nearest to q
            SPL = (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 30, 40, 50, 100)
            k2 = implied / last["shares_diluted"] if last.get("shares_diluted") else None
            n = None
            if k2 and k2 > 1.5:
                c = min(SPL, key=lambda c: abs(math.log(k2 / c)))
                if abs(k2 / c - 1) < 0.2 and 0.4 < q / c < 2.5:
                    n = c
            if not n:
                c = min(SPL, key=lambda c: abs(math.log(q / c)))
                n = c if abs(q / c - 1) < 0.25 else None
                # 9 Dec 2026: an EPS gap alone is not a split. A one-off gain in the last fiscal year (Boyd Gaming
                # 2025: $22.56 a share against a trailing $6.81, a "3-for-1 split") or a collapsed share price (Verra
                # Mobility, "4-for-1") looks the same, and ten companies had every year's share count multiplied and
                # every year's EPS divided by a split that never happened. A split multiplies the share count too:
                # the latest count in the filings, or the one the market price implies, must have moved with it.
                if n:
                    now_ = (r.get("ttm") or {}).get("shares_diluted") or (r.get("bs") or {}).get("shares_out")
                    moved = [now_ / last["shares_diluted"] if (now_ and last.get("shares_diluted")) else None, k2]
                    if not any(x and 0.6 < x / n < 1.6 for x in moved):
                        n = None
            if n:
                for row in r["annual"]:
                    for f in ("shares_diluted", "shares_out"):
                        if row.get(f):
                            row[f] = row[f] * n
                    for f in PS_FIELDS:
                        if row.get(f) is not None:
                            row[f] = r4(row[f] / n)
                r["share_factor"] = n
                fixed.append(r["ticker"])
            elif mk["price"] / eps < 2 and not (k2 and 0.6 < k2 < 1.6):
                # (not when the filed share count agrees with the market's: then the EPS is on the right basis and
                # simply large against the price - a collapsed share price or a one-off gain)
                # per-share history on an unknown old basis: restate from net figures and today's share count
                for row in r["annual"]:
                    row["shares_diluted"] = implied
                    for k, src in PS_SRC:
                        row[k] = r4(safe_div(row.get(src), implied)) if row.get(src) is not None else None
                r["per_share_basis"] = "market"
                fixed.append(r["ticker"])
    for r in recs:
        last = r["annual"][-1]
        r["latest"].update({k: last.get(k) for k in ("eps_diluted", "shares_diluted", "shares_out")})
        mk = market.get(r["ticker"]) or {}
        if mk.get("mcap") and mk.get("price"):
            implied = mk["mcap"] / mk["price"]
            for blk, key in (("ttm", "shares_diluted"), ("bs", "shares_out")):
                v = (r.get(blk) or {}).get(key)
                if v and not (0.75 < v / implied < 1.33):
                    r[blk][key] = None
    log("per-share fixes (ADR ratio / missing shares / late splits):", len(fixed), fixed[:25])

    # peer multiples for the DCF exit value: median forward P/E (Yahoo; trailing when missing) and trailing P/FCF
    # of companies above $2B in the same industry (at least 5), else the sector
    pe_g, pf_g = defaultdict(list), defaultdict(list)
    for r in recs:
        mk = market.get(r["ticker"]) or {}
        if not mk.get("mcap") or mk["mcap"] < 2e9:
            continue
        t_, a_ = r.get("ttm") or {}, r["annual"][-1]
        ni_ = t_["net_income"] if t_.get("net_income") is not None else a_.get("net_income")
        fc_ = t_["fcf"] if t_.get("fcf") is not None else a_.get("fcf")
        fpe = ((EST.get(r["ticker"]) or {}).get("ref") or {}).get("fpe")
        pe_ = fpe if isinstance(fpe, (int, float)) and 0 < fpe < 200 else (mk["mcap"] / ni_ if ni_ and ni_ > 0 else None)
        for k in (mk.get("industry"), "sector:" + str(mk.get("sector"))):
            if not k:
                continue
            if pe_:
                pe_g[k].append(pe_)
            if fc_ and fc_ > 0:
                pf_g[k].append(mk["mcap"] / fc_)
    med = lambda v: sorted(v)[len(v) // 2] if len(v) >= 5 else None
    PEER.clear()
    PEER.update({k: {"pe": med(pe_g[k]), "pf": med(pf_g.get(k, []))} for k in pe_g if med(pe_g[k])})
    log("peer multiples:", len(PEER))

    index, screener = [], []
    for r in recs:
        mk = market.get(r["ticker"]) or {}
        sc, ratios, checks = score(r, mk, sector_pe)
        r["market"] = {"price": mk.get("price"), "mcap": mk.get("mcap"), "sector": mk.get("sector"),
                       "industry": mk.get("industry"), "country": mk.get("country"), "ipo": mk.get("ipo"),
                       "as_of": mk.get("px_date") or dt.date.today().isoformat()}
        r["ratios"] = {k: r4(v) for k, v in ratios.items()}
        r["scores"] = sc
        r["checks"] = checks

        # ---- gaps the filings leave behind, filled from figures already proven above ----
        # The cover-page share count is often filed once per share class, which the fact reader skips,
        # so a quarter of the companies carried no share count at all. Market cap / price is the
        # exchange's own count for the same moment, so it fills the hole without inventing a number.
        if not r["latest"].get("shares_out") and mk.get("mcap") and mk.get("price"):
            r["latest"]["shares_out"] = int(round(mk["mcap"] / mk["price"]))
            r["latest"]["shares_out_src"] = "market"
        # Total debt: the newest balance sheet carries it even where the annual row does not, which is
        # the normal case for 20-F filers whose yearly columns use IFRS tags.
        if r["latest"].get("debt") is None and (r.get("bs") or {}).get("debt") is not None:
            r["latest"]["debt"] = r["bs"]["debt"]
            r["latest"]["debt_src"] = "balance_sheet"
        # Until the next quarter is filed, the trailing twelve months ARE the fiscal year. Leaving the
        # block empty put a dash on every TTM figure of a company that had just closed its year.
        if not r.get("ttm"):
            _l = r["annual"][-1]
            _e = _l.get("fy_end")
            # A 20-F filer reports once a year, so its last twelve months stay the fiscal year for far
            # longer than a domestic filer's do; anything older than that is a delinquent filer and keeps
            # the empty block rather than showing a year-old figure as current.
            _age = days(_e, dt.date.today().isoformat()) if _e else 10 ** 6
            if _e and (_age <= 150 or (not r.get("quarterly") and _age <= 450)):
                r["ttm"] = {k: _l.get(k) for k in ("revenue", "net_income", "cfo", "capex", "fcf",
                                                   "op_income", "da", "ebitda", "dividends", "gross_profit",
                                                   "rnd", "sbc", "interest_exp", "tax", "shares_diluted",
                                                   "buybacks")}
                r["ttm"].update({"pretax_income": _l.get("pretax"), "eps": _l.get("eps_diluted"),
                                 "dps": r4(safe_div(_l.get("dividends"), _l.get("shares_diluted"))),
                                 "end": _e, "src": "fy"})

        # ---- a figure that was published while contradicting the one beside it ----
        # Where our own quarterly EPS disagreed with the independent figure, the P/E above was
        # rebuilt from the independent one on purpose, but the EPS row kept our number, so the page
        # showed a price/earnings ratio that did not divide into the earnings per share beside it.
        # ADRs were the worst of it: EPS per local share against a P/E per receipt.
        _pe, _px, _te = ratios.get("pe"), mk.get("price"), (r.get("ttm") or {}).get("eps")
        if _pe and _pe > 0 and _px and _te and _te > 0 and abs(_px / _pe / _te - 1) > 0.05:
            r["ttm"]["eps"] = r4(_px / _pe)
            r["ttm"]["eps_src"] = "consensus"

        # ---- reviewed EPS (ttm_fix.json) wins last: the fiscal-year fallback and roll-forwards above
        # rebuild the TTM block after reconcile_per_share, which dropped the fix for BV and VVOS (30 Nov 2026)
        _fx = _ttm_fix().get(r.get("ticker"))
        if _fx and r.get("ttm") and _fx.get("end") == r["ttm"].get("end") and isinstance(_fx.get("eps"), (int, float)):
            r["ttm"]["eps"] = _fx["eps"]
            r["ttm"]["eps_src"] = "sec-reviewed"
            if _fx["eps"] <= 0:
                r["ratios"]["pe"] = None
            elif _px:
                r["ratios"]["pe"] = r4(_px / _fx["eps"])

        with open(os.path.join(OUT, "stocks", f"{r['ticker']}.json"), "w") as f:
            json.dump(r, f, separators=(",", ":"))
        last, s = r["annual"][-1], r["summary"]
        index.append({"t": r["ticker"], "n": r["name"], "rev": last["revenue"]})
        fair_up = (ratios["fair_mcap"] / mk["mcap"] - 1) if (ratios.get("fair_mcap") and mk.get("mcap")) else None
        screener.append([r["ticker"], r["name"], mk.get("sector"), mk.get("industry"),
                         mk.get("price"), mk.get("mcap"),
                         r4(ratios["pe"]), r4(ratios["pfcf"]), r4(ratios["ps"]), r4(ratios["div_yield"]),
                         r4(last.get("revenue_growth")), s.get("rev_cagr_5y"), last.get("net_margin"),
                         last.get("fcf_margin"), last.get("roic"), last.get("debt_to_equity"),
                         sc["value"], sc["future"], sc["past"], sc["health"], sc["capital"], sc["total"],
                         last["revenue"], r.get("reported_currency", "USD"),
                         s.get("rev_cagr_3y"), s.get("eps_cagr_5y"), s.get("fcf_cagr_3y"),
                         last.get("gross_margin"), last.get("op_margin"), last.get("roe"),
                         r4(ratios["ev_ebitda"]), r4(ratios["fcf_yield"]), r4(ratios["peg"]), r4(ratios["pb"]),
                         last.get("nd_ebitda"), last.get("interest_cov"), s.get("sh_cagr_3y"), last.get("sbc_pct"),
                         s.get("nm_trend"), r4(ratios["shareholder_yield"]), s.get("profit_years"), s.get("div_years"),
                         last.get("fcf_conv"), r4(fair_up), s.get("years"),
                         r4(ratios.get("fwd_pe")), r4(ratios.get("fwd_ps")), r4(ratios.get("fwd_pfcf")),
                         r4((r.get("analyst") or {}).get("up")), (r.get("analyst") or {}).get("rm")])
    index.sort(key=lambda x: -(x["rev"] or 0))
    with open(os.path.join(OUT, "index.json"), "w") as f:
        json.dump([{"t": x["t"], "n": x["n"]} for x in index] +
                  [{"t": a, "n": alias_names.get(a, ""), "a": p} for a, p in sorted(aliases.items())],
                  f, separators=(",", ":"))
    screener.sort(key=lambda x: -(x[5] or 0))
    with open(os.path.join(OUT, "screener.json"), "w") as f:
        json.dump({"cols": SCREENER_COLS, "as_of": dt.date.today().isoformat(), "rows": screener},
                  f, separators=(",", ":"))
    # sector / industry medians for the "compared to sector" view
    med = defaultdict(lambda: defaultdict(list))
    ci = {c: i for i, c in enumerate(SCREENER_COLS)}
    for row in screener:
        sec = row[ci["sector"]]
        if not sec:
            continue
        for k in ("pe", "pfcf", "ps", "ev_ebitda", "nm", "gm", "roic", "revg1", "divy", "fcf_yield", "de", "fwd_pe", "fwd_ps"):
            v = row[ci[k]]
            if v is not None and isinstance(v, (int, float)):
                med[sec][k].append(v)
    with open(os.path.join(OUT, "sectors.json"), "w") as f:
        json.dump({sec: {k: r4(sorted(v)[len(v) // 2]) for k, v in d.items() if len(v) >= 10}
                   for sec, d in med.items()}, f, separators=(",", ":"))
    log("wrote", len(recs), "stocks + screener")
    write_related(recs, market, screener, ci)


# ---------------- "related companies" strip on every stock page ----------------
MAGNETS = ["NVDA", "AAPL", "MSFT", "TSLA", "AMZN", "GOOGL", "META", "AMD", "PLTR", "AVGO", "NFLX", "MU", "COIN", "HOOD", "MELI", "SE"]


def write_related(recs, market, screener, ci):
    """data/related.json: {ticker: [[t, name, price, s_value, s_future, s_past, s_health, s_capital, s_total, pe], ...]}
    Six companies a visitor is most likely to click next: the profile's named rivals, then the largest companies in the
    same industry, then one or two 'magnet' large caps the whole audience knows. Only companies with a score."""
    by_t = {r["ticker"]: r for r in recs}
    rows = {row[0]: row for row in screener if row[ci["s_total"]] is not None}
    ind = defaultdict(list)
    for t, row in rows.items():
        if row[ci["industry"]]:
            ind[row[ci["industry"]]].append((row[ci["mcap"]] or 0, t))
    for k in ind:
        ind[k].sort(reverse=True)
    rivals = {}
    # 16 Dec 2026 (weekly review): Fair Isaac has no Farsi profile, so its strip showed Visa, Mastercard and Alibaba (the
    # same Nasdaq "business services" industry) instead of Equifax and TransUnion. The English profiles name rivals for
    # about 1,000 more companies; they fill in wherever the Farsi profile is missing or names none.
    for pdir in (os.path.join(os.getcwd(), "content", "profiles"), os.path.join(os.getcwd(), "content", "profiles_en")):
        if not os.path.isdir(pdir):
            continue
        for f in os.listdir(pdir):
            if not f.endswith(".json") or rivals.get(f[:-5]):
                continue
            try:
                pr = json.load(open(os.path.join(pdir, f), encoding="utf-8"))
                rivals[f[:-5]] = [x.split("|")[1] for x in (pr.get("rivals") or []) if "|" in x]
            except Exception:
                pass

    def card(t):
        row = rows[t]
        return [t, row[ci["n"]], row[ci["price"]], row[ci["s_value"]], row[ci["s_future"]], row[ci["s_past"]],
                row[ci["s_health"]], row[ci["s_capital"]], row[ci["s_total"]], row[ci["pe"]]]
    out = {}
    for t, row in rows.items():
        picks = []
        for x in rivals.get(t, []):
            if x in rows and x != t and x not in picks:
                picks.append(x)
        for _, x in ind.get(row[ci["industry"]], []):
            if len(picks) >= 4:
                break
            if x != t and x not in picks:
                picks.append(x)
        # magnets: 2 for most stocks, 1 when the industry already filled the strip; skip the stock itself
        mag = [m for m in MAGNETS if m != t and m not in picks and m in rows]
        for m in mag:
            if len(picks) >= 6:
                break
            picks.append(m)
        out[t] = [card(x) for x in picks[:6]]
    rd = os.path.join(OUT, "related")
    os.makedirs(rd, exist_ok=True)
    for t, cards in out.items():          # one small file per stock (~0.5 KB) instead of one 2 MB file
        with open(os.path.join(rd, t + ".json"), "w") as f:
            json.dump(cards, f, separators=(",", ":"))
    log("related strips:", len(out))


TAG_DIAG = {}
DEBT_DIAG = {}   # debt-like balance-sheet tag -> tickers whose latest annual row has no debt figure (see _debt_diag)


def _tag_diag(t, rec, facts):
    """Blank-value guard, data side: when a company's latest year has no revenue or no EPS, list the concepts its
    filing does carry that look like one (name contains Revenue/Sales/PerShare), with their latest annual value, so a
    missing tag can be added to CONCEPTS instead of the page showing a dash."""
    L = rec["annual"][-1]
    need = [k for k in ("revenue", "eps_diluted") if L.get(k) is None]
    if not need:
        return
    out = {}
    for ns, concepts in ((facts.get("facts") if isinstance(facts.get("facts"), dict) else facts) or {}).items():   # build passes doc["facts"]
        if ns == "dei":
            continue
        for name, c in concepts.items():
            if not re.search(r"Revenue|Sales|PerShare|Turnover", name):
                continue
            best = None
            for u, arr in (c.get("units") or {}).items():
                for x in arr:
                    if x.get("form") in ("10-K", "20-F", "40-F") and x.get("fp") == "FY" and x.get("end", "") >= str(L.get("fy", 0)):
                        if best is None or x["end"] > best[0]:
                            best = (x["end"], x.get("val"), u)
            if best:
                out[ns + ":" + name] = best
    TAG_DIAG[t] = {"missing": need, "fy": L.get("fy"), "candidates": dict(sorted(out.items())[:20])}


def _debt_diag(t, rec, facts):
    """23 Dec 2026: about 9,100 annual rows in about 3,300 companies have no debt figure. For a company whose latest
    annual row has none (and does report liabilities), record the balance-sheet concepts its annual report carries at
    that year end whose names look like borrowings, so the tags that are really missing from CONCEPTS["debt_*"] can be
    added with evidence: tag_diag.json key "_debt_tags" (tag -> count and example tickers). Diagnostics only."""
    try:
        L = rec["annual"][-1]
        if L.get("debt") is not None or not L.get("fy_end") or not L.get("liabilities"):
            return
        end = L["fy_end"]
        for ns, concepts in ((facts.get("facts") if isinstance(facts.get("facts"), dict) else facts) or {}).items():   # build passes doc["facts"]
            if ns in ("dei", "srt"):
                continue
            for name, c in concepts.items():
                if not re.search(r"Debt|Borrowing|NotesPayable|LoansPayable|LineOfCredit|CommercialPaper|Debenture|SeniorNotes|ConvertibleNotes", name):
                    continue
                if re.search(r"Securit|Investment|Receivable|Proceeds|Repayment|Payment|Issuance|Interest|Amortiz|Extinguish|Gain|Loss|Expense"
                             r"|FairValue|Maturit|Weighted|Rate|Covenant|Percent|Increase|Decrease|Number|Discount|Premium|Cost|Fee|Available|Capacity"
                             r"|Held|Undrawn|Undiscounted|Provision|Doubtful|BadDebt|Reserve|Collateral|FaceAmount|ConversionPrice|Repurchase|NetDebt", name):
                    continue
                for u, arr in (c.get("units") or {}).items():
                    if any(x.get("end") == end and not x.get("start") and x.get("val")
                           and x.get("form") in ("10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A") for x in arr):
                        DEBT_DIAG.setdefault(ns + ":" + name, []).append(t)
                        break
    except Exception as e:
        log("debt diag failed", t, repr(e)[:80])

def main():
    os.makedirs(os.path.join(OUT, "stocks"), exist_ok=True)
    log("downloading ticker map")
    tickers = json.loads(fetch("https://www.sec.gov/files/company_tickers.json"))
    by_cik = defaultdict(list)
    for v in tickers.values():
        by_cik[int(v["cik_str"])].append({"ticker": v["ticker"], "title": v["title"]})
    log("companies with tickers:", len(by_cik))

    log("downloading companyfacts.zip (about 1.2 GB)")
    zpath = os.path.join(os.environ.get("RUNNER_TEMP", "/tmp"), "companyfacts.zip")
    req = urllib.request.Request("https://www.sec.gov/Archives/edgar/daily-index/xbrl/companyfacts.zip",
                                 headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=1800) as r, open(zpath, "wb") as f:
        while True:
            chunk = r.read(8 << 20)
            if not chunk:
                break
            f.write(chunk)
    log("downloaded", os.path.getsize(zpath) // 1_000_000, "MB")
    zf = zipfile.ZipFile(zpath)

    import shutil
    # tickers that had a record in the previous build: finish() keeps a second share class of theirs inside a
    # wider market-cap band, so a class near the edge (FOXA at 1.4x FOX, KELYB) does not flip in and out hourly
    try:
        PREV_STOCKS.update(fn[:-5] for fn in os.listdir(os.path.join(OUT, "stocks")) if fn.endswith(".json"))
    except OSError:
        pass
    shutil.rmtree(os.path.join(OUT, "stocks"), ignore_errors=True)
    os.makedirs(os.path.join(OUT, "stocks"), exist_ok=True)
    load_fx()
    market = load_market()
    # 23 Dec 2026: SEC's ticker map listed White Mountains only as WTM.BH (its Bermuda line), so WTM lost its page. A
    # suffixed SEC ticker whose base ticker trades here, while the base is missing from the map and the suffixed one has
    # no market data, goes back to the base ticker.
    _sec_t = {e["ticker"] for es in by_cik.values() for e in es}
    for es in by_cik.values():
        for e in es:
            _t = e["ticker"]
            _b = _t.split(".")[0] if "." in _t else None
            if _b and _b not in _sec_t and _t not in market and _b in market:
                log("suffixed SEC ticker back to its listing:", _t, "->", _b)
                e["ticker"] = _b
                _sec_t.add(_b)
    load_estimates()
    recs, done, skipped = [], 0, 0
    seen_cik, why = set(), {}
    for name in zf.namelist():
        m = re.match(r"CIK(\d+)\.json$", name)
        if not m:
            continue
        cik = int(m.group(1))
        if cik not in by_cik or cik in PRED_NOTES_ONLY:
            continue
        if LIMIT and done >= LIMIT:
            break
        try:
            doc = json.loads(zf.read(name))
        except Exception as e:
            log("bad json", name, e)
            continue
        facts = doc.get("facts", {})
        if cik in FRESH:
            # filed today: the nightly bulk file does not have it yet, the per-company API does (minutes after filing)
            try:
                facts = json.loads(fetch("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json" % cik)).get("facts", {}) or facts
                FRESH_OK.add(cik)
                time.sleep(0.12)
            except Exception as e:
                log("fresh facts failed", cik, e)
        seen_cik.add(cik)
        pred = PREDECESSOR.get(cik)
        if pred:
            try:
                old = json.loads(zf.read("CIK%010d.json" % pred)).get("facts", {})
                for ns, tags in old.items():
                    for name, node in tags.items():
                        cur = facts.setdefault(ns, {}).setdefault(name, {"units": {}})
                        for u, arr in node.get("units", {}).items():
                            cur.setdefault("units", {})
                            cur["units"][u] = arr + cur["units"].get(u, [])
                log("merged predecessor", pred, "into", cik)
            except Exception as e:
                log("predecessor merge failed", cik, e)
        for entry in by_cik[cik]:
            # one listing can have several share classes (GOOGL/GOOG): same data, both tickers
            try:
                rec = build_company(cik, entry, facts)
                if rec and rec.get("annual"):
                    _tag_diag(entry["ticker"], rec, facts)
                    _debt_diag(entry["ticker"], rec, facts)
            except Exception as e:
                log("build error", entry["ticker"], repr(e)[:200])
                why[entry["ticker"]] = "error: " + repr(e)[:120]
                rec = None
            if not rec:
                skipped += 1
                why.setdefault(entry["ticker"], "no usable annual data")
                try:
                    nl = newlist_extract(cik, entry, facts)
                    if nl:
                        NEWLIST[entry["ticker"]] = nl
                except Exception as e:
                    log("newlist extract failed", entry["ticker"], repr(e)[:120])
                continue
            recs.append(rec)
            done += 1
            if done % 500 == 0 and done:
                log("processed", done)

    # large listed companies that did not make it into the data set, with the reason (data/missing.json)
    built = {r["ticker"] for r in recs}
    t2cik = {e["ticker"]: c for c, es in by_cik.items() for e in es}
    miss = []
    for t, mk in market.items():
        if (mk.get("mcap") or 0) < 2e9 or t in built:
            continue
        reason = why.get(t) or ("not in SEC ticker map" if t not in t2cik else
                               ("no companyfacts file" if t2cik[t] not in seen_cik else "unknown"))
        miss.append({"t": t, "mcap": round(mk["mcap"]), "why": reason, "cik": t2cik.get(t)})
    miss.sort(key=lambda x: -x["mcap"])
    with open(os.path.join(OUT, "missing.json"), "w") as f:
        json.dump(miss, f, indent=0)
    # recent listings without a first annual report (SpaceX, new spin-offs): quarterly facts from their 10-Qs, so the
    # site can show a reduced page until the first 10-K arrives (data/newlist/<T>.json)
    nd = os.path.join(OUT, "newlist")
    os.makedirs(nd, exist_ok=True)
    keep = set()
    # Who gets a reduced page (22 Dec 2026): until today only companies worth $5B+ from the missing list did, so 38 of the
    # 53 IPOs on the 2026 IPO page had no stock page at all. Now: every skipped company worth $2B+, and every listing of
    # this year or last year worth $300M+ (blank-check shells excluded), as long as it has quarterly figures or a seed.
    seed_dir = os.path.join(OUT, "newlist_seed")
    seeds = {fn[:-5] for fn in (os.listdir(seed_dir) if os.path.isdir(seed_dir) else []) if fn.endswith(".json")}
    this_year = dt.datetime.now(dt.timezone.utc).year
    for t_ in sorted((set(NEWLIST) | seeds) - built):
        try:
            mk_ = market.get(t_) or {}
            cap = mk_.get("mcap") or 0
            try:
                recent = int(str(mk_.get("ipo") or 0)[:4]) >= this_year - 1
            except ValueError:
                recent = False
            nl = NEWLIST.get(t_)
            shell = "blank check" in (mk_.get("industry") or "").lower() or "acquisition corp" in ((nl or {}).get("name") or "").lower()
            if not (cap >= 2e9 or (recent and cap >= 3e8 and not shell)):
                continue
            # hand-checked figures from data/newlist_seed/<T>.json: used when the filings give no quarters (only a
            # prospectus, or a foreign company whose 6-K results carry no XBRL) or when the seed is more recent
            if t_ in seeds:
                try:
                    sd_ = json.load(open(os.path.join(seed_dir, t_ + ".json")))
                    last_q = lambda x: max((q.get("end", "") for q in (x or {}).get("q") or []), default="")
                    if not nl or last_q(sd_) > last_q(nl):
                        nl = sd_
                except Exception as e:
                    log("newlist seed unreadable", t_, e)
            if not nl:
                continue
            nl = dict(nl, ticker=t_, market=mk_, mcap=round(cap))
            with open(os.path.join(nd, t_ + ".json"), "w") as f:
                json.dump(nl, f, separators=(",", ":"))
            keep.add(t_ + ".json")
        except Exception as e:
            log("newlist write failed", t_, repr(e)[:120])
    for fn in os.listdir(nd):
        if fn not in keep:
            os.remove(os.path.join(nd, fn))
    # search list for the tools (web/stock.html): recent listings are not in index.json, so a search for them found nothing
    try:
        nli = []
        for fn in keep:
            j = json.load(open(os.path.join(nd, fn)))
            nli.append((-(j.get("mcap") or 0), {"t": j["ticker"], "n": re.sub(r"\s+", " ", j.get("name") or j["ticker"]).strip()}))
        with open(os.path.join(OUT, "newlist_index.json"), "w") as f:
            json.dump([x for _, x in sorted(nli, key=lambda x: x[0])], f, ensure_ascii=False, separators=(",", ":"))
    except Exception as e:
        log("newlist index failed", repr(e)[:120])
    log("new listings (quarterly only):", sorted(keep))
    log("large companies missing:", len(miss), [(m["t"], m["why"]) for m in miss[:30]])
    finish(recs, market)
    TAG_DIAG["_debt_tags"] = {k: {"n": len(v), "ex": sorted(set(v))[:8]}
                              for k, v in sorted(DEBT_DIAG.items(), key=lambda kv: -len(kv[1]))[:80]}
    with open(os.path.join(OUT, "tag_diag.json"), "w") as f:
        json.dump(TAG_DIAG, f, indent=0, sort_keys=True)
    with open(os.path.join(OUT, "meta.json"), "w") as f:
        json.dump({"built": dt.datetime.now(dt.timezone.utc).isoformat(), "stocks": done, "skipped": skipped,
                   "source": "SEC EDGAR", "version": 2}, f)
    log("done. stocks:", done, "skipped (no usable annual data):", skipped, "fresh SEC facts:", len(FRESH_OK), "of", len(FRESH))


if __name__ == "__main__":
    main()
