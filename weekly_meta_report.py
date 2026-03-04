import os
from datetime import datetime
from audit_logger import log_audit
from config import BUSINESS_PATHS
from mcp_manager import MCPManager # Import the central MCP Manager

def generate_weekly_meta_report():
    """
    Generates a weekly social media performance report by fetching data from Meta (Facebook/Instagram)
    using the MCPManager and creating a markdown report in Business/Vault/Reports.
    """
    mcp_manager = MCPManager() # Instantiate the manager
    report_data = {}
    audit_results = []
    
    log_audit("META_REPORT_INITIATED", {"period": "weekly", "source_script": os.path.basename(__file__)})

    print("--- Generating Weekly Meta Report ---")

    # Fetch Performance Summary
    perf_summary = mcp_manager.execute_action("meta", "generate_performance_summary")
    if perf_summary.get("success"):
        report_data["performance_summary"] = perf_summary["summary"]
        audit_results.append("Performance Summary: SUCCESS")
    else:
        report_data["performance_summary"] = {"error": perf_summary.get("error", "Failed to fetch performance summary")}
        audit_results.append(f"Performance Summary: FAILED ({perf_summary.get('error')})")
        log_audit("META_REPORT_ERROR", {"report": "Performance Summary", "error": perf_summary.get("error")})

    # Fetch Recent Posts
    recent_posts_payload = {"limit": 10}
    recent_posts = mcp_manager.execute_action("meta", "fetch_recent_posts", recent_posts_payload)
    if recent_posts.get("success"):
        report_data["recent_posts"] = recent_posts["posts"]
        audit_results.append("Recent Posts: SUCCESS")
    else:
        report_data["recent_posts"] = {"error": recent_posts.get("error", "Failed to fetch recent posts")}
        audit_results.append(f"Recent Posts: FAILED ({recent_posts.get('error')})")
        log_audit("META_REPORT_ERROR", {"report": "Recent Posts", "error": recent_posts.get("error")})
    
    # Generate Markdown Report
    report_dir = os.path.join(BUSINESS_PATHS["vault"], "Reports")
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)

    report_filename = f"Weekly_Meta_Performance_Report_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.md"
    report_path = os.path.join(report_dir, report_filename)

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# Weekly Meta Performance Report - {datetime.now().strftime('%Y-%m-%d')}\n\n")
        f.write("## Executive Summary\n")
        f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Audit Status: {'SUCCESS' if all('SUCCESS' in r for r in audit_results) else 'WITH ISSUES'}\n")
        f.write("\n---\n\n")

        if "performance_summary" in report_data and not report_data["performance_summary"].get("error"):
            f.write("## Page Performance Summary\n")
            summary_data = report_data["performance_summary"]
            for entry in summary_data:
                f.write(f"- **Metric:** {entry.get('name')}\n")
                f.write(f"  - **Description:** {entry.get('description')}\n")
                f.write(f"  - **Period:** {entry.get('period')}\n")
                if entry.get('values'):
                    for value_entry in entry['values']:
                        f.write(f"    - **Value ({value_entry.get('end_time')}):** {value_entry.get('value')}\n")
            f.write("\n")
        else:
            f.write(f"## Page Performance Summary\n- Error: {report_data['performance_summary'].get('error', 'N/A')}\n\n")

        if "recent_posts" in report_data and not report_data["recent_posts"].get("error"):
            f.write(f"## Recent Posts ({len(report_data['recent_posts'])} found)\n")
            if report_data['recent_posts']:
                f.write("| Post ID | Message (Snippet) | Created Time | Likes | Comments |\n")
                f.write("|---|---|---|---|---|\n")
                for post in report_data['recent_posts']:
                    message_snippet = post.get('message', 'N/A')[:50].replace('\n', ' ') + '...' if post.get('message') else 'N/A'
                    likes = post.get('likes', {}).get('summary', {}).get('total_count', 0)
                    comments = post.get('comments', {}).get('summary', {}).get('total_count', 0)
                    f.write(f"| {post.get('id')} | {message_snippet} | {post.get('created_time')} | {likes} | {comments} |\n")
            else:
                f.write("- No recent posts found.\n")
            f.write("\n")
        else:
            f.write(f"## Recent Posts\n- Error: {report_data['recent_posts'].get('error', 'N/A')}\n\n")

        f.write("---\n")
        f.write("*(Note: Actual data requires valid Meta API credentials and permissions.)*")
    
    print(f"Weekly Meta performance report generated: {report_path}")
    log_audit("META_REPORT_COMPLETED", {"report_path": report_path, "status": "success"})


if __name__ == "__main__":
    generate_weekly_meta_report()
