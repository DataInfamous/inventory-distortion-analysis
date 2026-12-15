"""Approximate reconstruction of the public synthetic SSCC dataset.
Not the original generator; parameters are inferred from published synthetic rows.
No original records or identifiers are needed to run this script.
"""
import argparse
import numpy as np
import pandas as pd

CATEGORIES = ['Correct', 'SSCC Wrong Qty', 'SSCC Wrong Item', 'SSCC Wrong Item + Qty']
PROBS = [135/250, 59/250, 38/250, 18/250]

def generate(n=250, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    # Discrete approximations to observed conditional ranges and moments.
    for i in range(n):
        error = rng.choice(CATEGORIES, p=PROBS)
        site = rng.choice(['Standard', 'High-compliance'], p=[.584,.416])
        path = rng.choice(['Automated (SSCC)', 'Manual'], p=[.752,.248])
        mismatch = int(error in CATEGORIES[2:])
        final = int(rng.integers(8, 1801))
        hazard = int(rng.random() < .184)
        cost = round(float(np.clip(rng.lognormal(np.log(9), .5), 2.5, 35)), 2)
        if error == CATEGORIES[0]:
            over = int(rng.choice([0,1,2], p=[.83,.16,.01]))
            unfilled = int(rng.choice([0,1,2], p=[.83,.16,.01]))
            extra = 0
            minutes = max(.1, rng.normal(.385,.14))
        elif error == CATEGORIES[1]:
            over = int(np.clip(np.rint(rng.normal(25,11)),6,45))
            unfilled = int(np.clip(np.rint(rng.normal(13.34,7)),0,27))
            extra = 0
            minutes = max(.1, rng.normal(1.533,.482))
        elif error == CATEGORIES[2]:
            over = int(np.clip(np.rint(rng.normal(18.26,7)),4,31))
            unfilled = int(rng.integers(3,20))
            extra = int(rng.integers(1,42))
            minutes = max(.1, rng.normal(6.846,1.971))
        else:
            over = int(rng.integers(8,69))
            unfilled = int(rng.integers(9,49))
            extra = int(rng.integers(2,48))
            minutes = max(.1, rng.normal(7.898,2.265))
        initial = final + over
        unreceived = over + extra
        initial_value = round(initial*cost,2)
        final_value = round(final*cost,2)
        rows.append(dict(shipment_id=f'SYN-SHIP-{i+1:06d}', sku_id=f'SYN-SKU-{rng.integers(1,181):04d}', site_type=site, process_path=path, error_type=error, item_mismatch=mismatch, final_received=final, overaged_units=over, unfilled_units=unfilled, initial_units=initial, unreceived_units=unreceived, unit_cost=cost, initial_value=initial_value, final_value=final_value, value_distortion=round(initial_value-final_value,2), unreceived_value=round(unreceived*cost,2), correction_minutes_est=round(float(minutes),2), **{'labor_cost_est_at_$30hr':round(float(minutes)*.5,2)}, hazard_flag=hazard, compliance_hold=hazard*mismatch))
    return pd.DataFrame(rows)

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--n',type=int,default=250)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--output',default='inventory_distortion_reconstructed.csv')
    args=p.parse_args()
    if args.n < 1: p.error('--n must be positive')
    df=generate(args.n,args.seed)
    df.to_csv(args.output,index=False)
    print(df.groupby('error_type').agg(shipments=('shipment_id','size'), distortion=('value_distortion','sum'), correction_minutes=('correction_minutes_est','mean')).round(2))
    print('Total distortion:',round(df.value_distortion.sum(),2))
    print('Saved:',args.output)
