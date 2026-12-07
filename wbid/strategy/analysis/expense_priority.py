"""WBID 2027 expense priority and funding-gap actions (Est.).

Reads the 2027 Mgmt Base cost lines from ../../data/wbid_pnl_2021_2027.csv,
assigns each line a priority tier, applies the savings assumptions below,
and writes data/expense_priority_2027.csv and data/funding_actions_2027.csv.
All savings and new-revenue figures are estimates (Est.), not management numbers.
"""
import csv, pathlib

HERE = pathlib.Path(__file__).resolve().parent
PNL = HERE.parent.parent / "data" / "wbid_pnl_2021_2027.csv"
OUT = HERE.parent / "data"

rows = {r["line"]: r for r in csv.DictReader(open(PNL))}
lines = ["personnel", "upkeep_maintenance", "utilities", "marketing", "tax",
         "group_management_fee", "office", "travel", "charity_moe",
         "communication", "bank"]

# tier, action, estimated 2027 saving (US$), method
policy = {
    "personnel": ("2 Protect, phase", "Keep sales and facility core. Start the second new hire only when 1,500 m2 is under LOI (target Q3).",
                  round((63718 - 40899) / 2 / 12 * 6), "Half of the 2027 increase over 2026e is one hire; delay it 6 months"),
    "upkeep_maintenance": ("3 Optimise", "Split into safety and tenant-facing work (do) and cosmetic work (defer to Building 9 decision). Tender the maintenance contract.",
                           round(49187 * 0.20), "20% of the line, since 2027 is +88% on 2026e"),
    "utilities": ("4 Recover", "Extend cost-plus-10% recharge to common areas and fuel; meter every unit; quote rooftop solar PPA (no capex).",
                  3000, "Common-area share recovered from tenants (judgement)"),
    "marketing": ("1 Protect, refocus", "Hold at $12.4k but move it to conversion: digital lead gen, site tours, ID/MY roadshow. Every dollar tracked to m2 under LOI.",
                  0, "Budget held"),
    "tax": ("5 Fixed", "Compliance; check eligibility for SME and QIP incentives.", 0, "Fixed"),
    "group_management_fee": ("5 Fixed", "Group charge; ask group to bundle legal, HR and IT support into it.", 0, "Fixed"),
    "office": ("3 Optimise", "Run admin from the Business Center; share supplies with tenants' service desk.", 0, "Small line"),
    "travel": ("1 Protect, refocus", "Fund two outreach trips: Kuala Lumpur (MIHAS, Sep) and Jakarta.", 0, "Budget held"),
    "charity_moe": ("5 Fixed", "Keep as community licence to operate.", 0, "Fixed"),
    "communication": ("5 Fixed", "", 0, "Fixed"),
    "bank": ("5 Fixed", "", 0, "Fixed"),
}

total = sum(float(rows[l]["2027_budget"]) for l in lines)
out = []
for l in lines:
    b = float(rows[l]["2027_budget"])
    tier, action, saving, method = policy[l]
    out.append({"line": l.replace("_", " "), "budget_2027": round(b), "share_pct": round(100 * b / total, 1),
                "vs_2026e_pct": round(100 * (b / float(rows[l]["2026_estimate"]) - 1)) if float(rows[l]["2026_estimate"]) else "",
                "tier": tier, "action": action, "saving_est": saving, "saving_method": method})
with open(OUT / "expense_priority_2027.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
savings = sum(r["saving_est"] for r in out)

# New revenue streams in 2027 (Est., net contribution after direct cost)
new_streams = [
    ("SME micro-suites and hot desks in the Business Center", 3600, "10 desks x $60/month x 6 months"),
    ("Halal and food-compliance service desk with HPC", 4500, "15 SMEs x $300 per licensing or halal file"),
    ("Training, buyer days and sponsor fees", 4000, "4 events x $1,000 net sponsorship"),
    ("Service charge on new leases", 1000, "$0.20/m2/month on new 2027 leases"),
]
gross_new = sum(v for _, v, _ in new_streams)
net_new = round(gross_new * 0.5)  # 50% direct cost and ramp-up haircut (judgement)
gap_close = savings + net_new

scen = {"Downside": (93000, 136000), "Base": (108489, 114000), "Upside": (127059, 104000)}
with open(OUT / "funding_actions_2027.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item", "usd", "note"])
    for r in out:
        if r["saving_est"]:
            w.writerow([f"Saving: {r['line']}", r["saving_est"], r["saving_method"]])
    for n, v, note in new_streams:
        w.writerow([f"New revenue (gross): {n}", v, note])
    w.writerow(["New revenue net contribution (50% haircut)", net_new, "judgement"])
    w.writerow(["Total gap closed", gap_close, "savings + net new revenue"])
with open(OUT / "scenarios_2027.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scenario", "revenue", "shareholder_funding", "funding_after_actions"])
    for k, (rev, fund) in scen.items():
        w.writerow([k, rev, fund, round((fund - gap_close) / 1000) * 1000])

print("cash cost", round(total), "savings", savings, "gross new", gross_new, "net new", net_new, "gap closed", gap_close)
