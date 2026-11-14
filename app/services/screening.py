"""Readable screening prototype: extraction, conservative masking, and job relevance.

IMPORTANT: Relevance is an interpretable retrieval heuristic, NOT a trained hiring
classifier, hiring probability, suitability verdict or substitute for human review.
"""
from __future__ import annotations

from io import BytesIO
import re
import uuid
from typing import Iterable

from docx import Document
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = {
    "python": ["python"],
    "sql": ["sql", "mysql", "postgresql", "postgres"],
    "machine learning": ["machine learning", "ml models"],
    "data analysis": ["data analysis", "data analytics", "data analyst"],
    "natural language processing": ["natural language processing", "nlp"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "flask": ["flask"],
    "django": ["django"],
    "fastapi": ["fastapi"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch", "torch"],
    "javascript": ["javascript", "ecmascript"],
    "typescript": ["typescript"],
    "react": ["react", "react.js"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "node.js": ["node.js", "nodejs"],
    "java": ["java"],
    "c++": ["c++"],
    "docker": ["docker"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure"],
    "git": ["git", "github"],
    "power bi": ["power bi", "powerbi"],
    "tableau": ["tableau"],
    "excel": ["excel"],
    "communication": ["communication skills", "communicate"],
    "project management": ["project management"],
    "statistics": ["statistics", "statistical analysis"],
}

class ResumeProcessingError(ValueError):
    """Bad document format, unreadable content, or unsuitable PDF/DOCX."""


def parse_resume(filename: str, content: bytes) -> str:
    """Read directly from memory. Uploaded raw files are never written to disk."""
    suffix = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if not content:
        raise ResumeProcessingError('The file is empty.')
    if suffix == 'pdf':
        if not content.startswith(b'%PDF-'):
            raise ResumeProcessingError('This is not a valid PDF file.')
        try:
            reader = PdfReader(BytesIO(content), strict=False)
            if reader.is_encrypted:
                raise ResumeProcessingError('Password-protected PDFs are not supported.')
            text = '\n'.join(page.extract_text() or '' for page in reader.pages[:40])
        except ResumeProcessingError:
            raise
        except Exception as exc:
            raise ResumeProcessingError('This PDF could not be read.') from exc
    elif suffix == 'docx':
        if not content.startswith(b'PK'):
            raise ResumeProcessingError('This is not a valid DOCX file.')
        try:
            doc = Document(BytesIO(content))
            lines = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    lines.extend(cell.text for cell in row.cells)
            text = '\n'.join(lines)
        except Exception as exc:
            raise ResumeProcessingError('This DOCX file could not be read.') from exc
    else:
        raise ResumeProcessingError('Only PDF and DOCX resumes are accepted.')
    text = re.sub(r'[\t ]+', ' ', text).strip()[:50000]
    if len(text) < 40:
        raise ResumeProcessingError('Not enough extractable text. Scanned-image PDFs need OCR, which is not included yet.')
    return text


EMAIL = re.compile(r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b', re.I)
PHONE = re.compile(r'(?<!\w)(?:\+?\d[\s().-]?){9,15}(?!\w)')
SENSITIVE_LINES = re.compile(r'(?im)^\s*(?:name|gender|sex|nationality|date of birth|dob|age|marital status)\s*:\s*.*$')

def anonymize(text: str) -> tuple[str, dict]:
    """Conservative text masking, not a guarantee of removal of all personal data."""
    result, emails = EMAIL.subn('[contact removed]', text)
    result, phones = PHONE.subn('[contact removed]', result)
    result, fields = SENSITIVE_LINES.subn('[personal detail removed]', result)
    # First standalone line is often a candidate name. Mask only if it looks like a name.
    lines = result.splitlines()
    first_nonempty = next((i for i, line in enumerate(lines) if line.strip()), None)
    possible_name = 0
    if first_nonempty is not None:
        first_line = lines[first_nonempty].strip()
        words = first_line.split()
        if (2 <= len(words) <= 4 and all(re.fullmatch(r"[A-Za-z][A-Za-z'’-]*", w) for w in words)
                and not any(w.lower() in {'curriculum', 'vitae', 'resume', 'profile', 'data', 'software', 'developer'} for w in words)):
            lines[first_nonempty] = '[candidate name removed]'
            possible_name = 1
    return '\n'.join(lines), {'emails': emails, 'phones': phones, 'labelled_fields': fields, 'header_names': possible_name}


def find_skills(text: str) -> list[str]:
    found = []
    for skill, aliases in SKILLS.items():
        if any(re.search(r'(?<![\w])' + re.escape(alias) + r'(?![\w])', text, re.I) for alias in aliases):
            found.append(skill)
    return found


def job_skill_groups(job_description: str) -> tuple[list[str], list[str]]:
    """Separate recognizable preferred skills from requirements when phrasing is explicit.

    This is a small, transparent heuristic; employers must review the parsed groups.
    """
    optional = set()
    optional_markers = ('nice to have', 'preferred', 'bonus', 'a plus', 'desirable', 'optional')
    for sentence in re.split(r'[.!?\n]+', job_description):
        if any(marker in sentence.lower() for marker in optional_markers):
            optional.update(find_skills(sentence))
    all_skills = set(find_skills(job_description))
    return sorted(all_skills - optional), sorted(optional & all_skills)


def cv_guidance(resume_text: str, required: list[str], optional: list[str]) -> dict:
    """Practical writing feedback on extracted text, not a verified ATS rating.

    Never instruct applicants to claim experience they do not actually have.
    """
    content = resume_text.lower()
    headings = [
        ('Professional summary', r'(?im)^\s*(?:profile|professional summary|summary|about me|objective)\s*[:\-]?\s*$'),
        ('Skills', r'(?im)^\s*(?:technical skills|key skills|core competencies|skills|technologies)\s*[:\-]?'),
        ('Experience or projects', r'(?im)^\s*(?:work experience|professional experience|experience|employment|projects|project experience)\s*[:\-]?'),
        ('Education', r'(?im)^\s*(?:education|qualifications|academic background)\s*[:\-]?'),
    ]
    section_checks = [{'label': label, 'present': bool(re.search(pattern, resume_text))} for label, pattern in headings]
    words = len(resume_text.split())
    achievement_examples = bool(re.search(r'(?i)(?:\d+(?:[.,]\d+)?\s*%|\d+\s*(?:reports|dashboards|users|clients|projects|hours|days|records|tickets|customers|teams)|\$\s*\d+)', resume_text))
    action_verbs = bool(re.search(r'(?i)\b(?:built|developed|designed|improved|implemented|led|managed|analyzed|analysed|automated|delivered|created|reduced|increased|coordinated|optimized|optimised)\b', resume_text))
    bullet_count = len(re.findall(r'(?m)^\s*(?:[-*•]|\d+[.)])\s+', resume_text))
    actual = set(find_skills(resume_text))
    missing = sorted(set(required) - actual)
    optional_missing = sorted(set(optional) - actual)
    tips = []
    if missing:
        tips.append({'title':'Address the missing role keywords', 'detail': f"The parser did not detect {', '.join(missing[:5])}. Check whether your resume describes these accurately. Add them only where you have genuine experience."})
    if not section_checks[0]['present']:
        tips.append({'title':'Add a short professional summary','detail':'Write 2–3 concise lines describing your role, relevant experience, and strongest job-related strengths.'})
    if not section_checks[1]['present']:
        tips.append({'title':'Make technical skills easy to find','detail':'Include a clearly labeled Skills section listing tools you can actually use. Keep names consistent with your project descriptions.'})
    if not section_checks[2]['present']:
        tips.append({'title':'Highlight experience or project evidence','detail':'Use an Experience or Projects section to show what you built or achieved, rather than just listing tools.'})
    if not achievement_examples:
        tips.append({'title':'Quantify impact where possible','detail':'Consider measurable outcomes such as reports delivered, process time reduced, or team size. Only use numbers you can substantiate.'})
    if not action_verbs or bullet_count == 0:
        tips.append({'title':'Use action-based bullet points','detail':'Try: “Built [deliverable] using [genuine tools] to improve [verified outcome].” Keep bullets concise and specific.'})
    if words > 1200:
        tips.append({'title':'Trim repeated or unrelated detail','detail':'Review lengthy paragraphs and prioritize evidence directly relevant to the role. CV length depends on experience and local conventions.'})
    if words < 80:
        tips.append({'title':'Check extraction quality','detail':'Very little text was extracted. Confirm that the resume is searchable text and not a scanned image.'})
    if not tips:
        tips.append({'title':'Polish the evidence, not the buzzwords','detail':'The document contains recognizable sections and action language. Review clarity and accuracy for the target role.'})
    guidance = []
    for skill in missing[:7]:
        examples = {
            'python':'Developed [project] in Python to [real outcome]',
            'sql':'Wrote SQL queries to [analyze/report] [actual dataset]',
            'power bi':'Built a Power BI dashboard showing [real KPI] for [audience]',
            'excel':'Used Excel to [clean/analyze] [actual business data]',
            'communication':'Presented [actual findings] to [team/stakeholders]',
            'statistics':'Applied [actual statistical method] to [project/dataset]',
            'data analysis':'Analyzed [real dataset] and summarized [insight] for [audience]',
            'machine learning':'Trained and evaluated [actual model] on [dataset] using [metric]',
            'pandas':'Used pandas to transform [real dataset] and produce [output]',
            'react':'Developed [actual UI feature] using React for [project]',
            'project management':'Coordinated [real project] across [team] to deliver [outcome]',
        }
        guidance.append({'skill': skill, 'example': examples.get(skill, f'Used {skill} to [describe a real task] and achieved [verifiable outcome]')})
    return {
        'sections': section_checks,
        'tips': tips[:7],
        'keyword_guidance': guidance,
        'optional_missing': optional_missing,
        'word_count': words,
        'bullet_count': bullet_count,
        'has_metrics': achievement_examples,
        'has_action_verbs': action_verbs,
    }


def screen_resumes(job_description: str, resumes: Iterable[tuple[str, str]],
                   pre_anonymized_masks: list[dict] | None = None) -> list[dict]:
    """Compute retrieval relevance with TF-IDF cosine similarity and explicit skills.

    On the first pass, use a 70/30 text-similarity/skill-coverage index; it is
    descriptive, not calibrated and must never be used as an automatic rejection.
    """
    docs = list(resumes)
    if not docs:
        return []
    job_skills, optional_skills = job_skill_groups(job_description)
    if pre_anonymized_masks is None:
        anonymized = [anonymize(text) for _, text in docs]
    else:
        if len(pre_anonymized_masks) != len(docs):
            raise ValueError('Expected one masking report per pre-anonymized resume.')
        anonymized = [(text, report) for (_, text), report in zip(docs, pre_anonymized_masks)]
    texts = [r[0] for r in anonymized]
    try:
        vect = TfidfVectorizer(stop_words='english', ngram_range=(1, 2), max_features=16000)
        matrix = vect.fit_transform([job_description] + texts)
        cos = cosine_similarity(matrix[0:1], matrix[1:]).ravel()
    except ValueError:
        cos = [0.0] * len(texts)
    results = []
    for index, ((filename, _), (redacted, mask_stats), similarity) in enumerate(zip(docs, anonymized, cos), start=1):
        skills = find_skills(redacted)
        matched = sorted(set(skills) & set(job_skills))
        missing = sorted(set(job_skills) - set(skills))
        coverage = len(matched) / len(job_skills) if job_skills else 0
        feedback = cv_guidance(redacted, job_skills, optional_skills)
        index_score = 100 * (0.7 * float(similarity) + 0.3 * coverage) if job_skills else 100 * float(similarity)
        result = {
            'id': uuid.uuid4().hex[:10],
            'label': f'Candidate {index:03d}',
            'filename': f'Resume {index:03d}.' + filename.rsplit('.', 1)[-1].lower(),
            'score': round(min(max(index_score, 0), 100)),
            'similarity': round(float(similarity) * 100, 1),
            'coverage': round(coverage * 100, 1) if job_skills else None,
            'skills': skills,
            'matched': matched,
            'missing': missing,
            'optional_matched': sorted(set(skills) & set(optional_skills)),
            'optional_missing': feedback['optional_missing'],
            'coach': feedback,
            'preview': redacted[:2400],
            'mask_stats': mask_stats,
        }
        results.append(result)
    results.sort(key=lambda r: r['score'], reverse=True)
    return results
