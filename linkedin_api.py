import os
import datetime
import json

from config import BUSINESS_PATHS
from audit_logger import log_audit

# --- Configuration ---
LOGS_PATH = BUSINESS_PATHS["logs"]
SOCIAL_OUTBOX_PATH = BUSINESS_PATHS["vault"] 

LINKEDIN_LOG = os.path.join(LOGS_PATH, "linkedin_posts.log")

class LinkedInAPI:
    def __init__(self):
        # Ensure directories exist
        if not os.path.exists(SOCIAL_OUTBOX_PATH):
            os.makedirs(SOCIAL_OUTBOX_PATH)
        if not os.path.exists(LOGS_PATH):
            os.makedirs(LOGS_PATH)

    def execute(self, action, payload):
        """
        Executes a LinkedIn action.

        :param action: The specific action to perform (e.g., "post_update").
        :param payload: A dictionary of parameters for the action.
                        Expected keys for "post_update": "content".
        :return: Structured JSON response indicating success or failure.
        """
        if action == "post_update":
            content = payload.get("content")
            if not content:
                error_message = "Content is required for 'post_update' action."
                log_audit("LINKEDIN_API_ERROR", {"error": error_message, "action": action, "payload": payload})
                return {"success": False, "error": error_message}
            return self._post_to_linkedin(content)
        else:
            error_message = f"Unknown action for LinkedInAPI: {action}"
            log_audit("LINKEDIN_API_ERROR", {"error": error_message, "action": action, "payload": payload})
            return {"success": False, "error": error_message}

    def _post_to_linkedin(self, content):
        """Simulates posting to LinkedIn, integrated with Audit Logger."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Clean content for logging to prevent errors
        cleaned_content = content.replace('\n', ' ')
            
        # Write to log
        log_entry = f"[{timestamp}] POSTED TO LINKEDIN: {cleaned_content}\n"
        with open(LINKEDIN_LOG, "a", encoding="utf-8") as f:
            f.write(log_entry)
            
        # Write to Outbox (simulating the actual post being "sent" to the platform)
        outbox_file = os.path.join(SOCIAL_OUTBOX_PATH, f"linkedin_post_{timestamp.replace(':', '-')}.md")
        with open(outbox_file, "w", encoding="utf-8") as f:
            f.write(f"# LinkedIn Post\n**Date:** {timestamp}\n\n{content}")
            
        print(f"Successfully posted to LinkedIn: {cleaned_content[:50]}...")
        log_audit("MCP_CALLED", {
            "mcp": "linkedin",
            "action": "post_update",
            "content_snippet": cleaned_content[:100],
            "outcome": "simulated_success"
        })
        return {"success": True, "message": "LinkedIn post simulated successfully."}

if __name__ == "__main__":
    linkedin_api = LinkedInAPI()

    print("--- Testing LinkedIn API (Post Update) ---")
    test_content = "This is a test post from the new LinkedIn API."
    response = linkedin_api.execute("post_update", {"content": test_content})
    print(json.dumps(response, indent=2))

    print("--- Testing LinkedIn API (Unknown Action) ---")
    response = linkedin_api.execute("unknown_action", {"content": "Should fail"})
    print(json.dumps(response, indent=2))

    print("--- Testing LinkedIn API (Missing Content) ---")
    response = linkedin_api.execute("post_update", {})
    print(json.dumps(response, indent=2))
