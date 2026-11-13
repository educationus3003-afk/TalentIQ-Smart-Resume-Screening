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
