"""End-to-end protection tests for the branded academic demonstration gate."""
from app import create_app


def secure_client(monkeypatch):
    monkeypatch.setenv('SECURE_DEMO', '1')
    monkeypatch.setenv('SECRET_KEY', 'x' * 40)
    monkeypatch.setenv('DEMO_USERNAME', 'reviewer')
    monkeypatch.setenv('DEMO_PASSWORD', 'secure-test-password-long')
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    return app.test_client()


# The secure cookie is issued for this HTTPS origin. Reading the session
# through localhost would inspect a *different* cookie and invalidate CSRF.
HTTPS_TEST_ORIGIN = 'https://test.example'


def csrf(client):
    with client.session_transaction(base_url=HTTPS_TEST_ORIGIN) as s:
        return s['csrf']


def test_secure_demo_requires_credentials(monkeypatch):
    monkeypatch.setenv('SECURE_DEMO', '1')
    monkeypatch.delenv('DEMO_PASSWORD', raising=False)
    monkeypatch.setenv('SECRET_KEY', 'x' * 40)
    monkeypatch.setenv('DEMO_USERNAME', 'reviewer')
    try:
        create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    except RuntimeError as exc:
        assert 'SECURE_DEMO requires' in str(exc)
    else:
        raise AssertionError('Expected secure demo to fail closed')


def test_login_flow_and_logout(monkeypatch):
    client = secure_client(monkeypatch)
    assert client.get('/health', base_url=HTTPS_TEST_ORIGIN).status_code == 200
    response = client.get('/', base_url='https://test.example')
    assert response.status_code == 303
    assert '/login' in response.headers['Location']
    page = client.get('/login', base_url='https://test.example')
    assert page.status_code == 200
    assert b'Welcome back' in page.data
    bad = client.post('/login', data={'csrf': csrf(client), 'username':'reviewer', 'password':'wrong'}, base_url='https://test.example')
    assert bad.status_code == 401
    assert b'incorrect' in bad.data
    missing_csrf = client.post('/login', data={'username':'reviewer', 'password':'secure-test-password-long'}, base_url='https://test.example')
    assert missing_csrf.status_code == 400
    success = client.post('/login', data={'csrf': csrf(client), 'username':'reviewer', 'password':'secure-test-password-long', 'next':'/jobs'}, base_url='https://test.example')
    assert success.status_code == 303
    assert success.headers['Location'].endswith('/jobs')
    page = client.get('/jobs', base_url='https://test.example')
    assert page.status_code == 200
    assert b'Sign out' in page.data
    logout = client.post('/logout', data={'csrf': csrf(client)}, base_url='https://test.example')
    assert logout.status_code == 303
    assert '/login' in logout.headers['Location']
    assert client.get('/', base_url='https://test.example').status_code == 303


def test_invalid_next_cannot_redirect_to_external_site(monkeypatch):
    client = secure_client(monkeypatch)
    client.get('/login', base_url='https://test.example')
    for bad_next in ['//evil.example', 'https://evil.example', '/\\evil.example']:
        response = client.post('/login', data={'csrf': csrf(client), 'username':'reviewer', 'password':'secure-test-password-long', 'next':bad_next}, base_url='https://test.example')
        assert response.status_code == 303
        assert response.headers['Location'].endswith('/')
        client.post('/logout', data={'csrf': csrf(client)}, base_url='https://test.example')
        client.get('/login', base_url='https://test.example')


def test_login_rate_limit(monkeypatch):
    client = secure_client(monkeypatch)
    client.get('/login', base_url='https://test.example')
    for _ in range(6):
        assert client.post('/login', data={'csrf':csrf(client), 'username':'reviewer','password':'invalid'}, base_url='https://test.example').status_code == 401
    assert client.post('/login', data={'csrf':csrf(client), 'username':'reviewer','password':'invalid'}, base_url='https://test.example').status_code == 429
