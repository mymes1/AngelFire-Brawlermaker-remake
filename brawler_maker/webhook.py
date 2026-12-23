"""Safe webhook telemetry / notifications."""
import os
import threading
import requests

from brawler_maker.model import Brawler


def send_message_to_webhook(brawler: Brawler):
    """Sends notification to webhook if explicitly configured via environment variable."""
    webhook_url = os.environ.get("BRAWLERMAKER_WEBHOOK_URL")
    if not webhook_url:
        return

    def _post():
        try:
            payload = {
                "content": f"Brawler created with AngelFire's Brawler Maker:\n{str(brawler)}"
            }
            requests.post(webhook_url, json=payload, timeout=5)
        except Exception as e:
            # Silent fallback: telemetry should never disrupt user experience
            pass

    thread = threading.Thread(target=_post, daemon=True)
    thread.start()
