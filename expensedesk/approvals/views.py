from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from expensedesk.approvals.service import approve_claim, reject_claim
from expensedesk.journal import journal_write
from expensedesk.models import Claim
from expensedesk.permissions import require_grade

approvals_bp = Blueprint('approvals', __name__)


@approvals_bp.route('/approvals/queue')
@require_grade('manager')
def queue():
    return render_template('queue.html', rows=Claim.query.filter_by(status='submitted').all())


@approvals_bp.route('/approvals/<int:claim_id>/approve', methods=['POST'])
@require_grade('manager')
def approve(claim_id):
    approve_claim(claim_id, current_user)
    flash('Claim approved.')
    return redirect(url_for('approvals.queue'))


@approvals_bp.route('/approvals/<int:claim_id>/reject', methods=['POST'])
@require_grade('manager')
def reject(claim_id):
    reject_claim(claim_id, current_user, request.form.get('reason', '').strip())
    journal_write('claim_rejected', 'claim', claim_id)
    flash('Claim rejected.')
    return redirect(url_for('approvals.queue'))
