import os
from datetime import datetime
from audit_logger import log_audit
from config import BUSINESS_PATHS
from mcp_manager import MCPManager # Import the central MCP Manager

# --- Configuration ---
DEFAULT_TWITTER_USER_ID = "YOUR_TWITTER_USER_ID" 

def generate_weekly_twitter_report(twitter_user_id=DEFAULT_TWITTER_USER_ID):
    """
    Generates a weekly Twitter (X) performance report by fetching data from Twitter
    using the MCPManager and creating a markdown report in Business/Vault/Reports.
    """
    if twitter_user_id == "YOUR_TWITTER_USER_ID":
        print("WARNING: Default Twitter User ID used. Please update the script or provide a valid user_id.")
        log_audit("TWITTER_REPORT_SKIPPED", {"reason": "Default Twitter User ID used"})
        return

    mcp_manager = MCPManager() # Instantiate the manager
    report_data = {}
    audit_results = []
    
    log_audit("TWITTER_REPORT_INITIATED", {"period": "weekly", "user_id": twitter_user_id, "source_script": os.path.basename(__file__)})

    print(f"--- Generating Weekly Twitter Report for User ID: {twitter_user_id} ---")

    # Fetch Engagement Summary
    engagement_summary_payload = {"user_id": twitter_user_id, "limit": 20} # Analyze last 20 tweets
    engagement_summary = mcp_manager.execute_action("twitter", "generate_engagement_summary", engagement_summary_payload)
    if engagement_summary.get("success"):
        report_data["engagement_summary"] = engagement_summary["summary"]
        audit_results.append("Engagement Summary: SUCCESS")
    else:
        report_data["engagement_summary"] = {"error": engagement_summary.get("error", "Failed to fetch engagement summary")}
        audit_results.append(f"Engagement Summary: FAILED ({engagement_summary.get('error')})")
        log_audit("TWITTER_REPORT_ERROR", {"report": "Engagement Summary", "error": engagement_summary.get("error")})

    # Fetch Recent Tweets (just for display in report)
    recent_tweets_payload = {"user_id": twitter_user_id, "limit": 5}
    recent_tweets = mcp_manager.execute_action("twitter", "fetch_recent_tweets", recent_tweets_payload)
    if recent_tweets.get("success"):
        report_data["recent_tweets"] = recent_tweets["tweets"]
        audit_results.append("Recent Tweets: SUCCESS")
    else:
        report_data["recent_tweets"] = {"error": recent_tweets.get("error", "Failed to fetch recent tweets")}
        audit_results.append(f"Recent Tweets: FAILED ({recent_tweets.get('error')})")
        log_audit("TWITTER_REPORT_ERROR", {"report": "Recent Tweets", "error": recent_tweets.get("error")})
    
    # Generate Markdown Report
    report_dir = os.path.join(BUSINESS_PATHS["vault"], "Reports")
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)

    report_filename = f"Weekly_Twitter_Engagement_Report_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.md"
    report_path = os.path.join(report_dir, report_filename)

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# Weekly Twitter (X) Engagement Report - {datetime.now().strftime('%Y-%m-%d')}\n\n")
        f.write("## Executive Summary\n")
        f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"User ID: {twitter_user_id}\n")
        f.write(f"Audit Status: {'SUCCESS' if all('SUCCESS' in r for r in audit_results) else 'WITH ISSUES'}\n")
        f.write("\n---\n\n")

        if "engagement_summary" in report_data and not report_data["engagement_summary"].get("error"):
            summary = report_data["engagement_summary"]
            f.write("## Engagement Metrics\n")
            f.write(f"- **Tweets Analyzed:** {summary.get('analyzed_tweets_count', 0)}\n")
            f.write(f"- **Total Likes:** {summary.get('total_likes', 0)}\n")
            f.write(f"- **Total Retweets:** {summary.get('total_retweets', 0)}\n")
            f.write(f"- **Total Replies:** {summary.get('total_replies', 0)}\n")
            f.write(f"- **Average Likes/Tweet:** {summary.get('average_likes_per_tweet', 0)}\n")
            f.write(f"- **Average Retweets/Tweet:** {summary.get('average_retweets_per_tweet', 0)}\n")
            f.write(f"*(Disclaimer: {summary.get('disclaimer')})*\n\n")
        else:
            f.write(f"## Engagement Metrics\n- Error: {report_data['engagement_summary'].get('error', 'N/A')}\n\n")

        if "recent_tweets" in report_data and not report_data["recent_tweets"].get("error"):
            f.write(f"## Recent Tweets ({len(report_data['recent_tweets'])} found)\n")
            if report_data['recent_tweets']:
                f.write("| Tweet ID | Text (Snippet) | Created At | Likes | Retweets | Replies |\n")
                f.write("|---|---|---|---|---|---|\n")
                for tweet in report_data['recent_tweets']:
                    text_snippet = tweet.get('text', 'N/A')[:50].replace('\n', ' ') + '...' if tweet.get('text') else 'N/A'
                    metrics = tweet.get('public_metrics', {})
                    f.write(f"| {tweet.get('id', 'N/A')} | {text_snippet} | {tweet.get('created_at', 'N/A')} | {metrics.get('like_count', 0)} | {metrics.get('retweet_count', 0)} | {metrics.get('reply_count', 0)} |\n")
            else:
                f.write("- No recent tweets found.\n")
            f.write("\n")
        else:
            f.write(f"## Recent Tweets\n- Error: {report_data['recent_tweets'].get('error', 'N/A')}\n\n")

        f.write("---\n")
        f.write("*(Note: Actual data requires valid Twitter API credentials and permissions.)*")
    
    print(f"Weekly Twitter engagement report generated: {report_path}")
    log_audit("TWITTER_REPORT_COMPLETED", {"report_path": report_path, "status": "success"})


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate weekly Twitter engagement report.")
    parser.add_argument("--user_id", type=str, default=DEFAULT_TWITTER_USER_ID,
                        help="The Twitter User ID to generate the report for.")
    args = parser.parse_args()
    generate_weekly_twitter_report(twitter_user_id=args.user_id)
