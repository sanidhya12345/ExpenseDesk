from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required, login_user, logout_user

from expensedesk.security import authenticate, register_employee

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        register_employee(request.form.get('email', '').strip().lower(), request.form.get('password', ''))
        flash('Account created. Please sign in.')
        return redirect(url_for('auth.login'))
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        person = authenticate(request.form.get('email', '').strip().lower(), request.form.get('password', ''))
        if person is None:
            flash('Invalid email or password.')
            return render_template('login.html'), 401
        login_user(person)
        return redirect(url_for('claims.mine'))
    return render_template('login.html')


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
