"""Central MCP Manager to route actions to the correct API modules."""
import os
from audit_logger import log_audit
from odoo_api import OdooAPI
from meta_api import MetaAPI
from twitter_api import TwitterAPI
from email_api import EmailAPI

class MCPManager:
    def __init__(self):
        self.odoo = OdooAPI()
        self.meta = MetaAPI()
        self.twitter = TwitterAPI()
        self.email = EmailAPI()

    def execute_action(self, mcp_name, action, payload=None, domain="System"):
        """
        Routes an execution request to the appropriate MCP API class.

        :param mcp_name: The name of the MCP (e.g., "odoo", "meta", "twitter", "email").
        :param action: The specific action to perform.
        :param payload: Parameters for the action.
        :param domain: The domain ("Business" or "Personal") for auditing.
        :return: Result from the API call.
        """
        log_audit("MCP_MANAGER_ROUTING", {"mcp": mcp_name, "action": action}, domain=domain)
        
        try:
            if mcp_name == "odoo":
                return self.odoo.execute(action, payload)
            elif mcp_name == "meta":
                return self.meta.execute(action, payload)
            elif mcp_name == "twitter":
                return self.twitter.execute(action, payload)
            elif mcp_name == "email":
                return self.email.execute(action, payload)
            else:
                return {"success": False, "error": f"Unknown MCP name: {mcp_name}"}
        except Exception as e:
            log_audit("MCP_MANAGER_ERROR", {"mcp": mcp_name, "error": str(e)}, domain=domain)
            return {"success": False, "error": str(e)}
