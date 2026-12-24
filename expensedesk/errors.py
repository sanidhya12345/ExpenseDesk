class AppError(Exception):
    status = 400
    message = "The request was rejected"

    def __init__(self, *_):
        super().__init__(self.message)


class Forbidden(AppError):
    status = 403
    message = "You are not allowed to do that"


class InvalidState(AppError):
    status = 409
    message = "That is not allowed in the claim's current state"


class InvalidAmount(AppError):
    message = "Amount must be greater than 0 and at most 5000"


class DuplicateEmail(AppError):
    status = 409
    message = "That email address is already registered"


class AccountSuspended(AppError):
    status = 403
    message = "This account is suspended"


class BadReceipt(AppError):
    message = "Choose a receipt file of an allowed type (pdf, png, jpg)"


class MissingReceipt(AppError):
    message = "Attach at least one receipt before submitting"


class SelfApproval(AppError):
    status = 403
    message = "You cannot approve your own claim"


class ReasonRequired(AppError):
    message = "A written reason is required to reject a claim"


class SelfAction(AppError):
    status = 403
    message = "You cannot do that to your own account"


class InvalidGrade(AppError):
    message = "Grade must be one of: staff, manager, finance, admin"
