# Agent Skill: Track Business Revenue
**ID:** BIZ-SKL-002 | **Category:** Finance | **Status:** Operational

## 1. Purpose
To monitor revenue figures and report significant changes or trends.

## 2. When to Use
- Scheduled to run periodically (e.g., daily, weekly).
- Triggered by a new revenue report file in `Business/Vault/Inbox`.
- Can be invoked manually for ad-hoc revenue checks.

## 3. Logic
1.  **Ingest Revenue Data:** Read latest revenue figures from provided source or integrate with a simulated data source.
2.  **Compare:** Compare current revenue with historical data (e.g., previous day, week, month) and targets.
3.  **Detect Anomalies:** Identify significant drops or spikes in revenue.
4.  **Report/Action:**
    *   **Significant Drop (e.g., >10%):**
        *   Log a critical alert in the audit log.
        *   **Cross-Domain Trigger:** Create a task in `Personal/Vault/Needs_Action` to "Review Spending Habits". (This is a simplified cross-domain example).
        *   Create a "Investigate Revenue Decline" task in `Business/Vault/Needs_Action`.
    *   **Significant Increase:** Log positive trend in audit log.
5.  **Log:** Record revenue analysis and findings in the audit log.

## 4. Output
- Alerts, tasks, and audit log entries.
