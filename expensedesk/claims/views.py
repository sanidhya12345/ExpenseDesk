from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from expensedesk.claims.service import attach_receipt, create_claim, submit_claim
from expensedesk.errors import BadReceipt, InvalidAmount
from expensedesk.journal import journal_write
from expensedesk.models import Claim, Receipt

claims_bp = Blueprint('claims', __name__)


@claims_bp.route('/')
def index():
    return redirect(url_for('claims.mine'))


@claims_bp.route('/claims/new', methods=['POST'])
@login_required
def new_claim():
    try:
        amount = Decimal(request.form.get('amount', ''))
    except InvalidOperation:
        raise InvalidAmount()
    claim = create_claim(current_user.id, amount)
    journal_write('claim_created', 'claim', claim.id)
    flash('Claim created. Attach a receipt, then submit it.')
    return redirect(url_for('claims.view_claim', claim_id=claim.id))


@claims_bp.route('/claims/<int:claim_id>/receipt', methods=['POST'])
@login_required
def add_receipt(claim_id):
    upload = request.files.get('f')
    if upload is None or not upload.filename:
        raise BadReceipt()
    attach_receipt(claim_id, current_user.id, upload)
    flash('Receipt attached.')
    return redirect(url_for('claims.view_claim', claim_id=claim_id))


@claims_bp.route('/claims/<int:claim_id>/submit', methods=['POST'])
@login_required
def submit(claim_id):
    submit_claim(claim_id, current_user.id)
    journal_write('claim_submitted', 'claim', claim_id)
    flash('Claim submitted for approval.')
    return redirect(url_for('claims.view_claim', claim_id=claim_id))


@claims_bp.route('/claims/mine')
@login_required
def mine():
    rows = Claim.query.filter_by(employee_id=current_user.id).all()
    return render_template('claims.html', rows=rows)


@claims_bp.route('/claims/<int:claim_id>')
@login_required
def view_claim(claim_id):
    claim = Claim.query.get_or_404(claim_id)
    if claim.employee_id != current_user.id and current_user.grade not in ('manager', 'finance'):
        abort(403)
    receipts = Receipt.query.filter_by(claim_id=claim_id).all()
    return render_template('claim.html', claim=claim, receipts=receipts)
