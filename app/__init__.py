import os
import secrets
from pathlib import Path
from flask import Flask, request, abort, session, url_for, Response
from sqlalchemy.engine import URL
from .models import db
from .services.store import get_session


def create_app(test_config=None):
    app = Flask(__name__)
    base = Path(__file__).resolve().parent.parent
    # Secure, password-gated demo is for SYNTHETIC DATA ONLY. It is not a
    # substitute for individual accounts, access control or a privacy review.
    secure_demo = os.environ.get('SECURE_DEMO', '0') == '1'
    secret = os.environ.get('SECRET_KEY')
    username = os.environ.get('DEMO_USERNAME', '')
    password = os.environ.get('DEMO_PASSWORD', '')
    if secure_demo and (not secret or len(secret) < 32 or not username or len(password) < 16):
        raise RuntimeError('SECURE_DEMO requires SECRET_KEY (32+ chars), DEMO_USERNAME and DEMO_PASSWORD (16+ chars).')

    # MySQL credentials may be supplied as individual Railway reference
    # variables to avoid URL-escaping problems with generated passwords.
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
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    from .routes import site
    app.register_blueprint(site)
    with app.app_context():
        db.create_all()

    @app.before_request
    def csrf_protection():
        if secure_demo and request.path != '/health':
            auth = request.authorization
            valid = (auth and auth.type.lower() == 'basic'
                     and secrets.compare_digest(auth.username or '', username)
                     and secrets.compare_digest(auth.password or '', password))
            if not valid:
                return Response('Private TalentIQ demonstration. Sign in to continue.', 401,
                                {'WWW-Authenticate': 'Basic realm="TalentIQ Demo"',
                                 'Cache-Control': 'no-store'})
        if 'csrf' not in session:
            session['csrf'] = secrets.token_urlsafe(32)
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            submitted = request.form.get('csrf') or request.headers.get('X-CSRF-Token')
            if submitted != session.get('csrf'):
                abort(400, 'Your session token expired. Refresh the page and retry.')

    @app.context_processor
    def globals_for_templates():
        current = get_session(session.get('screen_id')) if session.get('screen_id') else None
        return {'current_screen': current, 'csrf': session.get('csrf'), 'app_name': 'TalentIQ'}

    @app.errorhandler(413)
    def too_large(_):
        return 'The upload is too large. Maximum total request size is 12 MB.', 413

    @app.after_request
    def safe_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Cache-Control'] = 'no-store'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; object-src 'none'; frame-ancestors 'none'"
        return response
    return app
