from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from expensedesk.config import Config
from expensedesk.errors import InvalidGrade, SelfAction
from expensedesk.journal import journal_tail, journal_write
from expensedesk.models import Employee, db
from expensedesk.permissions import require_grade

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/admin/employees')
@require_grade('admin')
def employees():
    return render_template('employees.html', rows=Employee.query.order_by(Employee.id).all(), grades=Config.GRADES)


@admin_bp.route('/admin/grade/<int:employee_id>', methods=['POST'])
@require_grade('admin')
def set_grade(employee_id):
    new_grade = request.form.get('grade', '')
    if new_grade not in Config.GRADES:
        raise InvalidGrade()
    person = Employee.query.get_or_404(employee_id)
    person.grade = new_grade
    db.session.commit()
    journal_write('grade_changed', 'employee', employee_id)
    flash('Grade updated.')
    return redirect(url_for('admin.employees'))


@admin_bp.route('/admin/suspend/<int:employee_id>', methods=['POST'])
@require_grade('admin')
def suspend(employee_id):
    if employee_id == current_user.id:
        raise SelfAction()
    person = Employee.query.get_or_404(employee_id)
    person.suspended = True
    db.session.commit()
    journal_write('employee_suspended', 'employee', employee_id)
    flash('Employee suspended.')
    return redirect(url_for('admin.employees'))


@admin_bp.route('/admin/journal')
@require_grade('admin')
def journal_view():
    return render_template('journal.html', rows=journal_tail())
