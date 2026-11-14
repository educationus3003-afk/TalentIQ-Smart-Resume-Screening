# TalentIQ branded login - safe deployment instructions

## Changes in this release
- The browser's HTTP Basic Auth prompt is replaced with a **first-party, branded Flask sign-in page** at `/login`.
- Sign-in uses the existing `SECURE_DEMO`, `SECRET_KEY`, `DEMO_USERNAME`, and `DEMO_PASSWORD` Railway variables. **Do not create a new account or add new plaintext passwords in the code.**
- A server-side login check (Flask signed-session authentication), CSRF token, sign-out action, HTTP-only/secure cookies, 4-hour login expiry, and a basic single-worker login attempt throttle are included.
- No changes to the MySQL database schema or resume-screening code are required.

## Apply to the existing GitHub repository (Windows VS Code PowerShell)
1. Extract the new archive to the existing TalentIQ code folder so `run.py` appears at its root. Retain the original `.git` folder and Railway project.
2. Run `python -m pip install -r requirements.txt` in your existing `.venv` environment if needed.
3. Run `python -m pytest -q`. Do not push if tests fail.
4. Review `git diff -- app` and `git status`, ensuring no secrets, private resumes, or local databases are staged.
5. Run:

```powershell
git add app/__init__.py app/routes.py app/templates/base.html app/templates/login.html app/static/css/login.css app/static/css/blue-edition.css app/static/js/login.js app/static/js/icons.js tests/test_secure_demo.py docs/PROFESSIONAL_LOGIN_DEPLOYMENT.md
git commit -m "Add professional TalentIQ login with secure session and logout"
git push origin main
```

6. Railway redeploys automatically from `main` when your GitHub integration is enabled. Verify the **latest** deployment is Active and the logs are clean.
7. Open your normal Railway HTTPS URL in an incognito/private window. It should redirect to `/login` and display the TalentIQ-branded form **not a browser popup**.
8. Sign in with your current Railway `DEMO_USERNAME`/`DEMO_PASSWORD`; then open Job Studio and confirm MySQL job records still load.
9. Click Sign out and confirm the protected dashboard redirects to login. Check that incorrect password gives a friendly error and does not admit the user.
10. Take a screenshot of the branded login, the signed-in dashboard, and a successful sign-out for Chapter 5.

## Environment variables
Keep existing values in **web -> Variables**:
`SECURE_DEMO=1`, `SECRET_KEY` (32+ random characters), `DEMO_USERNAME`, `DEMO_PASSWORD` (16+ random characters), and the five MySQL references. No new variables are needed.

## Limitations
This is a single shared password gate for a synthetic-data academic demonstration, **not a production recruitment identity system**. It has no individual user accounts, MFA, audit trails, or distributed session/lockout storage. Keep `--workers 1` for the in-memory resume screening store. Rotate any password previously shared in a screenshot and keep Railway secret values private. A newly deployed release invalidates ongoing temporary candidate screenings.
