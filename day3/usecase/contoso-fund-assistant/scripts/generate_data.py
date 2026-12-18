"""Generate the fictional Contoso Mutual Fund transaction data set.

Writes CSV files to data/seed/. PostgreSQL loads them automatically the first time the
container starts (see db/init/02_seed.sql). The output is deterministic: the same seed
always produces the same rows, so every participant has identical data.

    uv run python scripts/generate_data.py            # default: 1,200 investors
    uv run python scripts/generate_data.py --investors 3000

Built-in stories that make good natural-language questions:
  * 5 Nov 2026: SIP instalments presented through Coastal Bank failed with
    "Sponsor bank file rejected" (a one-day bank-side incident).
  * ELSS (CTSF) redemptions requested within the 3-year lock-in are Rejected.
  * March 2026: a quarter-end spike in Short Duration Debt Fund (CSDF) redemptions.
  * A handful of transactions submitted on 15 Dec 2026 are still Pending.

All names, numbers and identifiers are fictional. Nothing here is investment advice.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "data" / "reference"
OUT = ROOT / "data" / "seed"

START = date(2025, 1, 1)
END = date(2026, 12, 15)          # "today" in the data set
INCIDENT_DATE = date(2026, 11, 5)
INCIDENT_BANK = "Coastal Bank"
STAMP_DUTY_RATE = Decimal("0.00005")  # 0.005% on purchases

FIRST = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Krishna", "Ishaan", "Rohan",
         "Kabir", "Dhruv", "Karthik", "Nikhil", "Rahul", "Siddharth", "Varun", "Manish", "Suresh", "Ramesh",
         "Ananya", "Diya", "Aadhya", "Saanvi", "Pari", "Ira", "Myra", "Kavya", "Meera", "Nisha",
         "Priya", "Pooja", "Sneha", "Lakshmi", "Divya", "Shreya", "Asha", "Neha", "Radhika", "Tara",
         "Farhan", "Imran", "Zoya", "Sara", "Joseph", "Maria", "Anil", "Gita", "Harpreet", "Gurpreet"]
LAST = ["Sharma", "Verma", "Iyer", "Nair", "Reddy", "Rao", "Patel", "Shah", "Mehta", "Gupta",
        "Kulkarni", "Joshi", "Deshpande", "Menon", "Pillai", "Banerjee", "Chatterjee", "Das", "Bose", "Sen",
        "Singh", "Gill", "Khan", "Qureshi", "Fernandes", "D'Souza", "Thomas", "Mathew", "Agarwal", "Jain"]
CITIES = [("Mumbai", "Maharashtra", "West"), ("Pune", "Maharashtra", "West"), ("Ahmedabad", "Gujarat", "West"),
          ("Bengaluru", "Karnataka", "South"), ("Chennai", "Tamil Nadu", "South"), ("Hyderabad", "Telangana", "South"),
          ("Kochi", "Kerala", "South"), ("Delhi", "Delhi", "North"), ("Jaipur", "Rajasthan", "North"),
          ("Lucknow", "Uttar Pradesh", "North"), ("Chandigarh", "Chandigarh", "North"), ("Kolkata", "West Bengal", "East"),
          ("Bhubaneswar", "Odisha", "East"), ("Guwahati", "Assam", "East")]
BANKS = ["Coastal Bank", "Northern Trust Bank", "Harbour Bank", "Union Co-operative Bank", "Metro City Bank"]
DIST_TYPES = ["Bank", "National Distributor", "Independent Financial Advisor", "Online Platform"]
CHANNELS = ["Mobile App", "Website", "Branch", "Distributor Platform"]

# Scheme behaviour used by the generator (not stored): annual drift and daily volatility of NAV.
NAV_MODEL = {"CBEF": (0.12, 0.010), "CSDF": (0.07, 0.0008), "CBAF": (0.10, 0.005), "CTSF": (0.13, 0.011)}
SCHEME_WEIGHTS = {"CBEF": 0.35, "CSDF": 0.20, "CBAF": 0.25, "CTSF": 0.20}


def money(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def units4(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def business_days(start: date, end: date):
    d = start
    while d <= end:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)


def next_business_day(d: date) -> date:
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name:<24} {len(rows):>7,} rows")


def build_navs(rng: random.Random, schemes: list[dict]) -> dict[tuple[str, str], dict[date, Decimal]]:
    """Daily NAVs. The last 11 business days equal the Day 2 nav_history.csv exactly; earlier
    values are a random walk backwards from 1 Dec 2026."""
    anchor: dict[tuple[str, str], dict[date, Decimal]] = {}
    with open(REF / "nav_anchor_dec2026.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["scheme_code"], row["plan"])
            anchor.setdefault(key, {})[date.fromisoformat(row["date"])] = Decimal(row["nav"])

    navs: dict[tuple[str, str], dict[date, Decimal]] = {}
    days = list(business_days(START, END))
    for s in schemes:
        drift, vol = NAV_MODEL[s["scheme_code"]]
        for plan in ("Regular", "Direct"):
            key = (s["scheme_code"], plan)
            series = dict(anchor[key])
            first_anchor = min(series)
            value = float(series[first_anchor])
            for d in reversed([d for d in days if d < first_anchor]):
                daily = drift / 250 + rng.gauss(0, vol)
                # March 2026 debt-market wobble for the CSDF redemption story
                if s["scheme_code"] == "CSDF" and date(2026, 3, 9) <= d <= date(2026, 3, 20):
                    daily -= 0.0006
                value = value / (1 + daily)
                series[d] = Decimal(str(round(value, 4)))
            navs[key] = series
    return navs


def nav_on(navs, scheme: str, plan: str, d: date) -> tuple[date, Decimal]:
    nd = next_business_day(d)
    if nd > END:
        nd = END
    return nd, navs[(scheme, plan)][nd]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--investors", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    rng = random.Random(args.seed)

    master = json.loads((REF / "fund_master.json").read_text(encoding="utf-8"))["schemes"]
    by_code = {s["scheme_code"]: s for s in master}
    print("Writing data/seed/ ...")

    write_csv("schemes.csv",
              ["scheme_code", "scheme_name", "category", "riskometer", "benchmark", "fund_manager", "launch_date",
               "exit_load_pct", "exit_load_days", "lock_in_years", "min_lumpsum", "min_sip_monthly",
               "ter_regular_pct", "ter_direct_pct"],
              [[s["scheme_code"], s["scheme_name"], s["category"], s["riskometer"], s["benchmark"], s["fund_manager"],
                s["launch_date"], s["exit_load"]["rate_pct"], s["exit_load"]["within_days"], s["lock_in_years"],
                s["min_lumpsum"], s["min_sip_monthly"], s["ter_regular_pct"], s["ter_direct_pct"]] for s in master])

    navs = build_navs(rng, master)
    write_csv("nav_history.csv", ["scheme_code", "plan", "nav_date", "nav"],
              [[k[0], k[1], d.isoformat(), f"{v:.4f}"] for k, series in navs.items() for d, v in sorted(series.items())])

    branches = []
    for i, (city, state, region) in enumerate(CITIES, start=1):
        branches.append([f"BR{i:03d}", f"Contoso Investor Centre {city}", city, state, region])
    write_csv("branches.csv", ["branch_code", "branch_name", "city", "state", "region"], branches)
    branch_by_city = {b[2]: b[0] for b in branches}

    distributors = []
    dist_names = ["Prime Wealth", "Lotus Advisors", "BlueRiver Investments", "Sahyadri Finserv", "Ganga Capital",
                  "Coastal Bank Wealth Desk", "Metro City Bank Investments", "FinNest Online", "SmartSIP Platform",
                  "Kaveri Financial Services", "Northstar Planners", "Deccan Money Partners"]
    for i, name in enumerate(dist_names, start=1):
        dtype = "Bank" if "Bank" in name else ("Online Platform" if name in ("FinNest Online", "SmartSIP Platform")
                                               else rng.choice(DIST_TYPES[1:3]))
        distributors.append([f"ARN-{10400 + i * 37}", name, dtype, rng.choice(CITIES)[0]])
    write_csv("distributors.csv", ["arn_code", "distributor_name", "distributor_type", "city"], distributors)

    investors, folios, sips, txns = [], [], [], []
    holdings: dict[str, list[tuple[date, Decimal]]] = {}  # folio -> purchase lots (date, units)
    txn_seq = 0

    def new_txn(folio, sip_id, ttype, d, amount, units, nav, nav_date, load, stamp, channel, pay, status, reason=""):
        nonlocal txn_seq
        txn_seq += 1
        txns.append([f"TXN{txn_seq:09d}", folio, sip_id or "", ttype, d.isoformat(),
                     nav_date.isoformat() if nav_date else "", f"{amount:.2f}",
                     f"{units:.4f}" if units is not None else "", f"{nav:.4f}" if nav is not None else "",
                     f"{load:.2f}", f"{stamp:.2f}", channel, pay, status, reason])

    def buy(folio, scheme, plan, d, amount, ttype, channel, pay, sip_id=None):
        nav_date, nav = nav_on(navs, scheme, plan, d)
        stamp = money(amount * STAMP_DUTY_RATE)
        units = units4((amount - stamp) / nav)
        holdings.setdefault(folio, []).append((d, units))
        new_txn(folio, sip_id, ttype, d, amount, units, nav, nav_date, Decimal(0), stamp, channel, pay, "Processed")
        return units

    folio_seq = 0
    sip_seq = 0
    for n in range(1, args.investors + 1):
        inv_id = f"INV{100000 + n}"
        city, state, _ = rng.choice(CITIES)
        since = START - timedelta(days=rng.randint(0, 2400))
        risk = rng.choices(["Conservative", "Moderate", "Aggressive"], [0.25, 0.45, 0.30])[0]
        kyc = rng.choices(["Verified", "Pending", "Expired"], [0.93, 0.04, 0.03])[0]
        pan_digits = rng.randint(1000, 9999)
        investors.append([inv_id, f"{rng.choice(FIRST)} {rng.choice(LAST)}", f"XXXXX{pan_digits}X",
                          f"XXXXXX{rng.randint(1000, 9999)}", city, state, risk, kyc, since.isoformat()])

        n_folios = rng.choices([1, 2, 3], [0.55, 0.32, 0.13])[0]
        schemes_for_inv = rng.sample(list(SCHEME_WEIGHTS), k=n_folios)
        inv_folios = []
        for scheme in schemes_for_inv:
            folio_seq += 1
            folio = f"F{7000000 + folio_seq}"
            plan = rng.choices(["Regular", "Direct"], [0.6, 0.4])[0]
            arn = rng.choice(distributors)[0] if plan == "Regular" else ""
            opened = START + timedelta(days=rng.randint(0, 520))
            folios.append([folio, inv_id, scheme, plan, arn, branch_by_city[city], opened.isoformat(), "Active"])
            inv_folios.append((folio, scheme, plan, opened))
            channel_pref = "Distributor Platform" if plan == "Regular" and rng.random() < 0.6 else rng.choice(CHANNELS[:3])
            s = by_code[scheme]

            # Opening lump sum (most folios)
            if rng.random() < 0.7:
                amt = money(rng.choice([5000, 10000, 15000, 25000, 50000, 100000, 200000]))
                amt = max(amt, money(s["min_lumpsum"]))
                buy(folio, scheme, plan, opened, amt, "PURCHASE", channel_pref,
                    rng.choice(["UPI", "Net Banking", "Cheque"]))

            # SIP registration (about 65% of folios)
            if rng.random() < 0.65:
                sip_seq += 1
                sip_id = f"SIP{500000 + sip_seq}"
                monthly = money(max(s["min_sip_monthly"], rng.choice([500, 1000, 2000, 2500, 3000, 5000, 10000, 15000])))
                sip_day = rng.choice([1, 5, 10, 15, 20, 25])
                mandate = rng.choices(["NACH", "UPI AutoPay"], [0.6, 0.4])[0]
                bank = rng.choices(BANKS, [0.28, 0.22, 0.2, 0.15, 0.15])[0]
                start = opened + timedelta(days=rng.randint(0, 40))
                status = rng.choices(["Active", "Paused", "Cancelled", "Completed"], [0.78, 0.06, 0.12, 0.04])[0]
                stop = END
                end_date = ""
                if status in ("Cancelled", "Completed"):
                    stop = start + timedelta(days=rng.randint(120, 600))
                    stop = min(stop, END - timedelta(days=20))
                    end_date = stop.isoformat()
                pause_from = END - timedelta(days=rng.randint(10, 90)) if status == "Paused" else None
                sips.append([sip_id, folio, f"{monthly:.2f}", sip_day, start.isoformat(), end_date, mandate, bank,
                             status, channel_pref])

                # Monthly instalments
                y, m = start.year, start.month
                while True:
                    try:
                        due = date(y, m, sip_day)
                    except ValueError:
                        due = date(y, m, 28)
                    m += 1
                    if m == 13:
                        y, m = y + 1, 1
                    if due < start:
                        continue
                    if due > stop or (pause_from and due >= pause_from):
                        break
                    pay = "NACH" if mandate == "NACH" else "UPI"
                    if due == INCIDENT_DATE and bank == INCIDENT_BANK:
                        new_txn(folio, sip_id, "SIP", due, monthly, None, None, None, Decimal(0), Decimal(0),
                                channel_pref, pay, "Failed", "Sponsor bank file rejected")
                        continue
                    r = rng.random()
                    if r < 0.035:
                        new_txn(folio, sip_id, "SIP", due, monthly, None, None, None, Decimal(0), Decimal(0),
                                channel_pref, pay, "Failed", "Insufficient funds in bank account")
                    elif r < 0.045:
                        reason = "Mandate expired" if mandate == "NACH" else "UPI AutoPay mandate revoked by investor"
                        new_txn(folio, sip_id, "SIP", due, monthly, None, None, None, Decimal(0), Decimal(0),
                                channel_pref, pay, "Failed", reason)
                    elif due >= date(2026, 12, 15):
                        new_txn(folio, sip_id, "SIP", due, monthly, None, None, None, Decimal(0), Decimal(0),
                                channel_pref, pay, "Pending", "")
                    else:
                        buy(folio, scheme, plan, due, monthly, "SIP", channel_pref, pay, sip_id)

            # Additional purchases
            for _ in range(rng.choices([0, 1, 2, 3], [0.5, 0.3, 0.15, 0.05])[0]):
                d = opened + timedelta(days=rng.randint(20, max(21, (END - opened).days)))
                amt = money(rng.choice([1000, 2000, 5000, 10000, 25000, 50000]))
                if rng.random() < 0.02:
                    new_txn(folio, None, "PURCHASE", d, money(500), None, None, None, Decimal(0), Decimal(0),
                            channel_pref, "UPI", "Rejected", "Amount below scheme minimum")
                    continue
                if kyc != "Verified" and rng.random() < 0.5:
                    new_txn(folio, None, "PURCHASE", d, amt, None, None, None, Decimal(0), Decimal(0),
                            channel_pref, "Net Banking", "Rejected", "KYC not compliant")
                    continue
                if rng.random() < 0.01:
                    new_txn(folio, None, "PURCHASE", d, amt, None, None, None, Decimal(0), Decimal(0),
                            "Branch", "Cheque", "Failed", "Cheque returned unpaid")
                    continue
                buy(folio, scheme, plan, d, amt, "PURCHASE", channel_pref, rng.choice(["UPI", "Net Banking"]))

        # Redemptions (partial), more likely for debt; quarter-end spike in March 2026 for CSDF
        for folio, scheme, plan, opened in inv_folios:
            s = by_code[scheme]
            n_red = rng.choices([0, 1, 2], [0.6, 0.3, 0.1])[0]
            if scheme == "CSDF" and rng.random() < 0.35:
                n_red += 1
                spike = True
            else:
                spike = False
            for k in range(n_red):
                if spike and k == n_red - 1:
                    d = date(2026, 3, rng.randint(10, 31))
                else:
                    d = opened + timedelta(days=rng.randint(30, max(31, (END - opened).days)))
                if d > END - timedelta(days=1):
                    d = END - timedelta(days=1)
                lots = [lot for lot in holdings.get(folio, []) if lot[0] < d]
                held = sum((u for _, u in lots), Decimal(0))
                if held <= 0:
                    continue
                nav_date, nav = nav_on(navs, scheme, plan, d)
                if s["lock_in_years"] and all((d - ld).days < 365 * s["lock_in_years"] for ld, _ in lots):
                    gross = money(held * Decimal("0.5") * nav)
                    new_txn(folio, None, "REDEMPTION", d, gross, None, None, None, Decimal(0), Decimal(0),
                            rng.choice(CHANNELS), "Not applicable", "Rejected", "Units under lock-in")
                    continue
                if s["lock_in_years"]:
                    continue  # keep ELSS simple: only show the lock-in rejection story
                frac = Decimal(str(rng.choice([0.2, 0.3, 0.5, 0.75])))
                red_units = units4(held * frac)
                gross = money(red_units * nav)
                # Exit load: applies to units bought within exit_load_days (FIFO simplification: oldest lot age)
                newest_age = min((d - ld).days for ld, _ in lots)
                load = Decimal(0)
                if s["exit_load"]["rate_pct"] and newest_age < s["exit_load"]["within_days"]:
                    load = money(gross * Decimal(str(s["exit_load"]["rate_pct"])) / 100)
                # reduce holdings FIFO
                remaining = red_units
                new_lots = []
                for ld, u in sorted(holdings[folio]):
                    if remaining > 0 and ld < d:
                        take = min(u, remaining)
                        remaining -= take
                        if u - take > 0:
                            new_lots.append((ld, u - take))
                    else:
                        new_lots.append((ld, u))
                holdings[folio] = new_lots
                status, reason = "Processed", ""
                if d >= date(2026, 12, 14):
                    status = "Pending"
                new_txn(folio, None, "REDEMPTION", d, gross - load, red_units, nav, nav_date, load, Decimal(0),
                        rng.choice(CHANNELS), "Not applicable", status, reason)

        # Occasional switch between two of the investor's folios (same plan only)
        if len(inv_folios) >= 2 and rng.random() < 0.15:
            (f_out, s_out, p_out, o_out), (f_in, s_in, p_in, o_in) = rng.sample(inv_folios, 2)
            if p_out == p_in and s_out != "CTSF":
                d = max(o_out, o_in) + timedelta(days=rng.randint(60, 300))
                lots = [lot for lot in holdings.get(f_out, []) if lot[0] < d]
                held = sum((u for _, u in lots), Decimal(0))
                if d < END and held > 0:
                    nav_date, nav_o = nav_on(navs, s_out, p_out, d)
                    out_units = units4(held * Decimal("0.4"))
                    value = money(out_units * nav_o)
                    holdings[f_out] = [(ld, u * Decimal("0.6")) for ld, u in holdings[f_out]]
                    new_txn(f_out, None, "SWITCH_OUT", d, value, out_units, nav_o, nav_date, Decimal(0), Decimal(0),
                            "Website", "Not applicable", "Processed")
                    _, nav_i = nav_on(navs, s_in, p_in, d)
                    in_units = units4(value / nav_i)
                    holdings.setdefault(f_in, []).append((d, in_units))
                    new_txn(f_in, None, "SWITCH_IN", d, value, in_units, nav_i, nav_date, Decimal(0), Decimal(0),
                            "Website", "Not applicable", "Processed")

    write_csv("investors.csv", ["investor_id", "full_name", "pan_masked", "mobile_masked", "city", "state",
                                "risk_profile", "kyc_status", "investor_since"], investors)
    write_csv("folios.csv", ["folio_no", "investor_id", "scheme_code", "plan", "arn_code", "branch_code",
                             "opened_on", "status"], folios)
    write_csv("sip_registrations.csv", ["sip_id", "folio_no", "monthly_amount", "sip_day", "start_date", "end_date",
                                        "mandate_type", "sponsor_bank", "status", "registered_channel"], sips)

    txns.sort(key=lambda r: (r[4], r[0]))
    for i, row in enumerate(txns, start=1):  # renumber so IDs follow transaction date
        row[0] = f"TXN{i:09d}"
    write_csv("transactions.csv", ["txn_id", "folio_no", "sip_id", "txn_type", "txn_date", "nav_date", "amount",
                                   "units", "nav", "exit_load_amount", "stamp_duty", "channel", "payment_mode",
                                   "status", "failure_reason"], txns)
    print("Done. Restart PostgreSQL with a fresh volume to load it:  docker compose down -v && docker compose up -d")


if __name__ == "__main__":
    main()
