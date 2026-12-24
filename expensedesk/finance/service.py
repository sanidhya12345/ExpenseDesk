from expensedesk.errors import InvalidState
from expensedesk.models import Claim, LedgerEntry, db


def pay_claim(claim_id):
    claim = Claim.query.get_or_404(claim_id)
    if claim.status != 'approved':
        raise InvalidState()
    db.session.add(LedgerEntry(claim_id=claim_id, amount=claim.amount))
    claim.status = 'paid'
    db.session.commit()
    return claim
