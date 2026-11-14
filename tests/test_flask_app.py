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


def _sample_docx_bytes(text):
    doc = Document()
    doc.add_paragraph('Sample Candidate')
    doc.add_paragraph(text)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_add_separate_batches_to_same_job(client):
    client.get('/jobs')
    token = get_token(client)
    client.post('/jobs', data={
        'csrf': token, 'title': 'Data Analyst',
        'description': 'We need Python, SQL, Excel and Power BI expertise to build dashboards, assess data quality and report results to business leaders.'
    })
    first = _sample_docx_bytes('Experienced Python SQL analyst working on business reporting and interactive dashboards for internal teams.')
    second = _sample_docx_bytes('Business intelligence specialist building Power BI and Excel dashboards, with SQL reporting and analytical workflows.')
    client.post('/upload', data={'csrf': token, 'job_id': '1', 'resumes': (BytesIO(first), 'first.docx')},
                content_type='multipart/form-data')
    response = client.post('/upload', data={'csrf': token, 'job_id': '1', 'resumes': (BytesIO(second), 'second.docx')},
                           content_type='multipart/form-data', follow_redirects=True)
    assert response.status_code == 200
    assert b'Candidate 001' in response.data
    assert b'Candidate 002' in response.data
    with client.session_transaction() as sess:
        from app.services.store import get_session
        current = get_session(sess['screen_id'])
    assert len(current['candidates']) == 2
    assert len(current['sources']) == 2
    assert current['candidates'][0]['score'] >= 0
    export = client.get('/reports/export.csv')
    assert b'Resume 001.docx' in export.data and b'Resume 002.docx' in export.data
    # Duplicated CV in a later upload must not create an extra candidate.
    client.post('/upload', data={'csrf': token, 'job_id': '1', 'resumes': (BytesIO(second), 'again.docx')},
                content_type='multipart/form-data')
    with client.session_transaction() as sess:
        current = get_session(sess['screen_id'])
    assert len(current['candidates']) == 2
    # Explicit reset starts anew.
    response = client.post('/upload', data={
        'csrf': token, 'job_id': '1', 'start_new': '1', 'resumes': (BytesIO(first), 'fresh.docx')
    }, content_type='multipart/form-data', follow_redirects=True)
    assert b'Candidate 001' in response.data
    assert b'Candidate 002' not in response.data
    with client.session_transaction() as sess:
        current = get_session(sess['screen_id'])
    assert len(current['candidates']) == 1


def test_two_files_in_one_upload(client):
    client.get('/jobs')
    token = get_token(client)
    client.post('/jobs', data={
        'csrf': token, 'title': 'Software Engineer',
        'description': 'Looking for React and JavaScript engineers to build new web products, maintain APIs and write effective technical documentation.'
    })
    a = _sample_docx_bytes('Experienced React and JavaScript software developer who has designed customer applications.')
    b = _sample_docx_bytes('Backend engineer with Python and Flask API development, system monitoring and documentation experience.')
    response = client.post('/upload', data={
        'csrf': token, 'job_id': '1', 'resumes': [(BytesIO(a), 'a.docx'), (BytesIO(b), 'b.docx')]
    }, content_type='multipart/form-data', follow_redirects=True)
    assert response.status_code == 200
    assert b'Candidate 001' in response.data and b'Candidate 002' in response.data


def test_anonymous_candidate_label_includes_job_context_across_ui_and_export(client):
    """Candidate identity stays hidden but the related job is visible throughout review."""
    client.get('/jobs')
    token = get_token(client)
    job_title = 'Junior Data Analyst'
    response = client.post('/jobs', data={
        'csrf': token, 'title': job_title,
        'description': 'We need Python, SQL, Excel and Power BI professionals for reporting and analysis in a data analytics team.'
    })
    assert response.status_code == 302
    first = _sample_docx_bytes('A candidate with Python, SQL and Excel reporting experience and professional training in analytics.')
    second = _sample_docx_bytes('A business intelligence analyst working with Power BI and data visualization projects.')
    response = client.post('/upload', data={
        'csrf': token, 'job_id': '1', 'resumes': [(BytesIO(first), 'real-name-1.docx'), (BytesIO(second), 'real-name-2.docx')]
    }, content_type='multipart/form-data', follow_redirects=True)
    assert response.status_code == 200
    assert b'Candidate 001 for Junior Data Analyst' in response.data
    assert b'Candidate 002 for Junior Data Analyst' in response.data
    assert b'real-name-1.docx' not in response.data
    response = client.get('/compare')
    assert b'Candidate 001 for Junior Data Analyst' in response.data
    assert b'Candidate 002 for Junior Data Analyst' in response.data
    with client.session_transaction() as sess:
        from app.services.store import get_session
        profile = get_session(sess['screen_id'])['candidates'][0]
    response = client.get(f"/candidates/{profile['id']}")
    assert b'Candidate' in response.data and b'for Junior Data Analyst' in response.data
    response = client.get('/reports/export.csv')
    assert b'Candidate 001 for Junior Data Analyst' in response.data
    assert b'Candidate 002 for Junior Data Analyst' in response.data
    assert b'real-name-1.docx' not in response.data
