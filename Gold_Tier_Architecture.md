# Gold Tier AI Employee Architecture

## 1. Overview
The Gold Tier AI Employee is a fully autonomous, cross-domain agent capable of managing business operations (accounting, social media, marketing) and personal tasks with a self-correcting reasoning loop.

## 2. Core Components

### 2.1 The "Ralph Wiggum" Reasoning Loop
Implemented in `planner.py` and `llm_api.py`, this loop follows a **Think -> Act -> Verify** pattern:
- **Think:** The LLM analyzes the current task, plan progress, and available **Agent Skills**.
- **Act:** The LLM decides on a specific MCP tool and action (e.g., Odoo, Meta, Twitter).
- **Verify:** The system executes the action and passes the result back to the LLM for verification or planning the next step.
- **Escalation:** If a task is stuck for more than 3 cycles, it is escalated for human review.

### 2.2 Agent Skills (Instruction Manuals)
All AI functionality is driven by **Agent Skills**—markdown files stored in `Business/Vault/Skills` and `Personal/Vault/Skills`.
- `generate_plan.md`: Logic for breaking down tasks.
- `manage_odoo_accounting.md`: Logic for financial data fetching.
- `post_to_linkedin.md`: Logic for social media engagement.
- These skills are dynamically loaded into the LLM's context, ensuring the agent follows pre-defined business logic.

### 2.3 Cross-Domain Integration
The agent monitors for "Cross-Domain Triggers":
- **Business -> Personal:** A revenue drop in Odoo can trigger a "Review Personal Spending" task.
- **Personal -> Business:** A calendar overload can trigger a "Reschedule Sales Calls" task.

### 2.4 MCP (Model Context Protocol) Servers
The agent uses specialized MCP servers to interact with external APIs:
- `mcp-odoo-server`: Accounting and Invoicing (JSON-RPC Odoo 19+).
- `mcp-meta-server`: Facebook/Instagram posting and performance summaries.
- `mcp-twitter-server`: Twitter/X posting and engagement metrics.
- `mcp-email-server`: GMail/Outlook integration.

### 2.5 Audit & Accountability
- **Comprehensive Audit Log:** Every action, LLM thought, and process start/stop is logged in `Audit/audit_log.jsonl`.
- **CEO Briefing:** A weekly script aggregates data from all MCPs to generate a high-level briefing with recommendations and bottleneck analysis.

## 3. Error Recovery & Graceful Degradation
- **Supervisor:** A robust process manager (`supervisor.py`) monitors all background services and restarts them if they fail.
- **Recovery Tasks:** When an action fails, the system creates a "Recovery Task" in `Needs_Action` for human intervention.

## 4. Lessons Learned
1.  **Modularity is Key:** Using MCP servers allows the agent to swap integrations without changing core logic.
2.  **Skill-Based Context:** Providing logic in markdown files (Agent Skills) is more flexible than hardcoding prompts, as it allows non-technical users to "train" the agent by editing markdown.
3.  **Cross-Domain Awareness:** True autonomy requires the agent to understand how personal constraints affect business outcomes.
