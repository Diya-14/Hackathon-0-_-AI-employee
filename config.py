import os

# --- Core Paths ---
# Get the absolute path of the project's root directory
ROOT_PATH = os.path.dirname(os.path.abspath(__file__))

AUDIT_PATH = os.path.join(ROOT_PATH, "Audit")
RECOVERY_PATH = os.path.join(ROOT_PATH, "Recovery")
INTEGRATIONS_PATH = os.path.join(ROOT_PATH, "Integrations")
APPROVALS_PATH = os.path.join(ROOT_PATH, "Approvals") # Added APPROVALS_PATH

# --- Domain-Specific Paths ---
# A helper function to build the path structure for any given domain
def get_domain_paths(domain_name):
    """Builds a dictionary of paths for a specific domain (e.g., 'Business', 'Personal')."""
    domain_root = os.path.join(ROOT_PATH, domain_name)
    vault_path = os.path.join(domain_root, "Vault")
    return {
        "root": domain_root,
        "vault": vault_path,
        "inbox": os.path.join(vault_path, "Inbox"),
        "needs_action": os.path.join(vault_path, "Needs_Action"),
        "plans": os.path.join(vault_path, "Plans"),
        "done": os.path.join(vault_path, "Done"),
        "logs": os.path.join(vault_path, "Logs"),
        "skills": os.path.join(vault_path, "Skills"),
    }

# Define the paths for each domain the agent will manage
BUSINESS_PATHS = get_domain_paths("Business")
PERSONAL_PATHS = get_domain_paths("Personal")

# List of all domains for the planner to iterate over
ALL_DOMAINS = [BUSINESS_PATHS, PERSONAL_PATHS]


# --- MCP Paths ---
MCP_EMAIL_SERVER_PATH = os.path.join(INTEGRATIONS_PATH, "mcp-email-server")
MCP_CALENDAR_SERVER_PATH = os.path.join(INTEGRATIONS_PATH, "mcp-calendar-server")
MCP_ODOO_SERVER_PATH = os.path.join(INTEGRATIONS_PATH, "mcp-odoo-server")
MCP_META_SERVER_PATH = os.path.join(INTEGRATIONS_PATH, "mcp-meta-server")
MCP_TWITTER_SERVER_PATH = os.path.join(INTEGRATIONS_PATH, "mcp-twitter-server")


# --- LLM (Gemini) Configuration ---
# It's best practice to load secrets from environment variables
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyAgIdpmUkcXBEu7T7DpiwqmsGvJB7tBOPA")
GEMINI_MODEL = "gemini-2.0-flash"


# --- Ensure Core Directories Exist ---
for path in [AUDIT_PATH, RECOVERY_PATH, INTEGRATIONS_PATH, BUSINESS_PATHS["root"], PERSONAL_PATHS["root"]]:
    if not os.path.exists(path):
        os.makedirs(path)
