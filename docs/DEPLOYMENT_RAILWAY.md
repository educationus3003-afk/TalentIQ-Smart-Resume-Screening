# TalentIQ - password-gated academic demo deployment on Railway

**IMPORTANT:** This is for a limited, synthetic-data project showcase. This app does not have individual recruiter accounts, a full data protection review, user isolation, production monitoring or audited ML fairness. **Do not expose it as a public real-hiring service or process real applicant CVs online.**

## 0. Local release checks
- `python -m pytest -q` passes.
- Job Studio, Upload, Candidate Review, CV Studio, CSV export work on your laptop with synthetic examples.
- `ml/metrics.json` contains real results; `.joblib` is for local offline research only and intentionally omitted from the GitHub deployment.
- Confirm `.gitignore` excludes `.env`, local database, raw data, model binary, and Python environment.

## 1. GitHub repository
Run from project root in VS Code Terminal:
```powershell
git init
git add .
git commit -m "TalentIQ semester project prototype"
git branch -M main
```
Create a new PRIVATE empty repository on GitHub. Add its URL, then:
```powershell
git remote add origin https://github.com/YOUR_USERNAME/TalentIQ.git
git push -u origin main
```
If Git asks for credentials, sign in with GitHub. Do **not** run `git add` on the raw dataset. Keep `ml/metrics.json` versioned so the online laboratory can show actual evaluation numbers.

## 2. Railway services
1. Log into Railway, select New Project -> Deploy from GitHub repo -> select your TalentIQ repo.
2. Add a MySQL service from the Railway canvas. Wait until provisioned.
3. In TalentIQ web service -> Variables set `MYSQLHOST`, `MYSQLPORT`, `MYSQLUSER`, `MYSQLPASSWORD`, `MYSQLDATABASE` using **references to the MySQL service** (not manually typed passwords). The Flask code reads these values if `DATABASE_URL` is absent.
4. Set `SECURE_DEMO=1`, and configure a random `SECRET_KEY` (64+ hex chars), `DEMO_USERNAME` (random username), `DEMO_PASSWORD` (strong random password, 16+ chars). Use the Railway dashboard's private variables, never GitHub source code.
5. Start command is specified in Procfile: `gunicorn run:app --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120`. If auto-detection does not pick it up, add this as the Railway Start Command.
6. Deploy changes. Open Settings -> Networking -> Generate Domain, then test the secure URL. Expect the branded TalentIQ /login form, not a browser Basic Auth popup or a public dashboard.
7. Test `/health` (it is intentionally reachable unauthenticated and reports only service status), then log in to the password-gated demo.

## 3. Test after deployment
- Use only synthetic demo candidates, and check UI on desktop and mobile.
- Test Job Studio -> load demo workspace -> Candidates -> Compare -> ML Lab -> Reports -> export CSV -> Clear Session.
- Check logs and test browser reload. Confirm MySQL-backed test job persists after restart.
- The screening session itself is stored only in server memory: a service restart discards it. Keep **one worker**, as configured in Procfile.
- Inspect the URL after deployment and test the password gate in a private browser window.

## 4. Capture Chapter 5 evidence
- GitHub repository overview (without secrets).
- Railway service and MySQL configuration (redact credentials and private secrets).
- Live HTTPS domain with password-gated demo screen.
- ML Lab metrics (real values) and local test run.
- Downloaded CSV from synthetic screening run.
- Test cases for successful upload, corrupt/oversize files, CSRF, secret gate, mobile view.

## 5. Limitations and ongoing operational costs
Railway plans and billing can change. Check the official pricing before adding services. The service and MySQL may incur charges. No cloud configuration or payment is performed by this ZIP. App may need work for multiple simultaneous users, durable sessions, private file handling, proper individual auth, and production-grade database migrations.
