# Agent Skill: Analyze Business Leads
**ID:** BIZ-SKL-001 | **Category:** Sales | **Status:** Operational

## 1. Purpose
To process and qualify new business leads, initiating follow-up actions.

## 2. When to Use
- Triggered when a new lead file is detected in `Business/Vault/Inbox`.
- Can be invoked directly to analyze a specific lead record.

## 3. Logic
1.  **Ingest Lead Data:** Read information from the lead file (e.g., contact details, company size, potential interest).
2.  **Qualify Lead:** Assess the lead's potential using predefined criteria (e.g., budget, authority, need, timeline - BANT).
3.  **Categorize:** Assign a lead score (Hot, Warm, Cold).
4.  **Action:**
    *   **Hot Lead:** Create a "Schedule Sales Call" task in `Business/Vault/Needs_Action`.
    *   **Warm Lead:** Create a "Send Introductory Email" task in `Business/Vault/Needs_Action`.
    *   **Cold Lead:** Archive lead data, log for future re-engagement.
5.  **Log:** Record lead analysis and action in the audit log.

## 4. Output
- New tasks in `Business/Vault/Needs_Action` or audit log entries.
