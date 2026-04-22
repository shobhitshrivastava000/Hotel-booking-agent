import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from app.config import SMTP_EMAIL, SMTP_PASSWORD

def send_confirmation_email(user_email: str, booking_details: dict):
    """Send booking confirmation email to user"""
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        print("Email credentials not set. Skipping email.")
        return

    msg = MIMEMultipart()
    msg['From'] = SMTP_EMAIL
    msg['To'] = user_email
    msg['Subject'] = f"BOOKING INVOICE: {booking_details['hotel_name']}"

    body = f"""
    ================================================
               STAYSMART AI - INVOICE
    ================================================
    Booking ID: {booking_details.get('timestamp', 'N/A').upper()}
    Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}
    
    CUSTOMER DETAILS:
    Email: {user_email}
    
    RESERVATION SUMMARY:
    Hotel: {booking_details['hotel_name']}
    Check-in: {booking_details['check_in']}
    Check-out: {booking_details['check_out']}
    
    CHARGES:
    Accommodation Total: ₹{booking_details['total_price']}
    Taxes & Fees: Inclusive
    ------------------------------------------------
    TOTAL AMOUNT DUE: ₹{booking_details['total_price']}
    ------------------------------------------------
    STATUS: PAID / CONFIRMED
    
    Thank you for using StaySmart AI - Your autonomous travel partner.
    ================================================
    """
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)
        print("Confirmation email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")
