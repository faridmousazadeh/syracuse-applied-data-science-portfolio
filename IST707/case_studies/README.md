# Selected Applied ML Case Studies

These results were verified against the saved outputs and conclusions in Farid's completed project notebooks. The charts are original saved analysis outputs. This is a public-facing summary of the work, not the original graded assignments, instructor materials or solution notebooks.

## Bank Marketing: initial end-to-end analysis

Using the public bank marketing dataset, the analysis examined numerical and categorical variables, built a preprocessing pipeline, compared decision tree and SGD classifiers, and tuned the latter with five-fold cross-validation.

- Tuned SGD accuracy: 89.99%; original SGD 89.71%; decision tree 83.92%.
- Majority-class baseline: 88.73%, illustrating why accuracy alone is misleading for an imbalanced business outcome.

![Historical subscription rates by previous campaign outcome](figures/bank_campaign_outcomes.png)

The initial study motivated evaluating positive-class precision, recall and F1 rather than treating a high headline accuracy as an indication of subscriber identification.

## Missing-data and classifier evaluation

The 2,000-row modeling exercise included missingness, invalid measurements and outliers. The analysis used train-only imputation, IQR capping, categorical encoding, scaling and derived pulse pressure; then compared several classifications.

The saved Random Forest baseline attained macro-F1 of **0.8750** on the validation split and 0.8700 mean cross-validation macro-F1. The training macro-F1 was 1.0000, so overfitting was discussed rather than concealed.

![Saved aggregate Random Forest confusion matrix](figures/imputation_confusion_matrix.png)

No original patient-level or participant data is provided. This was an educational dataset, not a clinically validated model.

## Bank Marketing: threshold-tuned HistGradientBoosting

A second project compared six classifiers with five-fold stratified CV, emphasizing F1 for the minority subscription class. The final model used native categorical features and a 0.20 decision threshold.

| Model / evaluation | Positive-class F1 |
|---|---:|
| Default-threshold HistGradientBoosting (mean CV) | 0.3293 |
| Original HistGradientBoosting, OOF threshold tuning | 0.4826 |
| Native categorical HistGradientBoosting, OOF threshold tuning | 0.4926 |
| Native categorical HistGradientBoosting, validation | 0.4868 |

The selected model was retrained on all 44,211 training rows. The 1,000 test predictions had no supplied ground truth, so their F1 cannot be stated. The validation set was used for earlier comparisons; its result is not an independent untouched holdout. These numbers are historical results, not the result of the new demonstration script.

## Word embedding clustering

The project examined 150 terms represented by 100-dimensional GloVe vectors, comparing K-means, hierarchical agglomerative clustering (HAC), and HDBSCAN with no projection or with PCA, t-SNE and UMAP.

The saved comparison evaluated cluster assignments in the **original** 100-dimensional space to avoid treating distortion in a projection as evidence of improved separation.

- HDBSCAN without projection achieved silhouette 0.2958 but assigned only 47.33% of the words to clusters.
- UMAP + HDBSCAN achieved silhouette 0.1753 with all words assigned.
- Two-cluster PCA + HAC achieved silhouette 0.1782 in the subsequent cluster-count evaluation.

![Clustering evaluation in original embedding space](figures/embedding_clustering_metrics.png)

The findings illustrate the tradeoff between cluster quality, coverage and projection. No pretrained vectors or raw newsgroup content are redistributed.

## CIFAR-10: neural network training experiments

A controlled comparison examined a baseline dense neural network, batch normalization and SELU activation. In the original saved training experiment, batch normalization produced the highest held-out test accuracy.

| Model | Historical test accuracy |
|---|---:|
| Baseline | 48.55% |
| SELU | 50.00% |
| Batch Normalization | 52.87% |

![Saved training and validation curves](figures/cifar10_training_comparison.png)

SELU reached its minimum validation loss by epoch 9. The batch-normalized model reached 48% validation accuracy sooner (epoch 6), while training longer overall on the original system. These are a comparative training study, not state-of-the-art CIFAR-10 results, and training time depends on hardware and configuration.

## Portfolio implementations

- [Tabular ML demonstration](../tabular_ml.py)
- [Embedding clustering demonstration](../embedding_clustering.py)
- [Neural network demonstration](../neural_networks.py)

The scripts are independent public examples of techniques explored in the coursework, not exact copies of assessment answers. The historical experiments were not retrained when this case-study page was assembled.
