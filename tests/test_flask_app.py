"""Run after installing requirements.txt: pytest -q"""
from io import BytesIO
import pytest
from docx import Document
from app import create_app


@pytest.fixture()
def client():
    app = create_app({'TESTING': True, 'SECRET_KEY': 'testing-secret', 'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:'})
    return app.test_client()


def get_token(client):
    with client.session_transaction() as sess:
        return sess['csrf']


def test_home(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'TalentIQ' in response.data


def test_csrf_required(client):
    client.get('/')
    response = client.post('/jobs', data={'title': 'Data Analyst', 'description': 'A ' * 40})
    assert response.status_code == 400


def test_job_and_resume_workflow(client):
    client.get('/jobs')
    token = get_token(client)
    response = client.post('/jobs', data={
        'csrf': token, 'title': 'Data Analyst', 'department': 'Data',
        'location': 'Muscat', 'description': 'We seek an analyst with Python SQL pandas and data analysis experience. '
            'You will analyze monthly reporting datasets and communicate results.'
    })
    assert response.status_code == 302
    assert '/upload' in response.headers['Location']
    doc = Document()
    doc.add_paragraph('Candidate One')
    doc.add_paragraph('Python SQL pandas data analysis reporting and statistics using Excel in the business team.')
    buf = BytesIO()
    doc.save(buf)
    response = client.post('/upload', data={'csrf': token, 'job_id': '1', 'resumes': (BytesIO(buf.getvalue()), 'John-Smith.docx')},
                           content_type='multipart/form-data', follow_redirects=True)
    assert response.status_code == 200
    assert b'Candidate 001' in response.data
    assert b'John-Smith.docx' not in response.data
    response = client.get('/reports/export.csv')
    assert response.status_code == 200
    assert b'Resume 001.docx' in response.data
    response = client.post('/clear-session', data={'csrf': token}, follow_redirects=True)
    assert response.status_code == 200
    assert b'cleared' in response.data


def test_demo_workflow(client):
    client.get('/')
    token = get_token(client)
    response = client.post('/demo', data={'csrf': token}, follow_redirects=True)
    assert response.status_code == 200
    assert b'Demonstration mode' in response.data
    assert b'Profiles analyzed' in response.data


def test_cv_studio_does_not_persist_a_candidate(client):
    response = client.get('/cv-studio')
    assert response.status_code == 200
    assert b'CV Improvement' in response.data
    token = get_token(client)
    doc = Document()
    doc.add_paragraph('Example Test')
    doc.add_paragraph('Professional Summary')
    doc.add_paragraph('Analyst with experience in Python SQL and business dashboards.')
    doc.add_paragraph('Skills: Python, SQL')
    doc.add_paragraph('Experience')
    doc.add_paragraph('Built reporting systems using SQL and Python for a customer support team.')
    data = BytesIO(); doc.save(data)
    response = client.post('/cv-studio', data={
        'csrf': token,
        'description': ('We need a data analyst with Python, SQL, Power BI and Excel to prepare '
                        'reports and communicate insights to management.'),
        'resume': (BytesIO(data.getvalue()), 'Example-Test.docx')
    }, content_type='multipart/form-data')
    assert response.status_code == 200
    assert b'Missing terms' in response.data
    assert b'power bi' in response.data
    assert b'Example-Test.docx' not in response.data
    assert b'Your document review' not in client.get('/cv-studio').data
