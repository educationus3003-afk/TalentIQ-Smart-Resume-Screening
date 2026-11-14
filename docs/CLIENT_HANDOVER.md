# TalentIQ - Final client handover and Railway update

## Delivery status and limitations

- **Existing service:** Railway has been reported active and password-protected at `https://web-production-71b93612.up.railway.app`.
- **Existing database:** Railway MySQL is active, and a record for `Junior Data Analyst` has been observed in the `jobs` table.
- **This handover release:** A new local source-code revision. The client or maintainer must push it to the linked GitHub branch and verify the resulting Railway deployment. The updated code is **not** automatically live merely because the ZIP was delivered.
- **Permitted demonstration data:** Synthetic CVs only. Do not share or upload personal applicant data to the academic demo.
- **Security:** Rotate any previously exposed MySQL passwords through Railway's Database -> Config -> Connection -> Regenerate; check references after rotation. Never send credentials in screenshots/chat/source code.
- **Academic status:** Reported baseline is 76.66% hold-out *resume-category* classification accuracy; the live 70/30 candidate relevance index is a separate heuristic and has no validated hiring accuracy.

## Updated candidate labels

- Dashboard / candidate table / candidate details / comparison / CSV: **Candidate 001 for Junior Data Analyst**, etc.
- Applicant names remain hidden. These labels are document references, not ranks or hiring decisions.
- Comparison rows use stable candidate numbers instead of temporary display order.

## Updating the existing Windows project and Railway deployment

**Do not delete the existing Git repository, `.git` folder, Railway project, MySQL service, or Railway variables.**

1. Download `TalentIQ_Final_Web_App.zip` and copy it to Downloads.
2. Open VS Code in the existing Git-backed project, e.g. `C:\Users\Aiman Nasar\Downloads\TalentIQ_Distinction_Release`.
3. Back up the existing project folder before copying new files.
4. Open **PowerShell** in that project folder and run:

```powershell
Expand-Archive -LiteralPath "$env:USERPROFILE\Downloads\TalentIQ_Final_Web_App.zip" -DestinationPath . -Force
```

This merges the updated code over the existing project and leaves `.git` and `.venv` in place. If using CMD instead, open a PowerShell terminal in VS Code for the command above.

5. Run automated tests in the existing Python environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

6. Fix any failing tests before pushing. In particular, confirm the same-job, two-batch resume test and new candidate-context test.
7. Commit only safe files. First inspect `git status` and ensure no `.env`, private CV, raw training dataset, local database, or passwords have been staged:

```powershell
git status
git add app ml/metrics.json tests docs README.md requirements.txt Procfile .gitignore
# Review the staged paths before committing.
git diff --cached --name-only
git commit -m "Improve contextual candidate labels and multi-resume screening"
git push origin main
```

8. Railway normally deploys from the linked GitHub branch on push. Confirm **web -> Deployments -> latest commit -> Active** and open the live HTTPS site. If no deployment occurs, check **web -> Settings -> Source** for autodeploy settings.
9. Never share private demo login credentials. Use a private/incognito window to check the TalentIQ /login screen.
10. **Final acceptance scenario:** Create or select one synthetic `Junior Data Analyst` job, upload CV A, then add CV B and CV C *without choosing a fresh screening*. Confirm that Candidate 001, 002 and 003 remain in one list, open detail/compare, export CSV and check all three contextual labels. Re-upload CV B and verify it is skipped, then test a deliberate fresh screening and confirm reset is intentional.
11. Create one new sample job and confirm it appears in Railway **MySQL -> Database -> Data -> jobs**, then restart only the **web** service and confirm the job persists. Temporary candidate records will **not** survive the restart.
12. Save sanitized screenshots and a test log in Chapter 5 evidence. Close the loop with the client's acceptance confirmation.

## Client acceptance checklist

| Item | Expected result | Evidence to retain |
|---|---|---|
| Private login | Anonymous requests are challenged | Screenshot without credentials |
| Persistent jobs | A saved job appears in MySQL and after web restart | Database and UI captures |
| Three resumes, same job | All three appear after two or three batches | Candidate page screenshot |
| Duplicate detection | Re-upload of same CV is skipped | Warning message screenshot |
| Candidate role context | All pages and CSV identify role next to anonymous number | UI and CSV example |
| Comparison | Select and compare at least 2 candidates | Compare screenshot |
| CV improvement | Returns grounded keyword/section advice | Synthetic CV screenshot |
| Offline ML report | Shows 4 measured category classifiers | ML Lab screenshot |
| CSV export | CSV contains no raw resume text | CSV open in spreadsheet app |
| Security rotation | Old exposed DB password invalidated | Railway confirmation (no values) |

## Source code / academic handover

- `app/` contains Flask routes and templates.
- `ml/metrics.json` contains genuine category benchmark results; `ml/train_models.py` can reproduce the experiment with an authorized dataset.
- `ml/category_classifier.joblib` is for controlled local research only; it is excluded from Git commits and not used to score hiring suitability.
- `tests/` contains processing, Flask, auth and multi-resume integration tests.
- The GitHub repository is **private**; examiners need a specific invitation to inspect source code.
- The application stores temporary masked screening results in one Python process for up to 2 hours. It is **not** a production multi-user ATS.

## Sign-off items that must remain open until verified

- New code pushed and latest Railway deployment Active.
- Windows pytest output saved and reviewed.
- Batch A+B+C test and CSV context test demonstrated to client.
- Exposed DB password securely rotated.
- Post-deployment smoke test and screenshots filed with Chapter 5.
- Any remaining fairness, latency, multilingual and job-relevance evaluation documented as limitations, not achieved requirements.

## New v3 release note - pending staging

The earlier sections describe the prior deployed release. The optional self-registration and owner-isolated job update is now a **separate v3 release candidate**. It is not automatically live; first run the new tests, back up MySQL, stage the schema additions, then merge to the connected production branch after client approval. Refer to `V3_REGISTRATION_AND_RAILWAY_ROLLOUT.md` and `CLIENT_V3_ACCEPTANCE.md`. The existing live v2 deployment should remain accessible until that process is complete.
