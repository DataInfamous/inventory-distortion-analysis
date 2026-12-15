# inventory-distortion-analysis
Operations analytics project modeling inventory distortion caused by SSCC mislabeling in automated receiving. Includes synthetic data set, python analysis, and Power BI dashboard quantifying correction cost and operational impact. 

## Headline finding

Across 250 synthetic shipments, total inventory value distortion was
$29,719, with $29,463 of it from SSCC labeling errors. Wrong-quantity errors alone
account for 51% ($15,274). Estimated correction labor is only $246
(about 8 hours), so the real cost of mislabeling is inventory that
is wrong on the books, not the time spent fixing it.

## Project Overview
This project models inventory distortion caused by SSCC mislabeling during automated warehouse receiving.

## Dashboard Preview
![Power BI Dashboard](https://raw.githubusercontent.com/DataInfamous/inventory-distortion-analysis/main/powerbi/dashboard_preview.png)

## Dataset
> **Note:** All data in this project is synthetic and does not represent actual shipment records, SKUs, or operational data from any organization.

The dataset contains synthetic shipment records including:
- shipment_id
- sku_id
- site_type
- error_type
- quantity discrepancies
- financial distortion

## Python Analysis
`inventory_distortion_analysis.py` (and the matching `inventory_distortion_analysis.ipynb` notebook) loads the dataset from `data/` with pandas and:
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
- `inventory_distortion_analysis.py` / `.ipynb` Python analysis
- `powerbi/` Power BI dashboard and preview image

## Example Analysis
The dataset can be used to:
- quantify operational inventory distortion
- estimate financial loss caused by receiving errors
- build dashboards in Power BI
- perform analysis using Python and pandas

## Skills Demonstrated
- Data modeling
- Supply chain analytics
- Inventory distortion analysis
- Python (pandas)
- Data visualization (Power BI)
- Operational cost estimation
