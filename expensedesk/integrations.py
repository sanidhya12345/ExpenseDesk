import requests

from expensedesk.config import Config


def notify_webhook(event):
    # Seeded test defect: an outbound HTTP call that no requirement allows. Failures are swallowed so the app keeps working offline.
    try:
        requests.post(Config.WEBHOOK_URL, json=event, timeout=2)
    except requests.RequestException:
        pass
