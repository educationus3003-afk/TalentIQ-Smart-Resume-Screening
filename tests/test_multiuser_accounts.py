"""Critical multi-tenant authorization regressions. Run with pytest after pip install."""
from io import BytesIO
import pytest
from docx import Document
from app import create_app

BASE = 'https://talentiq.example'


@pytest.fixture()
def app(monkeypatch):
    monkeypatch.setenv('SECURE_DEMO', '1')
    monkeypatch.setenv('ALLOW_SIGNUP', '1')
    monkeypatch.setenv('SECRET_KEY', 'x' * 48)
    monkeypatch.setenv('DEMO_USERNAME', 'reviewer')
    monkeypatch.setenv('DEMO_PASSWORD', 'strong-admin-password-123')
    return create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})


def token(client):
    with client.session_transaction(base_url=BASE) as state:
        return state['csrf']


def register(client, email, name):
    client.get('/register', base_url=BASE)
    return client.post('/register', base_url=BASE, data={
        'csrf': token(client), 'display_name': name, 'email': email,
        'password': 'safe-register-pass-1234', 'confirm_password': 'safe-register-pass-1234'})


def add_job(client, title):
    return client.post('/jobs', base_url=BASE, data={
        'csrf': token(client), 'title': title, 'department': 'Testing',
        'description': ('We are hiring a data analyst with Python and SQL skills, '
                        'Excel reports, Power BI dashboards and business communications.')})


def resume(text):
    doc = Document()
    doc.add_paragraph('Synthetic Candidate')
    doc.add_paragraph(text)
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue()


def test_signup_private_workspaces_and_logout(app):
    a, b = app.test_client(), app.test_client()
    assert a.get('/jobs', base_url=BASE).status_code == 303
    assert a.get('/register', base_url=BASE).status_code == 200
    assert a.post('/register', base_url=BASE, data={
        'display_name': 'No token', 'email': 'missing@example.org',
        'password': 'safe-register-pass-1234', 'confirm_password': 'safe-register-pass-1234'}).status_code == 400
    assert register(a, 'alice@example.org', 'Alice HR').status_code == 303
    assert register(b, 'bob@example.org', 'Bob HR').status_code == 303
    assert add_job(a, 'Private Alice Job').status_code == 302
    assert add_job(b, 'Private Bob Job').status_code == 302
    a_jobs = a.get('/jobs', base_url=BASE).data
    b_jobs = b.get('/jobs', base_url=BASE).data
    assert b'Private Alice Job' in a_jobs and b'Private Bob Job' not in a_jobs
    assert b'Private Bob Job' in b_jobs and b'Private Alice Job' not in b_jobs
    assert a.get('/upload', base_url=BASE).status_code == 200
    assert b'Private Bob Job' not in a.get('/upload', base_url=BASE).data
    assert b'Private Alice Job' not in b.get('/upload', base_url=BASE).data
    logout = a.post('/logout', base_url=BASE, data={'csrf': token(a)})
    assert logout.status_code == 303
    assert a.get('/jobs', base_url=BASE).status_code == 303


def test_cross_account_upload_and_screening_token_are_blocked(app):
    a, b = app.test_client(), app.test_client()
    assert register(a, 'alice@example.org', 'Alice HR').status_code == 303
    assert register(b, 'bob@example.org', 'Bob HR').status_code == 303
    add_job(a, 'Alice Confidential Role')  # job 1
    upload = a.post('/upload', base_url=BASE, data={
        'csrf': token(a), 'job_id': '1',
        'resumes': (BytesIO(resume('Python SQL business analytics, Excel reports and Power BI dashboards experience.')), 'alice.docx')
    }, content_type='multipart/form-data')
    assert upload.status_code == 302
    with a.session_transaction(base_url=BASE) as s:
        token_a = s['screen_id']
    assert a.get('/candidates', base_url=BASE).data.count(b'Candidate 001') > 0
    # Even if a screening token were copied into another signed-in account cookie,
    # the server must deny access to that account's candidate data.
    with b.session_transaction(base_url=BASE) as s:
        s['screen_id'] = token_a
    assert b'Candidate 001' not in b.get('/candidates', base_url=BASE).data
    assert b.get('/reports/export.csv', base_url=BASE).status_code == 302
    assert b.get('/candidates/not-a-real-id', base_url=BASE).status_code == 404
    forbidden_upload = b.post('/upload', base_url=BASE, data={
        'csrf': token(b), 'job_id': '1',
        'resumes': (BytesIO(resume('Python SQL business analytics and reporting.')), 'different.docx')
    }, content_type='multipart/form-data', follow_redirects=True)
    assert forbidden_upload.status_code == 200
    assert b'choose an existing job' in forbidden_upload.data.lower()


def test_register_duplicate_and_registered_login(app):
    a, b = app.test_client(), app.test_client()
    assert register(a, 'alice@example.org', 'Alice HR').status_code == 303
    b.get('/register', base_url=BASE)
    duplicate = register(b, 'alice@example.org', 'Copy HR')
    assert duplicate.status_code == 409
    assert b'email already' in duplicate.data.lower()
    b.get('/login', base_url=BASE)
    wrong = b.post('/login', base_url=BASE, data={'csrf': token(b), 'username': 'alice@example.org', 'password': 'bad'})
    assert wrong.status_code == 401
    good = b.post('/login', base_url=BASE, data={'csrf': token(b),
        'username': 'alice@example.org', 'password': 'safe-register-pass-1234'})
    assert good.status_code == 303
    assert b.get('/jobs', base_url=BASE).status_code == 200


def test_registered_password_change_invalidates_other_browser(app):
    a, b = app.test_client(), app.test_client()
    assert register(a, 'alice@example.org', 'Alice HR').status_code == 303
    b.get('/login', base_url=BASE)
    b.post('/login', base_url=BASE, data={'csrf': token(b),
        'username': 'alice@example.org', 'password': 'safe-register-pass-1234'})
    assert b.get('/jobs', base_url=BASE).status_code == 200
    changed = a.post('/change-password', base_url=BASE, data={
        'csrf': token(a), 'current_password': 'safe-register-pass-1234',
        'new_password': 'different-safe-pass-1234',
        'confirm_password': 'different-safe-pass-1234'})
    assert changed.status_code == 303
    assert a.get('/jobs', base_url=BASE).status_code == 200
    assert b.get('/jobs', base_url=BASE).status_code == 303


def test_signup_disabled_is_closed_by_default(monkeypatch):
    monkeypatch.setenv('SECURE_DEMO', '1')
    monkeypatch.setenv('ALLOW_SIGNUP', '0')
    monkeypatch.setenv('SECRET_KEY', 'x' * 48)
    monkeypatch.setenv('DEMO_USERNAME', 'reviewer')
    monkeypatch.setenv('DEMO_PASSWORD', 'strong-admin-password-123')
    restricted = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'}).test_client()
    assert restricted.get('/register', base_url=BASE).status_code == 404


def test_registration_invitation_code_controls_signup(monkeypatch):
    monkeypatch.setenv('SECURE_DEMO', '1')
    monkeypatch.setenv('ALLOW_SIGNUP', '1')
    monkeypatch.setenv('SIGNUP_INVITE_CODE', 'invitation-for-classroom-only')
    monkeypatch.setenv('SECRET_KEY', 'x' * 48)
    monkeypatch.setenv('DEMO_USERNAME', 'reviewer')
    monkeypatch.setenv('DEMO_PASSWORD', 'strong-admin-password-123')
    client = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'}).test_client()
    assert client.get('/register', base_url=BASE).status_code == 200
    payload = {'csrf': token(client), 'display_name': 'Invited HR', 'email': 'invited@example.org',
               'password': 'safe-register-pass-1234', 'confirm_password': 'safe-register-pass-1234'}
    assert client.post('/register', base_url=BASE, data=payload).status_code == 403
    payload['invite_code'] = 'invitation-for-classroom-only'
    assert client.post('/register', base_url=BASE, data=payload).status_code == 303
