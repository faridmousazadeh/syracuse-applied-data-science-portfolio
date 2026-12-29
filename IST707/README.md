# IST 707 — Applied Machine Learning

This course involved a full end-to-end model-development workflow: exploratory analysis, preprocessing, baselines, evaluation, hyperparameter tuning, clustering, dimensionality reduction and deep learning.

## Flagship project

[SmartDrive: Predicting Next-Hour Taxi Pickup Demand Across NYC](smartdrive/README.md) includes the actual project notebook with cell outputs stripped for public sharing (not retrained during publication). It aggregates official 2025 taxi pickup records across 262 zones and evaluates chronological holdout forecasts.

## Supervised learning projects

| Project | Approach | Evidence / scope |
|---|---|---|
| End-to-end bank marketing analysis | Mixed numerical/categorical preprocessing and tree/linear classification | End-to-end EDA, evaluation, stratified cross-validation and tuning. |
| Missing-data and classifier evaluation | Imputation strategies, leakage-aware preprocessing, Random Forest and other classifiers | Validation-based model comparison and macro-F1 on a 2,000-row modeling exercise. |
| Bank Marketing Term Deposit Prediction | Histogram gradient boosting and cross-validation | The original project reported **0.4926 threshold-tuned out-of-fold positive-class F1** and **0.4868 validation F1** on the 44,211-record training dataset; no test-set ground truth was available. |
| GloVe embedding clustering | Word vectors, dimensionality reduction, K-means and clustering validation | Original analysis of 150 terms drawn from newsgroups; no copyrighted article text or embeddings are redistributed. |
| Deep neural network training | CIFAR-10, learning-rate selection, early stopping, batch normalization and regularization | Experiments on image classification; results depend on the original training settings. |

Read the [original experiment case studies and saved charts](case_studies/README.md), including the measured baseline comparisons, methodology and limitations.

Standalone examples: [supervised tabular workflows](tabular_ml.py), [embedding clustering](embedding_clustering.py), and [neural network experiments](neural_networks.py). These are portfolio adaptations using public datasets or user-supplied source files, not copies of instructor notebooks or answers. Reported historical results above refer to the original coursework; the tabular demo passed a smoke test using its built-in public breast-cancer dataset (holdout macro-F1 0.9615 on that demonstration, not bank marketing). The original experiments and other demos were not rerun.

## Weekly lab and participation inventory

| Week | Work reviewed from the original course folder |
|---|---|
| 1 | Python, NumPy, pandas, exploratory data visualization |
| 2 | Titanic EDA, preprocessing, logistic regression and decision trees |
| 3 | Outlier analysis, transformations, scaling and classification |
| 4 | Linear versus nonlinear classification, scaling, KNN; end-to-end bank dataset modeling |
| 5 | Decision trees, ensembles and feature importance; missingness and classifier evaluation |
| 6 | PCA and MNIST, dimensionality-reduction evaluation; bank marketing prediction |
| 7 | K-means, clustering evaluation, PCA/t-SNE visual exploration |
| 8 | Neural network foundations and MLP classification; GloVe embedding clustering |
| 9 | SELU/ReLU comparison, Fashion-MNIST and CIFAR-10 model experiments |
| 10 | Learning-rate schedules, optimizers, regularization and hyperparameter tuning |

The source folder contains multiple draft and completed copies, instructor demonstrations, sample projects and participation exercises. Only my portfolio-safe materials and documented method summaries are represented here.
