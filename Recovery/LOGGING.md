# Comprehensive Logging System Documentation

## Overview
This document details the comprehensive audit logging system implemented to track all significant actions, outcomes, and errors within the AI Employee system. The goal is to provide full traceability of operations, facilitate debugging, and offer insights into system performance and behavior.

## Core Principles
-   **Traceability:** Every major action and its outcome is logged.
-   **Structure:** Logs are stored in a machine-readable JSON Lines format.
-   **Granularity:** Logs capture detailed information, including timestamps, domains, action types, outcomes, durations, and error specifics.
-   **Summarization:** Weekly summaries provide high-level insights into system activity and health.

## Audit Log File (`audit_log.jsonl`)

### Location
The central audit log file is located at `AUDIT_PATH/audit_log.jsonl`, where `AUDIT_PATH` is configured in `config.py`.

### Format
The log file uses [JSON Lines (JSONL) format](https://jsonlines.org/), where each line is a self-contained JSON object. This allows for easy appending of new entries and stream processing.

### Structure of a Log Entry
Each JSON object in `audit_log.jsonl` follows this general structure:

```json
{
    "timestamp": "YYYY-MM-DDTHH:MM:SS.ffffff",
    "event_type": "STRING_IDENTIFIER_FOR_EVENT",
    "domain": "System/Business/Personal",
    "data": {
        // Event-specific details
        "key1": "value1",
        "key2": "value2",
        "duration": 1.23, // Optional: duration in seconds
        "error": "Error message", // Optional: error details
        // ... other relevant details
    }
}
```

-   **`timestamp`**: UTC timestamp when the event occurred (ISO 8601 format).
-   **`event_type`**: A unique string identifier for the type of event (e.g., `MCP_CALL_SUCCESS`, `TASK_CREATED`, `CEO_BRIEFING_GENERATION_STARTED`).
-   **`domain`**: The operational context of the event, typically `System`, `Business`, or `Personal`.
-   **`data`**: A dictionary containing all specific details pertinent to the event. This includes:
    -   `duration`: The time taken for the action to complete (in seconds), where applicable.
    -   `error`: Detailed error message or exception string, if the event was an error.
    -   Other context-specific fields relevant to the `event_type`.

## Logged Actions and Event Types

The system logs a variety of actions across different components:

### 1. Skill Executions (Implicitly via higher-level calls)
-   Events related to the initiation and completion of skills would be logged by the orchestrator calling `MCPManager` or other modules.
    -   `event_type: SKILL_EXECUTION_STARTED`
    -   `event_type: SKILL_EXECUTION_COMPLETED`
    -   `event_type: SKILL_EXECUTION_FAILED`

### 2. MCP Calls (`mcp_manager.py`)
-   Detailed logging for all interactions with external MCP servers.
    -   `event_type: MCP_CALL_INITIATED`: When a request is sent to an MCP.
    -   `event_type: MCP_CALL_SUCCESS`: When an MCP call returns successfully.
    -   `event_type: MCP_LOGICAL_ERROR`: When an MCP returns a `success: False` response (MCP itself reported an error).
    -   `event_type: MCP_TRANSIENT_FAILURE`: When a transient error occurs during an MCP call, triggering a retry.
    -   `event_type: MCP_CRITICAL_FAILURE`: When an MCP call fails after all retries are exhausted.
    -   `event_type: MCP_MANAGER_ERROR`: For errors within the `MCPManager` itself (e.g., unknown MCP name).
    -   `event_type: RECOVERY_TASK_CREATED`: When a critical MCP failure leads to the creation of a human approval task.
    -   `event_type: RECOVERY_TASK_CREATION_FAILED`: If the recovery task itself fails to be created.

### 3. Approvals (`approve_task.py`)
-   Logging for actions taken within the approval system.
    -   `event_type: APPROVAL_LIST_ERROR`: Error when listing pending approvals.
    -   `event_type: APPROVAL_LISTED`: Successfully listed pending approvals.
    -   `event_type: APPROVAL_ACTIONED`: When a task is approved or rejected.
    -   `event_type: APPROVAL_ACTION_ERROR`: Error during the approval/rejection process.
    -   `event_type: ERROR`: Generic errors within the `approve_task.py` script.

### 4. CEO Briefing Generation (`weekly_ceo_briefing.py`)
-   Events related to the generation of the weekly CEO briefing.
    -   `event_type: CEO_BRIEFING_GENERATION_STARTED`: When the briefing generation process begins.
    -   `event_type: CEO_BRIEFING_GENERATION_COMPLETED`: When the briefing is successfully generated or fails.
    -   `event_type: CEO_BRIEFING_DATA_ERROR`: Errors encountered while fetching data for the briefing.

### 5. Log Summary Generation (`weekly_log_summary.py`)
-   Events related to the generation of the weekly log summary itself.
    -   `event_type: WEEKLY_LOG_SUMMARY_STARTED`: When the summary generation begins.
    -   `event_type: WEEKLY_LOG_SUMMARY_COMPLETED`: When the summary is successfully generated or fails.
    -   `event_type: LOG_SUMMARY_ERROR`: Errors encountered during log parsing or summary aggregation.

## Weekly Log Summary

### Purpose
The `weekly_log_summary.py` script processes the `audit_log.jsonl` file to generate a human-readable Markdown summary. This provides an executive-level overview of system activity, performance, and any critical issues that occurred during the week.

### Content
The summary includes:
-   Overall event counts and breakdown by type.
-   Detailed MCP performance statistics (total calls, successful, logical failures, transient failures, critical failures).
-   Approval system activity (total actions, approved, rejected, pending recovery tasks).
-   Breakdown of other errors.
-   Average durations for key actions.

### Location
The weekly log summary Markdown file is stored in the `AUDIT_PATH` with a filename like `Weekly_Log_Summary_YYYY-MM-DD.md`.

## Maintaining Professionalism and Traceability
-   **Structured Data:** The JSONL format ensures that all log entries are machine-readable and consistently structured, allowing for easy parsing and analysis by automated tools.
-   **Clear Event Types:** Specific `event_type` identifiers make it easy to filter and understand different categories of actions.
-   **Detailed `data` Payloads:** Comprehensive details within the `data` field provide context for each event, crucial for debugging and post-mortem analysis.
-   **Timestamping:** All entries are precisely timestamped for chronological tracing of events.
-   **Domain Categorization:** The `domain` field helps to differentiate events originating from different operational areas (e.g., Business vs. Personal tasks).

This logging system is designed to provide a transparent and robust record of all system operations, supporting the autonomous and resilient nature of the AI Employee.
