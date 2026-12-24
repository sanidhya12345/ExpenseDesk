from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def _now():
    return datetime.now(timezone.utc)


class Employee(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    pw_digest = db.Column(db.String(255), nullable=False)
    grade = db.Column(db.String(20), default='staff')
    suspended = db.Column(db.Boolean, default=False)


class Claim(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='draft')
    approver_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=_now)


class Receipt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(db.Integer, db.ForeignKey('claim.id'), nullable=False)
    stored_name = db.Column(db.String(200), nullable=False)


class LedgerEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(db.Integer, db.ForeignKey('claim.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    paid_at = db.Column(db.DateTime, default=_now)


class JournalRow(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(40))
    entity = db.Column(db.String(40))
    entity_id = db.Column(db.Integer)
    actor_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=_now)
