import os


class Config:
    SECRET_KEY = os.environ.get("EXPENSEDESK_SECRET", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("EXPENSEDESK_DB", "sqlite:///expensedesk.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    RECEIPT_DIR = os.environ.get("EXPENSEDESK_RECEIPTS", os.path.abspath("receipts"))
    WEBHOOK_URL = os.environ.get("EXPENSEDESK_WEBHOOK", "https://hooks.example.net/expense")
    ALLOWED_RECEIPT_TYPES = ("pdf", "png", "jpg")
    GRADES = ("staff", "manager", "finance", "admin")
    MAX_CLAIM = 5000
