"""Generate a fake pending-research survival dataset (no real records)."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
N = 17000

# Reversal count: mostly 0
rev = rng.choice([0, 1, 2, 3], size=N, p=[0.80, 0.177, 0.02, 0.003])
# Intake type: mostly direct
intake = rng.choice(["Direct intake", "Transfer intake", "Reversal intake"],
                    size=N, p=[0.996, 0.0025, 0.0015])
incomplete = rng.binomial(1, 0.01, N)

# True time-to-clear: Weibull; reversals clear faster, incomplete clears slower
base_scale = 160.0
hr = np.exp(0.58 * (rev >= 1) - 0.58 * incomplete)
t_true = base_scale * (rng.weibull(0.9, N) / hr)

# Censoring: units still pending at snapshot (random observation window)
t_cens = rng.exponential(250.0, N)
duration = np.minimum(t_true, t_cens).round(1)
event = (t_true <= t_cens).astype(int)

outcome = np.where(event == 1,
                   rng.choice(["Resolved - returned to normal status", "Resolved - removed"],
                              size=N, p=[0.91, 0.09]),
                   "Unresolved - ongoing")

df = pd.DataFrame({
    "record_id": [f"FAKE{i:07d}" for i in rng.permutation(N)],
    "Duration_Elapsed_Hours": duration,
    "Event_Observed": event,
    "Outcome_Category": outcome,
    "Reversal_Count": rev,
    "Incomplete_History_Flag": incomplete,
    "Generic_Process_Category": intake,
})
df.to_csv("fake_pending_research.csv", index=False)
print(df.describe().round(1))
