IMSE 780 — Final Fixed-Production Demand Sensitivity
====================================================

Purpose:
Measure how increased fictional demand affects inventory when production
remains at the already-solved baseline schedule. This is the FINAL sensitivity
analysis, not a change to the original optimization model.

Files:
- run_final_sensitivity.py                   (run this file)
- S0_Baseline_production_inventory.csv      (fixed production and baseline data)
- fictional_demand_shocks.csv              (the ONLY changed input)

How to run:
1. Put this folder inside your existing GitHub repository and open it in VS Code.
2. Right-click run_final_sensitivity.py and choose "Run Python File in Terminal".
   Or run in this folder: python3 run_final_sensitivity.py

No new packages or dependencies are required.

Output subfolder (created automatically): fixed_production_results/
- scenario_summary.csv        : 4-scenario demand, production, final stock, and status
- quarterly_inventory.csv     : total inventory by quarter for plotting
- product_quarter_inventory.csv : 64 product-quarter rows; reserve compliance
- reserve_violations.csv      : product-quarter records below reserve

EXPECTED RESULTS WITH SUPPLIED DATA
S0: demand 376, production 181, final inventory 35, meets reserves
S1: demand 385, production 181, final inventory 26, reserve violations
S2: demand 379, production 181, final inventory 32, reserve violations
S3: demand 388, production 181, final inventory 23, reserve violations

Important:
- All 4 scenarios use identical production, receipts, initial stock,
  capacity, and reserve floors. Only demand increases.
- Ending inventory is computed sequentially for each product each quarter.
- Reserve violations indicate a schedule that would NOT satisfy the original
  ILP reserve constraints; they are NOT optimal ILP solutions.
- No optimal costs or solver statuses are claimed for the stress-test scenarios.
- Input quantities and scenarios are fictional academic examples.
