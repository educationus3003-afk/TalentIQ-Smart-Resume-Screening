"""Checks the password-gated online showcase (not production authentication)."""
import base64
from app import create_app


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


def test_secure_demo_guard(monkeypatch):
    monkeypatch.setenv('SECURE_DEMO', '1')
    monkeypatch.setenv('SECRET_KEY', 'x' * 40)
    monkeypatch.setenv('DEMO_USERNAME', 'reviewer')
    monkeypatch.setenv('DEMO_PASSWORD', 'secure-test-password-long')
    app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    client = app.test_client()
    assert client.get('/health').status_code == 200
    assert client.get('/').status_code == 401
    bad = base64.b64encode(b'reviewer:wrong').decode()
    assert client.get('/', headers={'Authorization': 'Basic ' + bad}).status_code == 401
    correct = base64.b64encode(b'reviewer:secure-test-password-long').decode()
    assert client.get('/', headers={'Authorization': 'Basic ' + correct}).status_code == 200
