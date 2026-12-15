# inventory-distortion-analysis
Operations analytics project modeling inventory distortion caused by SSCC mislabeling in automated receiving. Includes a synthetic dataset, Python analysis, and a Power BI dashboard quantifying correction cost and operational impact.

## Project Overview
This project models inventory distortion caused by SSCC mislabeling during automated warehouse receiving.

## Headline Finding
Across 250 synthetic shipments, total inventory value distortion was $29,719, with $29,463 of it from SSCC labeling errors. Wrong-quantity errors alone account for 51% ($15,274). Estimated correction labor is only $246 (about 8 hours), so the real cost of mislabeling is inventory that is wrong on the books, not the time spent fixing it.

## Value vs. Labor
The error types that distort inventory value the most are not the ones that take the most time to correct:

| Error type | Share of total distortion | Share of SSCC correction time | Avg minutes per shipment |
|---|---|---|---|
| SSCC Wrong Qty | 51.4% | 18.4% | 1.5 |
| SSCC Wrong Item | 27.4% | 52.8% | 6.9 |
| SSCC Wrong Item + Qty | 20.4% | 28.9% | 7.9 |

Wrong-quantity errors drive half the value distortion but are quick to fix. Wrong-item errors take more than half of all correction time while causing about a quarter of the distortion. Reducing value distortion and reducing correction labor point to different prevention priorities.

## Dashboard Preview
![Power BI Dashboard](https://raw.githubusercontent.com/DataInfamous/inventory-distortion-analysis/main/powerbi/dashboard_preview.png)

## Dataset
> **Note:** All data in this project is synthetic. It does not represent actual shipment records, SKUs, or operational data from any organization.

`data/inventory_distortion_synthetic.csv` contains 250 synthetic shipment records with 20 fields (see `data/data_dictionary.txt` for full definitions):

| Group | Fields |
|---|---|
| Identifiers | `shipment_id`, `sku_id` |
| Context | `site_type`, `process_path`, `hazard_flag`, `compliance_hold` |
| Error | `error_type`, `item_mismatch` |
| Quantities | `initial_units`, `final_received`, `overaged_units`, `unfilled_units`, `unreceived_units` |
| Financials | `unit_cost`, `initial_value`, `final_value`, `value_distortion`, `unreceived_value` |
| Correction effort | `correction_minutes_est`, `labor_cost_est_at_$30hr` |

### How the data was made
The original 250-row dataset was generated with ChatGPT from specified assumptions about SSCC receiving errors. The code that produced it was not kept, so `scripts/generate_synthetic_shipments.py` is a reverse-engineered generator: its rules and parameters were inferred from the published rows. It is not the original source code.

| Component | Recovery status |
|---|---|
| Dataset schema (20 fields) | Recovered |
| Financial equations (values, distortion, labor cost) | Verified on all 250 rows |
| Initial units = final received + overage | Verified on 249 of 250 rows |
| Compliance hold = hazard flag × item mismatch | Verified on all 250 rows |
| Error frequencies | Estimated from observed counts |
| Quantity and correction-time distributions | Approximated |
| Original random seed and generation code | Unknown |

**Validation:** across 300 generated 250-row datasets, total distortion averaged $29,728 (90% between $24,963 and $35,269). The original dataset's $29,719 sits at the 52nd percentile, so the generator is consistent with the published data. Distortion per shipment for the two item-error types differs somewhat ($391 vs. $337 for Wrong Item + Qty, $187 vs. $214 for Wrong Item); those groups have only 18 and 38 original rows.

The generator reproduces two quirks of the original on purpose: some Manual process-path rows carry SSCC error types, and some Correct rows carry small overages (about $256 of distortion in the original). They are artifacts of the synthetic data, not intended realism.

To generate a new dataset of any size:

```
python scripts/generate_synthetic_shipments.py --n 10000 --seed 42
```

## Python Analysis
`inventory_distortion_analysis.py` (and the matching `inventory_distortion_analysis.ipynb` notebook) loads the dataset with pandas and:
- checks data quality (row count, missing values, duplicate shipment IDs)
- separates SSCC errors from the full dataset
- aggregates distortion by error type and site type
- estimates correction labor hours and cost at $30/hr
- reproduces the Power BI visuals with matplotlib

Run it from the repository root:

```
pip install pandas matplotlib
python inventory_distortion_analysis.py
```

> Inventory distortion measures value mismatch on the books, not necessarily realized financial loss.

## Survival Analysis Extension: Parameter Recovery
The shipment analysis measures how much distortion occurs. This extension asks a different question: how long do items stay in a pending research hold before they are resolved? It uses a separate, fully synthetic event-history dataset (`data/fake_pending_research.csv`, 17,000 items). It is not linked to the shipment data.

The dataset is built by `scripts/make_fake_data.py` from fixed rules and a fixed random seed, so the true effects are known. That makes this a parameter-recovery test: does a Cox proportional hazards model recover the effects the generator put in, and does it avoid finding effects that are not there? The results describe the method, not real warehouse behavior.

**Kaplan-Meier:** items with at least one reversal resolve faster (median 60.9 hours pending vs. 107.8 hours; log-rank p < 0.001).

![Kaplan-Meier time to resolution by reversal status](figures/km_by_reversal.png)

**Cox model:**

| Factor | True HR | Estimated HR (95% CI) | True value recovered |
|---|---|---|---|
| At least one reversal | 1.69 | 1.75 (1.68 to 1.84) | Yes |
| Incomplete history | 0.59 | 0.62 (0.51 to 0.77) | Yes |
| Transfer intake | 1.00 (no effect) | 0.73 (0.49 to 1.08) | Yes |
| Reversal intake | 1.00 (no effect) | 1.56 (0.97 to 2.52) | Yes |

![Cox model parameter recovery](figures/cox_parameter_recovery.png)

- The model recovers both real effects, and their confidence intervals contain the true values.
- It does not find false effects for intake type: both intervals include 1. Reversal intake has only 22 records, so its point estimate is noisy even though the true effect is zero.
- The true hazard ratios are 1.69 and 0.59, not exp(0.58) = 1.79. The generator speeds up a Weibull time with shape 0.9, and under a Weibull model that equals a hazard ratio of exp(0.58 × 0.9).
- A Schoenfeld residual test finds no violation of the proportional hazards assumption (all p > 0.25).

Run it from the repository root:

```
pip install pandas numpy matplotlib lifelines
python survival_analysis.py
```

To regenerate the dataset, run `python scripts/make_fake_data.py`. It writes `fake_pending_research.csv` to the current folder and reproduces the file in `data/` exactly.

## Repository Structure
- `data/` synthetic shipment dataset, data dictionary, and synthetic event-history dataset
- `inventory_distortion_analysis.py` and `.ipynb` Python analysis of shipment distortion
- `survival_analysis.py` Kaplan-Meier and Cox parameter-recovery analysis
- `scripts/make_fake_data.py` generator for the event-history dataset
- `scripts/generate_synthetic_shipments.py` reverse-engineered generator for the shipment dataset
- `figures/` survival analysis figures
- `powerbi/` Power BI dashboard (.pbix) and preview image

## Example Uses
- quantify operational inventory distortion
- estimate the value mismatch caused by receiving errors
- build dashboards in Power BI
- perform analysis using Python and pandas

## Skills Demonstrated
- Data modeling
- Supply chain analytics
- Inventory distortion analysis
- Python (pandas)
- Data visualization (Power BI)
- Operational cost estimation
- Survival analysis (Kaplan-Meier, log-rank test)
- Cox proportional hazards regression, including the proportional hazards assumption check
- Synthetic data simulation and parameter recovery
