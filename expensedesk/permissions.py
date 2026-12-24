from functools import wraps

from flask_login import current_user
from expensedesk.errors import Forbidden


def require_grade(*grades):
    def deco(view):
        @wraps(view)
        def wrapper(*a, **k):
            if not current_user.is_authenticated or current_user.grade not in grades:
                raise Forbidden()
            return view(*a, **k)
        return wrapper
    return deco
