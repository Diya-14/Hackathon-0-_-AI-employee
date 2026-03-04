# 🏆 Hackathon Submission: Digital FTE (Bronze Tier)
**Project Title:** Personal AI Employee: Local-First Autonomous FTE
**Author:** AI Architect & Developer Team
**Date:** February 17, 2026

---

## 1. Project Overview
The **Digital FTE** is an autonomous "Full-Time Equivalent" AI agent designed to manage personal and business affairs 24/7. Unlike traditional chatbots, this system is **proactive**, **local-first**, and **agent-driven**. It utilizes Claude Code as its reasoning engine and Obsidian as its primary GUI/Memory, ensuring that all sensitive data remains under the user's direct control.

## 2. Architecture Explanation
The system follows a "Sense-Think-Act" loop:
- **Sense (The Watcher):** A lightweight Python sentinel script monitors the file system for incoming data.
- **Think (The Brain):** Claude Code interprets raw data using specialized "Agent Skills" (Markdown-based instructions).
- **Act (The Execution):** The agent moves files, updates dashboards, and prepares task plans within the local vault.

## 3. Folder Structure
The project utilizes a strict organizational hierarchy to ensure scalability and reliability:
- `/Inbox`: Entry point for all raw, un-triaged data (emails, notes, files).
- `/Needs_Action`: The active queue where the agent generates structured task files and execution plans.
- `/Done`: A permanent archive of completed tasks and historical logs.
- `/Skills`: A modular library of `SKILL.md` files that define the agent's operational logic.
- `/Logs`: Comprehensive audit trails, including watcher activity and raw ingestion records.

## 4. Skill System Design
The **Skill System** decouples operational logic from core code. By defining instructions in Markdown (e.g., `analyze_inbox_item.md`), the agent can:
- Be updated without modifying the underlying Python/Node.js scripts.
- Follow complex, multi-step Standard Operating Procedures (SOPs).
- Maintain a consistent tone and decision-making framework as defined in the `Company_Handbook.md`.

## 5. Watcher System Explanation
The `watch_inbox.py` script serves as the system's "peripheral nervous system." 
- **Efficiency:** It uses a polling mechanism to monitor the `/Inbox` with minimal CPU overhead.
- **Trigger-Based:** It automatically wakes the AI agent only when new work is detected, solving the "lazy agent" problem.
- **Auditability:** Every detection event is logged with millisecond precision in the `/Logs` folder.

## 6. Limitations (Bronze Tier)
As a foundation-level deliverable, the Bronze Tier focuses on:
- **Local Triggers:** Relies on file-based triggers rather than direct API integrations (Gmail/Slack).
- **Single-Agent Logic:** Optimized for one primary reasoning loop.
- **Manual CLI Start:** Requires the user to initialize the watcher script manually.

## 7. Future Expansion (Silver & Gold)
- **Silver Tier:** Implementation of MCP (Model Context Protocol) servers to allow the agent to click buttons, send real emails, and manage calendars directly.
- **Gold Tier:** Multi-agent orchestration, "Monday Morning CEO Briefings" with automated financial auditing, and long-term memory retrieval using vector embeddings.

## 8. Screenshots (Placeholders)
> [!NOTE]
> *Insert Screenshot 1: Obsidian Dashboard showing the CEO Control Panel.*
> *Insert Screenshot 2: Terminal output of `watch_inbox.py` detecting a file.*
> *Insert Screenshot 3: A generated Task file in `/Needs_Action` with its execution plan.*

## 9. Conclusion
The Bronze Tier Digital FTE successfully demonstrates that a local-first, agentic workflow is not only possible but highly efficient. By combining the reasoning power of Claude Code with the structural integrity of an Obsidian vault, we have created a "Digital Employee" that is ready to scale from simple triage to complex business management.
