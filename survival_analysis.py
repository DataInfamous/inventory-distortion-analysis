"""Survival analysis of a fully synthetic pending-research event history.

The data comes from scripts/make_fake_data.py, which builds every record from
fixed rules and a fixed random seed. Because the true effects are known, this
script is a parameter-recovery check: does a Cox proportional hazards model
recover the effects the generator put in, and does it avoid finding effects
that were never there?

Run from the repository root:
    pip install pandas numpy matplotlib lifelines
    python survival_analysis.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from lifelines import CoxPHFitter, KaplanMeierFitter
from lifelines.statistics import logrank_test, proportional_hazard_test

CSV = Path('data') / 'fake_pending_research.csv'
if not CSV.exists():
    CSV = Path('fake_pending_research.csv')
FIG_DIR = Path('figures')
FIG_DIR.mkdir(exist_ok=True)

df = pd.read_csv(CSV)
print('Rows:', len(df))
print(f"Resolved (event observed): {df.Event_Observed.mean():.1%}")
print(f"Censored (still pending at snapshot): {1 - df.Event_Observed.mean():.1%}")
print('Intake types:', df.Generic_Process_Category.value_counts().to_dict())

# Model inputs. Duration is hours from entering the hold to resolution or censoring.
X = pd.DataFrame({
    'duration': df.Duration_Elapsed_Hours,
    'event': df.Event_Observed,
    'At least one reversal': (df.Reversal_Count >= 1).astype(int),
    'Incomplete history': df.Incomplete_History_Flag,
    'Transfer intake': (df.Generic_Process_Category == 'Transfer intake').astype(int),
    'Reversal intake': (df.Generic_Process_Category == 'Reversal intake').astype(int),
})

# True effects, taken from the generator.
# make_fake_data.py divides a Weibull(shape 0.9) time by exp(0.58 * x), which
# speeds time up by that factor. Under a Weibull model that equals a hazard
# ratio of exp(0.58 * x) raised to the shape, so the true Cox hazard ratio is
# exp(0.58 * 0.9), not exp(0.58). Intake type has no effect in the generator.
SHAPE, BETA = 0.9, 0.58
TRUE_HR = {
    'At least one reversal': np.exp(BETA * SHAPE),
    'Incomplete history': np.exp(-BETA * SHAPE),
    'Transfer intake': 1.0,
    'Reversal intake': 1.0,
}

# Kaplan-Meier: share of items still pending over time, by reversal status.
fig, ax = plt.subplots(figsize=(8, 5))
kmf = KaplanMeierFitter()
for flag, label in [(0, 'No reversal'), (1, 'At least one reversal')]:
    sub = X[X['At least one reversal'] == flag]
    kmf.fit(sub.duration, sub.event, label=f'{label} (n={len(sub):,})')
    kmf.plot_survival_function(ax=ax)
    print(f'Median hours pending, {label}: {kmf.median_survival_time_:.1f}')
lr = logrank_test(X.duration[X['At least one reversal'] == 0], X.duration[X['At least one reversal'] == 1],
                  X.event[X['At least one reversal'] == 0], X.event[X['At least one reversal'] == 1])
print(f'Log-rank test, reversal vs none: p = {lr.p_value:.2e}')
ax.set_xlim(0, 600)
ax.set_xlabel('Hours since entering the hold')
ax.set_ylabel('Share still pending')
ax.set_title('Time to resolution by reversal status (synthetic data)')
plt.tight_layout()
plt.savefig(FIG_DIR / 'km_by_reversal.png', dpi=150)
plt.close()

# Cox proportional hazards model.
cph = CoxPHFitter().fit(X, duration_col='duration', event_col='event')
s = cph.summary
results = pd.DataFrame({
    'True HR': pd.Series(TRUE_HR),
    'Estimated HR': s['exp(coef)'],
    'CI low': s['exp(coef) lower 95%'],
    'CI high': s['exp(coef) upper 95%'],
    'p': s['p'],
})
results['True HR inside CI'] = (results['CI low'] <= results['True HR']) & (results['True HR'] <= results['CI high'])
print('\nParameter recovery:\n', results.round(3).to_string())

# Proportional hazards assumption (Schoenfeld residual test).
ph = proportional_hazard_test(cph, X, time_transform='rank')
print('\nProportional hazards test (small p suggests a violation):')
print(ph.summary[['test_statistic', 'p']].round(3).to_string())

# Forest plot of estimated hazard ratios, with the true values marked.
order = list(TRUE_HR)
r = results.loc[order]
y = np.arange(len(order))[::-1]
fig, ax = plt.subplots(figsize=(8, 4))
ax.errorbar(r['Estimated HR'], y, xerr=[r['Estimated HR'] - r['CI low'], r['CI high'] - r['Estimated HR']],
            fmt='s', color='tab:blue', capsize=4, label='Estimated HR (95% CI)')
ax.scatter(r['True HR'], y, marker='x', color='tab:red', s=60, zorder=3, label='True HR (from generator)')
ax.axvline(1, color='gray', linestyle='--', linewidth=1)
ax.set_yticks(y)
ax.set_yticklabels(order)
ax.set_xscale('log')
ax.set_xticks([0.5, 1, 1.5, 2, 3])
ax.set_xticklabels(['0.5', '1', '1.5', '2', '3'])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xlabel('Hazard ratio (log scale; above 1 = resolves faster)')
ax.set_title('Cox model recovers the generator\'s effects (synthetic data)')
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=8, frameon=False)
plt.tight_layout()
plt.savefig(FIG_DIR / 'cox_parameter_recovery.png', dpi=150)
plt.close()
print('\nFigures saved to', FIG_DIR)
