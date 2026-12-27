# NZ property markets and mortgage stress

Sreenath Suman | Independent credit analysis | Python, GeoPandas, SQLite, Excel, Power BI and DAX

**Which households would face a repayment squeeze and negative equity at the same time?** This study holds 200 fictional household profiles constant across eight New Zealand markets. Only the starting home values vary by market. The balances and household data are simulated. No lender or employer data is used.

Open [Dashboard.html](Dashboard.html) locally, select a market on the map, then switch from Base to Combined. [Mortgage.xlsx](Mortgage.xlsx) lets you follow the first Auckland loan through all four scenarios. Change the case in Mortgage C5 or the yellow assumptions on the second sheet. Workbook edits affect the example only.

## What changed?

| Scenario | Annual rate | Home value | Income | Above 40% of gross income | Negative equity | Both |
|---|---:|---:|---:|---:|---:|---:|
| Base | 5.5% | Unchanged | Unchanged | 301 | 0 | 0 |
| Rate rise | 7.5% | Unchanged | Unchanged | 486 | 0 | 0 |
| Value fall | 5.5% | Down 15% | Unchanged | 301 | 200 | 77 |
| Combined | 7.5% | Down 15% | Down 10% | 633 | 200 | 140 |

**Separate cash flow and collateral risk.** Each scenario covers 1,600 simulated loan cases, not 1,600 distinct households. The rate rise alone pushes 185 more cases over the payment threshold but leaves equity unchanged. The value fall alone creates an equity gap without changing repayments. In the combined scenario, 140 cases meet both conditions and 60 have negative equity without breaching the payment threshold. The total NZ$7.56 million gap is not an expected loss.

For a portfolio review, start with the overlap, then test living costs, reset dates, other debt and available cash reserves before drawing conclusions. A household can be under strain without being in arrears. These figures are not a national prevalence estimate or an underwriting rule.

## Evidence and method

- [QV House Price Index, February 2026](https://www.qv.co.nz/news/qv-house-price-index-february-2026-home-values-still-holding-steady-for-now/) provides the eight published average home values and quarterly and annual changes in [markets.csv](markets.csv). Changes are proportions. These are point in time comparisons, not sale prices or forecasts. The selected markets do not all have identical administrative boundaries.
- [Natural Earth, Admin 0 at 1:50m](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-countries-2/) supplies the public domain outline. Retain New Zealand polygons larger than 1,000 square kilometres, simplify by 2.6 km in NZTM2000 and export to WGS84. Approximate city markers are for orientation only.
- [Python](study.py) draws matched household profiles with seed 288. Home value multipliers range from 0.58 to 1.35, starting LVR from 43% to 96%, annual income from NZ$85,000 to NZ$265,000 and terms from 15 to 30 years. These ranges are design choices. The same LVR mix explains why the count in negative equity is identical across markets under a uniform price shock.
- Loan to value ratio = balance divided by current collateral. Monthly principal and interest payments assume a constant rate over the remaining term. Annual repayments divided by gross income are compared with an illustrative 40% flag. [SQL](analysis.sql) counts a loan only once per scenario. The scenario is an immediate revaluation, not a path over time.
- [Loans](results/loans.csv) join to [scenario calculations](results/positions.csv) by market and case ID. The build checks amortisation, scenario invariants and loan counts. Interest only lending, expenses, taxes, sales costs, defaults and recovery rates are excluded.

## Power BI Desktop

![Mortgage repayment stress and negative equity by market and scenario](screenshots/Mortgage_Risk.png)

Compare the base and combined repayment burden across eight markets. The equity gap is shown in NZD millions, not as an estimate of lender losses.

The [standalone Power BI report](PowerBI/Mortgage_Risk.pbix) includes the data shown above. The script below rebuilds the simpler PBIP source project, not the standalone PBIX.

## Data quality checks

All 6,400 positions were checked by market, case and scenario. Recalculating repayments and collateral reproduced all 32 market and scenario totals. Base and Rate rise have no negative equity.

## Reproduce locally

Use Python 3.12 in a fresh virtual environment in this folder. The build needs no network once dependencies are installed.

~~~sh
python -m pip install -r requirements.txt
python study.py
~~~

The script checks the calculations and rebuilds [results](results), the offline dashboard and the [Power BI project](PowerBI/Study.pbip). Keep both Power BI subfolders beside the PBIP. In Power BI Desktop, open the project and refresh the embedded [summary](results/summary.csv). [Measures.dax](PowerBI/Measures.dax) contains a grouped query. For a file connection instead, define a text parameter called SourcePath with the absolute CSV path and use [this query](PowerBI/Refresh-from-CSV.pq). The native report covers the main comparisons. The interactive case study includes additional detail. The screenshot below is the HTML version.

![Mortgage stress and market map](Preview.png)
