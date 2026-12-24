import os

from flask import Flask, render_template
from flask_login import LoginManager

from expensedesk.config import Config
from expensedesk.errors import AppError
from expensedesk.models import Employee, db

login_manager = LoginManager()


@login_manager.user_loader
def load_employee(user_id):
    return db.session.get(Employee, int(user_id))


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    from expensedesk.admin.views import admin_bp
    from expensedesk.approvals.views import approvals_bp
    from expensedesk.auth.views import auth_bp
    from expensedesk.claims.views import claims_bp
    from expensedesk.finance.views import finance_bp
    for bp in (auth_bp, claims_bp, approvals_bp, finance_bp, admin_bp):
        app.register_blueprint(bp)

    @app.errorhandler(AppError)
    def handle_app_error(err):
        return render_template('error.html', message=str(err), status=err.status), err.status

    os.makedirs(app.config['RECEIPT_DIR'], exist_ok=True)
    with app.app_context():
        db.create_all()
    return app
