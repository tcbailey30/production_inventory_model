
# IMSE 780 — Munitions Resource Allocation and Production Planning

## Project Overview

This project develops a deterministic Integer Linear Programming (ILP) model to evaluate multi-period production and inventory planning.

The model considers four fictional products (P1–P4) over four quarters of Fiscal Year 2027. The objective is to minimize production and inventory holding costs while satisfying demand, production capacity, budget, and minimum inventory reserve requirements.

The project is motivated by munitions resource allocation challenges. All numerical inputs, including production capacities, demand, inventories, and costs, are synthetic and do not represent actual military data.

## Repository Contents

| File | Description |
|---|---|
| `IMSE780_Production_Inventory_Model.py` | Python implementation of the baseline ILP model |
| `IMSE780_FY2027_Model_Inputs.csv` | Baseline production and inventory parameters |
| `FY2027_Baseline_Demand_By_Category.csv` | Synthetic demand data by product and category |
| `fictional_demand_shocks.csv` | Increased-demand scenarios used in sensitivity analysis |
| `results/` | Baseline and sensitivity analysis results |

### Results Files

The `results` folder contains:

| File | Description |
|---|---|
| `scenario_comparison.csv` | Summary of all four demand scenarios |
| `fixed_production_quarterly_inventory.csv` | Quarterly inventory under fixed production |
| `fixed_production_product_inventory.csv` | Product-level inventory and reserve verification |
| `optimized_production_inventory.csv` | Reoptimized production and inventory schedules |
| `optimized_quarterly_budget.csv` | Quarterly spending and budget verification |

## Mathematical Model

### Decision Variables

- \(x_{it}\): Quantity of product \(i\) produced during quarter \(t\)
- \(S_{it}\): Ending inventory of product \(i\) during quarter \(t\)

Both decision variables are nonnegative integers.

### Objective Function

Minimize total production and inventory holding costs:

$$
\min Z = \sum_{i \in I}\sum_{t \in T}
(c_{it}x_{it}+h_{it}S_{it})
$$

### Constraints

The model includes:

1. Inventory balance
2. Minimum inventory reserve requirements
3. Quarterly production capacity limits
4. Quarterly budget limitations
5. Nonnegative integer decision variables

Demand must be fully satisfied, and production and inventory quantities are determined for each product and quarter.

## Computational Methodology

The model was implemented in Python using SciPy's `scipy.optimize.milp` function and the HiGHS optimization solver.

The baseline model was solved using the synthetic FY2027 dataset. Results were verified against inventory balances, production limits, reserve requirements, and quarterly budgets.

## Baseline Optimization Results

| Measure | Result |
|---|---:|
| Total demand | 376 units |
| Total production | 181 units |
| Final inventory | 35 units |
| Production cost | 1,258.00 CU |
| Inventory holding cost | 73.95 CU |
| Optimal total cost | 1,331.95 CU |

The baseline solution satisfied all modeled constraints.

## Sensitivity Analysis

Two analyses were conducted to examine the effects of increased demand.

### Analysis 1: Increased Demand with Fixed Production

The original baseline production schedule was held constant at 181 units while demand was increased.

| Scenario | Total Demand | Final Inventory |
|---|---:|---:|
| S0 — Baseline | 376 | 35 |
| S1 — Internal Increase | 385 | 26 |
| S2 — External Increase | 379 | 32 |
| S3 — Combined Increase | 388 | 23 |

Increased demand reduced ending inventory and resulted in violations of the minimum reserve requirements.

These results represent inventory calculations rather than new optimized solutions.

### Analysis 2: Increased Demand with Adjusted Production

The same demand scenarios were evaluated by allowing the ILP model to adjust production in anticipation of future requirements.

| Scenario | Production | Optimal Cost (CU) | Result |
|---|---:|---:|---|
| S0 — Baseline | 181 | 1,331.95 | Optimal |
| S1 — Internal Increase | 190 | 1,449.35 | Optimal |
| S2 — External Increase | 184 | 1,361.80 | Optimal |
| S3 — Combined Increase | N/A | N/A | Infeasible |

The model increased production in earlier quarters to maintain the required inventory reserves.

However, the combined demand scenario exceeded the available production capacity for Product P3, making the problem infeasible under the modeled constraints.

## Running the Baseline Model

The baseline model can be executed using Python 3.10 or later.

Install the required libraries:

    python3 -m pip install numpy scipy

Run the model:

    python3 IMSE780_Production_Inventory_Model.py

Results are automatically saved to the `IMSE780_Model_Results/` folder.

The sensitivity analysis results are included in the repository as CSV files. The separate sensitivity scripts and intermediate experiment files are not included in this final submission.

## Future Improvements

Potential extensions to the model include:

- Incorporating uncertainty in demand using stochastic or robust optimization
- Integrating production and transportation decisions
- Accounting for manufacturing and delivery lead times
- Prioritizing demand when resources are insufficient

These improvements could make the model more applicable to complex production and inventory planning problems.

## Project Information

**Course:** IMSE 780 — Methods of Operations Research

**Institution:** Kansas State University

**Author:** Timothy Bailey

**Academic Year:** Fall 2026

**Data:** Independently generated synthetic inputs for academic research.
