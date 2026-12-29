# SmartDrive — Next-Hour Taxi Pickup Forecasting

**Farid Mousazadeh · Syracuse University · IST 707 Applied Machine Learning · December 2026**

SmartDrive forecasts the number of observed yellow-taxi pickups per NYC taxi zone for the next hour. It analyzes roughly 48 million 2025 trip records, aggregated to 2,162,548 usable zone-hour rows across 262 taxi zones. The final December holdout contains 194,928 observations over 744 hours.

## Historical reported results

| December 2025 model | MAE | RMSE |
|---|---:|---:|
| Previous-hour baseline | 5.4343 | 16.4411 |
| Random Forest | 3.8293 | 11.5749 |
| Tuned XGBoost | 3.5497 | 10.4778 |

XGBoost improved RMSE by 36.27% relative to the previous-hour baseline. Its top-10 overlap was 82.90% across all zones and 83.88% excluding JFK and LaGuardia airports. The model used chronological splits, zone-hour lag and rolling features, evaluation against multiple baselines, feature ablation, time-series cross-validation and SHAP explanation. It also includes an interactive historical map and prototype.

## Original saved evaluation charts

![December RMSE comparison](figures/model_comparison_2.png)

![December MAE comparison](figures/model_comparison_1.png)

![Top-10 overlap](figures/top10_overlap_1.png)

![SHAP versus gain feature importance](figures/feature_explainability_1.png)

These charts were recovered from the saved original notebook outputs, not newly generated or rerun.

## Reproduce

1. Install Python and JupyterLab or Notebook.
2. Run `pip install -r requirements.txt`.
3. Open [SmartDrive.ipynb](SmartDrive.ipynb) and run cells in order. Internet access and substantial processing time/storage will be required to retrieve and aggregate the original public dataset and train models.

The published notebook is a copy of the author's final project report notebook with outputs and transient metadata cleared. No raw trip records, executable model artifacts or checkpoints are included. Historical metrics above are from the original report; no independent retraining was performed in this publication step.

### Sources

- [2025 Yellow Taxi Trip Data](https://data.cityofnewyork.us/d/irx2-vgm4)
- [TLC trip record data and documentation](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- [TLC monthly pickups and drop-offs by zone](https://data.cityofnewyork.us/d/c5iv-bn4s)
- [Official zone lookup](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv)
- [Official zone boundaries](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip)

## Limitations

The study predicts observed pickups, not unmet passenger demand or guaranteed driver income. It is a historical evaluation, not a live dispatch system. Recent counts are assumed available when forecasts are generated; the public dataset is released with a lag. One held-out month and one data year limit generalization. Weather, traffic and driver supply are not modeled. Further limitations and references appear in the notebook.
