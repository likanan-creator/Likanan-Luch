"""WBID benchmarking and 2027 scenarios.

Reads the ledger P&L (wbid/data/wbid_pnl_2021_2027.csv), computes benchmark
ratios for 2021-2027, builds Downside / Base / Upside scenarios for FY2027 on
top of management's Base budget, and writes CSV outputs plus an SVG chart.

Run from the repository root:  python3 wbid/analysis/scenarios_2027.py
Only the standard library is used.
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "outputs")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- inputs
MARKET_RENT = 2.90          # US$/m2/month, ready-built factory, APS Q3 2026
MARKET_RENT_ALT = 3.05      # US$/m2/month, Phnom Penh Post, Jun 2026
LIQUINEX_M2 = 858           # signed lease area (weekly report, 28 Nov 2026)
LIQUINEX_MONTHLY_FULL = 2677  # US$/month from May 2027 (budget V4)
GROUP_FEE = 0.03            # of revenue
OVERDUE_PAYABLES = 26000    # cleared in 2027 (budget V4)
CAPEX = 25000               # K4 materials, concept design (budget V4)
OPENING_CASH, MIN_CASH = 3000, 2000

# Existing leasable space (WBID Cluster Business Proposal 2027-2031 Rev8, 24 Nov 2026,
# iCloud Documents/WBID/2026/Business proposal and plan/Claude/20261124):
# five signed leases on 2,696 m2; Logistics Center 567 m2 and Business Center 1,100 m2 vacant.
SIGNED_M2 = 2696
LOGISTICS_M2, BUSINESS_CENTER_M2 = 567, 1100
EXISTING_LEASABLE_M2 = SIGNED_M2 + LOGISTICS_M2 + BUSINESS_CENTER_M2  # 4,363
PLAN_LEASED_M2 = {2027: 3259, 2028: 3703, 2029: 3868, 2030: 4033, 2031: 4033}  # Rev8 plan path
BUILDING9_M2 = 6992  # opens Aug 2028 (Rev8 board case)

BASE = {  # FY2027 management Base (Budget Plan V4 / V3 model), US$
    "revenue": {
        "Parts Station": 29400,
        "Liquinex": 30300,
        "Halal Chicken (HPC K4)": 25678,
        "HPC Office": 5686,
        "New lease-up": 6658,
        "Utilities recharged": 10767,
    },
    "cost_ex_group_fee": 167061 - 3255,
    "upkeep": 49187,
    "utilities": 24476,
    "collection_rate": 0.95,
}

# Management's own V3 scenario values, kept for comparison.
MGMT = {"Downside": (96021, 172085, -76064, 145468),
        "Base": (108489, 167061, -58572, 113996),
        "Upside": (142813, 174719, -31906, 94506)}


def scenario(name, rev_adj, cost_adj, collection_rate, notes):
    rev = dict(BASE["revenue"])
    for k, v in rev_adj.items():
        rev[k] = rev.get(k, 0) + v
    revenue = sum(rev.values())
    cost = BASE["cost_ex_group_fee"] + sum(cost_adj.values()) + GROUP_FEE * revenue
    ebitda = revenue - cost
    collections = collection_rate * revenue
    cash_before_funding = collections - cost - OVERDUE_PAYABLES - CAPEX
    funding = max(0.0, -(cash_before_funding + OPENING_CASH - MIN_CASH))
    return {
        "scenario": name,
        "revenue": round(revenue),
        "cash_operating_cost": round(cost),
        "ebitda": round(ebitda),
        "revenue_cover_of_cash_cost": round(revenue / cost, 3),
        "collections": round(collections),
        "shareholder_funding_required": round(funding),
        "vs_current_60k_transfers": round(funding - 60000),
        "notes": notes,
        "_streams": rev,
    }


SCENARIOS = [
    scenario(
        "Downside",
        rev_adj={
            # HPC K4 start slips Mar -> Jun (Mar-May billings lost)
            "Halal Chicken (HPC K4)": -(1700 + 2563 + 2677),
            "New lease-up": -6658,                 # no new lease in 2027
            "Utilities recharged": -0.15 * 10767,  # lower tenant usage
        },
        cost_adj={"energy_price_upkeep_utilities_+5%": 0.05 * (BASE["upkeep"] + BASE["utilities"])},
        collection_rate=0.90,
        notes="Cambodia 2027 GDP ~4.0% (IMF). Oil shock persists; SME capex delayed; "
              "HPC K4 opens June; no new lease-up; collections 90%; energy-linked costs +5%.",
    ),
    scenario(
        "Base",
        rev_adj={}, cost_adj={}, collection_rate=0.95,
        notes="Cambodia 2027 GDP ~4.9% (World Bank Jun / AMRO). Management Base budget: "
              "signed leases + 60% lease-up of logistics/business centre from July.",
    ),
    scenario(
        "Upside",
        rev_adj={
            # Rev8 budget path: signed lease terms in place of V3 lease lines (incl. BGM 92 m2 billed all year)
            "Signed-lease terms incl. BGM (Rev8)": 1642,
            # Rev8 six-action 2027 improvement plan: lease the Logistics Center, small offices in the
            # Business Center, fee services, utilities recharge, faster collection
            "Six-action improvement plan (Rev8)": 16928,
        },
        # Rev8 plan opex 175,189 (= 127,059 revenue + 48,130 loss); extra marketing, agent fees, service delivery
        cost_adj={"improvement_plan_costs": 175189 - (BASE["cost_ex_group_fee"] + GROUP_FEE * 127059)},
        collection_rate=0.95,
        notes="Cambodia 2027 GDP ~5.0% (ADB). WBID's own 2027 improvement plan (Business Proposal Rev8): "
              "existing space leased rises to 3,259 m2 (75%). HPC 1,200 m2 and Unique Noble 2,000 m2 "
              "cannot fit the existing buildings and move to Building 9 from Aug 2028.",
    ),
]

WEIGHTS = {"Downside": 0.30, "Base": 0.50, "Upside": 0.20}


def read_pnl():
    with open(os.path.join(DATA, "wbid_pnl_2021_2027.csv")) as f:
        rows = list(csv.reader(f))
    cols = rows[0][1:]
    return cols, {r[0]: [float(x) for x in r[1:]] for r in rows[1:]}


def benchmarks():
    cols, p = read_pnl()
    out = []
    for i, c in enumerate(cols):
        rev, cost = p["total_revenue"][i], p["total_cash_operating_cost"][i]
        out.append({
            "period": c,
            "revenue": int(rev),
            "cash_operating_cost": int(cost),
            "ebitda": int(p["ebitda"][i]),
            "revenue_cover_of_cash_cost": round(rev / cost, 3),
            "personnel_share_of_cash_cost": round(p["personnel"][i] / cost, 3),
            "marketing_share_of_revenue": round(p["marketing"][i] / rev, 3) if rev else None,
            "interest_to_revenue_x": round(p["interest_shareholder_loans_accrued"][i] / rev, 1) if rev else None,
            "implied_leased_m2_at_market_rent": round(rev / 12 / MARKET_RENT) if rev else 0,
        })
    return out


def breakeven():
    cost = 167061
    lease_cost = cost - 10767  # utilities recharge roughly covers itself
    return {
        "liquinex_effective_rent_usd_m2_month": round(LIQUINEX_MONTHLY_FULL / LIQUINEX_M2, 2),
        "premium_vs_market_2.90": round(LIQUINEX_MONTHLY_FULL / LIQUINEX_M2 / MARKET_RENT - 1, 3),
        "premium_vs_market_3.05": round(LIQUINEX_MONTHLY_FULL / LIQUINEX_M2 / MARKET_RENT_ALT - 1, 3),
        "breakeven_leased_m2_at_2.90": round(lease_cost / 12 / MARKET_RENT / (1 - GROUP_FEE)),
        "breakeven_leased_m2_at_3.12": round(lease_cost / 12 / (LIQUINEX_MONTHLY_FULL / LIQUINEX_M2) / (1 - GROUP_FEE)),
        "existing_leasable_m2": EXISTING_LEASABLE_M2,
        "occupancy_signed_start_2027": round(SIGNED_M2 / EXISTING_LEASABLE_M2, 3),
        "occupancy_plan_2027": round(PLAN_LEASED_M2[2027] / EXISTING_LEASABLE_M2, 3),
        "occupancy_plan_2031": round(PLAN_LEASED_M2[2031] / EXISTING_LEASABLE_M2, 3),
        "breakeven_occupancy_at_3.12": round(lease_cost / 12 / (LIQUINEX_MONTHLY_FULL / LIQUINEX_M2) / (1 - GROUP_FEE) / EXISTING_LEASABLE_M2, 3),
        "breakeven_occupancy_at_2.90": round(lease_cost / 12 / MARKET_RENT / (1 - GROUP_FEE) / EXISTING_LEASABLE_M2, 3),
    }


def write_csv(path, rows):
    keys = [k for k in rows[0] if not k.startswith("_")]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def svg_chart(bench, scen, path):
    """Grouped bars: revenue vs cash cost, 2021-2027 plus scenarios."""
    labels = ["2021", "2022", "2023", "2024", "2025", "2026E"] + ["27 Down", "27 Base", "27 Up"]
    pick = [b for b in bench if b["period"] not in ("2026_budget", "2027_budget")]
    rev = [b["revenue"] for b in pick] + [s["revenue"] for s in scen]
    cost = [b["cash_operating_cost"] for b in pick] + [s["cash_operating_cost"] for s in scen]
    W, H, L, B, T = 760, 340, 60, 40, 30
    vmax = 260000
    step = (W - L - 20) / len(labels)
    bw = step * 0.35
    y = lambda v: T + (H - T - B) * (1 - v / vmax)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica,Arial,sans-serif" font-size="11">',
             f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
             f'<text x="{L}" y="18" font-size="13" font-weight="bold" fill="#1f2937">WBID revenue vs cash operating cost, US$ (2021-2026E actuals/estimate; 2027 scenarios)</text>']
    for g in range(0, vmax + 1, 50000):
        parts.append(f'<line x1="{L}" x2="{W-20}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{L-6}" y="{y(g)+4:.1f}" text-anchor="end" fill="#6b7280">{g//1000}k</text>')
    for i, lab in enumerate(labels):
        x0 = L + i * step + step * 0.12
        parts.append(f'<rect x="{x0:.1f}" y="{y(rev[i]):.1f}" width="{bw:.1f}" height="{y(0)-y(rev[i]):.1f}" fill="#2563eb"/>')
        parts.append(f'<rect x="{x0+bw+2:.1f}" y="{y(cost[i]):.1f}" width="{bw:.1f}" height="{y(0)-y(cost[i]):.1f}" fill="#f59e0b"/>')
        parts.append(f'<text x="{x0+bw:.1f}" y="{H-B+16}" text-anchor="middle" fill="#374151">{lab}</text>')
    parts.append(f'<rect x="{W-230}" y="34" width="10" height="10" fill="#2563eb"/><text x="{W-215}" y="43" fill="#374151">Revenue</text>')
    parts.append(f'<rect x="{W-150}" y="34" width="10" height="10" fill="#f59e0b"/><text x="{W-135}" y="43" fill="#374151">Cash operating cost</text>')
    parts.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts))


def main():
    bench = benchmarks()
    write_csv(os.path.join(OUT, "wbid_benchmark_ratios.csv"), bench)
    write_csv(os.path.join(OUT, "wbid_2027_scenarios.csv"), SCENARIOS)
    ev = {k: round(sum(WEIGHTS[s["scenario"]] * s[k] for s in SCENARIOS))
          for k in ("revenue", "cash_operating_cost", "ebitda", "shareholder_funding_required")}
    be = breakeven()
    with open(os.path.join(OUT, "wbid_2027_summary.txt"), "w") as f:
        f.write("Probability weights: %s\n" % WEIGHTS)
        f.write("Probability-weighted FY2027: %s\n" % ev)
        f.write("Break-even and rent benchmark: %s\n" % be)
        f.write("Management V3 scenarios (rev, cost, ebitda, funding): %s\n" % MGMT)
        for s in SCENARIOS:
            f.write("\n%s revenue streams: %s\n" % (s["scenario"], {k: round(v) for k, v in s["_streams"].items()}))
    svg_chart(bench, SCENARIOS, os.path.join(OUT, "wbid_revenue_vs_cost.svg"))
    for s in SCENARIOS:
        print({k: v for k, v in s.items() if not k.startswith("_") and k != "notes"})
    print("EV", ev)
    print("BE", be)


if __name__ == "__main__":
    main()
