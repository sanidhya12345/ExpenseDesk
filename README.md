# ExpenseDesk

Small Flask expense-reimbursement portal (staff -> manager -> finance, admin console, journal).
It is also **test material for requirements-to-code traceability**: it contains deliberate defects
(see the end of this file). Do not deploy it.

## Run

    py -m venv .venv
    .venv\\Scripts\\Activate.ps1
    pip install -r requirements.txt
    py seed.py            # demo accounts, see below
    py run.py             # http://127.0.0.1:5000

Demo accounts (created by seed.py): admin@example.com / Admin#12345, manager@example.com / Manager#12345,
finance@example.com / Finance#12345, staff@example.com / Staff#12345. New registrations get grade "staff".

## Check that it works

    py smoke_test.py

## Deliberate defects (for the traceability test)

- `integrations.notify_webhook` makes an outbound HTTP call on claim submission (errors are swallowed).
- `reports.archive_exports` runs an OS command (never called by the web app).
- `/finance/ledger` is open to every logged-in user (no grade check).
- Approving a claim writes no journal entry.

Not production-ready: no CSRF protection, development secret key, SQLite database.
