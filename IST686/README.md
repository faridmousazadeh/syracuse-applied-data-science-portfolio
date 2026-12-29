# IST 686 — Quantitative Reasoning for Data Science

My graduate statistical analysis work ranges from probability simulations through inference, regression and time-series change-point analysis. Below is the complete week-level index of skills evidenced in the course folder, with selected portfolio demonstrations in [statistical_workflows.R](statistical_workflows.R). Original textbook exercises, private student-level data, exams and instructor materials are not included.

| Week | Analysis / work | Methods |
|---|---|---|
| 1 | Descriptive statistics using R datasets | Summaries, distributions, histograms |
| 2 | Probability simulation | Binomial random variables, empirical proportions |
| 3 | Syracuse temperature and sample means | Resampling, quantiles, sampling distributions |
| 4 | Wine chemistry comparisons | Welch two-sample t tests, comparisons of group distributions |
| 5 | Classical and Bayesian inference | Bayes factors, posterior samples, practical equivalence |
| 6 | Wine-class group differences | ANOVA, post-hoc comparisons, Bayesian ANOVA |
| 7 | Athlete strength/speed and admission data | Correlation, chi-square, Bayes factors, contingency tables |
| 8 | Multiple regression and model comparison | Regression coefficients, assumptions and diagnostics, frequentist/Bayesian model comparisons |
| 9 | Voting intention and occupational outcomes | Binary logistic regression, model comparisons, multicollinearity |
| 10 | Repeated measures and volatility regimes | Repeated-measures ANOVA, PELT change-point detection |

## Representative projects

**VIX change-point analysis:** identified changes in mean and variance in the volatility index across an historical series using PELT. Regime detections are descriptive, not trading signals or proof of future market movements.

**Logistic regression:** modeled voting intention and occupational outcomes with explanatory variables. A regression coefficient describes conditional association, not causal effect.

**Repeated measures:** explored within-subject differences and compared models, with attention to dependency and appropriate statistical assumptions.

### Portfolio code

The demonstration script uses public built-in R datasets, synthetic simulations and optional public VIX data supplied by the reader. It intentionally uses fresh examples rather than reproducing assignment questions, answers or student-level datasets. The local R interpreter failed to start during publication, so this example has not been runtime-verified.
