# Agent Skill: Process Personal Email
**ID:** PER-SKL-002 | **Category:** Communication | **Status:** Operational

## 1. Purpose
To process incoming personal emails, categorize them, and suggest appropriate actions.

## 2. When to Use
- Triggered when a new email file is detected in `Personal/Vault/Inbox`.
- Can be invoked manually for ad-hoc email processing.

## 3. Logic
1.  **Ingest Email:** Read email content, sender, subject, and attachments.
2.  **Categorize:** Classify email (e.g., Bill, Newsletter, Personal Correspondence, Spam).
3.  **Extract Key Information:** Pull out dates, amounts, names, or action items.
4.  **Action:**
    *   **Bill:** Create a "Pay Bill" task in `Personal/Vault/Needs_Action`.
    *   **Important Personal Mail:** Create a "Respond to [Sender]" task in `Personal/Vault/Needs_Action`.
    *   **Newsletter:** Archive or summarize.
    *   **Spam:** Move to junk.
5.  **Log:** Record email processing and actions in the audit log.

## 4. Output
- New tasks in `Personal/Vault/Needs_Action` or audit log entries.
