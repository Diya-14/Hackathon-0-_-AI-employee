# Agent Skill: Complete Task
**ID:** SKL-002 | **Category:** Management | **Status:** Operational

## 1. Purpose
This skill provides the protocol for finalizing an active task, archiving its documentation, and reporting completion to the CEO Dashboard.

## 2. When to Use
- Triggered when all items in a task's "Proposed Plan" are checked off.
- Executed when a human supervisor approves the final output of a task.

## 3. Step-by-Step Execution Logic
1.  **Verification:** Confirm that the task file in `AI_Employee_Vault/Needs_Action/` is complete.
2.  **Archiving:** 
    - Move the task file from `/Needs_Action` to `/Done`.
    - Ensure all related assets/logs are linked or moved to relevant archive folders.
3.  **Dashboard Update:**
    - Remove the task from the `## 📋 Open Tasks` list in `Dashboard.md`.
    - Add the task to the `## ✅ Recently Completed` section.
    - Log the completion event in the `## 📜 Activity Log`.
4.  **Notification:** Generate a brief completion summary for the system log.

## 4. File Movement Rules
- **From:** `AI_Employee_Vault/Needs_Action/task_[name].md`
- **To:** `AI_Employee_Vault/Done/task_[name]_[completion_date].md`

## 5. Dashboard Update Instructions
1.  Locate and remove the specific task line from the checklist in `## 📋 Open Tasks`.
2.  Insert a new checklist item in `## ✅ Recently Completed` with a timestamp.
3.  Update the `## 📜 Activity Log` table with a "Task Completion" status.

## 6. Error Handling
- **File Locked:** If the file is open/locked, retry in 60 seconds.
- **Missing Dashboard:** If `Dashboard.md` is missing, recreate it using the template in `Company_Handbook.md`.
