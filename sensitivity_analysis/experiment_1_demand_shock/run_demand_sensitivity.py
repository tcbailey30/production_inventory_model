"""IMSE 780 academic sensitivity analysis for a fictional inventory ILP.

Scenarios:
  S0_Baseline  : original synthetic FY2027 inputs, unchanged
  S1_Internal  : adds fictional D3 demand to P3, P4 in Q3–Q4
  S2_External  : adds fictional D4 demand to P2, P3 in Q3–Q4
  S3_Combined  : combines the changes from S1 and S2, once each

No actual missile production, operational consumption, inventory, or allocation
figures are used. Production capacity, costs and reserves remain synthetic.
Run: python3 run_demand_sensitivity.py
"""

import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

# Resolve paths relative to this script, NOT the current Terminal folder.
# Supports both structures:
#   repo/IMSE780_Production_Inventory_Model.py
#   repo/sensitivity_analysis/run_demand_sensitivity.py
# or both scripts together inside sensitivity_analysis/.
ROOT = Path(__file__).resolve().parent
MODEL_FILENAME = 'IMSE780_Production_Inventory_Model.py'
model_candidates = [ROOT / MODEL_FILENAME, ROOT.parent / MODEL_FILENAME]
model_path = next((p for p in model_candidates if p.is_file()), None)
if model_path is None:
    tried = '\n  '.join(str(p) for p in model_candidates)
    raise FileNotFoundError(
        f'Cannot locate {MODEL_FILENAME}. Looked in:\n  {tried}\n'
        'Put the model script either beside this file or one folder above it.'
    )
sys.path.insert(0, str(model_path.parent))
import IMSE780_Production_Inventory_Model as model


def input_file(filename):
    """Find input files in sensitivity_analysis/ or its parent repository folder."""
    candidates = [ROOT / filename, ROOT.parent / filename]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    tried = '\n  '.join(str(p) for p in candidates)
    raise FileNotFoundError(
        f'Cannot find {filename}. Looked in:\n  {tried}\n'
        'Make sure all three CSV input files are present.'
    )

RESULTS = ROOT / 'sensitivity_results'
SCENARIOS = ('S0_Baseline', 'S1_Internal', 'S2_External', 'S3_Combined')
SHOCK_CSV = input_file('fictional_demand_shocks.csv')
CATEGORY_CSV = input_file('FY2027_Baseline_Demand_By_Category.csv')
INPUT_CSV = input_file('IMSE780_FY2027_Model_Inputs.csv')
ALLOWED = {'S1_Internal': {('P3','D3'),('P4','D3')},
           'S2_External': {('P2','D4'),('P3','D4')}}


def read_csv(path):
    with path.open('r',newline='',encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        return list(reader), list(reader.fieldnames or ())


def save_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    baseline_rows, fieldnames = read_csv(INPUT_CSV)
    cat_rows, cat_fields = read_csv(CATEGORY_CSV)
    shock_rows, _ = read_csv(SHOCK_CSV)

    base = {(r['product'],r['quarter']):r for r in baseline_rows}
    categories = {(r['product'],r['quarter'],r['demand_category']):r for r in cat_rows}
    assert len(base)==16, 'Expected 16 product-quarter baseline rows'
    assert len(categories)==80, 'Expected 80 product-quarter-category records (including zeros)'

    # Reconcile detailed source directly to the original solver inputs.
    for (p,q),row in base.items():
        m=sum(int(categories[p,q,k]['mandatory_demand']) for k in ('D1','D2','D3','D4','D5'))
        f=sum(int(categories[p,q,k]['flexible_demand']) for k in ('D1','D2','D3','D4','D5'))
        assert (m,f,m+f)==(int(row['mandatory_demand']),int(row['flexible_demand']),int(row['demand'])),(p,q)
    assert sum(int(r['demand']) for r in baseline_rows)==376,'The original baseline must remain 376'

    changes=defaultdict(lambda:defaultdict(int))
    for r in shock_rows:
        scenario=r['scenario']
        key=(r['product'],r['quarter'],r['demand_category'])
        delta=int(r['additional_units'])
        if scenario not in ALLOWED: raise ValueError('Unexpected scenario name: '+scenario)
        if key not in categories: raise ValueError('Shock targets unknown category record: '+str(key))
        if (key[0],key[2]) not in ALLOWED[scenario]:
            raise ValueError('Shock affects a category not allowed in this experiment: '+str(key))
        if key[1] not in ('FY Q3','FY Q4'): raise ValueError('Demand shocks must begin in Q3 or Q4')
        if int(categories[key]['total_demand'])==0: raise ValueError('Shock targets an inapplicable/zero baseline category')
        if delta<0: raise ValueError('Expected nonnegative demand increases')
        changes[scenario][key]+=delta

    # Combined is additive to the original baseline, NOT S2 applied to S1 values.
    changes['S3_Combined']=defaultdict(int)
    for source in ('S1_Internal','S2_External'):
        for key,delta in changes[source].items():
            changes['S3_Combined'][key]+=delta
    changes['S0_Baseline']=defaultdict(int)

    digest=hashlib.sha256(INPUT_CSV.read_bytes()).hexdigest()
    print('Baseline source SHA256:',digest)
    RESULT_ROWS=[]
    DETAIL_AUDIT=[]

    for scenario in SCENARIOS:
        modified=[]
        all_category_rows=[]
        for r in baseline_rows:
            p,q=r['product'],r['quarter']
            increment=sum(changes[scenario].get((p,q,k),0) for k in ('D1','D2','D3','D4','D5'))
            new=dict(r)
            new['demand']=str(int(r['demand'])+increment)
            # Additional fictional requirements treated as mandatory; the ILP serves all demand anyway.
            new['mandatory_demand']=str(int(r['mandatory_demand'])+increment)
            modified.append(new)
            for k in ('D1','D2','D3','D4','D5'):
                orig=categories[p,q,k]
                added=changes[scenario].get((p,q,k),0)
                detail={ 'scenario':scenario,'product':p,'quarter':q,'demand_category':k,
                    'baseline_mandatory':int(orig['mandatory_demand']),
                    'baseline_flexible':int(orig['flexible_demand']),
                    'added_mandatory':added,
                    'scenario_mandatory':int(orig['mandatory_demand'])+added,
                    'scenario_flexible':int(orig['flexible_demand']),
                    'scenario_total':int(orig['total_demand'])+added }
                all_category_rows.append(detail)
                if added:
                    DETAIL_AUDIT.append(detail)
        scenario_inputs=RESULTS/'scenario_inputs'/f'{scenario}.csv'
        save_csv(scenario_inputs,modified,fieldnames)
        save_csv(RESULTS/'scenario_categories'/f'{scenario}_by_category.csv',all_category_rows,list(all_category_rows[0]))

        # Preserve original model formulation and its independent checks.
        products,data=model.load_inputs(scenario_inputs)
        original=sum(int(r['demand']) for r in baseline_rows)
        total_demand=sum(int(r['demand']) for r in modified)
        delta_units=total_demand-original
        summary={'scenario':scenario,'additional_demand':delta_units,'total_demand':total_demand,
                 'solver_status':'','optimal_cost_CU':'','production_units':'',
                 'final_inventory_units':'','production_cost_CU':'','holding_cost_CU':'',
                 'capacity_binding_count':'','reserve_binding_count':'',
                 'quarterly_budget_binding_count':'','explanation':''}
        try:
            result,schedule,budgets=model.build_and_solve(products,data)
            summary['solver_status']='OPTIMAL'
            summary['optimal_cost_CU']=f'{result.fun:.2f}'
            summary['production_units']=sum(int(r['production']) for r in schedule)
            summary['final_inventory_units']=sum(int(r['ending_inventory']) for r in schedule if r['quarter']=='FY Q4')
            summary['production_cost_CU']=f'{sum(float(r["production_cost_CU"]) for r in schedule):.2f}'
            summary['holding_cost_CU']=f'{sum(float(r["holding_cost_CU"]) for r in schedule):.2f}'
            summary['capacity_binding_count']=sum(r['production']==r['production_capacity'] for r in schedule)
            summary['reserve_binding_count']=sum(r['ending_inventory']==r['reserve_floor'] for r in schedule)
            summary['quarterly_budget_binding_count']=sum(abs(float(b['unused_budget_CU']))<1e-6 for b in budgets)
            summary['explanation']='All modeled demand, reserve, capacity and budget constraints satisfied'
            save_csv(RESULTS/'solutions'/f'{scenario}_production_inventory.csv',schedule,list(schedule[0]))
            save_csv(RESULTS/'solutions'/f'{scenario}_budget.csv',budgets,list(budgets[0]))
        except RuntimeError as exc:
            summary['solver_status']='INFEASIBLE_OR_NO_PROVEN_OPTIMUM'
            summary['explanation']=str(exc)
            # An infeasible scenario has NO optimal cost; do not substitute zero.
        RESULT_ROWS.append(summary)
        print(f'{scenario:<13} demand={total_demand:<4}  status={summary["solver_status"]:<31} cost={summary["optimal_cost_CU"] or "N/A"}')

    save_csv(RESULTS/'sensitivity_comparison.csv',RESULT_ROWS,list(RESULT_ROWS[0]))
    save_csv(RESULTS/'demand_change_audit.csv',DETAIL_AUDIT,list(DETAIL_AUDIT[0]))
    (RESULTS/'source_checksum.txt').write_text(f'Original baseline SHA256: {digest}\nSource: {INPUT_CSV.name}\n',encoding='utf-8')
    print('Results written to:', RESULTS)

if __name__=='__main__':
    main()
