# services/webhook_service.py

"""
Send ticket data to n8n webhook
"""

import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")


def send_ticket_to_webhook(ticket):

    # Check if webhook URL is configured
    if not WEBHOOK_URL or WEBHOOK_URL == "your_n8n_webhook_url_here":
        print("Webhook URL not configured in .env file")
        return None

    try:
        response = requests.post(
            WEBHOOK_URL,
            json=ticket,
            timeout=10  # Add timeout to prevent hanging
        )
        return response.status_code

    except Exception as e:
        print("Webhook error:", e)
        return None