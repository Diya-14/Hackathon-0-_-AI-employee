import os
import json
from datetime import datetime, timedelta
from audit_logger import log_audit
from config import AUDIT_PATH

def generate_weekly_log_summary():
    """
    Generates a weekly summary from the audit log, highlights key events,
    and stores it as a Markdown file in the Audit folder.
    """
    summary_start_time = time.monotonic()
    summary_domain = "System"

    log_audit("WEEKLY_LOG_SUMMARY_STARTED", {"status": "initiated"}, domain=summary_domain)

    AUDIT_LOG_FILE = os.path.join(AUDIT_PATH, "audit_log.jsonl")
    
    current_date = datetime.now()
    # Define the period for the weekly summary (e.g., last 7 days)
    end_date = current_date
    start_date = current_date - timedelta(days=7)

    summary_filename = f"Weekly_Log_Summary_{end_date.strftime('%Y-%m-%d')}.md"
    summary_filepath = os.path.join(AUDIT_PATH, summary_filename)

    logs_this_week = []
    if os.path.exists(AUDIT_LOG_FILE):
        with open(AUDIT_LOG_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    log_entry = json.loads(line)
                    log_timestamp = datetime.fromisoformat(log_entry["timestamp"])
                    if start_date <= log_timestamp <= end_date:
                        logs_this_week.append(log_entry)
                except json.JSONDecodeError as e:
                    log_audit("LOG_SUMMARY_ERROR", {
                        "error": f"Failed to parse log line: {line.strip()}",
                        "details": str(e)
                    }, domain=summary_domain)
                except Exception as e:
                    log_audit("LOG_SUMMARY_ERROR", {
                        "error": f"Error processing log entry: {line.strip()}",
                        "details": str(e)
                    }, domain=summary_domain)
    
    # --- Aggregate Data ---
    stats = {
        "total_events": len(logs_this_week),
        "event_types_count": {},
        "mcp_calls": {"total": 0, "success": 0, "failed_logical": 0, "failed_transient": 0, "critical": 0},
        "approvals": {"total": 0, "approved": 0, "rejected": 0, "pending_recovery": 0},
        "errors": {"total": 0, "breakdown": {}},
        "durations": {}, # e.g., {"MCP_CALL_SUCCESS": {"total": 0, "count": 0, "avg": 0}}
        "critical_failures": []
    }

    for entry in logs_this_week:
        event_type = entry.get("event_type")
        data = entry.get("data", {})
        domain = entry.get("domain", "N/A")

        stats["event_types_count"][event_type] = stats["event_types_count"].get(event_type, 0) + 1

        duration = data.get("duration")
        if duration is not None:
            if event_type not in stats["durations"]:
                stats["durations"][event_type] = {"total": 0, "count": 0}
            stats["durations"][event_type]["total"] += duration
            stats["durations"][event_type]["count"] += 1

        if event_type.startswith("MCP_CALL"):
            stats["mcp_calls"]["total"] += 1
            if event_type == "MCP_CALL_SUCCESS":
                stats["mcp_calls"]["success"] += 1
            elif event_type == "MCP_LOGICAL_ERROR":
                stats["mcp_calls"]["failed_logical"] += 1
            elif event_type == "MCP_TRANSIENT_FAILURE":
                stats["mcp_calls"]["failed_transient"] += 1
            elif event_type == "MCP_CRITICAL_FAILURE":
                stats["mcp_calls"]["critical"] += 1
                stats["critical_failures"].append(f"[{entry['timestamp']}] MCP: {data.get('mcp_name')}, Action: {data.get('action')}, Error: {data.get('final_error')}")
        
        elif event_type == "APPROVAL_ACTIONED":
            stats["approvals"]["total"] += 1
            if data.get("action") == "approved":
                stats["approvals"]["approved"] += 1
            elif data.get("action") == "rejected":
                stats["approvals"]["rejected"] += 1
        elif event_type == "RECOVERY_TASK_CREATED":
            stats["approvals"]["pending_recovery"] += 1
        
        # Aggregate errors not directly tied to MCP failures
        if "error" in data and not event_type.startswith("MCP_"):
            stats["errors"]["total"] += 1
            error_msg_snippet = str(data["error"])[:50] # Snippet of error message
            stats["errors"]["breakdown"][error_msg_snippet] = stats["errors"]["breakdown"].get(error_msg_snippet, 0) + 1
        elif event_type.endswith("_ERROR"): # Catch general error types
             stats["errors"]["total"] += 1
             error_msg_snippet = str(data.get("error", "Unknown Error"))[:50]
             stats["errors"]["breakdown"][error_msg_snippet] = stats["errors"]["breakdown"].get(error_msg_snippet, 0) + 1


    # Calculate averages for durations
    for event, data in stats["durations"].items():
        if data["count"] > 0:
            data["avg"] = data["total"] / data["count"]
        else:
            data["avg"] = 0

    # --- Generate Markdown Content ---
    summary_content = []
        summary_content.append(f"# Weekly System Log Summary - {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        summary_content.append("")
        summary_content.append("## Overall Statistics")
        summary_content.append(f"- **Total Logged Events:** {stats['total_events']}")
        summary_content.append("### Event Type Breakdown")
        for event_type, count in stats["event_types_count"].items():
            summary_content.append(f"  - `{event_type}`: {count} times")
        summary_content.append("")
    
        summary_content.append("## MCP Performance")
        summary_content.append(f"- **Total MCP Calls:** {stats['mcp_calls']['total']}")
        summary_content.append(f"  - Successful: {stats['mcp_calls']['success']}")
        summary_content.append(f"  - Failed (Logical Error from MCP): {stats['mcp_calls']['failed_logical']}")
        summary_content.append(f"  - Failed (Transient, Retried): {stats['mcp_calls']['failed_transient']}")
        summary_content.append(f"  - **Critical Failures (after retries):** {stats['mcp_calls']['critical']}")
        if stats["critical_failures"]:
            summary_content.append("### Critical Failure Details:")
            for failure in stats["critical_failures"]:
                summary_content.append(f"  - {failure}")
        summary_content.append("")
    
        summary_content.append("## Approval System Activity")
        summary_content.append(f"- **Total Approval Actions:** {stats['approvals']['total']}")
        summary_content.append(f"  - Approved: {stats['approvals']['approved']}")
        summary_content.append(f"  - Rejected: {stats['approvals']['rejected']}")
        summary_content.append(f"- **Pending Recovery Tasks Created:** {stats['approvals']['pending_recovery']}")
        summary_content.append("")
    
        summary_content.append("## Error Breakdown (Excluding Transient/Critical MCP Failures)")
        if stats["errors"]["total"] > 0:
            summary_content.append(f"- **Total Other Errors:** {stats['errors']['total']}")
            for error_snippet, count in stats["errors"]["breakdown"].items():
                summary_content.append(f"  - `{error_snippet}...`: {count} times")
        else:
            summary_content.append("*(No other significant errors recorded this week.)*")
        summary_content.append("")
    
        summary_content.append("## Action Durations (Average)")
        if stats["durations"]:
            for event_type, data in stats["durations"].items():
                summary_content.append(f"- `{event_type}`: {data['avg']:.2f} seconds (over {data['count']} events)")
        else:
            summary_content.append("*(No duration data recorded.)*")
        summary_content.append("")

    # Write the summary to file
    try:
        with open(summary_filepath, "w", encoding="utf-8") as f:
            f.writelines(summary_content)
        log_audit("WEEKLY_LOG_SUMMARY_COMPLETED", {
            "status": "success",
            "filepath": summary_filepath,
            "duration": time.monotonic() - summary_start_time
        }, domain=summary_domain)
        print(f"Successfully generated Weekly Log Summary: {summary_filepath}")
        return {"success": True, "filepath": summary_filepath}
    except Exception as e:
        log_audit("WEEKLY_LOG_SUMMARY_COMPLETED", {
            "status": "failed",
            "filepath": summary_filepath,
            "error": str(e),
            "duration": time.monotonic() - summary_start_time
        }, domain=summary_domain)
        print(f"Error generating Weekly Log Summary: {str(e)}")
        return {"success": False, "error": str(e)}

if __name__ == "__main__":
    generate_weekly_log_summary()
