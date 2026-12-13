"""IMSE 780: final fixed-production demand sensitivity (fictional data only).

Only DEMAND changes.  Quarterly production, beginning stock, scheduled receipts,
capacity, and reserve floors come directly from the original baseline schedule.
This is an inventory stress test, NOT a new optimization/optimal cost calculation.

Run from anywhere: python3 run_final_sensitivity.py
Or right-click this file in VS Code -> Run Python File in Terminal.
Requires only the Python standard library; inputs are stored beside this script.
"""

import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "fixed_production_results"
BASELINE = HERE / "S0_Baseline_production_inventory.csv"
SHOCKS = HERE / "fictional_demand_shocks.csv"
QUARTERS = ("FY Q1", "FY Q2", "FY Q3", "FY Q4")
SCENARIOS = ("S0_Baseline", "S1_Internal", "S2_External", "S3_Combined")
PRODUCTS = ("P1", "P2", "P3", "P4")


def load_csv(path):
    if not path.is_file():
        raise FileNotFoundError(f"Required file missing beside script: {path.name}")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(name, rows, columns):
    RESULTS.mkdir(parents=True, exist_ok=True)
    with (RESULTS / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def whole_number(value, name):
    n = int(value)
    if str(n) != str(value).strip():
        raise ValueError(f"Expected integer for {name}; got {value!r}")
    return n


def main():
    schedule_rows = load_csv(BASELINE)
    shocks = load_csv(SHOCKS)
    schedule = {}
    for row in schedule_rows:
        key = (row["product"], row["quarter"])
        if key in schedule:
            raise ValueError(f"Duplicate baseline row: {key}")
        schedule[key] = row
    if set(schedule) != {(p, q) for p in PRODUCTS for q in QUARTERS}:
        raise ValueError("Baseline must contain exactly P1–P4 and FY Q1–FY Q4 (16 rows).")

    # Validate that the supplied baseline is the agreed fixed schedule.
    baseline_production = sum(whole_number(row["production"], "production") for row in schedule_rows)
    baseline_demand = sum(whole_number(row["demand_satisfied"], "demand") for row in schedule_rows)
    if baseline_production != 181 or baseline_demand != 376:
        raise ValueError("Baseline file does not match the accepted 181-production/376-demand model.")

    increments = defaultdict(lambda: defaultdict(int))
    allowed = {
        "S1_Internal": {("P3", "D3"), ("P4", "D3")},
        "S2_External": {("P2", "D4"), ("P3", "D4")},
    }
    for row in shocks:
        scenario, product, quarter = row["scenario"], row["product"], row["quarter"]
        category = row["demand_category"]
        if scenario not in allowed or (product, category) not in allowed[scenario]:
            raise ValueError(f"Unexpected scenario or fictional category in shock: {row}")
        if quarter not in ("FY Q3", "FY Q4"):
            raise ValueError(f"Demand increases should be in Q3/Q4 only: {row}")
        additional = whole_number(row["additional_units"], "additional_units")
        if additional < 0:
            raise ValueError("Demand increase cannot be negative.")
        increments[scenario][(product, quarter)] += additional

    # S3 combines S1 and S2, each added exactly once to the ORIGINAL baseline.
    for source in ("S1_Internal", "S2_External"):
        for key, amount in increments[source].items():
            increments["S3_Combined"][key] += amount

    details, quarters, summaries, violations = [], [], [], []
    for scenario in SCENARIOS:
        inventory = {p: whole_number(schedule[(p, "FY Q1")]["beginning_inventory"],
                                     "beginning_inventory") for p in PRODUCTS}
        scenario_details = []
        scenario_quarters = []
        for quarter in QUARTERS:
            total_production = total_receipts = total_demand = 0
            total_end = total_floor = total_shortfall = 0
            for product in PRODUCTS:
                row = schedule[(product, quarter)]
                start = inventory[product]
                production = whole_number(row["production"], "production")
                receipts = whole_number(row["scheduled_receipts"], "receipts")
                original_demand = whole_number(row["demand_satisfied"], "demand")
                added_demand = increments[scenario][(product, quarter)]
                demand = original_demand + added_demand
                ending = start + production + receipts - demand
                reserve = whole_number(row["reserve_floor"], "reserve_floor")
                capacity = whole_number(row["production_capacity"], "production_capacity")
                if production > capacity:
                    raise ValueError(f"Original baseline exceeds capacity: {product}, {quarter}")
                shortfall = max(0, reserve - ending)
                detail = {
                    "scenario": scenario, "product": product, "quarter": quarter,
                    "beginning_inventory": start, "fixed_baseline_production": production,
                    "scheduled_receipts": receipts, "original_demand": original_demand,
                    "additional_demand": added_demand, "scenario_demand": demand,
                    "ending_inventory": ending, "reserve_floor": reserve,
                    "reserve_shortfall": shortfall,
                    "reserve_met": "YES" if shortfall == 0 else "NO",
                }
                scenario_details.append(detail)
                if shortfall:
                    violations.append(detail.copy())
                inventory[product] = ending
                total_production += production
                total_receipts += receipts
                total_demand += demand
                total_end += ending
                total_floor += reserve
                total_shortfall += shortfall
            scenario_quarters.append({
                "scenario": scenario, "quarter": quarter,
                "fixed_production": total_production,
                "scheduled_receipts": total_receipts,
                "total_demand": total_demand,
                "ending_inventory": total_end,
                "total_reserve_floor": total_floor,
                "sum_product_reserve_shortfalls": total_shortfall,
                "all_product_reserves_met": "YES" if total_shortfall == 0 else "NO",
            })
        total_increased = sum(increments[scenario].values())
        final_inventory = sum(inventory.values())
        all_reserves_met = all(d["reserve_met"] == "YES" for d in scenario_details)
        nonnegative = all(d["ending_inventory"] >= 0 for d in scenario_details)
        status = ("MEETS_RESERVES" if all_reserves_met and nonnegative else
                  "NEGATIVE_INVENTORY" if not nonnegative else "RESERVE_VIOLATION")
        summary = {
            "scenario": scenario, "additional_demand": total_increased,
            "total_demand": baseline_demand + total_increased,
            "fixed_annual_production": baseline_production,
            "final_ending_inventory": final_inventory,
            "required_final_reserve": sum(whole_number(schedule[(p, "FY Q4")]["reserve_floor"], "reserve") for p in PRODUCTS),
            "total_reserve_shortfall_across_product_quarters": sum(d["reserve_shortfall"] for d in scenario_details),
            "number_of_reserve_violations": sum(d["reserve_met"] == "NO" for d in scenario_details),
            "status": status,
        }
        if final_inventory != 35 - total_increased:
            raise AssertionError(f"Inventory balance mismatch for {scenario}.")
        summaries.append(summary)
        details.extend(scenario_details)
        quarters.extend(scenario_quarters)

    write_csv("scenario_summary.csv", summaries, list(summaries[0]))
    write_csv("quarterly_inventory.csv", quarters, list(quarters[0]))
    write_csv("product_quarter_inventory.csv", details, list(details[0]))
    write_csv("reserve_violations.csv", violations, list(details[0]))

    print("Final demand sensitivity — production held fixed at 181 units")
    for row in summaries:
        print(f"{row['scenario']:<14} demand={row['total_demand']:<4}  "
              f"ending_inventory={row['final_ending_inventory']:<3}  "
              f"status={row['status']}")
    print("\nOutput files saved in:", RESULTS)
    print("This is a fixed-production inventory check, not a new optimization run.")


if __name__ == "__main__":
    main()
