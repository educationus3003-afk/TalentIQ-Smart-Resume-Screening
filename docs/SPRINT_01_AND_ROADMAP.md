# TalentIQ — milestone evidence and roadmap

## Evidence summary, Sprint 01

Implemented a custom responsive Flask/Jinja dashboard UI, local SQLAlchemy jobs store, real PDF/DOCX extraction, limited redaction, TF-IDF + skill coverage relevance index, temporary candidate profiles, human comparison view, export and demonstration data. See `README.md` for scope warnings and reproducible local setup.

**This milestone is not a complete evaluated ML hiring system.** No dataset, pretrained classifier or fairness metrics were supplied. The ML laboratory intentionally indicates pending experiments.

## Next steps, tied to MEC Chapter 4–6 expectations

| Sprint | Work | Evidence to capture |
|---|---|---|
| 2 — Design review | Ask supervisor to review UI and system architecture; refine Figma wireframes and diagrams; test responsive keyboard navigation | Screenshots from actual app, labelled mockups, use case / sequence / ER diagrams |
| 3 — NLP dataset | Verify resume dataset license, labels, counts and class balance; select train/test split; clean and document inputs | Dataset manifest, preprocessing code, class distribution, duplicate audit |
| 4 — Four ML models | Run NB, LR, Random Forest and SVM with stratified CV and held-out evaluation | Confusion matrices, precision/recall/F1 tables, environment and seed |
| 5 — Matching validation | Design actual job-resume relevance dataset with expert ratings; compare TF-IDF baseline to better approaches | Ranking evaluation (nDCG/precision@k), known failure modes, citations |
| 6 — Privacy/fairness | Improve PII masking, evaluate with authorized demographic/outcome labels where available; add privacy controls | Masking error analysis, fairness report (or explicit data limitation) |
| 7 — Production readiness | Add authentication, access controls, secure uploads, integration tests, review security/legal obligations | Test cases, performance logs, security checklist, deployment screenshots |
| 8 — Reporting | Prepare Chapters 4 (design), 5 (development/evaluation), 6 (conclusion/limitations), poster and viva | Real screenshots, GitHub code link, manual, submission package |

## MEC source alignment

- Project objectives: four models, 500+ sample target, PDF/DOCX upload, job description, ranking, bias reduction, CSV and performance evaluation.
- Report's architecture: Flask API, MySQL + SQLAlchemy, NLP and three logical layers. This starter uses SQLite by default solely to remove setup friction; set MySQL `DATABASE_URL` to match final documented architecture.
- Current report contains conflicting chronology (dated 2025) and statements of already trained models without experiment artifacts; verify, revise and explain them with your supervisor.
- Do not claim benchmark metrics without saved logs and actual model outputs.

## Human-authored quality process

Maintain clear issue statements, commit code in meaningful increments, record rejected alternatives, describe problems and fixes, and take screenshots directly from the working app. Explain each decision in the student's own terms. Don't falsify dates, tests, authoring credit, interviews, evidence or grades.
