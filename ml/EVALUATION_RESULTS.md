# Measured Model Evaluation (uploaded resume dataset)

Usable unique resumes: **2481**; train: **1984**; test: **497**; categories: **24**.
Best cross-validation model: **Random Forest**. Selection criterion: mean stratified 5-fold CV weighted F1.

| Model | CV F1 | Holdout accuracy | Weighted F1 |
|---|---:|---:|---:|
| Naive Bayes | 50.86% | 54.93% | 50.84% |
| Logistic Regression | 63.88% | 66.00% | 64.90% |
| Random Forest | 71.01% | 76.66% | 75.22% |
| Support Vector Machine | 70.07% | 72.43% | 71.55% |

Random Forest holdout **macro F1: 71.20%**.

These results were measured on occupational category labels, **not CV-job suitability or hiring quality**. The original report's 85% target was not reached by the baseline.

Files: `metrics.json`, `classification_report.json`, `confusion_matrix.json`. Full experiment re-run: see README command. Retain test logs and record local timings as Chapter 5 evidence.

## v3 evaluation note

An optional offline fairness-evaluation CLI (`fairness_audit.py`) and repeatable local latency benchmark are included. The account feature does not change the trained occupational-category baseline. Do **not** infer hiring suitability accuracy from this figure. A broader exploratory classifier tuning job exceeded its execution window; no new candidate model has been validated or substituted for the published Random Forest benchmark.
