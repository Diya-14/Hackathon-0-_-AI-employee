# Agent Skill: Summarize Meta Activity (Facebook/Instagram)
**ID:** BIZ-SKL-005 | **Category:** Analytics | **Status:** Operational

## 1. Purpose
To fetch recent posts and generate a summary of engagement metrics from connected Meta (Facebook/Instagram) accounts.

## 2. When to Use
- Triggered by tasks requiring social media performance analysis (e.g., weekly social media report).
- Can be invoked manually for ad-hoc performance checks.

## 3. Logic
This skill utilizes the `mcp-meta-server` to perform the following actions:

1.  **Fetch Recent Posts:** Retrieve a specified number of recent posts from the connected Facebook Page.
2.  **Generate Performance Summary:** Fetch high-level page insights metrics (e.g., page post engagements, unique impressions) for a given period.
3.  **Consolidate Data:** Combine the retrieved data into a concise summary.

All interactions are logged to the central audit system.

## 4. Input Parameters (Examples)
- **fetch_recent_posts:** `{"limit": 10}` (optional)

## 5. Output
- JSON data containing recent posts and a performance summary.
- Audit log entries for all Meta interactions.
