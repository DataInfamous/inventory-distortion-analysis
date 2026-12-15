"""Reconstructed analysis of the existing synthetic shipment dataset."""
from pathlib import Path
from io import StringIO
import re
import pandas as pd
import matplotlib.pyplot as plt

# Change this path if running from a notebook or another directory.
CSV = Path('inventory_distortion_synthetic.csv')
if not CSV.exists():
    CSV = Path('data') / CSV.name

# Restore row boundaries if the exported CSV has flattened line breaks.
raw = CSV.read_text(encoding='utf-8-sig')
df = pd.read_csv(StringIO(re.sub(r'\s+(?=SHIP-)', '\n', raw)))

# Inspect data quality without silently filling missing values.
print('Rows:', len(df))
print('Missing values:\n', df.isna().sum())
assert not df['shipment_id'].duplicated().any(), 'Duplicate shipment IDs'
metrics = ['value_distortion', 'unreceived_units', 'correction_minutes_est',
           'labor_cost_est_at_$30hr']
assert df[metrics + ['error_type', 'site_type']].notna().all().all()

# Separate SSCC errors from the full dataset.
sscc = df[df['error_type'].str.startswith('SSCC')]
total = df['value_distortion'].sum()
print(f'Total inventory distortion: ${total:,.2f}')
print(f'SSCC distortion: ${sscc.value_distortion.sum():,.2f}')
for label, subset in [('All shipments', df), ('SSCC errors only', sscc)]:
    print(f'{label}: {subset.correction_minutes_est.sum()/60:.2f} hours; '
          f'${subset["labor_cost_est_at_$30hr"].sum():,.2f} estimated labor')

# Aggregate by error type and site type.
by_error = df.groupby('error_type')[metrics].sum()
by_error['share_pct'] = 100 * by_error['value_distortion'] / total
by_error = by_error.sort_values('value_distortion', ascending=False)
by_site = df.groupby('site_type').agg(
    shipments=('shipment_id', 'size'),
    distortion=('value_distortion', 'sum'),
    distortion_per_shipment=('value_distortion', 'mean'))
print('\nBy error type:\n', by_error.round(2))
print('\nBy site type:\n', by_site.round(2))

# Visualizations corresponding to the existing Power BI analysis.
by_error['value_distortion'].plot.bar(title='Inventory distortion by error type', ylabel='USD', rot=20)
plt.tight_layout(); plt.show()
by_site['distortion'].plot.bar(title='Inventory distortion by site type', ylabel='USD', rot=0)
plt.tight_layout(); plt.show()
# Exclude missing unit costs only from the cost-colored scatter plot.
plot_df = df.dropna(subset=['unit_cost'])
plt.scatter(plot_df['unreceived_units'], plot_df['value_distortion'],
            c=plot_df['unit_cost'], alpha=.7)
plt.colorbar(label='Unit cost (USD)')
plt.xlabel('Unreceived units'); plt.ylabel('Inventory distortion (USD)')
plt.title('Unreceived units and inventory distortion')
plt.tight_layout(); plt.show()
