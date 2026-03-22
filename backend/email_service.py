import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

# SMTP Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")

def send_email_notification(to_email, subject, body):
    """
    Sends an email using SMTP. 
    Currently falls back to logging if SMTP is not configured.
    """
    print(f"DEBUG: Attempting to send email to {to_email} with subject: {subject}")
    
    # Check if SMTP is configured
    if not SMTP_USER or not SMTP_PASS:
        # FALLBACK: Log to file for verification
        with open("notifications.log", "a") as f:
            log_content = f"""
[EMAIL LOG] To: {to_email}
Subject: {subject}
Body: {body}
{'-'*30}
"""
            f.write(log_content)
        print(f"INFO: SMTP not configured. Logged email to 'notifications.log' for {to_email}")
        return True

    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)
        server.quit()
        print(f"SUCCESS: Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"ERROR: Failed to send email: {e}")
        return False

def notify_phantom_stock(shop_name, shop_email):
    subject = f"Urgent Stock Check: {shop_name}"
    body = f"""Hello {shop_name} Manager,

Our AI vision system has detected a significant discrepancy in your current stock levels. Please check the shelf stock immediately.

Status: Phantom Stock Detected"""
    return send_email_notification(shop_email, subject, body)

def notify_restock_allocated(shop_name, shop_email, product, qty):
    subject = f"Restock Allocated: {product} for {shop_name}"
    body = f"""Hello {shop_name} Manager,

Based on our regional audit, your restock request has been approved.

Product: {product}
Quantity Allocated: {qty} units
Status: Restock Allocated Message"""
    return send_email_notification(shop_email, subject, body)

def notify_audit_started(region, product):
    recipient = "sr26072005@gmail.com"
    subject = f"Restock Process Started: {region}"
    body = f"""The regional restock audit has been initiated.

Region: {region}
Product: {product}
Status: Monitoring in progress..."""
    
    print(f"INFO: Regional Audit started for {region} - Product: {product}")
    with open("notifications.log", "a") as f:
        f.write(f"\n[AUDIT STARTED] Region: {region}, Product: {product}\n")
    
    return send_email_notification(recipient, subject, body)
