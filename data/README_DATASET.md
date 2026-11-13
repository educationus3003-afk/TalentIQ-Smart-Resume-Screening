# TalentIQ: training data setup

The TalentIQ Distinction Release ZIP includes a **trained Random Forest category classifier** and genuine evaluation outputs but excludes raw training resumes for privacy/size. The three DOCX files under `sample_data` are synthetic interface test fixtures only. The delivered trained model was built from the supplied uploaded `archive (1).zip`, and the training CSV is not redistributed.

## Preferred academic research dataset

- Source: Kaggle, "Resume Dataset", by Snehaan Bhawal
- Source URL: https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset
- Published dataset description: 2,484 resume examples, **24** occupational categories.
- CSV columns: `ID`, `Resume_str`, `Resume_html`, `Category`
- The dataset's Kaggle listing labels it CC0. Verify current terms/provenance before use.

The previous planning report refers to around 2,400 resumes and 25 categories; the latter is not correct for this specific source. Record the actual audit counts in the final report.

## Download and inspect (Windows, PowerShell)

1. Visit the Kaggle link, sign in and click Download.
2. Extract the downloaded archive to a temporary directory.
3. Locate `Resume.csv`; copy **only** it to `TalentIQ/data/raw/Resume.csv`.
4. From the TalentIQ root directory in VS Code, run:

```powershell
.\.venv\Scripts\python.exe scripts\check_dataset.py --csv data\raw\Resume.csv --text-column Resume_str --label-column Category
```

Review duplicate resume texts, label distribution and missing fields. Do not print personal resume contents in your screenshots or upload the raw dataset to the public repository.

## Train and evaluate four supervised models

```powershell
.\.venv\Scripts\python.exe ml\train_models.py --csv data\raw\Resume.csv --text-column Resume_str --label-column Category
```

The script creates `ml/metrics.json` and `ml/category_classifier.joblib`. Open the ML Laboratory page again to see real benchmark results.

**The benchmark predicts resume occupational category, not suitability for a specific vacancy.** The app's job match index is a separate, preliminary TF-IDF/skill-coverage heuristic. Validation of job-match relevance and fairness requires additional labeled job-resume pairs and analysis.

## Alternative dataset

"Updated Resume Dataset" is smaller (~962 entries across 25 categories) and typically has `Resume` and `Category` columns. If using it, replace the column name argument accordingly and revise the project report's dataset description. Kaggle: https://www.kaggle.com/datasets/gauravduttakiit/resume-dataset
