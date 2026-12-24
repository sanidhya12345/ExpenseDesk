from flask_login import current_user
from expensedesk.models import JournalRow, db


def journal_write(action, entity, entity_id):
    row = JournalRow(action=action, entity=entity, entity_id=entity_id, actor_id=current_user.id)
    db.session.add(row)
    db.session.commit()


def journal_tail(n=100):
    return JournalRow.query.order_by(JournalRow.id.desc()).limit(n).all()
