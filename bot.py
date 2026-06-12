import os
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
import requests


def get_weather(city="Thiruvananthapuram"):
    url = f"https://wttr.in/{city}?format=3"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text.strip()
    except Exception as e:
        return f"Weather unavailable ({e})"


def get_quote():
    url = "https://zenquotes.io/api/random"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return f'"{data[0]["q"]}" - {data[0]["a"]}'
    except Exception as e:
        return f"Quote unavailable ({e})"


def build_summary():
    today = datetime.today().strftime("%A, %d %B %Y")
    weather = get_weather()
    quote = get_quote()

    return f"""=====================================
PULSE - Daily Summary
{today}
=====================================

WEATHER
{weather}

TODAY'S QUOTE
{quote}

====================================="""


# ===================================================
# NEW FEATURE: Secure Email Transfer Function
# ===================================================
def send_email(summary_text):
    """Logs into Gmail server securely using environment variables."""
    sender = os.environ.get("EMAIL_SENDER")
    password = os.environ.get("EMAIL_PASSWORD")
    receiver = os.environ.get("EMAIL_RECEIVER")

    # If variables aren't set (like running locally), skip smoothly
    if not all([sender, password, receiver]):
        print(
            "\n[Notice] Email credentials missing in environment. Skipping transmission."
        )
        return

    # Package the payload
    msg = MIMEText(summary_text, "plain", "utf-8")
    msg["Subject"] = "Pulse Daily Summary Report"
    msg["From"] = sender
    msg["To"] = receiver

    # Open SSL pipeline to Google's standard outgoing mail hub
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(msg)
        print("Email report sent successfully.")
    except Exception as e:
        print(f"Failed to transmit email: {e}")


def run():
    summary = build_summary()
    print(summary)

    with open("daily_summary.txt", "w", encoding="utf-8") as f:
        f.write(summary)

    # Fire the new email function
    send_email(summary)
    print("\nPulse execution complete.")


if __name__ == "__main__":
    run()
 