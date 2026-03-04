import requests
import json
import os
from audit_logger import log_audit
from config import MCP_CALENDAR_SERVER_PATH

# Assuming mcp-calendar-server runs on port 3001 as defined in its server.js
CALENDAR_MCP_URL = "http://localhost:3001" # Base URL, manager will call /execute

class CalendarAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def execute(self, action, payload):
        """
        Generic execute method for the calendar MCP.
        Routes to the /execute endpoint of the Node.js MCP.
        """
        url = f"{CALENDAR_MCP_URL}/execute"
        
        log_audit("MCP_CALL_INITIATED", {
            "mcp": "mcp-calendar-server",
            "action": action,
            "payload_snippet": str(payload)[:100],
            "source_script": os.path.basename(__file__)
        })

        try:
            response = self.session.post(url, json={"action": action, "payload": payload}, timeout=30)
            response.raise_for_status() # Raise an exception for HTTP errors (4xx or 5xx)
            result = response.json()
            
            if result.get('success'):
                log_audit("MCP_CALL_SUCCESS", {
                    "mcp": "mcp-calendar-server",
                    "action": action,
                    "status_code": response.status_code,
                    "response_snippet": str(result)[:100],
                    "source_script": os.path.basename(__file__)
                })
                return result
            else:
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "mcp-calendar-server",
                    "action": action,
                    "status_code": response.status_code,
                    "error": result.get('error'),
                    "response_snippet": str(result)[:100],
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": result.get('error', 'Unknown error from MCP')}

        except requests.exceptions.ConnectionError as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-calendar-server",
                "action": action,
                "error": "ConnectionError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Could not connect to Calendar MCP server: {e}"}
        except requests.exceptions.Timeout as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-calendar-server",
                "action": action,
                "error": "TimeoutError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Calendar MCP server timed out: {e}"}
        except requests.exceptions.RequestException as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-calendar-server",
                "action": action,
                "error": "RequestException",
                "details": str(e),
                "status_code": e.response.status_code if e.response else None,
                "response_text": e.response.text if e.response else None,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Request to Calendar MCP server failed: {e}"}
        except Exception as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-calendar-server",
                "action": action,
                "error": "UnhandledException",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"An unexpected error occurred: {e}"}

# Example Usage (for testing purposes)
if __name__ == "__main__":
    calendar_client = CalendarAPI()
    print("--- Adding Test Calendar Event ---")
    test_event_payload = {
        "title": "Team Sync",
        "date": "2026-03-01",
        "time": "10:00 AM",
        "duration": "1 hour",
        "description": "Weekly team synchronization meeting.",
        "participants": ["team@example.com"]
    }
    result = calendar_client.execute("add_event", test_event_payload)
    print(json.dumps(result, indent=2))
