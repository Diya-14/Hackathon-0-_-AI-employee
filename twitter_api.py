import requests
import json
import os
from audit_logger import log_audit
from config import MCP_TWITTER_SERVER_PATH

# Assuming mcp-twitter-server runs on port 3004 as defined in its server.js
TWITTER_MCP_URL = "http://localhost:3004/twitter"

class TwitterAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def _call_mcp(self, endpoint, method='GET', data=None, params=None):
        url = f"{TWITTER_MCP_URL}/{endpoint}"
        
        log_audit("MCP_CALL_INITIATED", {
            "mcp": "mcp-twitter-server",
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
                    "mcp": "mcp-twitter-server",
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status_code,
                    "source_script": os.path.basename(__file__)
                })
                return result
            else:
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "mcp-twitter-server",
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status_code,
                    "error": result.get('error'),
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": result.get('error', 'Unknown error from MCP')}

        except requests.exceptions.ConnectionError as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-twitter-server",
                "endpoint": endpoint,
                "error": "ConnectionError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Could not connect to Twitter MCP server: {e}"}
        except requests.exceptions.Timeout as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-twitter-server",
                "endpoint": endpoint,
                "error": "TimeoutError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Twitter MCP server timed out: {e}"}
        except requests.exceptions.RequestException as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-twitter-server",
                "endpoint": endpoint,
                "error": "RequestException",
                "details": str(e),
                "status_code": e.response.status_code if e.response else None,
                "response_text": e.response.text if e.response else None,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Request to Twitter MCP server failed: {e}"}
        except Exception as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-twitter-server",
                "endpoint": endpoint,
                "error": "UnhandledException",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"An unexpected error occurred: {e}"}

    def execute(self, action, payload=None):
        """
        Executes a Twitter action.

        :param action: The specific action to perform (e.g., "post_tweet", "fetch_recent_tweets").
        :param payload: A dictionary of parameters for the action.
        :return: Structured JSON response from the Twitter MCP or an error message.
        """
        if payload is None:
            payload = {}

        log_audit("MCP_CALL_INITIATED", {
            "mcp": "twitter",
            "action": action,
            "payload_snippet": str(payload)[:100],
            "source_script": os.path.basename(__file__)
        })

        try:
            if action == "post_tweet":
                return self._post_tweet(text=payload.get("text"))
            elif action == "fetch_recent_tweets":
                return self._fetch_recent_tweets(user_id=payload.get("user_id"), limit=payload.get("limit", 5))
            elif action == "generate_engagement_summary":
                return self._generate_engagement_summary(user_id=payload.get("user_id"), limit=payload.get("limit", 10))
            else:
                error_message = f"Unknown action for TwitterAPI: {action}"
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "twitter",
                    "action": action,
                    "error": error_message,
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": error_message}
        except Exception as e:
            error_message = f"Error executing action '{action}' in TwitterAPI: {str(e)}"
            log_audit("MCP_CALL_FAILED", {
                "mcp": "twitter",
                "action": action,
                "error": error_message,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": error_message}

    def _post_tweet(self, text):
        data = {"text": text}
        return self._call_mcp('post-tweet', method='POST', data=data)

    def _fetch_recent_tweets(self, user_id, limit=5):
        params = {'user_id': user_id, 'limit': limit}
        return self._call_mcp('fetch-recent-tweets', method='GET', params=params)

    def _generate_engagement_summary(self, user_id, limit=10):
        params = {'user_id': user_id, 'limit': limit}
        return self._call_mcp('generate-engagement-summary', method='GET', params=params)
