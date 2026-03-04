# Recovery System Documentation

## Overview
This document outlines the error recovery and graceful degradation mechanisms implemented in the system, specifically focusing on failures encountered when interacting with Multi-Channel Protocol (MCP) servers. The goal is to ensure system resilience and autonomy by preventing single points of failure from crashing the entire operation and by providing mechanisms for human intervention when necessary.

## Core Principles
-   **Resilience:** The system should be able to withstand transient failures in MCP communication.
-   **Degradation:** In the event of persistent MCP failures, the system should continue to operate, albeit with reduced functionality related to the failed MCP.
-   **Visibility:** Critical failures requiring human intervention should be clearly flagged and documented.
-   **Prevention of Crash Loops:** Mechanisms are in place to prevent indefinite retry attempts that could consume resources or exacerbate issues.

## Error Recovery Mechanism (MCPManager)

All interactions with external MCP servers are routed through the `MCPManager` class. This class incorporates a robust error recovery mechanism:

### 1. Transient Failure Detection
-   Any `Exception` raised during the `client.execute(action, payload)` call within `MCPManager.execute_action` is considered a transient failure (e.g., network issues, MCP server temporary unavailability).
-   Failures where the MCP explicitly returns `{"success": False}` are treated as *logical errors* by the MCP itself and are not subject to the retry mechanism, as retrying a logical error is unlikely to resolve it.

### 2. Exponential Backoff and Retries
-   When a transient failure occurs, the `MCPManager` attempts to retry the action.
-   **`MAX_RETRIES`**: The maximum number of retry attempts is currently set to `3`.
-   **`INITIAL_BACKOFF_DELAY`**: The initial delay before the first retry is `1` second.
-   **Exponential Backoff**: After each failed retry, the delay before the next attempt is doubled. This reduces the load on a potentially struggling MCP server and provides increasing time for transient issues to resolve.

### 3. Critical Failure and Recovery Task Creation
-   If an MCP action fails after exhausting all `MAX_RETRIES`, it is classified as a *critical failure*.
-   **Recovery Task Generation**: A Markdown file is automatically generated in the `APPROVALS_PATH` (configured in `config.py`). This file serves as a recovery task for human review.
-   **Task Content**: The recovery task details:
    -   The failed MCP name and action.
    -   The payload that was attempted.
    -   The final error message.
    -   Recommended human actions to investigate and resolve the issue.
    -   The task is initially set to "**Status:** PENDING", making it visible to the approval system (`approve_task.py`).
-   **Logging**: The creation of this recovery task is logged using `audit_logger`.

### 4. Degraded Mode Operation
-   Even after a critical failure and the creation of a recovery task, the `MCPManager.execute_action` method returns a structured error response (`{"success": False, "error": "..."}`).
-   This allows the calling components (e.g., `weekly_ceo_briefing.py`) to handle the failure gracefully. They can choose to:
    -   Proceed with available data (degraded mode).
    -   Log the missing data.
    -   Present a partial report.
-   This prevents a single MCP failure from halting the entire system's operation.

## Example Recovery Task Workflow
1.  An MCP server (e.g., Odoo) becomes temporarily unavailable.
2.  `MCPManager` attempts to call an Odoo action (e.g., `fetch_profit_loss`).
3.  The initial call fails due to a connection error.
4.  `MCPManager` retries the call with increasing delays (1s, 2s, 4s).
5.  After 3 retries, the call still fails.
6.  `MCPManager` logs a `MCP_CRITICAL_FAILURE` and calls `_create_recovery_task`.
7.  A Markdown file, e.g., `Approve_Recovery_odoo_fetch_profit_loss_YYYYMMDDHHMMSS.md`, is created in the `APPROVALS_PATH` with "Status: PENDING".
8.  The `approve_task.py` script (or a human monitoring the `APPROVALS_PATH`) identifies this pending task.
9.  A human investigates the Odoo server issue.
10. Once the Odoo server is restored, the human can mark the recovery task as APPROVED, indicating the issue is resolved and the system can proceed.

## Future Enhancements
-   **Alerting Integration:** Integrate with an alerting system (e.g., email, Slack) upon critical failure and recovery task creation.
-   **Automated Retesting:** After a recovery task is approved and the underlying issue is resolved, the system could automatically re-attempt the failed action.
-   **Dynamic Thresholds:** Allow for dynamic adjustment of `MAX_RETRIES` and `INITIAL_BACKOFF_DELAY` based on historical performance or MCP criticality.
