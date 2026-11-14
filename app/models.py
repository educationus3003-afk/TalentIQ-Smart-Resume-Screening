"""Database records for recruiter accounts, job ownership and job descriptions.

The ownership table adds isolation WITHOUT altering existing Railway jobs columns.
"""
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


def utcnow():
    return datetime.now(timezone.utc)


class UserAccount(db.Model):
    __tablename__ = 'user_accounts'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    session_version = db.Column(db.String(64), nullable=False)
    is_demo_admin = db.Column(db.Boolean, nullable=False, default=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class Job(db.Model):
    __tablename__ = 'jobs'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    department = db.Column(db.String(120), nullable=False, default='General')
    location = db.Column(db.String(120), nullable=False, default='Muscat, Oman')
    employment_type = db.Column(db.String(60), nullable=False, default='Full time')
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


class JobOwner(db.Model):
    __tablename__ = 'job_owners'
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user_accounts.id'), nullable=False, index=True)
    assigned_at = db.Column(db.DateTime, default=utcnow, nullable=False)
