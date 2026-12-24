from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import login_required

from expensedesk.finance.service import pay_claim
from expensedesk.journal import journal_write
from expensedesk.models import Claim, LedgerEntry
from expensedesk.permissions import require_grade

finance_bp = Blueprint('finance', __name__)


@finance_bp.route('/finance/queue')
@require_grade('finance')
def pay_queue():
    return render_template('payqueue.html', rows=Claim.query.filter_by(status='approved').all())


@finance_bp.route('/finance/pay/<int:claim_id>', methods=['POST'])
@require_grade('finance')
def pay(claim_id):
    pay_claim(claim_id)
    journal_write('claim_paid', 'claim', claim_id)
    flash('Claim paid.')
    return redirect(url_for('finance.pay_queue'))


@finance_bp.route('/finance/ledger')
@login_required
def ledger():
    return render_template('ledger.html', rows=LedgerEntry.query.all())
