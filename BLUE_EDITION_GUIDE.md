# TalentIQ — Blue Edition: user guide

This upgrade adds a **navy/black/blue user interface** with an optional **white/blue** appearance, plus CV guidance features. It keeps the existing Flask, SQLAlchemy and transparent TF-IDF screening workflow.

## Start in VS Code on Windows 10/11

1. Extract `TalentIQ_Professional_Blue_White.zip` using **Extract All**.
2. Open the extracted folder in VS Code, and verify `run.py` and `requirements.txt` are visible directly in the Explorer. This ZIP has no extra nested `TalentIQ` directory.
3. Open **Terminal → New Terminal** (PowerShell) and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

4. Visit http://127.0.0.1:5000 in Chrome or Edge.

If you already have an older TalentIQ local database and want to keep your jobs, copy only the `talentiq_local.db` from your previous project folder to this project folder **before** starting. Make a backup; don't put databases with real user data in GitHub.

## Try the new features

1. **Appearance** at the upper right: switch Navy Night (black/blue) and Frost White (white/blue). This browser remembers your choice.
2. **CV Improvement Studio** (sidebar): upload one PDF/DOCX resume, paste a job description and click **Analyze CV & identify gaps**.
3. Review **detected role skills**, **job keywords not detected**, **document section checks**, and **editable example bullet frameworks**.
4. **Job Studio → Resume Upload → Candidates → Candidate profile**: view the same CV guidance inside the usual recruiter workflow.
5. **Compare** candidates and **Reports → Export CSV**; exports now include a short list of CV improvement note titles.

## Key accuracy boundaries

- A missing keyword means **not detected in extracted text**, not necessarily a missing qualification. The recognizer uses a finite English-language skill dictionary. Synonyms, unusual formatting, scanned PDFs, and other languages may be missed.
- Guidance examples have placeholders such as `[real KPI]`; replace only with truthful, verifiable experience. Never keyword-stuff or invent achievements.
- The default matching number remains a **preliminary, uncalibrated TF-IDF/skill-coverage index**. It is **not** an ATS score, selection verdict or trained probability of hiring success.
- Preferred job skills are separated only when the job description contains recognizable wording such as `bonus`, `preferred` or `nice to have`; verify the distinction manually.
- CV Studio processes one uploaded document in the current request and does not persist the result to screening history or the local database. HTTP response and browser caches should still be handled responsibly.
- Identifying details are masked conservatively; masking can miss information. This prototype is not ready for unrestricted public exposure or real hiring without production authentication, privacy and security reviews.

## Testing

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The code includes processing tests, Flask route tests and CV-feedback tests. The full Flask test suite must be run in your local environment after dependencies are installed.

## Academic alignment

The current milestone supports the existing report's required upload, job description, anonymized screening, ranking, CSV export and four-model training script. This new CV feature is a **transparent, rule-based extension**, not a generative model or a validated ATS evaluator. Model training, fairness metrics and bilingual Arabic/English evaluation remain separate research milestones requiring datasets and testing evidence. Document your contributions and any external assistance in accordance with the project guidelines.
