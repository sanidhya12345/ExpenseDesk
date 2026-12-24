"""Create the four demo accounts (safe to run more than once)."""
from expensedesk import create_app
from expensedesk.models import Employee, db
from expensedesk.security import hash_secret

USERS = [
    ('admin@example.com', 'Admin#12345', 'admin'),
    ('manager@example.com', 'Manager#12345', 'manager'),
    ('finance@example.com', 'Finance#12345', 'finance'),
    ('staff@example.com', 'Staff#12345', 'staff'),
]

app = create_app()
with app.app_context():
    for email, password, grade in USERS:
        if not Employee.query.filter_by(email=email).first():
            db.session.add(Employee(email=email, pw_digest=hash_secret(password), grade=grade))
            print('created', email, grade)
    db.session.commit()
