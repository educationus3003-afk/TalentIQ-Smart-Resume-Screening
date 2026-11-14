# TalentIQ v3: controlled recruiter registration rollout

**Release status: candidate code package, NOT automatically live.** The existing Railway v2 demo at https://web-production-71b93612.up.railway.app must stay active until v3 passes local, staging and client acceptance tests.

## What changes in v3

- Branded `/register` plus existing `/login`; sign in with registered email, or retain the existing `DEMO_USERNAME`/`DEMO_PASSWORD` for the legacy admin.
- Strong passwords hashed using Werkzeug scrypt. Distinct signed sessions; CSRF checks and simple in-memory per-IP throttles. Registered users can change their passwords, invalidating other browser sessions.
- New MySQL tables: `user_accounts` and `job_owners`. The **existing jobs table is not altered or dropped**. On first successful startup, *unowned legacy jobs only* are attached to the legacy admin account. Ownership of other people's jobs is never changed.
- New jobs and all job listings are owner-scoped. Every resume upload must reference a job owned by the signed-in recruiter. Active screening records also include an owner ID; a copied screening token is not enough to read another user's data.
- **Screening sessions remain temporary (2 hours, in memory)**. They are not permanent candidate histories. Re-deployment, restart, clearing a screening or logging out discards the current result. Export CSV before signing out if needed.
- The existing offline classifier is unchanged and is **not** used to make hiring decisions.

## Release prerequisites

1. Back up the existing Railway MySQL data and keep a copy of the currently deployed GitHub commit. Do not run any schema-changing commands on an unbacked-up database. Record the current deployed revision in the release notes.
2. Stage the code in a separate local Git branch; NEVER overwrite `.git`, `.venv`, local `.env` or customer CVs.
3. Install the exact `requirements.txt` from the release into a Python 3.11 environment and run `pytest -q`. Existing v2 passed 20/20 tests on the developer's Windows laptop. The new v3 multi-account integration tests MUST pass separately; they have not been run on that machine yet.
4. Test locally with secure auth turned on (see below) and a scratch SQLite database. Check two registered users, their jobs, duplicate resume behaviour, no cross-account access, CSV and logout.
5. Perform a safe staging deployment with a test database before merging to the production GitHub branch.

## Local Windows CMD test (secure mode)

```bat
cd /d "%USERPROFILE%\Downloads\TalentIQ_Deploy"
set SECURE_DEMO=1
set SECRET_KEY=replace-this-with-64-random-hex-characters
set DEMO_USERNAME=admin-reviewer
set DEMO_PASSWORD=replace-this-with-a-long-private-admin-password
set ALLOW_SIGNUP=1
set SIGNUP_INVITE_CODE=reviewer-invitation-code-change-me
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe run.py
```

Secure mode sends secure cookies, so for local manual browser testing use **`SECURE_DEMO=0`** (localhost development bypasses authentication) or serve localhost through an HTTPS tunnel / local TLS server. The Flask secure-mode integration tests use an HTTPS test origin; do not disable secure cookies for public Railway deployments.

## Existing Railway service variables

Preserve existing values for `SECURE_DEMO=1`, `SECRET_KEY`, `DEMO_USERNAME`, `DEMO_PASSWORD` and the five MySQL reference variables. **Do not share any secret values in a ZIP, chat, screenshots or GitHub.**

New optional variables, AFTER staging validation:

| Key | Value | Why |
| --- | --- | --- |
| `ALLOW_SIGNUP` | `1` | Enables `/register`. Default is `0`, closed by default. |
| `SIGNUP_INVITE_CODE` | Long private random string | Optional invite-only registration; recommended for academic demos. Leave unset only if genuinely testing open signup. |

The app also refuses to start in an identified Railway environment when `SECURE_DEMO` is disabled. Never unset the secure demo variables on production.

## Production / existing data behaviour

- `db.create_all()` creates `user_accounts` and `job_owners` if missing; it does NOT perform destructive ALTER/DROP operations on the existing `jobs` table.
- The admin account representing the existing `DEMO_USERNAME` is seeded with a synthetic internal email `legacy-admin@talentiq.invalid` and is authenticated through the existing private Railway secret variables. It is not a public registration account.
- Pre-existing jobs with no `job_owners` record are associated with that legacy admin on startup. User-created jobs are recorded as owned by the current account and will not be reassigned.
- Verify all pre-existing jobs are visible after admin login and absent in every registered user account.

## Mandatory acceptance test (two independent browser sessions)

- Anonymous `/jobs` redirects to `/login`; `/health` returns 200.
- Admin signs in with existing credentials; old job profiles remain visible.
- User A registers, creates Job A, uploads sample CV A/B and exports CSV. User B registers and creates Job B. Neither should see the other's jobs, uploads, candidate details or CSV results.
- Attempt a guessed or copied Job A ID from User B's upload form: it must not allow screening.
- Sign out and sign in again. User-created job records persist; temporary candidate results are allowed to expire/disappear.
- Test malformed PDF, duplicate resumes, multiple upload batches, a different job, 15-file limit, CSRF, incorrect password and changing password.
- Check latest Railway deployment status Active and logs free from errors. Capture screenshots without secrets.

## Rollback

If staging or production fails, restore the previously successful Railway deployment / GitHub revision; **do not delete the MySQL database or new tables**. Existing v2 code will ignore `user_accounts` and `job_owners`. Check login and job records again. If a migration failed partway, resolve the database state from the verified backup before retrying.

## Known limitations

Not suitable for real applicant data without independent review: no email ownership verification or password-recovery email, no account deletion flow, no persistent candidate histories, limited personally identifying information masking, one-process in-memory throttles, and no validated fairness or hiring suitability metrics. Self-registration is optional, not a substitute for full production authentication and consent governance.

## GitHub Actions secondary verification

This source release includes `.github/workflows/validate.yml`. Pushing the feature branch can trigger the same full pytest suite in a GitHub-hosted Python 3.11 runner, if GitHub Actions is enabled for the repository. Verify its success before merging the feature branch into `main`. A green automated check does not replace the staging account-isolation and client acceptance tests.
