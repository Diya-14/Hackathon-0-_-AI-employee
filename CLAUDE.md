# Claude Code: Digital FTE Configuration

This project is a **Digital FTE (Full-Time Equivalent)** system built on a local-first Obsidian vault.

## 🛠️ Operational Rules
1. **Skill-First Execution:** All complex workflows (triage, reporting, research) MUST be guided by the instructions found in `AI_Employee_Vault/Skills/`.
2. **Standard Operating Procedures:** Follow the `AI_Employee_Vault/Company_Handbook.md` for prioritization, tone, and file movement policies.
3. **Dashboard Integrity:** Every significant task start/completion must be reflected in `AI_Employee_Vault/Dashboard.md`.
4. **Local-First:** Do not upload vault contents to external services unless explicitly required by an MCP tool.

## 📂 Primary Workspace
The agent operates within the `AI_Employee_Vault/` directory.
- **Inbox:** `AI_Employee_Vault/Inbox/`
- **Needs Action:** `AI_Employee_Vault/Needs_Action/`
- **Done:** `AI_Employee_Vault/Done/`
- **Skills:** `AI_Employee_Vault/Skills/`
- **Logs:** `AI_Employee_Vault/Logs/`

## ⌨️ Common Commands
- **Triage Inbox:** Scan `/Inbox`, categorize, and move to `/Needs_Action` using `SKL-001`.
- **Update Dashboard:** Refresh the status, open tasks, and logs in `Dashboard.md`.
- **Complete Task:** Move task files from `/Needs_Action` to `/Done` and log the completion.
