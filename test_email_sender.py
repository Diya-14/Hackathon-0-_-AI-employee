import os
import requests
import json

# Gold Tier Imports
from config import MCP_EMAIL_SERVER_PATH
from audit_logger import log_audit

# This is the address where your Node.js server is running
# It now uses the config module to find the server
email_server_url = "http://localhost:3000/send-email" # Assuming default port 3000

def send_test_email(recipient_email, email_subject, email_body):
    payload = {
        "recipient": recipient_email,
        "subject": email_subject,
        "body": email_body
    }
    print(f"Attempting to send email to: {recipient_email}")
    log_audit("TEST_EMAIL_INITIATED", {
        "recipient": recipient_email,
        "subject": email_subject,
        "source_script": os.path.basename(__file__)
    })

    try:
        response = requests.post(email_server_url, json=payload, timeout=10) # 10-second timeout
        response.raise_for_status() # This will give an error if the server said "something went wrong"
        
        print("\n--- Success! ---")
        print("The server responded with:", response.json())
        print("Check your inbox for the test email.")
        log_audit("TEST_EMAIL_SENT", {
            "recipient": recipient_email,
            "subject": email_subject,
            "message_id": response.json().get("messageId"),
            "status": "success"
        })
    except requests.exceptions.ConnectionError:
        print("\n--- ERROR ---")
        print("Could not connect to the email server.")
        print("Is the Node.js server running? Check its Command Prompt window.")
        print("It should say 'MCP Email Server running on http://localhost:3000'.")
        log_audit("TEST_EMAIL_FAILED", {
            "recipient": recipient_email,
            "subject": email_subject,
            "error": "Connection refused",
            "details": "Email server not running or unreachable"
        })
    except requests.exceptions.Timeout:
        print("\n--- ERROR ---")
        print("The request to the email server timed out.")
        print("The server might be busy or having trouble.")
        log_audit("TEST_EMAIL_FAILED", {
            "recipient": recipient_email,
            "subject": email_subject,
            "error": "Request timed out"
        })
    except requests.exceptions.HTTPError as e:
        print("\n--- ERROR ---")
        print(f"The server responded with an error: {e}")
        print("Server Response:", response.text)
        log_audit("TEST_EMAIL_FAILED", {
            "recipient": recipient_email,
            "subject": email_subject,
            "error": "HTTP Error",
            "status_code": e.response.status_code,
            "server_response": response.text
        })
    except Exception as e:
        print(f"\n--- An unexpected error occurred: {e} ---")
        log_audit("TEST_EMAIL_FAILED", {
            "recipient": recipient_email,
            "subject": email_subject,
            "error": "Unexpected error",
            "details": str(e)
        })

if __name__ == "__main__":
    # --- IMPORTANT: Edit These Details ---
    # # 1. Replace "your_test_email@example.com" with an email address you can check right now.
    # 2. Make sure "subject" and "body" are what you want to test.
    recipient_email = "your_test_email@example.com" # <<< REPLACE THIS with a real email
    email_subject = "Gold Tier AI Employee Test Email"
    email_body = "<p>Hello! This is a test email from your **Gold Tier AI Employee** to confirm the server is sending beautiful emails correctly.</p><p>It includes a new **audit log** entry for this action!</p>"
    # --- End of edits ---

    # Basic check to ensure the user configured the email
    if recipient_email == "your_test_email@example.com":
        print("\n--- WARNING ---")
        print("Please edit 'test_email_sender.py' and replace 'your_test_email@example.com' with your actual email address.")
        log_audit("TEST_EMAIL_SKIPPED", {"reason": "Recipient email not configured in script"})
    else:
        send_test_email(recipient_email, email_subject, email_body)
