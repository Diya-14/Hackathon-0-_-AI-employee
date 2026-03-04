# Agent Skill: Ask Approval
**ID:** SKL-005 | **Category:** Governance | **Status:** Operational

## 1. Purpose
To pause execution of sensitive tasks until human authorization is granted.

## 2. When to Use
- Before sending external communications (Email, Social Media).
- Before deleting data or making financial transactions.

## 3. Logic
1.  **Create Request:** Generate a file in `Approvals/` with the task details and status "PENDING".
2.  **Pause:** The calling process (Planner) waits/polls for the status to change.
3.  **Check Status:** Read the file periodically.
    - If "APPROVED": Proceed.
    - If "REJECTED": Abort task or skip step.

## 4. Output
- A file in `Approvals/`.
