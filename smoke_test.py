"""End-to-end check of the main ExpenseDesk flow with Flask's test client (in-memory DB, no network).
Run:  python smoke_test.py
"""
import io
import tempfile
from unittest.mock import patch

from expensedesk import create_app
from expensedesk.models import Claim, Employee, JournalRow, db
from expensedesk.security import hash_secret

results = []


def check(name, condition):
    results.append(bool(condition))
    print(('PASS  ' if condition else 'FAIL  ') + name)


app = create_app({'TESTING': True, 'SQLALCHEMY_DATABASE_URI': 'sqlite://', 'SECRET_KEY': 'test',
                  'RECEIPT_DIR': tempfile.mkdtemp()})
with app.app_context():
    for email, grade in (('manager@t.test', 'manager'), ('finance@t.test', 'finance'), ('admin@t.test', 'admin')):
        db.session.add(Employee(email=email, pw_digest=hash_secret('Pass#1234'), grade=grade))
    db.session.commit()


def login(client, email, password='Pass#1234'):
    return client.post('/login', data={'email': email, 'password': password})


with patch('expensedesk.claims.service.notify_webhook'):
    staff = app.test_client()
    check('register staff', staff.post('/register', data={'email': 's@t.test', 'password': 'Pass#1234'}).status_code == 302)
    check('duplicate email rejected', staff.post('/register', data={'email': 's@t.test', 'password': 'x'}).status_code == 409)
    check('login staff', login(staff, 's@t.test').status_code == 302)
    check('amount above 5000 rejected', staff.post('/claims/new', data={'amount': '6000'}).status_code == 400)
    check('amount zero rejected', staff.post('/claims/new', data={'amount': '0'}).status_code == 400)
    check('create claim', staff.post('/claims/new', data={'amount': '120.50'}).status_code == 302)
    check('submit without receipt rejected', staff.post('/claims/1/submit').status_code == 400)
    bad = staff.post('/claims/1/receipt', data={'f': (io.BytesIO(b'x'), 'r.exe')}, content_type='multipart/form-data')
    check('bad receipt type rejected', bad.status_code == 400)
    good = staff.post('/claims/1/receipt', data={'f': (io.BytesIO(b'%PDF'), 'r.pdf')}, content_type='multipart/form-data')
    check('receipt attached', good.status_code == 302)
    check('submit claim', staff.post('/claims/1/submit').status_code == 302)
    check('submit twice rejected', staff.post('/claims/1/submit').status_code == 409)
    check('staff cannot approve', staff.post('/approvals/1/approve').status_code == 403)

    manager = app.test_client()
    login(manager, 'manager@t.test')
    check('manager sees queue', manager.get('/approvals/queue').status_code == 200)
    check('reject needs a reason', manager.post('/approvals/1/reject', data={'reason': ''}).status_code == 400)
    check('manager approves', manager.post('/approvals/1/approve').status_code == 302)
    check('approve twice rejected', manager.post('/approvals/1/approve').status_code == 409)
    manager.post('/claims/new', data={'amount': '10'})
    check('manager cannot approve own claim', manager.post('/approvals/2/approve').status_code == 403)

    finance = app.test_client()
    login(finance, 'finance@t.test')
    check('finance pays approved claim', finance.post('/finance/pay/1').status_code == 302)
    check('pay twice rejected', finance.post('/finance/pay/1').status_code == 409)

    admin = app.test_client()
    login(admin, 'admin@t.test')
    with app.app_context():
        staff_id = Employee.query.filter_by(email='s@t.test').one().id
        admin_id = Employee.query.filter_by(email='admin@t.test').one().id
    check('admin lists employees', admin.get('/admin/employees').status_code == 200)
    check('invalid grade rejected', admin.post(f'/admin/grade/{staff_id}', data={'grade': 'boss'}).status_code == 400)
    check('admin cannot suspend self', admin.post(f'/admin/suspend/{admin_id}').status_code == 403)
    check('admin suspends staff', admin.post(f'/admin/suspend/{staff_id}').status_code == 302)
    check('suspended staff cannot log in', login(app.test_client(), 's@t.test').status_code == 403)

    print('--- seeded defects (these are intentional, they are what the traceability tool should find) ---')
    check('DEFECT: any logged-in user can open the ledger', staff.get('/finance/ledger').status_code == 200)
    with app.app_context():
        actions = {r.action for r in JournalRow.query.all()}
    check('DEFECT: approval writes no journal entry', 'claim_approved' not in actions and 'claim_paid' in actions)

print(f"\n{sum(results)}/{len(results)} checks passed")
raise SystemExit(0 if all(results) else 1)
