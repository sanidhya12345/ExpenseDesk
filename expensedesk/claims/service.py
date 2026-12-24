import os
import uuid

from flask import current_app

from expensedesk.config import Config
from expensedesk.errors import BadReceipt, Forbidden, InvalidAmount, InvalidState, MissingReceipt
from expensedesk.integrations import notify_webhook
from expensedesk.models import Claim, Receipt, db


def create_claim(employee_id, amount):
    if amount <= 0:
        raise InvalidAmount()
    if amount > Config.MAX_CLAIM:
        raise InvalidAmount()
    claim = Claim(employee_id=employee_id, amount=amount, status='draft')
    db.session.add(claim)
    db.session.commit()
    return claim


def attach_receipt(claim_id, employee_id, upload):
    claim = Claim.query.get_or_404(claim_id)
    if claim.employee_id != employee_id:
        raise Forbidden()
    ext = upload.filename.rsplit('.', 1)[-1].lower() if '.' in upload.filename else ''
    if ext not in Config.ALLOWED_RECEIPT_TYPES:
        raise BadReceipt()
    stored_name = uuid.uuid4().hex + '.' + ext
    upload.save(os.path.join(current_app.config['RECEIPT_DIR'], stored_name))
    db.session.add(Receipt(claim_id=claim_id, stored_name=stored_name))
    db.session.commit()


def submit_claim(claim_id, employee_id):
    claim = Claim.query.get_or_404(claim_id)
    if claim.employee_id != employee_id:
        raise Forbidden()
    if claim.status != 'draft':
        raise InvalidState()
    if Receipt.query.filter_by(claim_id=claim_id).count() == 0:
        raise MissingReceipt()
    claim.status = 'submitted'
    db.session.commit()
    notify_webhook({'event': 'claim_submitted', 'id': claim_id})
    return claim
