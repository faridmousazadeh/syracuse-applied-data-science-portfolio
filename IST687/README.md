# IST 687 — Introduction to Data Science

Applied R work on data wrangling, visual analysis, modeling and interactive reporting.

| Week | Project or exercise | Methods |
|---|---|---|
| 1 | Vector-based population summaries | R vectors, aggregation, conditional filtering |
| 2 | Earthquake data and data frames | Exploration, filtering, summaries |
| 3 | Company funding rounds | Web CSV ingestion, filtering, resampling and sample-size effects |
| 4 | Public legislative JSON | Nested JSON parsing, date-derived attributes, exploratory summaries |
| 5 | WHO tuberculosis surveillance | Missing values, interpolation, age/sex distributions and temporal visualization |
| 6 | United States population maps | JSON data, geographic joins, choropleth visualization |
| 7 | Air quality regression | Univariate/multivariable regression, prediction and diagnostic interpretation |
| 8 | German credit-risk classification | Train/test split, classification, decision trees and evaluation |
| 9 | [Syracuse snowplow text analysis](https://github.com/faridmousazadeh/syracuse-snowplow-text-analysis) | Quanteda, text cleaning, word frequencies, visual summaries |
| 10 | Interactive TB data explorer | R Shiny, selectable axes, reactive plots |

## Final project

[Vacation Package Purchase Analysis](https://github.com/faridmousazadeh/vacation-package-purchase-analysis) — portfolio reconstruction of the original travel marketing analysis, with data cleaning, imputation, modeling, business questions and limitations documented in its repository.

## Selected portfolio demonstrations

- [Air quality regression](air_quality.R): public built-in R dataset, transparent model evaluation.
- [Data exploration](data_exploration.R): public built-in data and fresh synthetic data, JSON parsing, sampling, mapping and visualization examples.
- [Credit risk](credit_risk.R): optional public UCI Statlog German Credit data; separate train/test split and evaluation.
- [TB dashboard](tb_dashboard/app.R): fresh Shiny implementation with a user-supplied public aggregate CSV; no course-specific raw files are included.

These are new, standalone portfolio examples of the techniques, not exports of graded assignment answers. The exact original weekly submissions and personal data are excluded. The local R interpreter failed to start during publication; the example scripts are not runtime-verified. See their required packages and expected inputs.
