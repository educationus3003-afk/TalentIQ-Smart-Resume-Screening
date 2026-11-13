# What has and has not been validated

- Source dataset supplied in `archive (1).zip`; CSV has 2,484 labeled rows and 24 categories. Two exact duplicate resume text records were removed, followed by exclusion of one very short record (under 30 characters), yielding **2,481 usable unique resumes**.
- The four-model training script is an occupational **category classifier** experiment, not a job-application relevance classifier or prediction of hiring suitability.
- Validation: 80/20 stratified split; TF-IDF inside 5 CV training folds; best model based on mean **weighted F1** for CV folds; evaluate final trained model on held-out 20%.
- Compare holdout accuracy, precision, recall and weighted F1. Weighted F1 may conceal poor results on small categories: add a class-level classification report and confusion matrix in the final research analysis.
- Explicitly document preprocessing, small classes, dataset license/provenance, risk of near-duplicates, potential demographic proxies and category-vs-job matching distinction.
- Benchmark job relevance separately using a labeled (job description, resume, relevance grade) assessment set and HR expert ratings; evaluate ranking metrics such as precision@k / nDCG if suitable.
- Fairness: anonymization is partial, not proof of bias elimination. Demographic parity/equal opportunity require justified reference labels and appropriate consent/data, and may not be estimable on the current dataset.
- Baseline Random Forest accuracy was **76.66%**, so the report's 85% classification target remains unmet. The five-seconds-per-resume performance target must be measured on the screening route, not the classifier alone.
- Do not use real/private CVs in the cloud demonstration. Do not commit raw CSV, PDFs, `*.joblib` or secrets to the repository.
- Reproduce models with `python ml/train_models.py --csv data/raw/Resume.csv --text-column Resume_str --label-column Category`.
