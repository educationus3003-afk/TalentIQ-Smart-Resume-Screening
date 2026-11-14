"""Server-rendered browser routes. This local prototype is not an exposed multi-user service."""
import csv
import io
import hashlib
import secrets
from datetime import datetime
from pathlib import Path
from flask import Blueprint, Response, abort, flash, redirect, render_template, request, session, url_for, jsonify, current_app
from .models import Job, db
from .services.screening import ResumeProcessingError, parse_resume, screen_resumes, job_skill_groups, anonymize
from .services.store import get_session, put_session, delete_session, session_ttl_minutes

site = Blueprint('site', __name__)


def active():
    return get_session(session.get('screen_id')) if session.get('screen_id') else None


def all_jobs():
    return Job.query.order_by(Job.created_at.desc()).all()


MAX_CANDIDATES_PER_SCREENING = 15


def run_screen(job, entries, demo=False, start_new=False):
    """Add to a current same-job session, or start a deliberately new screening.

    All candidates are re-scored in one TF-IDF fit, keeping the index
    comparable between batches. Only masked extracted text is retained in
    process memory; it expires with the 2-hour session, never in MySQL.
    """
    old_token = session.get('screen_id')
    previous = active()
    can_append = bool(
        previous and not previous['demo'] and not demo and not start_new
        and previous['job_id'] == job.id and 'sources' in previous
    )
    sources = list(previous['sources']) if can_append else []
    existing_hashes = {hashlib.sha256(text.encode('utf-8')).digest() for _, text, _ in sources}
    added = 0
    duplicates = 0
    for filename, text in entries:
        redacted, mask_counts = anonymize(text)
        fingerprint = hashlib.sha256(redacted.encode('utf-8')).digest()
        if fingerprint in existing_hashes:
            duplicates += 1
            continue
        if len(sources) >= MAX_CANDIDATES_PER_SCREENING:
            raise ResumeProcessingError('A screening can contain up to 15 resumes. Start a fresh screening to continue.')
        existing_hashes.add(fingerprint)
        suffix = filename.rsplit('.', 1)[-1].lower()
        sources.append((f'Upload {len(sources) + 1:03d}.{suffix}', redacted, mask_counts))
        added += 1

    if added == 0 and can_append:
        return previous['candidates'], 0, duplicates, True
    if not sources:
        raise ResumeProcessingError('No new resumes available to analyze.')

    results = screen_resumes(job.description,
                             [(name, text) for name, text, _ in sources],
                             pre_anonymized_masks=[counts for _, _, counts in sources])
    # Display the job context while retaining stable, anonymized internal labels.
    # A rank is not an applicant's name and must not be treated as a hiring verdict.
    for candidate in results:
        candidate['display_label'] = f"{candidate['label']} for {job.title}"
    if can_append:
        existing_ids = {c['label']: c['id'] for c in previous['candidates']}
        for candidate in results:
            if candidate['label'] in existing_ids:
                candidate['id'] = existing_ids[candidate['label']]
    new_token = put_session(job.id, job.title, results, demo=demo, sources=sources)
    session['screen_id'] = new_token
    if old_token:
        delete_session(old_token)
    return results, added, duplicates, can_append


def safe_next_path(target):
    """Redirect only to a path within this application."""
    if (not target or not target.startswith('/') or target.startswith('//')
            or '\\' in target or any(ord(c) < 32 for c in target)):
        return url_for('site.dashboard')
    return target


@site.route('/login', methods=['GET', 'POST'])
def login():
    """Branded sign-in for a single-credential, synthetic-data demonstration."""
    access = current_app.extensions['talentiq_login']
    if not access['enabled']:
        return redirect(url_for('site.dashboard'))
    if secrets.compare_digest(session.get('demo_auth_tag', ''), access['auth_tag']):
        return redirect(url_for('site.dashboard'))
    next_url = safe_next_path(request.values.get('next', ''))
    error = None
    status = 200
    if request.method == 'POST':
        ip = request.remote_addr or 'unknown'
        if access['blocked'](ip):
            error, status = 'Too many attempts. Try again in a few minutes.', 429
        else:
            valid_user = secrets.compare_digest(request.form.get('username', ''), access['username'])
            valid_pass = secrets.compare_digest(request.form.get('password', ''), access['password'])
            if valid_user and valid_pass:
                access['clear_failed'](ip)
                session.clear()  # rotate the session state when the user authenticates
                session.permanent = True
                session['demo_auth_tag'] = access['auth_tag']
                session['csrf'] = secrets.token_urlsafe(32)
                return redirect(next_url, code=303)
            access['record_failed'](ip)
            error, status = 'Username or password is incorrect. Please try again.', 401
    return render_template('login.html', title='Secure Sign In', error=error,
                           next_url=next_url), status


@site.post('/logout')
def logout():
    session.clear()
    if current_app.extensions['talentiq_login']['enabled']:
        return redirect(url_for('site.login'), code=303)
    return redirect(url_for('site.dashboard'), code=303)


@site.get('/')
def dashboard():
    s = active()
    candidates = s['candidates'] if s else []
    avg = round(sum(c['score'] for c in candidates) / len(candidates)) if candidates else None
    top = sum(c['score'] >= 60 for c in candidates)
    return render_template('dashboard.html', page='dashboard', title='Overview', jobs=all_jobs(),
                           candidates=candidates, average=avg, top_count=top)


@site.route('/jobs', methods=['GET', 'POST'])
def jobs():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        if len(title) < 3 or len(description) < 40:
            flash('Use a job title of at least 3 characters and a description of at least 40 characters.', 'error')
        else:
            job = Job(title=title[:160], department=request.form.get('department', 'General').strip()[:120] or 'General',
                      location=request.form.get('location', 'Muscat, Oman').strip()[:120] or 'Muscat, Oman',
                      employment_type=request.form.get('employment_type', 'Full time')[:60],
                      description=description[:15000])
            db.session.add(job)
            db.session.commit()
            flash('Job profile created. You can now screen resumes against it.', 'success')
            return redirect(url_for('site.upload', job_id=job.id))
    return render_template('jobs.html', page='jobs', title='Job Studio', jobs=all_jobs())


@site.route('/upload', methods=['GET', 'POST'])
def upload():
    jobs = all_jobs()
    selected = request.args.get('job_id', type=int)
    if request.method == 'POST':
        job = db.session.get(Job, request.form.get('job_id', type=int))
        if not job:
            flash('Please choose an existing job profile first.', 'error')
            return redirect(url_for('site.upload'))
        files = [f for f in request.files.getlist('resumes') if f.filename]
        if not files or len(files) > 15:
            flash('Select between 1 and 15 PDF/DOCX resumes.', 'error')
            return redirect(url_for('site.upload', job_id=job.id))
        entries, failures = [], []
        for file in files:
            filename = Path(file.filename).name[:160]
            try:
                content = file.read(4 * 1024 * 1024 + 1)
                if len(content) > 4 * 1024 * 1024:
                    raise ResumeProcessingError('Individual file exceeds 4 MB.')
                entries.append((filename, parse_resume(filename, content)))
            except ResumeProcessingError as error:
                failures.append(f'{filename}: {error}')
        if not entries:
            flash('No resumes could be processed. ' + ' '.join(failures[:2]), 'error')
            return redirect(url_for('site.upload', job_id=job.id))
        try:
            results, added, duplicates, appended = run_screen(
                job, entries, start_new=request.form.get('start_new') == '1')
        except ResumeProcessingError as error:
            flash(str(error), 'error')
            return redirect(url_for('site.upload', job_id=job.id))
        if added:
            action = 'Added' if appended else 'Analyzed'
            flash(f'{action} {added} resume(s) for {job.title}. {len(results)} candidate(s) now in this screening. This index is not a hiring decision.', 'success')
        else:
            flash('The selected resumes were already included in this screening; no duplicates were added.', 'warning')
        if duplicates and added:
            flash(f'Skipped {duplicates} duplicate resume(s).', 'warning')
        if failures:
            flash(f'{len(failures)} file(s) could not be processed: ' + ' '.join(failures[:2]), 'warning')
        return redirect(url_for('site.candidates'))
    if not selected and active():
        selected = active()['job_id']
    return render_template('upload.html', page='upload', title='Resume Upload', jobs=jobs, selected=selected,
                           active_screen=active(), max_candidates=MAX_CANDIDATES_PER_SCREENING)


@site.route('/cv-studio', methods=['GET', 'POST'])
def cv_studio():
    """Private request-scoped CV feedback. No original resume or result is stored."""
    candidate = None
    job_text = ''
    if request.method == 'POST':
        job_text = request.form.get('description', '').strip()[:15000]
        upload = request.files.get('resume')
        if len(job_text) < 40:
            flash('Add a job description of at least 40 characters.', 'error')
        elif not upload or not upload.filename:
            flash('Choose one PDF or DOCX resume to review.', 'error')
        else:
            try:
                contents = upload.read(4 * 1024 * 1024 + 1)
                if len(contents) > 4 * 1024 * 1024:
                    raise ResumeProcessingError('Maximum file size is 4 MB.')
                resume = parse_resume(Path(upload.filename).name, contents)
                candidate = screen_resumes(job_text, [('private-review.docx', resume)])[0]
            except ResumeProcessingError as error:
                flash(str(error), 'error')
    return render_template('cv_studio.html', page='cv_studio', title='CV Improvement Studio',
                           candidate=candidate, job_text=job_text)


@site.get('/candidates')
def candidates():
    s = active()
    return render_template('candidates.html', page='candidates', title='Candidates', screening=s,
                           candidates=s['candidates'] if s else [])


@site.get('/candidates/<candidate_id>')
def candidate_detail(candidate_id):
    s = active()
    if not s:
        abort(404)
    candidate = next((c for c in s['candidates'] if c['id'] == candidate_id), None)
    if not candidate:
        abort(404)
    return render_template('candidate_detail.html', page='candidates', title='Candidate Review',
                           screening=s, candidate=candidate)


@site.get('/compare')
def compare():
    s = active()
    options = s['candidates'] if s else []
    ids = request.args.getlist('ids')[:3]
    selected = [c for c in options if c['id'] in ids]
    if not ids:
        selected = options[:2]
    return render_template('compare.html', page='compare', title='Compare Candidates',
                           candidates=options, selected=selected, screening=s)


@site.get('/lab')
def lab():
    metrics_path = Path(__file__).resolve().parent.parent / 'ml' / 'metrics.json'
    metrics = None
    if metrics_path.exists():
        import json
        try:
            metrics = json.loads(metrics_path.read_text(encoding='utf-8'))
        except (ValueError, OSError):
            pass
    return render_template('lab.html', page='lab', title='ML Laboratory', metrics=metrics)


@site.get('/fairness')
def fairness():
    s = active()
    cand = s['candidates'] if s else []
    total = sum(sum(c['mask_stats'].values()) for c in cand)
    return render_template('fairness.html', page='fairness', title='Fairness & Privacy',
                           screening=s, masked=total, count=len(cand))


@site.get('/reports')
def reports():
    return render_template('reports.html', page='reports', title='Reports', screening=active())


@site.get('/reports/export.csv')
def export_csv():
    s = active()
    if not s:
        flash('Run a screening session before exporting.', 'error')
        return redirect(url_for('site.reports'))
    stream = io.StringIO()
    w = csv.writer(stream)
    w.writerow(['Candidate ID', 'Uploaded filename', 'Job', 'Preliminary relevance index /100',
                'Text similarity %', 'Required skill coverage %', 'Matched job skills', 'Unmatched job skills',
                'CV improvement notes', 'Method', 'Demo data'])
    def safe_cell(value):
        if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@')):
            return "'" + value
        return value
    for c in s['candidates']:
        w.writerow([safe_cell(v) for v in [c.get('display_label', c['label']), c['filename'], s['job_title'], c['score'], c['similarity'],
                    c['coverage'] if c['coverage'] is not None else 'N/A', ', '.join(c['matched']),
                    ', '.join(c['missing']), ' | '.join(t['title'] for t in c.get('coach',{}).get('tips', [])[:4]), 'TF-IDF cosine 70% + stated skill coverage 30% (when skills found)',
                    'YES' if s['demo'] else 'NO']])
    return Response('\ufeff' + stream.getvalue(), mimetype='text/csv', headers={
        'Content-Disposition': 'attachment; filename=TalentIQ_screening_results.csv'})


@site.get('/settings')
def settings():
    return render_template('settings.html', page='settings', title='Workspace Settings', ttl=session_ttl_minutes())


@site.post('/clear-session')
def clear_session():
    if session.get('screen_id'):
        delete_session(session.pop('screen_id'))
    flash('Temporary screening session cleared from server memory.', 'success')
    return redirect(url_for('site.settings'))


DEMO_DESCRIPTION = '''We are hiring a Data Analyst for our Muscat-based team. Responsibilities include
analyzing business data, building reporting dashboards, and communicating insights.
Required skills: Python, SQL, pandas, data analysis, statistics, Excel and Power BI.
Experience with machine learning, Tableau and visualization is a bonus.
Candidates should be able to explain technical findings and collaborate with stakeholders.'''
DEMO_RESUMES = [
    ('resume_alpha.pdf', '''Candidate One\nData Analyst with three years of experience building reporting dashboards.\nSkills: Python, SQL, pandas, data analysis, statistics, Excel and Power BI.\nCreated automated monthly reporting solutions and communicated findings to executives.\nBachelor of Computer Science. Projects included customer segmentation and Tableau reporting.'''),
    ('resume_beta.pdf', '''Candidate Two\nSoftware Engineer with four years working on web platforms and internal applications.\nSkills: JavaScript, React, HTML, CSS, Node.js, Git, Docker and Python.\nBuilt internal dashboards and deployed applications for multiple clients.\nBachelor of Software Engineering.'''),
    ('resume_gamma.pdf', '''Candidate Three\nJunior Business Intelligence Analyst with practical dashboard experience.\nSkills: SQL, Excel, Power BI, data analysis and statistics.\nDesigned quarterly sales reports and discussed insights with department managers.\nBachelor of Information Systems.'''),
    ('resume_delta.pdf', '''Candidate Four\nMachine Learning Research Assistant focused on text classification.\nSkills: Python, machine learning, natural language processing, pandas, numpy, scikit-learn and statistics.\nBuilt experiments with cross validation and wrote research summaries.\nBSc in Computing.'''),
    ('resume_epsilon.pdf', '''Candidate Five\nProject Coordinator with project delivery and business communication background.\nSkills: project management, communication, Excel and Git.\nCoordinated schedules, reviewed documentation and supported operations teams.\nBachelor of Business Administration.''')
]


@site.post('/demo')
def demo():
    job = Job.query.filter_by(title='Data Analyst · Demo role').first()
    if not job:
        job = Job(title='Data Analyst · Demo role', department='Data & Insights', location='Muscat, Oman',
                  employment_type='Full time', description=DEMO_DESCRIPTION)
        db.session.add(job)
        db.session.commit()
    run_screen(job, DEMO_RESUMES, demo=True, start_new=True)
    flash('Demo workspace loaded with five synthetic candidates. All values are computed from sample text.', 'success')
    return redirect(url_for('site.dashboard'))


@site.get('/health')
def health():
    return jsonify({'service': 'TalentIQ', 'status': 'ok', 'engine': 'preliminary relevance prototype'})
