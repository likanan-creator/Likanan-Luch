"""WBID 2027 expense priority and funding-gap actions (Est.).

Reads the 2027 Mgmt Base cost lines from ../../data/wbid_pnl_2021_2027.csv,
assigns each line a priority tier, applies the savings assumptions below,
and writes data/expense_priority_2027.csv, data/funding_actions_2027.csv and
data/scenarios_2027.csv (funding figures from the Rev8 business plan model).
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

# Funding scenarios from WBID_Cluster_Business_Plan_Model_2027-2031_Rev8.xlsx (Mgmt).
# Cash result = profit after land and interest, less hidden cash costs ("Plan 2027-2031" rows 31, 44).
# The six 2027 Plan actions replace this pack's earlier estimate of new service revenue.
DEPOSITS = 29951  # HPC and Unique Noble deposits on signing Building 9 ("Plan 2027-2031" row 33)
scen = {
    # name: (2027 revenue, 2027 shareholder funding, deposits, source)
    "Downside": (93000, 113498 + (110131 - 93000), 0, "Est.: budget path with revenue at the earlier Downside"),
    "Budget path": (110131, 113498, 0, "Mgmt Rev8: existing buildings, no actions, no Building 9"),
    "Plan": (127059, 112888, DEPOSITS, "Mgmt Rev8: six actions plus Building 9 from Aug 2028"),
}
with open(OUT / "funding_actions_2027.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item", "usd", "note"])
    for r in out:
        if r["saving_est"]:
            w.writerow([f"Saving: {r['line']}", r["saving_est"], r["saving_method"]])
    w.writerow(["Total savings (Est.)", savings, "on top of the Rev8 plan; not in the model"])
    w.writerow(["Six 2027 Plan actions, profit (Mgmt)", 8861, "Rev8 '2027 Plan': +16,928 revenue, 8,067 cost; 35,108 full year"])
    w.writerow(["Deposits on signing Building 9 (Mgmt)", DEPOSITS, "HPC and Unique Noble; Plan only"])
with open(OUT / "scenarios_2027.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["scenario", "revenue", "shareholder_funding", "funding_after_actions", "funding_net_of_deposits", "source"])
    for k, (rev, fund, dep, src) in scen.items():
        after = fund - savings
        w.writerow([k, rev, fund, after, after - dep, src])

print("cash cost", round(total), "savings", savings)
