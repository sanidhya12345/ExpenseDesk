from expensedesk.errors import InvalidState, ReasonRequired, SelfApproval
from expensedesk.models import Claim, db


def approve_claim(claim_id, approver):
    claim = Claim.query.get_or_404(claim_id)
    if claim.employee_id == approver.id:
        raise SelfApproval()
    if claim.status != 'submitted':
        raise InvalidState()
    claim.status = 'approved'
    claim.approver_id = approver.id
    db.session.commit()
    return claim


def reject_claim(claim_id, approver, reason):
    if not reason:
        raise ReasonRequired()
    claim = Claim.query.get_or_404(claim_id)
    if claim.status != 'submitted':
        raise InvalidState()
    claim.status = 'rejected'
    db.session.commit()
    return claim
