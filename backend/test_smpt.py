import smtplib
import ssl
from app import app

with app.app_context():

    try:
        print("Connecting to Gmail...")

        server = smtplib.SMTP(
            "smtp.gmail.com",
            587,
            timeout=30
        )

        server.set_debuglevel(1)

        server.ehlo()
        print("\n--- STARTING TLS ---")

        server.starttls(context=ssl.create_default_context())
        server.ehlo()

        print("\n--- TESTING LOGIN ---")

        server.login(
            app.config["MAIL_USERNAME"],
            app.config["MAIL_PASSWORD"]
        )

        print("\nLogin successful!")

        server.sendmail(
            app.config["MAIL_DEFAULT_SENDER"],
            app.config["MAIL_USERNAME"],
            "Subject: EMP Test Email\n\nHello from EMP!"
        )

        print("\nEmail sent successfully!")
        server.quit()

    except Exception as e:
        print("\nSMTP ERROR:", type(e).__name__, str(e))