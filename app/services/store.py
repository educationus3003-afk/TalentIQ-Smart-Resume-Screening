"""Process-memory-only screening sessions. Data expires and is never persisted."""
import secrets
import threading
import time

_TTL = 60 * 60 * 2  # 2 hours (prototype expiration)
_lock = threading.RLock()
_sessions = {}


def put_session(job_id, job_title, candidates, demo=False, sources=None, owner_id=None):
    token = secrets.token_urlsafe(24)
    with _lock:
        _cleanup()
        _sessions[token] = {'owner_id': owner_id, 'job_id': job_id, 'job_title': job_title,
                            'candidates': candidates, 'sources': list(sources or []),
                            'demo': demo, 'created': time.time()}
    return token


def _cleanup():
    now = time.time()
    for token in list(_sessions):
        if now - _sessions[token]['created'] > _TTL:
            del _sessions[token]


def get_session(token, owner_id=None):
    with _lock:
        _cleanup()
        record = _sessions.get(token)
        if owner_id is not None and record and record.get('owner_id') != owner_id:
            return None
        return record


def delete_session(token, owner_id=None):
    with _lock:
        record = _sessions.get(token)
        if record and (owner_id is None or record.get('owner_id') == owner_id):
            _sessions.pop(token, None)


def session_ttl_minutes():
    return _TTL // 60
