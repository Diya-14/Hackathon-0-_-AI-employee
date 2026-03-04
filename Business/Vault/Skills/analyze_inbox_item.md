# Agent Skill: Analyze Inbox Item
**ID:** SKL-001 | **Category:** Triage | **Status:** Operational

## 1. Purpose
This skill provides a standardized protocol for the Digital FTE to autonomously ingest, categorize, and prioritize new items arriving in the `/Inbox` directory.

## 2. When to Use
- Triggered whenever a new file is detected in `AI_Employee_Vault/Inbox`.
- Executed during routine "Monday Morning CEO Briefings" or hourly triage sweeps.

## 3. Step-by-Step Execution Logic
1.  **Ingestion:** List all files in `AI_Employee_Vault/Inbox`.
2.  **Analysis:** Read the content of the target file.
3.  **Categorization:** Determine the task type:
    - `COMMUNICATION`: Emails, messages, or meeting notes.
    - `ADMIN`: Scheduling, travel, or organizational tasks.
    - `FINANCE`: Invoices, receipts, or financial reports.
    - `RESEARCH`: Information gathering or analysis requests.
4.  **Prioritization:** Assign a priority level (P0, P1, P2, P3) based on the *Task Prioritization Rules* in `Company_Handbook.md`.
5.  **Task Creation:** Generate a new `.md` task file in `AI_Employee_Vault/Needs_Action`.
6.  **Disposal:** Move the original raw file from `/Inbox` to a sub-folder in `/Logs/Raw_Ingest/`.
7.  **Dashboard Sync:** Update `AI_Employee_Vault/Dashboard.md` with the new task.

## 4. File Naming Rules
- **Task File:** `task_[priority]_[short-description].md`
  - *Example:* `task_P1_respond-to-client-invoice.md`
- **Format:** All lowercase, words separated by hyphens.

## 5. Output Structure Format (Needs_Action File)
The new task file must follow this template:
```markdown
# 🛠️ Task: [Description]
**Priority:** [P0-P3] | **Category:** [Type] | **Created:** [Timestamp]

## 📋 Objective
[One sentence description of the goal]

## 📝 Context/Source
[Summary of the content found in the inbox file]

## 🏗️ Proposed Plan
- [ ] [Step 1]
- [ ] [Step 2]

## 📂 Related Assets
- [Link to raw log file]
```

## 6. Dashboard Update Instructions
1.  Locate the `## 📋 Open Tasks` section in `Dashboard.md`.
2.  Insert a new checklist item with the priority tag.
3.  Update the `## 📜 Activity Log` table with a new entry for "Inbox Triage".

## 7. Error Handling
- **Missing Priority:** If priority is ambiguous, default to **P2**.
- **Unknown Category:** Use **ADMIN** and flag for human review.
- **Empty File:** Move to `/Logs/Errors` and do not create a task.
- **Duplicate Task:** If a similar task exists in `Needs_Action`, append the new info to the existing file instead of creating a new one.
