# Release v3 addendum for Chapters 4-6

Use this material **only after the new registration implementation is tested and deployed**. The existing Chapter 4 diagrams and Chapter 5 screenshots must reflect the actual release, not proposed UI.

## Chapter 4 - Database and access control update

The original job posting table (`jobs`) remains unchanged. The `user_accounts` table stores one account per recruiter (email, display name, one-way password hash, session invalidation version, active status and timestamp); it does not store plaintext passwords. The `job_owners` table links each job to one account through foreign keys. Existing unowned jobs are assigned to the legacy administrator during the upgrade; newly created jobs are linked to their creating user. Every job-list, resume-upload and screening retrieval route checks the signed-in account. The screening token also contains server-side ownership metadata, so a token from one recruiter does not authorize another.

For the final ER diagram show: UserAccount 1-to-many JobOwner, Job 1-to-1 JobOwner. The active screening is currently in temporary process memory and is not a permanent database entity.

## Chapter 5 - Implementation evidence

Include the new registration interface and registered login, account-specific job lists, cross-account denied upload test, password change, and the existing final dashboard, Candidate Review, Compare, Reports and Settings screens. Note that account registration is disabled by default (`ALLOW_SIGNUP=0`) and should be enabled only after staging checks. Repeat automated tests after deploying and include counts **from actual output**, not the old 20-test screenshot for the changed release. Supplement tests with client UAT and clean deployment logs.

## Chapter 5 - Classification and fairness limitations

Retain the documented baseline results: Random Forest 76.66% held-out occupational-category accuracy and 75.22% weighted F1, below the originally proposed 85% performance target. Do not describe this as a measured suitability score. The new offline `ml/fairness_audit.py` supports demographic parity and equal opportunity calculations only if consented group labels, independent ground truth and outcome labels are available. In the present release, these metrics remain unmeasured. The local synthetic latency result must not be represented as Railway production latency.

## Chapter 6 - Conclusion and future work

The project demonstrates a deployed, human-reviewed, explainable prototype with job profiles, resume extraction, preliminary relevance ranking, anonymized candidate labels, candidate comparison and export. With v3 verified, it also demonstrates recruiter account isolation. Remaining limitations include lack of email verification, two-hour in-memory screening state, constrained anonymization, unsupported scanned PDFs and Arabic NLP, no independently validated job suitability or group fairness, and absence of real-world UAT until client sign-off. Future work should prioritize data governance, consent and access controls, independent relevance labeling, true multilingual evaluation, account recovery, durable encrypted screening history and impact-aware fairness auditing.
