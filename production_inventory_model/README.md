# IMSE 780 — Production and Inventory Optimization

This repository contains the final deterministic integer linear programming (ILP) model and selected results for the IMSE 780 course project. All four products (P1–P4), quantities, and cost units are fictional. The military application provides motivation, not operational input data.

## Contents

| File | Purpose |
| --- | --- |
| `IMSE780_Production_Inventory_Model.py` | Original baseline ILP implementation using SciPy/HiGHS. |
| `IMSE780_FY2027_Model_Inputs.csv` | Quarterly baseline model parameters. |
| `FY2027_Baseline_Demand_By_Category.csv` | Synthetic quarterly demand by category (used in scenario design). |
| `fictional_demand_shocks.csv` | Additional demand for S1, S2, and S3 in Q3–Q4. |
| `results/scenario_comparison.csv` | Four scenario summary: fixed-production inventory vs. reoptimized cost and feasibility. |
| `results/fixed_production_quarterly_inventory.csv` | Quarterly inventory when baseline production is held fixed. |
| `results/fixed_production_product_inventory.csv` | Product-level inventory and reserve checks with fixed production. |
| `results/optimized_production_inventory.csv` | Production and inventory schedules for feasible reoptimized scenarios S0–S2. |
| `results/optimized_quarterly_budget.csv` | Quarterly spending for feasible reoptimized scenarios S0–S2. |

## Model and results

The baseline minimizes production plus inventory holding cost subject to inventory balance, minimum reserves, product-quarter capacity limits, and quarterly budgets. All production and inventory decisions are nonnegative integers.

**Baseline:** 376 units of demand, 181 units produced, 35 units of ending inventory, and 1,331.95 fictional cost units (CU) of optimal total cost.

**Demand sensitivity:** Demand increases in Q3–Q4 for selected fictional products and categories. Two responses are compared:

1. **Fixed production:** Hold the 181-unit baseline production schedule unchanged and recalculate inventory. These are inventory stress-test calculations, not optimized solutions. Final inventory is 35, 26, 32, and 23 units for S0–S3.
2. **Reoptimized production:** Allow the same original ILP to adjust production in response to the new demand. S0, S1, and S2 are optimal, at 1,331.95, 1,449.35, and 1,361.80 CU respectively; S3 is infeasible under the modeled limits.

The S3 infeasibility follows independently from the P3 annual supply bound: opening stock 72 + receipts 28 + maximum production 94 = 194, while increased demand 181 + required reserve 14 = 195.

## Running the baseline (optional)

Install `numpy` and `scipy`, then run `python3 IMSE780_Production_Inventory_Model.py` from this folder. It writes baseline output to `IMSE780_Model_Results/`. The historical sensitivity outputs are preserved in `results/`; sensitivity runner scripts and intermediate test folders are deliberately excluded from this streamlined submission archive. **This archive does not provide an executable reproduction of the two sensitivity experiments.**

The final written report and citations are maintained separately.
