# Agent Skill: Manage Personal Calendar
**ID:** PER-SKL-001 | **Category:** Scheduling | **Status:** Operational

## 1. Purpose
To manage personal calendar events, identify conflicts, and optimize schedules.

## 2. When to Use
- Triggered by new calendar requests in `Personal/Vault/Inbox`.
- Scheduled to run periodically for calendar review.
- Can be invoked manually to add/reschedule events.

## 3. Logic
1.  **Ingest Event Request:** Read new event details (e.g., date, time, duration, attendees, title).
2.  **Check Availability:** Consult personal calendar (simulated via local file or integration).
3.  **Detect Conflicts:** Identify overlapping events or excessive commitments.
4.  **Action:**
    *   **Conflict/Overload:**
        *   Log an alert in the audit log.
        *   **Cross-Domain Trigger:** If calendar is severely overloaded (e.g., >80% capacity), create a task in `Business/Vault/Needs_Action` to "Reschedule Non-Urgent Sales Calls". (Simplified example).
        *   Propose alternative times for the event.
    *   **No Conflict:** Add event to calendar.
5.  **Log:** Record calendar actions and findings in the audit log.

## 4. Output
- Calendar updates, tasks, and audit log entries.
