# Agent Skill: Generate Tweet (Twitter/X)
**ID:** BIZ-SKL-006 | **Category:** Marketing | **Status:** Operational

## 1. Purpose
To create and publish short text messages (tweets) to a connected Twitter (X) account.

## 2. When to Use
- Triggered by tasks requiring social media updates.
- Can be invoked manually for ad-hoc tweeting.
- Always precedes an approval step for sensitive content.

## 3. Logic
This skill utilizes the `mcp-twitter-server` to perform the following actions:

1.  **Draft Content:** Prepare the text message for the tweet.
2.  **Request Approval:** Submit the content to the human-in-the-loop approval workflow.
3.  **Post Tweet:** Publish the approved content to the specified Twitter account.

All interactions are logged to the central audit system.

## 4. Input Parameters (Examples)
- **text:** "Excited to share our latest blog post! #AI #Innovation"

## 5. Output
- Confirmation of successful tweeting or error details.
- Audit log entries for all Twitter interactions.
