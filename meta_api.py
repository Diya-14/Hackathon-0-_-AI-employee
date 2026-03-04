import requests
import json
import os
from audit_logger import log_audit
from config import MCP_META_SERVER_PATH

# Assuming mcp-meta-server runs on port 3003 as defined in its server.js
META_MCP_URL = "http://localhost:3003/meta"

class MetaAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def _call_mcp(self, endpoint, method='GET', data=None, params=None):
        url = f"{META_MCP_URL}/{endpoint}"
        
        log_audit("MCP_CALL_INITIATED", {
            "mcp": "mcp-meta-server",
            "endpoint": endpoint,
            "method": method,
            "params": params,
            "source_script": os.path.basename(__file__)
        })

        try:
            if method == 'GET':
                response = self.session.get(url, params=params, timeout=30)
            elif method == 'POST':
                response = self.session.post(url, json=data, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status() # Raise an exception for HTTP errors (4xx or 5xx)
            result = response.json()
            
            if result.get('success'):
                log_audit("MCP_CALL_SUCCESS", {
                    "mcp": "mcp-meta-server",
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status_code,
                    "source_script": os.path.basename(__file__)
                })
                return result
            else:
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "mcp-meta-server",
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status_code,
                    "error": result.get('error'),
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": result.get('error', 'Unknown error from MCP')}

        except requests.exceptions.ConnectionError as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-meta-server",
                "endpoint": endpoint,
                "error": "ConnectionError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Could not connect to Meta MCP server: {e}"}
        except requests.exceptions.Timeout as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-meta-server",
                "endpoint": endpoint,
                "error": "TimeoutError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Meta MCP server timed out: {e}"}
        except requests.exceptions.RequestException as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-meta-server",
                "endpoint": endpoint,
                "error": "RequestException",
                "details": str(e),
                "status_code": e.response.status_code if e.response else None,
                "response_text": e.response.text if e.response else None,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Request to Meta MCP server failed: {e}"}
        except Exception as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-meta-server",
                "endpoint": endpoint,
                "error": "UnhandledException",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"An unexpected error occurred: {e}"}

    def execute(self, action, payload=None):
        """
        Executes a Meta action.

        :param action: The specific action to perform (e.g., "post_message", "fetch_recent_posts").
        :param payload: A dictionary of parameters for the action.
        :return: Structured JSON response from the Meta MCP or an error message.
        """
        if payload is None:
            payload = {}

        log_audit("MCP_CALL_INITIATED", {
            "mcp": "meta",
            "action": action,
            "payload_snippet": str(payload)[:100],
            "source_script": os.path.basename(__file__)
        })

        try:
            if action == "post_message":
                return self._post_message(
                    message=payload.get("message"),
                    link=payload.get("link"),
                    image_url=payload.get("image_url"),
                    post_to_fb=payload.get("post_to_fb", True),
                    post_to_ig=payload.get("post_ig", False)
                )
            elif action == "fetch_recent_posts":
                return self._fetch_recent_posts(limit=payload.get("limit", 5))
            elif action == "generate_performance_summary":
                return self._generate_performance_summary()
            else:
                error_message = f"Unknown action for MetaAPI: {action}"
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "meta",
                    "action": action,
                    "error": error_message,
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": error_message}
        except Exception as e:
            error_message = f"Error executing action '{action}' in MetaAPI: {str(e)}"
            log_audit("MCP_CALL_FAILED", {
                "mcp": "meta",
                "action": action,
                "error": error_message,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": error_message}

    def _post_message(self, message, link=None, image_url=None, post_to_fb=True, post_to_ig=False):
        data = {"message": message, "link": link, "image_url": image_url, "post_to_fb": post_to_fb, "post_to_ig": post_to_ig}
        return self._call_mcp('post-message', method='POST', data=data)

    def _fetch_recent_posts(self, limit=5):
        params = {'limit': limit}
        return self._call_mcp('fetch-recent-posts', method='GET', params=params)

    def _generate_performance_summary(self):
        return self._call_mcp('generate-performance-summary', method='GET')
