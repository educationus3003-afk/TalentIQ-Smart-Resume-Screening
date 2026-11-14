# TalentIQ - MEC Bachelor Project Guide alignment and honest results

**Scope:** software/product-development project, Middle East College Bachelor Project Guide (MEC_CEE_GUI_002_03), valid until 22 Dec 2026, compared to student-supplied Chapters 1-3 and this source release.

## Functional requirements

| Requirement | v3 release candidate | Verification |
|---|---|---|
| PDF and DOCX resumes | Implemented with text extraction and strict size/type validation | Existing integration tests; rerun v3 |
| Job descriptions and job management | Implemented and persisted in MySQL | Existing v2 production deployed; verify after v3 |
| Anonymous candidate ranks and comparison | Implemented as preliminary TF-IDF + recognized-skill index | Unit tests and user acceptance |
| CSV reports | Implemented | Integration tests; formula injection mitigation |
| Add more CVs for same job | Implemented within one active 2-hour session | Existing v2 tests and v3 acceptance |
| Private self-signup recruiter accounts | Added in v3; **not yet deployed or integration-verified** | New integration suite, staging and UAT required |
| Per-user job and screening isolation | Added through new `user_accounts`, `job_owners` tables and owner-bound session tokens | Two-client regression tests; staging required |
| Four offline resume-category ML classifiers | Recorded: NB, Logistic Regression, Random Forest, SVM | `ml/metrics.json` |
| 85% held-out occupational classification accuracy | **Unmet**: best previous 76.66% (weighted F1 75.22%) | Improve with training-only CV, then externally validate |
| Demographic parity / equal opportunity | **Unmeasured**: no consented demographic and qualification labels | `ml/fairness_audit.py` provides calculations, not fabricated evidence |
| Under five seconds per resume in production | **Unverified on Railway** | `scripts/benchmark_local.py` records local synthetic latency only; measure Railway separately |
| Ethical review, privacy & client acceptance | Partial: scoped accounts and temporary masked data; acceptance letter pending | Consent, risk review, UAT letter |

## Critical research correction

`ml/metrics.json` measures **occupational category prediction** over 2,481 unique resumes split into 1,984 training and 497 held-out test samples. The best recorded model is Random Forest: accuracy **0.7666**, weighted F1 **0.7522**. The web UI's job-relevance score is a separate heuristic, not the trained classifier's calibrated hiring prediction. Claims that the algorithm has 85% suitability accuracy, trained candidate-to-job classification, or proven bias mitigation are NOT supported.

The original planning report mentions spaCy/NLTK preprocessing and Bootstrap. The delivered source's screening pipeline uses Python text processing, scikit-learn TF-IDF, and custom CSS; align the report with what the app **actually implements**, or implement and prove any claimed additional methods. Likewise, the 500+ labeled resume-and-job-description pairs are not established merely by a resume occupational-category CSV.

## Latency and fairness

The included local latency JSON is from three **synthetic DOCX** files measured repeatedly on a Linux/Python 3.13 environment (in-memory extraction + TF-IDF). It cannot establish the nonfunctional 5-second target for real files on Railway. To verify the target, record end-to-end upload wall-clock time for different PDF/DOCX sizes on live staging and report sample size, median and p95.

The fairness CLI requires an explicitly authorized evaluation file with `group,qualified,selected` fields. It can calculate selection-rate gap and true-positive-rate gap. Without genuine protected-group labels and independently justified qualification labels, any numeric claim of demographic parity or equal opportunity would be speculation. Candidate masking is not proof of group fairness.

## Guide checklist before final university submission

- Guide pp. 18-19, 61-62: design architecture, wireframes, use-case/sequence/activity/class/ER diagrams, database fields and access-control explanation. Revise the existing Chapter 4 for `user_accounts` and `job_owners` after v3 is accepted.
- Guide pp. 21-22, 62-64: code evidence, screenshots of **every final page**, unit/integration/system/UAT test cases and actual outcomes, deployment specifications and requirement-fulfillment table.
- Guide pp. 22-23, 65: social/legal/ethical impact, privacy, consent, fairness and sustainability, limitations and recommendations.
- Guide pp. 26-30: A4, 12 pt Times New Roman, 1.5 line spacing, required margins, front matter, correct numbering, captions and references; 10,000-12,000 word target for Design & Implementation (verify exclusions and report scope with supervisor).
- Guide pp. 23, 30-32: final presentation/viva, GitHub source link, final upload, student/supervisor forms and client organization acceptance letter.
- Current four sections provide roughly 14,500 raw extracted words including preliminaries and table text. This is not the official report body count; calculate the final count correctly and edit in the student's source files to meet the guide. Do not secretly discard figures, references or consent documents to hit a number.

## Still needs external confirmation

The student's true role in the project, supervisor feedback, client-authored approval letter, final plagiarism/originality declaration and institutional approval cannot be generated as if already received. Attach genuine signed documents and complete a real two-user staging test. No grade, distinction result, fairness or model performance improvement is guaranteed by adding registration.
