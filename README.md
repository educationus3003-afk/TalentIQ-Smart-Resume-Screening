# TalentIQ — Smart Resume Screening System Using Machine Learning

**Distinction Release: professional Blue Edition interface, CV Improvement Studio, and measured four-classifier ML benchmark.**

A polished local research application designed around the Middle East College project plan. This is a **working prototype**, not a certified hiring system. It uses real PDF/DOCX text extraction and a transparent TF-IDF + skill-coverage relevance index for candidate review. The four-classifier research benchmark has now been executed on the user-supplied labeled CSV (occupational category classification only), with genuine results stored in `ml/metrics.json`. The winning model is provided as an offline `joblib` artifact.

## What is implemented now

- Premium navy/black/blue interface with a white/blue toggle, readable responsive layouts, and self-hosted icons (no React/Node build step).
- Dashboard, Job Studio, Resume Upload, Candidates, Candidate Detail, Compare, **CV Improvement Studio**, ML Laboratory, Fairness & Privacy, Reports, and Settings.
- Working job creation and storage using SQLAlchemy. Local default: SQLite for easiest setup; MySQL available with a connection URL.
- Multi-file PDF/DOCX upload (1–15 resumes total per screening; 4 MB per file; 12 MB combined request).
- **Add more resumes:** later uploads for the same job are appended to the current 2-hour session. Existing candidates remain visible, duplicate resume texts are skipped, and all candidates are re-scored together for consistent TF-IDF comparisons. Use the optional *Start a fresh screening* checkbox to replace them. Selecting another job starts a new screening.
- In-memory document parsing, email/phone/labeled-field redaction and limited candidate name header masking.
- Real TF-IDF cosine similarity, recognized-skill coverage, preliminary relevance index, matched/missing skills, optional-skills grouping, candidate comparison, CSV export and rule-based CV improvement guidance.
- Five synthetic examples for an interactive demo. **Demo scores are calculated**, not hardcoded.
- In-process screening state with a maximum 2-hour TTL. Masked extracted text is held only in memory to support additional batches; no uploaded file bytes or candidate results are stored in MySQL. Server restart, new-job screening and "Clear session" remove the current result. This prototype does not preserve history across browser sessions or deployments.
- Four trained/evaluated supervised classifiers (NB, LR, RF, SVM); saved best classifier, cross-validation metrics, holdout reports and confusion matrix.
- Unit/API tests and implementation documentation.

## Windows 10/11 — run in VS Code

1. Extract `TalentIQ_Distinction_Release.zip` to your **Desktop**. Open the extracted `TalentIQ_Distinction_Release` folder containing `run.py` and `requirements.txt`.
2. Open **VS Code → File → Open Folder → Desktop/TalentIQ**.
3. Open **Terminal → New Terminal** (PowerShell) and type:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

If you only have Python 3.12, replace `-3.11` with `-3.12`. **Run the commands from inside the TalentIQ folder.** It is important that `requirements.txt` and `run.py` are visible in VS Code's Explorer.

4. Open **http://127.0.0.1:5000** in Chrome or Edge.
5. Click **Load demo workspace** to explore all screens using *synthetic* resume data. To screen real authorized files, create a job in **Job Studio**, then visit **Resume Upload**.

To stop: press `Ctrl+C` in the terminal.

### Optional local secret (recommended if keeping sessions after restarts)

Generate a secret locally in PowerShell:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
$env:SECRET_KEY = "paste-the-generated-secret-here"
.\.venv\Scripts\python.exe run.py
```

Do not commit this value or upload a real `.env` file to GitHub.

## Switch local database from SQLite to MySQL

The approved report specifies **MySQL + SQLAlchemy**. SQLite is the no-setup development fallback for Sprint 1. Before presenting the *final* implementation, configure MySQL and test it. In MySQL, create a database and a least-privileged application user:

```sql
CREATE DATABASE talentiq CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'talentiq_user'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX ON talentiq.* TO 'talentiq_user'@'localhost';
```

In the same PowerShell terminal (update password; URL-encode special characters):

```powershell
$env:DATABASE_URL = "mysql+pymysql://talentiq_user:choose-a-strong-password@127.0.0.1:3306/talentiq"
.\.venv\Scripts\python.exe run.py
```

The ORM will create the `jobs` table on startup. On a shared network, use proper authentication and encrypted database connections; **this prototype is localhost-only**.

## ML benchmark (separate academic objective)

Only use licensed or authorized labeled data. The supplied Kaggle CSV has columns `Resume_str` (text) and `Category` (job label). Place the file outside the public repository and run:

```powershell
.\.venv\Scripts\python.exe ml\train_models.py --csv "C:\path\to\resumes.csv" --text-column Resume_str --label-column Category
```

The script drops duplicate resume text **before** splitting, does stratified 80/20 train/test split, applies five-fold stratified CV on training data, fits TF-IDF separately inside each training fold, evaluates each model on held-out test data, and selects by mean training-CV weighted F1. It writes `ml/metrics.json` for the Laboratory page and `ml/category_classifier.joblib` for possible later integration. For this release, results will appear when included in `ml/metrics.json`; rerun the script on a verified dataset to reproduce them. **Category accuracy is not evidence of job-matching accuracy.**

Run unit and API tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Safety and limitations

- **Account-separated recruiter registration is available in the v3 candidate release, but it is not production-grade identity verification.** Use only synthetic candidates in the hosted academic demonstration. Do not use it for actual hiring decisions.
- **No guarantee of full anonymization.** Names and other identifiers may remain in free text. Only a constrained masking prototype is implemented, so inspect the results manually.
- Resumes are not written to disk by the app. The service retains only partially masked excerpts and screening results in **server process memory** for up to 2 hours, then expires them on later requests. Job profiles are saved; exports persist once downloaded by the user. Filenames shown in candidate output are anonymous aliases.
- If several Python processes are running, memory sessions are not shared. Use single-process dev mode only. In production, redesign state handling with privacy controls and proper authentication.
- Scanned/image-only PDF extraction requires OCR, not included. Arabic NLP, robust multilingual NER, demographic parity/equal opportunity evaluation, and production security remain future milestones.
- The index (70% cosine similarity + 30% explicit skill coverage when recognized) is a **heuristic**, not a trained classifier, hiring probability, objective competency assessment, or automatic rejection rule. All hiring decisions require human judgement.
- The 5-second target and 85% test accuracy target in the existing report are **not claimed or achieved** by this release. Benchmark them when the dataset and test cases are ready.

## Files

- `app/templates`: all page layouts.
- `app/static/css/style.css`: base responsive design system; `app/static/css/blue-edition.css`: navy + white themes and CV feature styling.
- `app/static/js`: interactions, theme preference and self-hosted icons.
- `app/services/screening.py`: in-memory parser, redaction, transparent relevance engine and CV guidance heuristics.
- `app/services/store.py`: session-scoped ephemeral screening data.
- `app/routes.py`: pages, upload, comparison, export, demo.
- `app/models.py`: SQLAlchemy persistent job records.
- `ml/train_models.py`: reproducible offline four-model experiment.
- `tests`: processing and Flask integration tests.
- `docs/`: sprint, design and evaluation notes.

For the academic report, describe only what the code actually does. Keep real screenshots, test outputs, timings, dataset citations, supervisor feedback, and a Git commit history of changes. Credit any outside code or AI assistance according to MEC academic-integrity rules.

## Start with a real dataset (required before classifier evaluation)

See **`data/README_DATASET.md`** for the recommended Kaggle resume dataset (2,484 resume examples across 24 categories), the download procedure, a dataset-auditing command, and an exact command to train and compare the four classifiers. The raw resume CSV and its PDFs are deliberately not bundled or committed to GitHub. A compact trained Random Forest model is included for reproducible local demonstration; `.gitignore` excludes it from the deployment repository. This is separate from the three synthetic demonstration DOCX files.

## Blue Edition enhancement

See **`BLUE_EDITION_GUIDE.md`** for the updated interface, theme switching, CV keyword-gap report, section checks, privacy limitations and exact Windows instructions. Missing skills are **not detected terms**, not verified competency gaps. All advice examples must reflect genuine candidate experience.


## Release notes
See `docs/CHAPTER_4_SCREENSHOT_PLAN.md`, `docs/DEPLOYMENT_RAILWAY.md`, and `docs/RESEARCH_VALIDATION.md`. Avoid uploading real personal CVs to the online demo.

## Measured baseline on supplied data

- 2,484 total source rows; 2,481 usable unique after text-length filtering and deduplication.
- 24 categories, 1,984 train, 497 held-out test.
- Highest CV weighted F1: Random Forest (71.01%); held-out test accuracy 76.66%, weighted F1 75.22%, macro F1 71.20%.
- The 85% accuracy target is **not achieved**. Do not claim this model is a validated job suitability or hiring predictor.
- See `ml/EVALUATION_RESULTS.md` and `docs/RESEARCH_VALIDATION.md`.

## Final handover update (2026-11-14)

- Candidate labels include the job context (for example, `Candidate 001 for Junior Data Analyst`) without disclosing applicant names.
- The same job can accept additional CV batches without discarding earlier temporary results; duplicates are skipped.
- Use a private Railway demo with sample resumes, not real applicant records.
- Details of GitHub update, new deployment checks, final acceptance and client handover are in `docs/CLIENT_HANDOVER.md`.

## Professional login update (November 2026)

The protected Railway demo now has a branded `/login` screen and Sign out action. Unlike the browser's former HTTP Basic Auth popup, the first-party page can be styled to match TalentIQ. It uses existing `SECURE_DEMO`, `SECRET_KEY`, `DEMO_USERNAME`, `DEMO_PASSWORD` variables. See `docs/PROFESSIONAL_LOGIN_DEPLOYMENT.md`. That was the v2 shared-account design; the later v3 release candidate adds opt-in registered accounts and per-user ownership. See the v3 rollout guide before deploying.

---

## v3 recruiter-account release candidate (NOT YET LIVE)

New source revision adds opt-in `/register` and separately owned recruiter jobs and temporary screening sessions. `app/models.py` adds `user_accounts` and `job_owners` without changing the existing MySQL `jobs` schema. The current administrator retains `DEMO_USERNAME` / `DEMO_PASSWORD` login. Registered accounts use password hashes and may change passwords. **Do not merge v3 into the deployed Railway `main` branch without backing up the MySQL service and passing the NEW two-account integration tests.**

To enable registration on a tested staging service, set `ALLOW_SIGNUP=1`. For an invited-classroom demo, also set `SIGNUP_INVITE_CODE` (a long random secret). Signup is **off by default**, and **email ownership verification is not implemented**. An invited recruiter uses their email and chosen password; the administrator continues using the existing credentials. See `docs/V3_REGISTRATION_AND_RAILWAY_ROLLOUT.md`.

Job records are persistent; resume screening remains in process memory for no more than two hours and is deleted on logout. This is an academic test tool, not a live multi-tenant hiring ATS. The original occupational-category baseline remains 76.66% held-out accuracy; there is no verified 85% result, group fairness outcome or Railway processing-speed evidence. See `docs/ACADEMIC_REQUIREMENTS_AND_GAPS.md`, `ml/fairness_audit.py`, `scripts/benchmark_local.py`, `docs/CLIENT_V3_ACCEPTANCE.md`.

The 20-test result from November 14 belongs to the **previous v2** release. The v3 Flask integration suite must be run on the Windows laptop or another environment with Flask installed before the release is approved.
