import json
import os
from datetime import datetime
import datetime as dt # Alias datetime for _create_recovery_task
from config import AUDIT_PATH, APPROVALS_PATH, RECOVERY_PATH # Import additional paths for _create_recovery_task

# Define the audit log file path
AUDIT_LOG_FILE = os.path.join(AUDIT_PATH, "audit_log.jsonl")

# Ensure necessary directories exist.
# APPROVALS_PATH and RECOVERY_PATH are now ensured by config.py or their primary users.
os.makedirs(AUDIT_PATH, exist_ok=True)


def log_audit(event_type, event_data=None, domain=None):
    """
    Writes a structured audit log entry to the central audit file.

    :param event_type: A string representing the type of event (e.g., 'TASK_CREATED', 'PLAN_EXECUTED').
    :param event_data: A dictionary containing details about the event.
    :param domain: Optional. A string representing the domain (e.g., 'Business', 'Personal').
    """
    if event_data is None:
        event_data = {}

    try:
        # Create the structured log entry
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "domain": domain, # Add domain at the root level
            "data": event_data
        }

        # Append the log entry as a new line in the JSON Lines file
        with open(AUDIT_LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')

    except Exception as e:
        # If logging fails, print the error to stderr to avoid crashing the calling process
        print(f"CRITICAL: Audit logging failed. Event: {event_type}. Error: {e}")

def _create_recovery_task(mcp_name, action, payload, error_message, domain="System"):
    """
    Generates a Markdown recovery task file in the APPRROVALS_PATH
    and logs its creation.
    """
    timestamp = dt.datetime.now().strftime("%Y%m%d%H%M%S")
    task_filename = f"Approve_Recovery_{mcp_name}_{action}_{timestamp}.md"
    task_filepath = os.path.join(APPROVALS_PATH, task_filename)

    recovery_content = f"""# Recovery Task: MCP Failure
**Status:** PENDING
**Date:** {dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**MCP Name:** {mcp_name}
**Action:** {action}
**Payload (truncated):**
```json
{json.dumps(payload, indent=2)[:500]}
```
**Error Message:** {error_message}

## Issue:
The {mcp_name} MCP failed to execute the '{action}' action after multiple retries.
This requires human intervention to resolve the underlying issue (e.g., server down, invalid API key, malformed request).

## Recommended Action:
1.  Investigate the {mcp_name} server and its logs for errors.
2.  Verify API keys and network connectivity.
3.  Manually re-attempt the action if the issue is resolved, or adjust the system to bypass this action temporarily.
4.  Once the issue is resolved, update the status of this task to APPROVED or REJECTED.
"""

    try:
        with open(task_filepath, "w", encoding="utf-8") as f:
            f.write(recovery_content)
        log_audit("RECOVERY_TASK_CREATED", {
            "mcp_name": mcp_name,
            "action": action,
            "filepath": task_filepath
        }, domain=domain) # Recovery is a system-level event
        print(f"Recovery task created: {task_filepath}")
    except Exception as e:
        log_audit("RECOVERY_TASK_CREATION_FAILED", {
            "mcp_name": mcp_name,
            "action": action,
            "error": str(e)
        }, domain=domain)
        print(f"ERROR: Failed to create recovery task: {str(e)}")

# Example Usage (for other scripts to import and use):
if __name__ == "__main__":
    print(f"Audit log file is located at: {AUDIT_LOG_FILE}")
    
    log_audit("AGENT_STARTED", {"process": "audit_logger_test"}, domain="System")
    
    log_audit("TASK_CREATED", {
        "task_id": "task_12345",
        "source": "watch_inbox.py"
    }, domain="Business")
    
    log_audit("MCP_CALLED", {
        "mcp": "mcp-email-server",
        "action": "send-email",
        "recipient": "test@example.com"
    }, domain="Business")

    _create_recovery_task("test_mcp", "test_action", {"key": "value"}, "Test error message", domain="TestDomain")

    print("Wrote 4 example audit log entries.")
