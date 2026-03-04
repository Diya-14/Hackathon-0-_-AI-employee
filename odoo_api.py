import requests
import json
import os
from audit_logger import log_audit
from config import MCP_ODOO_SERVER_PATH

# Assuming mcp-odoo-server runs on port 3002 as defined in its server.js
ODOO_MCP_URL = "http://localhost:3002/odoo"

class OdooAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'Content-Type': 'application/json'})

    def _call_mcp(self, endpoint, method='GET', data=None, params=None):
        url = f"{ODOO_MCP_URL}/{endpoint}"
        
        log_audit("MCP_CALL_INITIATED", {
            "mcp": "mcp-odoo-server",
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
                    "mcp": "mcp-odoo-server",
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status_code,
                    "source_script": os.path.basename(__file__)
                })
                return result
            else:
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "mcp-odoo-server",
                    "endpoint": endpoint,
                    "method": method,
                    "status_code": response.status_code,
                    "error": result.get('error'),
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": result.get('error', 'Unknown error from MCP')}

        except requests.exceptions.ConnectionError as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-odoo-server",
                "endpoint": endpoint,
                "error": "ConnectionError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Could not connect to Odoo MCP server: {e}"}
        except requests.exceptions.Timeout as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-odoo-server",
                "endpoint": endpoint,
                "error": "TimeoutError",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Odoo MCP server timed out: {e}"}
        except requests.exceptions.RequestException as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-odoo-server",
                "endpoint": endpoint,
                "error": "RequestException",
                "details": str(e),
                "status_code": e.response.status_code if e.response else None,
                "response_text": e.response.text if e.response else None,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"Request to Odoo MCP server failed: {e}"}
        except Exception as e:
            log_audit("MCP_CALL_FAILED", {
                "mcp": "mcp-odoo-server",
                "endpoint": endpoint,
                "error": "UnhandledException",
                "details": str(e),
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": f"An unexpected error occurred: {e}"}

    def execute(self, action, payload=None):
        """
        Executes an Odoo action.

        :param action: The specific action to perform (e.g., "fetch_profit_loss", "create_invoice").
        :param payload: A dictionary of parameters for the action.
        :return: Structured JSON response from the Odoo MCP or an error message.
        """
        if payload is None:
            payload = {}

        log_audit("MCP_CALL_INITIATED", {
            "mcp": "odoo",
            "action": action,
            "payload_snippet": str(payload)[:100],
            "source_script": os.path.basename(__file__)
        })

        try:
            if action == "fetch_profit_loss":
                return self._fetch_profit_loss()
            elif action == "fetch_cash_flow":
                return self._fetch_cash_flow()
            elif action == "fetch_invoices":
                return self._fetch_invoices(domain=payload.get("domain"), fields=payload.get("fields"), limit=payload.get("limit"))
            elif action == "fetch_expenses":
                return self._fetch_expenses(domain=payload.get("domain"), fields=payload.get("fields"), limit=payload.get("limit"))
            elif action == "create_invoice":
                return self._create_invoice(invoice_data=payload.get("invoice_data"))
            else:
                error_message = f"Unknown action for OdooAPI: {action}"
                log_audit("MCP_CALL_FAILED", {
                    "mcp": "odoo",
                    "action": action,
                    "error": error_message,
                    "source_script": os.path.basename(__file__)
                })
                return {"success": False, "error": error_message}
        except Exception as e:
            error_message = f"Error executing action '{action}' in OdooAPI: {str(e)}"
            log_audit("MCP_CALL_FAILED", {
                "mcp": "odoo",
                "action": action,
                "error": error_message,
                "source_script": os.path.basename(__file__)
            })
            return {"success": False, "error": error_message}

    def _fetch_invoices(self, domain=None, fields=None, limit=None):
        params = {'domain': json.dumps(domain if domain is not None else []),
                  'fields': json.dumps(fields if fields is not None else []),
                  'limit': limit}
        return self._call_mcp('fetch-invoices', method='GET', params=params)

    def _fetch_expenses(self, domain=None, fields=None, limit=None):
        params = {'domain': json.dumps(domain if domain is not None else []),
                  'fields': json.dumps(fields if fields is not None else []),
                  'limit': limit}
        return self._call_mcp('fetch-expenses', method='GET', params=params)

    def _create_invoice(self, invoice_data):
        return self._call_mcp('create-invoice', method='POST', data=invoice_data)

    def _fetch_profit_loss(self):
        return self._call_mcp('fetch-profit-loss', method='GET')

    def _fetch_cash_flow(self):
        return self._call_mcp('fetch-cash-flow', method='GET')
