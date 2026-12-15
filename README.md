# inventory-distortion-analysis
Operations analytics project modeling inventory distortion caused by SSCC mislabeling in automated receiving. Includes a synthetic dataset, Python analysis, and a Power BI dashboard quantifying correction cost and operational impact.

## Project Overview
This project models inventory distortion caused by SSCC mislabeling during automated warehouse receiving.

## Headline Finding
Across 250 synthetic shipments, total inventory value distortion was $29,719, with $29,463 of it from SSCC labeling errors. Wrong-quantity errors alone account for 51% ($15,274). Estimated correction labor is only $246 (about 8 hours), so the real cost of mislabeling is inventory that is wrong on the books, not the time spent fixing it.

## Dashboard Preview
![Power BI Dashboard](https://raw.githubusercontent.com/DataInfamous/inventory-distortion-analysis/main/powerbi/dashboard_preview.png)

## Dataset
> **Note:** All data in this project is synthetic and anonymized. It does not represent actual shipment records, SKUs, or operational data from any organization.

`data/inventory_distortion_synthetic.csv` contains 250 synthetic shipment records with 20 fields (see `data/data_dictionary.txt` for full definitions):

| Group | Fields |
|---|---|
| Identifiers | `shipment_id`, `sku_id` |
| Context | `site_type`, `process_path`, `hazard_flag`, `compliance_hold` |
| Error | `error_type`, `item_mismatch` |
| Quantities | `initial_units`, `final_received`, `overaged_units`, `unfilled_units`, `unreceived_units` |
| Financials | `unit_cost`, `initial_value`, `final_value`, `value_distortion`, `unreceived_value` |
| Correction effort | `correction_minutes_est`, `labor_cost_est_at_$30hr` |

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

## Repository Structure
- `data/` synthetic dataset and data dictionary
- `inventory_distortion_analysis.py` and `.ipynb` Python analysis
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
