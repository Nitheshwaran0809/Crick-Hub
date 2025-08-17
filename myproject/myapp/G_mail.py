import smtplib
from email.mime.text import MIMEText
import logging

# Set up logging for errors
logger = logging.getLogger(__name__)


def send_email(subject, body, recipients):
    try:
        sender = 'nitheshwaran0809@gmail.com'
        password = 'tzti gprg kctv jsll'
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = sender
        msg['To'] = ', '.join(recipients)

        # Establish connection to Gmail SMTP server
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp_server:
            smtp_server.login(sender, password)
            smtp_server.sendmail(sender, recipients, msg.as_string())
        print(0)
        return True
    except smtplib.SMTPAuthenticationError:
        logger.error(f"Authentication error while sending email from {sender}")
        return False
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error: {e}")
        return False
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
        return False