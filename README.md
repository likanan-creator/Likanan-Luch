# Likanan-Luch

WBID (WorldBridge Industrial Developments) strategy work.

- [`wbid/WBID_Benchmarking_and_2027_Scenarios.md`](wbid/WBID_Benchmarking_and_2027_Scenarios.md): 2021–2026 performance benchmarked against Cambodia, Indonesia, Malaysia and the industrial-rent market, plus 2027 Downside / Base / Upside scenarios.
- `wbid/data/`: source data (WBID P&L 2021–2027, 2027 tenant schedule, macro series, growth forecasts).
- `wbid/analysis/scenarios_2027.py`: reproducible model (standard library only). Run `python3 wbid/analysis/scenarios_2027.py`.
- `wbid/outputs/`: ratios, scenario table, summary and chart produced by the script.

## WBID 2027 strategy pack

- `wbid/strategy/WBID_2027_Strategy_Pack.md`: mind map, economic outlook, market and demand analysis, SWOT, competition, ID/MY remote halal cluster, expense priorities, solutions and 2027 roadmap.
- `wbid/strategy/data/`: the tables behind it (also used by the shareable dashboard).
- `wbid/strategy/analysis/expense_priority.py`: expense tiers, savings and funding after actions.
- `wbid/strategy/dashboard/index.html`: source of the shareable mind map and demand dashboard (https://claude.ai/artifact/5KfxEpmxDMGfMmWAj7bND4). Figures rebuilt from the Rev8 business plan model on 7 Dec 2026; the published page loads the scripts as separate files s1.js to s7.js, in the order they appear here.
