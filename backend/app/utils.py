import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid
from app.config import settings

def send_automated_email(to_email: str, subject: str, body: str):
    """Call this only with BackgroundTasks, so that nobody waits for the mail server."""
    # Now pulling directly from our validated settings!
    sender_email = settings.SMTP_EMAIL
    sender_password = settings.SMTP_PASSWORD
    smtp_server = settings.SMTP_SERVER
    smtp_port = settings.SMTP_PORT
    
    if sender_email == "test@example.com":
        print("****************************************")
        print(f"MOCK EMAIL TO: {to_email}")
        print(f"SUBJECT: {subject}")
        print(f"BODY:\n{body}")
        print("****************************************")
        return

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg['Date'] = formatdate()  # without this line and the next, an email easily ends up in the spam folder
    msg['Message-ID'] = make_msgid(domain=sender_email.split("@")[-1])
    msg.attach(MIMEText(body, 'plain'))
    
    checked = ssl.create_default_context()  # a false mail server never gets the password of the mailbox
    try:
        if smtp_port == 465:
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, timeout=10, context=checked)
            server.login(sender_email, sender_password)
        else:
            server = smtplib.SMTP(smtp_server, smtp_port, timeout=10)
            server.starttls(context=checked)
            server.login(sender_email, sender_password)
            
        server.sendmail(sender_email, to_email, msg.as_string())
        server.quit()
    except Exception as e:
        print(f"Email failed to send: {e}")