"""TalentIQ application factory and restricted academic-demo access gate."""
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
from .models import db
from .services.store import get_session


def create_app(test_config=None):
    app = Flask(__name__)
    base = Path(__file__).resolve().parent.parent
    secure_demo = os.environ.get('SECURE_DEMO', '0') == '1'
    secret = os.environ.get('SECRET_KEY')
    username = os.environ.get('DEMO_USERNAME', '')
    password = os.environ.get('DEMO_PASSWORD', '')
    if secure_demo and (not secret or len(secret) < 32 or not username or len(password) < 16):
        raise RuntimeError('SECURE_DEMO requires SECRET_KEY (32+ chars), DEMO_USERNAME and DEMO_PASSWORD (16+ chars).')

    database_url = os.environ.get('DATABASE_URL')
    if not database_url and os.environ.get('MYSQLHOST'):
        database_url = URL.create(
            'mysql+pymysql',
            username=os.environ['MYSQLUSER'],
            password=os.environ['MYSQLPASSWORD'],
            host=os.environ['MYSQLHOST'],
            port=int(os.environ.get('MYSQLPORT', 3306)),
            database=os.environ['MYSQLDATABASE'],
        )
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
    from .routes import site
    app.register_blueprint(site)
    with app.app_context():
        db.create_all()

    # An authenticated session is signed by Flask, and invalidated automatically
    # if the configured demo password or key is rotated. No credentials go in a cookie.
    auth_tag = hmac.new(
        app.config['SECRET_KEY'].encode('utf-8'),
        (username + '\x00' + password).encode('utf-8'), hashlib.sha256
    ).hexdigest() if secure_demo else ''
    failures = {}  # best-effort single-worker demo throttle; not multi-user production auth
    failures_lock = threading.Lock()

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

    app.extensions['talentiq_login'] = {
        'enabled': secure_demo,
        'username': username,
        'password': password,
        'auth_tag': auth_tag,
        'blocked': failed_login_blocked,
        'record_failed': record_failed_login,
        'clear_failed': clear_login_failures,
    }

    @app.before_request
    def access_and_csrf():
        # A login GET issues a CSRF token even before authentication.
        if 'csrf' not in session:
            session['csrf'] = secrets.token_urlsafe(32)
        if secure_demo:
            is_public = request.endpoint in ('site.login', 'site.health', 'static')
            if not is_public:
                stored_tag = session.get('demo_auth_tag', '')
                authenticated = bool(stored_tag and secrets.compare_digest(stored_tag, auth_tag))
                if not authenticated:
                    next_url = request.full_path.rstrip('?') if request.method == 'GET' else url_for('site.dashboard')
                    return redirect(url_for('site.login', next=next_url), code=303)
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            submitted = request.form.get('csrf') or request.headers.get('X-CSRF-Token')
            if not secrets.compare_digest(str(submitted or ''), str(session['csrf'])):
                abort(400, 'Your session token expired. Refresh the page and retry.')

    @app.context_processor
    def globals_for_templates():
        current = get_session(session.get('screen_id')) if session.get('screen_id') else None
        return {
            'current_screen': current,
            'csrf': session.get('csrf'),
            'app_name': 'TalentIQ',
            'secure_demo_enabled': secure_demo,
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
