# IMSE 780 — Experiment 1: Fictional Demand Shock Sensitivity

This folder is **self-contained**: the original integer-optimization model and all required scenario input CSVs are included. No files are imported from your repository root.

## Install requirements (once)

```bash
python3 -m pip install -r requirements.txt
```

## Run all four scenarios

Open Terminal in **this `experiment_1_demand_shock` folder**, then run:

```bash
python3 run_demand_sensitivity.py
```

**Or, from your GitHub repository root**, run:

```bash
python3 sensitivity_analysis/experiment_1_demand_shock/run_demand_sensitivity.py
```

On Windows, replace `python3` with `py` if appropriate.

Output is created automatically inside this folder as `sensitivity_results/`. The primary summary is `sensitivity_results/sensitivity_comparison.csv`; the exact demand changes are shown in `sensitivity_results/demand_change_audit.csv`. The `solutions/` directory holds each scenario's production, inventory, and budget CSVs.

## Included files

| File | Role |
| --- | --- |
| `run_demand_sensitivity.py` | Runs all scenarios and exports comparisons |
| `IMSE780_Production_Inventory_Model.py` | Original ILP model, included locally for reliable import |
| `IMSE780_FY2027_Model_Inputs.csv` | Frozen baseline model inputs |
| `FY2027_Baseline_Demand_By_Category.csv` | Baseline demand by product, quarter, and demand category |
| `fictional_demand_shocks.csv` | **Edit this CSV** to adjust the illustrative demand changes |
| `requirements.txt` | Python dependencies |

## Scenario definitions

| Scenario | Fictional change | Extra units |
| --- | --- | ---: |
| S0_Baseline | No change | 0 |
| S1_Internal | P3/D3 +4 and P4/D3 +2 over Q3 and Q4 | 6 |
| S2_External | P2/D4 +1 and P3/D4 +2 over Q3 and Q4 | 3 |
| S3_Combined | Both of the above, each applied once | 9 |

The script validates category-specific changes and ensures the unchanged demand streams remain constant. All other baseline parameters are held fixed, and the model requires all demand to be satisfied. The full four-quarter plan is re-optimized with knowledge of each scenario from the outset.

**Academic use only:** P1–P4, resource levels, quantities, and costs are fabricated. The scenario results do not estimate actual missile consumption, military readiness, production capability, or wartime requirements.
