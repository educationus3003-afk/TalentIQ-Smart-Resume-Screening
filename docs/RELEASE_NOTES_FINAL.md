# TalentIQ final academic demonstration release

Changes relative to the earlier deployed release:

1. The multi-resume upload workflow supports appending new batches to the current same-job screening, with duplicate checks and a deliberate reset option. The 15-CV cap, 2-hour expiry, and single-process storage remain unchanged.
2. Candidate labels are job-specific and anonymous (`Candidate 001 for Junior Data Analyst`) in dashboard, candidate review, detail, comparison, and CSV export.
3. Candidate avatar numbers use stable labels, not the current sort position.
4. Settings and sidebar wording now distinguish a protected online demonstration from a localhost-only prototype.
5. A new Flask integration test checks role-context labels, comparison, candidate detail, CSV and alias protection.
6. All training metrics are unchanged. The ML Lab describes category classification, **not** applicant suitability.

Verification available in this delivery environment: 8 standalone processing tests passed; Python compilation and 12 Jinja templates parsed successfully. The full Flask integration tests were not run in this environment because Flask could not be installed. Run them locally before pushing to GitHub. The hosted update is not yet verified and should not be claimed as client-accepted.
