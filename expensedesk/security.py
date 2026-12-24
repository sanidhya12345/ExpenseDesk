import hashlib
import hmac
import os

from expensedesk.errors import AccountSuspended, DuplicateEmail
from expensedesk.models import Employee, db


def hash_secret(raw):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac('sha256', raw.encode(), salt, 200000)
    return salt.hex() + ':' + digest.hex()


def check_secret(stored, raw):
    salt_hex, digest_hex = stored.split(':')
    again = hashlib.pbkdf2_hmac('sha256', raw.encode(), bytes.fromhex(salt_hex), 200000)
    return hmac.compare_digest(again.hex(), digest_hex)


def register_employee(email, raw):
    if Employee.query.filter_by(email=email).first():
        raise DuplicateEmail(email)
    person = Employee(email=email, pw_digest=hash_secret(raw), grade='staff')
    db.session.add(person)
    db.session.commit()
    return person


def authenticate(email, raw):
    person = Employee.query.filter_by(email=email).first()
    if person is None or not check_secret(person.pw_digest, raw):
        return None
    if person.suspended:
        raise AccountSuspended(email)
    return person
