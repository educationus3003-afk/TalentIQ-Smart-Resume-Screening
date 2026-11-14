# Chapter 4 - design and implementation evidence plan

Based on the Middle East College Bachelor Project Guide (Computer Science design chapter requirements). The report must describe **the actual system**, rather than inventing features not in the implementation. Use your own screenshots from the final application.

## 4.1 Introduction
State project objective, user (HR/recruitment officer), scope, design rationale, and how Chapter 4 is organized.

## 4.2 System Architecture and Detailed Design

**Figure 4.1 - TalentIQ three-layer architecture** (draw in diagrams.net):
- Presentation: Flask/Jinja templates, custom CSS, JS, the browser.
- Processing: Flask routes, PDF/DOCX parsing, anonymization, preliminary similarity/skill matching, CSV exporter; offline ML training/evaluation.
- Data: SQLAlchemy `jobs` table in SQLite locally / MySQL deployment; *temporary in-process* screening state (do NOT claim it is a SQL table).
- The offline category classifier and candidate/job relevance engine are **separate** and the classifier is **not yet wired into individual candidate relevance scores**.

**Figure 4.2 - Use-case diagram:** Actor Recruiter; create job, upload resumes, view ranking, inspect evidence, compare candidates, export CSV, review research metrics, clear session. Optional second actor CV Owner for request-only CV improvement. A shared-credential demonstration login is implemented; full role-based accounts and public signup are not.

**Figure 4.3 - Activity diagram:** Create job -> validate -> upload documents -> parse -> mask limited identifiers -> tokenize/TF-IDF & skill match -> display rankings -> human review -> export -> delete session. Include error branches for unsupported/scanned/corrupt files.

**Figure 4.4 - Sequence diagram:** Recruiter -> Browser -> Flask routes -> parser -> screening engine -> session store -> template; separate optional ORM/MySQL call for saving job.

**Figure 4.5 - ER diagram / data design:** Implemented `Job` entity (`id`, `title`, `department`, `location`, `employment_type`, `description`, `created_at`). Screening sessions are stored in process memory and expire; draw these in a data-flow/in-memory structure, not as persistent SQL entities.

**Figure 4.6 - ML research pipeline:** Labeled resume CSV -> cleaning/deduplication -> stratified train/test split -> stratified 5-fold training CV -> TF-IDF inside each fold -> NB/LR/RF/SVM -> weighted F1 comparison -> holdout evaluation -> metrics JSON and best classifier. Distinguish from job-specific match ranking.

## 4.3 UI/UX design - screenshots from the real application

Use Windows Snipping Tool (Win+Shift+S) or Chrome screenshot. Set browser zoom to 100%, Windows scaling unchanged, scroll to top, and capture the main page without private personal details or browser desktop/taskbar when possible. Save in `docs/screenshots/chapter4/` with the exact names below; use a fake/test vacancy and the synthetic demo profiles, or appropriately approved anonymized examples.

| Figure | Capture | Filename | What the caption should describe |
|---|---|---|---|
| 4.7 | Overview, dark theme, populated with demo data | `fig_4_07_dashboard_dark.png` | Dashboard cards, candidate overview and workflow |
| 4.8 | Overview, light theme | `fig_4_08_dashboard_light.png` | Theme switch and visual accessibility |
| 4.9 | Job Studio, completed job creation form | `fig_4_09_job_studio.png` | Job criteria and description input |
| 4.10 | Resume Upload, selected sample files | `fig_4_10_resume_upload.png` | PDF/DOCX upload validation and workflow |
| 4.11 | Candidate Review, populated table | `fig_4_11_candidate_ranking.png` | Evidence-oriented candidate comparison and sortable/reviewable data (do not claim server sorting if absent) |
| 4.12 | Candidate Detail with matched/unmatched skill evidence | `fig_4_12_candidate_detail.png` | Detailed preliminary score components and rationale |
| 4.13 | Candidate Compare, two selected demo profiles | `fig_4_13_compare.png` | Comparison features and human review |
| 4.14 | CV Improvement Studio, input form | `fig_4_14_cv_studio_input.png` | CV upload and job description entry |
| 4.15 | CV Improvement Studio, generated feedback | `fig_4_15_cv_studio_result.png` | Missing terms, section checks and suggested improvements |
| 4.16 | ML Laboratory after genuine training | `fig_4_16_ml_lab_results.png` | Four classifier benchmark and actual held-out results |
| 4.17 | Fairness & Privacy | `fig_4_17_fairness.png` | Implemented masking and currently unimplemented fairness evaluation |
| 4.18 | Reports with active screening | `fig_4_18_reports.png` | CSV report workflow and controlled export |
| 4.19 | Mobile responsive navigation | `fig_4_19_mobile.png` | Screen-size adaptation |

Chapter 4 focuses on **design**. It is fine to include polished prototype screenshots here, but keep genuine working screenshots, test outputs, logs and deployment evidence especially for **Chapter 5**. Avoid padding Chapter 4 with duplicate shots. If the supervisor wants a shorter chapter, choose a main representative subset and move extras to the appendix.

## 4.4 Security and privacy design
Document the localhost-only prototype, single shared application, CSRF tokens, restricted uploads, request size, memory TTL, CSV protection, password-gated synthetic demo, and limitations of name masking. Distinguish between implemented and planned protections. Do not claim protected demographic fairness is proved.

## 4.5 Design tools and decisions
Explain Figma/diagrams.net, dark vs light design, keyboard focus, no external JS bundles, responsive grid, why Flask + MySQL was selected to match the project scope. Cite used assets/libraries.

## 4.6 Summary
Summarize how the design leads to the implementation and testing covered in Chapter 5.

## Screenshot capture sequence
1. Run locally -> create a test job -> load synthetic demo workspace (or upload authorized test resumes).
2. Verify each screen manually.
3. Take screenshots in sequence above and save named files.
4. Create diagrams using the **actual code**, not assumptions.
5. In the report put `Figure 4.X: ...` centered **below** each figure per MEC guide, and refer to each in prose.


## V3 note (only after testing)
After enabling and verifying opt-in registration, add the branded registration screenshot, new `user_accounts`/`job_owners` ER relationships, registered-login sequence, and access-denied cross-user case. See `REPORT_V3_ADDENDUM.md`. Until v3 is deployed, use actual v2 screenshots instead of depicting untested screens as live.
