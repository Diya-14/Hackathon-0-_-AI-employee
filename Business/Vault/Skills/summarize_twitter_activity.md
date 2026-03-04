# Agent Skill: Summarize Twitter Activity (Twitter/X)
**ID:** BIZ-SKL-007 | **Category:** Analytics | **Status:** Operational

## 1. Purpose
To fetch recent tweets and generate a summary of engagement metrics from a connected Twitter (X) account.

## 2. When to Use
- Triggered by tasks requiring social media performance analysis (e.g., weekly Twitter report).
- Can be invoked manually for ad-hoc performance checks.

## 3. Logic
This skill utilizes the `mcp-twitter-server` to perform the following actions:

1.  **Fetch Recent Tweets:** Retrieve a specified number of recent tweets from a given user's timeline.
2.  **Generate Engagement Summary:** Calculate key metrics like total likes, retweets, replies, and average engagement per tweet.
3.  **Consolidate Data:** Combine the retrieved data into a concise summary.

All interactions are logged to the central audit system.

## 4. Input Parameters (Examples)
- **user_id:** `"YOUR_TWITTER_USER_ID"`
- **limit:** `{"limit": 10}` (number of recent tweets to analyze)

## 5. Output
- JSON data containing recent tweets and an engagement summary.
- Audit log entries for all Twitter interactions.
