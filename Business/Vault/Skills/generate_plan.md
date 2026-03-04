# Agent Skill: Generate Plan
**ID:** SKL-003 | **Category:** Planning | **Status:** Operational

## 1. Purpose
To analyze a task in `Needs_Action`, break it down into actionable steps, and create a `Plan.md` file.

## 2. When to Use
- Triggered when a new task appears in `Needs_Action` and no corresponding plan exists.

## 3. Logic
1.  **Analyze Task:** Read the `.md` file in `Needs_Action`.
2.  **Determine Steps:** based on keywords (e.g., "email" -> draft, approve, send; "social" -> draft, approve, post).
3.  **Create Plan:** Write a `Plan_[taskname].md` file to `AI_Employee_Vault/Plans`.
4.  **Log:** Record the creation of the plan.

## 4. Output
- A markdown file in `Plans/` containing a checklist of steps.
