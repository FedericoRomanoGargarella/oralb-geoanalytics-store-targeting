# Oral-B Geo-Analytics Store Targeting

![Prediction model preview](assets/prediction-model-preview.png)

A retail analytics and business intelligence case study designed to prioritize Oral-B store activations using predictive modeling, clustering, geospatial analysis and Power BI dashboarding.

## Project Overview

This project identifies high-potential Italian retail stores for future campaign activation. The analysis combines store-level data, past campaign outcomes, geographic indicators and business KPIs to support a practical targeting decision: **which stores should be activated to maximize incremental sales and profitability?**

## Business Problem

Oral-B needed a more data-driven way to decide where to activate future campaigns. The project answers three questions:

- Which stores have the highest predicted probability of campaign success?
- Which geographic areas show the strongest commercial opportunity?
- Which market and store characteristics explain better campaign performance?

## Methodology

- Combined general store data with past campaign data.
- Created a campaign success label and profitability logic.
- Compared Decision Tree, Random Forest and XGBoost models using 10-fold cross-validation.
- Selected Random Forest because it delivered the strongest profitability-oriented performance.
- Activated only stores with predicted success probability >= 75%.
- Added clustering to interpret store segments and identify drivers of success.
- Built a Power BI dashboard to visualize store-level and regional opportunity.
- Developed a Python utility to assign Italian regions to store coordinates.

## Key Results

- Selected **124 high-potential stores** for future activation.
- Estimated **2026 predicted profit: EUR 124K**.
- Estimated **2026 predicted revenue: EUR 310K**.
- Identified success drivers such as online consumption, proximity to dental care, lower water hardness and income-related indicators.
- Highlighted strong regional opportunities in areas such as Puglia, Sicilia, Campania, Calabria and Lazio.

## Dashboard Preview

![Power BI dashboard preview](assets/powerbi-dashboard-preview.png)

![Success potential map preview](assets/success-potential-map-preview.png)

## Tools & Technologies

- Power BI
- KNIME
- Python
- Excel
- Random Forest
- XGBoost
- Decision Trees
- Clustering
- Geospatial Analytics
- Business Intelligence

## Repository Structure

```text
presentation/        Business case slides
assets/              README preview images
dashboard/           Power BI dashboard export and editable PBIX file
knime/               Optional KNIME workflow archive
region-assigner/     Python utility for assigning Italian regions to store coordinates
data/                Data placeholder; raw data is not included
```

## Files Included

- `presentation/oralb-business-case-slides.pdf` - final portfolio slide deck
- `dashboard/oralb-dashboard-export.pdf` - static export of the Power BI dashboard
- `dashboard/oralb-dashboard.pbix` - editable Power BI dashboard file, if included
- `knime/oralb-knime-workflow.knar` - KNIME workflow archive, if included
- `region-assigner/assign_regions.py` - Python script for region assignment
- `region-assigner/limits_IT_regions.geojson` - Italian regional boundaries used by the script

## Ownership

This repository presents my individual portfolio version of a commissioned academic business analytics project.

I developed the analytical workflow, model comparison logic, store targeting approach, geospatial analysis, Power BI dashboard structure and business interpretation presented in this repository.

## Data Note

Raw source datasets are not included as standalone CSV/XLSX files in this repository. The portfolio version includes the analytical documentation, dashboard export, editable Power BI file, KNIME workflow and supporting Python utility.

## Business Relevance

This project is relevant for business analytics, growth analytics, retail analytics and marketplace strategy roles because it connects data analysis with commercial decision-making.

It shows how analytics can support:

- Store activation prioritization
- Campaign planning
- Regional opportunity mapping
- KPI-based business recommendations
- Data-driven growth strategy
