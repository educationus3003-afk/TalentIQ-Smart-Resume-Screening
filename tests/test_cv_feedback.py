"""Unit coverage for CV advice and required/preferred skill separation.

All content is fabricated test data; no real resumes are checked in.
"""
from importlib import util
from pathlib import Path

path = Path(__file__).resolve().parents[1] / 'app' / 'services' / 'screening.py'
spec = util.spec_from_file_location('screening_feedback', path)
screen = util.module_from_spec(spec)
spec.loader.exec_module(screen)


def test_preferred_skills_are_not_required():
    required, preferred = screen.job_skill_groups(
        'Required skills: Python, SQL, Excel. Tableau and Power BI are a bonus.')
    assert set(required) == {'python', 'sql', 'excel'}
    assert set(preferred) == {'power bi', 'tableau'}


def test_missing_keywords_are_not_claimed_as_missing_abilities():
    job = 'Data analyst required skills: Python, SQL, Power BI and Excel.'
    resume = ('Test User\nProfessional Summary\nEntry level analyst.\nSkills: Python SQL\n'
              'Experience\n- Built a small data reporting tool.\nEducation\nBSc Computing')
    result = screen.screen_resumes(job, [('test.docx', resume)])[0]
    assert 'power bi' in result['missing']
    assert 'excel' in result['missing']
    assert result['coach']['keyword_guidance']
    assert any('only' in tip['detail'].lower() or 'genuine' in tip['detail'].lower() for tip in result['coach']['tips'])


def test_cv_structure_guidance_and_safe_examples():
    res = screen.cv_guidance(
        'Skills: Python\nExperience\n- Built a dashboard for 6 reports.\nEducation\nBSc in Software',
        ['python', 'power bi'], [])
    assert any(x['label'] == 'Experience or projects' and x['present'] for x in res['sections'])
    assert res['has_metrics']
    assert len(res['keyword_guidance']) == 1
    assert '[real KPI]' in res['keyword_guidance'][0]['example']
