"""TalentIQ application factory and isolated recruiter access control.

The demo credentials retain access to existing Railway jobs. Newly registered
recruiters have distinct, persistent account records and job ownership. The
prototype deliberately keeps masked screening data short-lived in memory.
"""
import hashlib
import hmac
import os
import secrets
import threading
import time
from datetime import timedelta
from pathlib import Path

from flask import Flask, request, abort, session, url_for, redirect
from sqlalchemy.engine import URL

from .models import db, Job, JobOwner, UserAccount


def _seed_owner(secure_demo, username):
    """Non-destructively claim only pre-existing *unowned* jobs for legacy admin.

    Existing job_owners rows are NEVER reassigned. This supports upgrading the
    one-account production database without adding an owner_id column to jobs.
    """
    email = 'legacy-admin@talentiq.invalid' if secure_demo else 'local-dev@talentiq.invalid'
    owner = UserAccount.query.filter_by(email=email).first()
    if owner is None:
        owner = UserAccount(email=email, display_name='TalentIQ administrator' if secure_demo else 'Local developer',
                            password_hash='external-demo-auth',
                            session_version=secrets.token_hex(24), is_demo_admin=True)
        db.session.add(owner)
        db.session.flush()
    # SQLite and MySQL both support this correlated anti-join.
    unowned = db.session.query(Job.id).outerjoin(JobOwner, JobOwner.job_id == Job.id).filter(JobOwner.job_id.is_(None)).all()
    if unowned:
        for (job_id,) in unowned:
            db.session.add(JobOwner(job_id=job_id, owner_id=owner.id))
    db.session.commit()
    return owner.id


def create_app(test_config=None):
    app = Flask(__name__)
    base = Path(__file__).resolve().parent.parent
    secure_demo = os.environ.get('SECURE_DEMO', '0') == '1'
    if (os.environ.get('RAILWAY_PROJECT_ID') or os.environ.get('RAILWAY_ENVIRONMENT')) and not secure_demo:
        raise RuntimeError('Public Railway deployments require SECURE_DEMO=1. Refusing open access.')
    signup_enabled = secure_demo and os.environ.get('ALLOW_SIGNUP', '0') == '1'
    secret = os.environ.get('SECRET_KEY')
    username = os.environ.get('DEMO_USERNAME', '')
    password = os.environ.get('DEMO_PASSWORD', '')
    if secure_demo and (not secret or len(secret) < 32 or not username or len(password) < 16):
        raise RuntimeError('SECURE_DEMO requires SECRET_KEY (32+ chars), DEMO_USERNAME and DEMO_PASSWORD (16+ chars).')

    database_url = os.environ.get('DATABASE_URL')
    if not database_url and os.environ.get('MYSQLHOST'):
        database_url = URL.create('mysql+pymysql',
            username=os.environ['MYSQLUSER'], password=os.environ['MYSQLPASSWORD'],
            host=os.environ['MYSQLHOST'], port=int(os.environ.get('MYSQLPORT', 3306)),
            database=os.environ['MYSQLDATABASE'])
    if not database_url:
        database_url = 'sqlite:///' + str(base / 'talentiq_local.db')
    app.config.update(
        SECRET_KEY=secret or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MAX_CONTENT_LENGTH=12 * 1024 * 1024,
        SESSION_COOKIE_SECURE=secure_demo,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        PERMANENT_SESSION_LIFETIME=timedelta(hours=4),
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    from .routes import site, active
    app.register_blueprint(site)
    with app.app_context():
        db.create_all()  # new user_accounts/job_owners tables; existing jobs table stays unchanged
        default_owner_id = _seed_owner(secure_demo, username)

    auth_tag = hmac.new(
        app.config['SECRET_KEY'].encode('utf-8'),
        (username + '\x00' + password).encode('utf-8'), hashlib.sha256
    ).hexdigest() if secure_demo else ''
    failures = {}
    failures_lock = threading.Lock()
    signup_attempts = {}
    signup_lock = threading.Lock()

    def failed_login_blocked(client_ip):
        now = time.monotonic()
        with failures_lock:
            failures[client_ip] = [t for t in failures.get(client_ip, []) if now - t < 600]
            return len(failures[client_ip]) >= 6

    def record_failed_login(client_ip):
        now = time.monotonic()
        with failures_lock:
            if len(failures) > 500:
                failures.clear()
            failures.setdefault(client_ip, []).append(now)

    def clear_login_failures(client_ip):
        with failures_lock:
            failures.pop(client_ip, None)

    def signup_limited(client_ip):
        now = time.monotonic()
        with signup_lock:
            signup_attempts[client_ip] = [t for t in signup_attempts.get(client_ip, []) if now - t < 3600]
            return len(signup_attempts[client_ip]) >= 5

    def record_signup_attempt(client_ip):
        with signup_lock:
            if len(signup_attempts) > 500:
                signup_attempts.clear()
            signup_attempts.setdefault(client_ip, []).append(time.monotonic())

    app.extensions['talentiq_login'] = {
        'enabled': secure_demo,
        'signup_enabled': signup_enabled,
        'signup_invite': os.environ.get('SIGNUP_INVITE_CODE', ''),
        'signup_limited': signup_limited,
        'record_signup': record_signup_attempt,
        'username': username,
        'password': password,
        'auth_tag': auth_tag,
        'default_owner_id': default_owner_id,
        'blocked': failed_login_blocked,
        'record_failed': record_failed_login,
        'clear_failed': clear_login_failures,
    }

    @app.before_request
    def access_and_csrf():
        if 'csrf' not in session:
            session['csrf'] = secrets.token_urlsafe(32)
        if secure_demo:
            is_public = request.endpoint in ('site.login', 'site.register', 'site.health', 'static')
            if not is_public:
                user_id = session.get('auth_account_id')
                user = db.session.get(UserAccount, user_id) if isinstance(user_id, int) else None
                authenticated = bool(user and user.is_active and
                    secrets.compare_digest(session.get('auth_version', ''), user.session_version))
                if authenticated and user.is_demo_admin:
                    authenticated = secrets.compare_digest(session.get('demo_auth_tag', ''), auth_tag)
                if not authenticated:
                    session.pop('auth_account_id', None)
                    session.pop('auth_version', None)
                    session.pop('screen_id', None)
                    next_url = request.full_path.rstrip('?') if request.method == 'GET' else url_for('site.dashboard')
                    return redirect(url_for('site.login', next=next_url), code=303)
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            submitted = request.form.get('csrf') or request.headers.get('X-CSRF-Token')
            if not secrets.compare_digest(str(submitted or ''), str(session['csrf'])):
                abort(400, 'Your session token expired. Refresh the page and retry.')

    @app.context_processor
    def globals_for_templates():
        account_id = session.get('auth_account_id') if secure_demo else default_owner_id
        user = db.session.get(UserAccount, account_id) if isinstance(account_id, int) else None
        return {
            'current_screen': active(), 'current_user': user, 'csrf': session.get('csrf'),
            'app_name': 'TalentIQ', 'secure_demo_enabled': secure_demo,
            'signup_enabled': signup_enabled,
        }

    @app.errorhandler(413)
    def too_large(_):
        return 'The upload is too large. Maximum total request size is 12 MB.', 413

    @app.after_request
    def safe_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Cache-Control'] = 'no-store'
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; font-src 'self'; object-src 'none'; "
            "frame-ancestors 'none'; form-action 'self'; base-uri 'self'"
        )
        return response
    return app
