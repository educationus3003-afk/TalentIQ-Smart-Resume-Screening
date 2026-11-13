"""Pure processing tests, no webserver required."""
from importlib import util
from pathlib import Path
from io import BytesIO

# Standalone import allows running this module without Flask installed.
module_path = Path(__file__).resolve().parents[1] / 'app' / 'services' / 'screening.py'
spec = util.spec_from_file_location('screening', module_path)
screening = util.module_from_spec(spec)
spec.loader.exec_module(screening)


def test_skills_synonyms():
    assert 'sql' in screening.find_skills('PostgreSQL and Python')
    assert 'natural language processing' in screening.find_skills('Worked on NLP projects')
    assert 'react' not in screening.find_skills('reaction kinetics')


def test_anonymization():
    text = 'John Smith\nEmail: john.smith@example.com\nGender: Male\nPython developer with SQL experience.'
    masked, stats = screening.anonymize(text)
    assert 'john.smith@example.com' not in masked
    assert 'John Smith' not in masked
    assert 'Male' not in masked
    assert stats['emails'] == 1
    assert 'Python' in masked


def test_ranking_not_hiring_probability():
    job = 'Looking for Python, SQL and pandas for data analysis and reports.'
    results = screening.screen_resumes(job, [
        ('excellent.pdf', 'John Smith\nPython SQL pandas data analysis reporting, business reporting and dashboards.'),
        ('different.docx', 'Anna Brown\nGraphic design, Photoshop, illustration, branding and typography.'),
    ])
    assert results[0]['score'] >= results[1]['score']
    assert results[0]['matched']
    assert results[0]['filename'] == 'Resume 001.pdf'  # blind filename aliases
    assert 'John Smith' not in results[0]['preview']


def test_docx_parsing():
    from docx import Document
    document = Document()
    document.add_paragraph('Resume: Software Developer with Python and SQL experience in three projects.')
    buf = BytesIO()
    document.save(buf)
    text = screening.parse_resume('resume.docx', buf.getvalue())
    assert 'Software Developer' in text
    assert 'Python' in text


def test_reject_disguised_file():
    try:
        screening.parse_resume('resume.pdf', b'not a PDF')
    except screening.ResumeProcessingError:
        pass
    else:
        assert False, 'Expected invalid PDF failure'
