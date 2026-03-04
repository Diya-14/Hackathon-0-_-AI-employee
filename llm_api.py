"""This module provides the interface to the Google Gemini Large Language Model.

It is responsible for taking a high-level task description and using the
power of an LLM to generate a detailed, step-by-step plan that the AI agent
can execute. This is the core of the agent's "intelligence".

This module requires the `google-generativeai` library to be installed and
relies on the `GEMINI_API_KEY` environment variable being set to authenticate
with the Google AI services.
"""
import os
import google.generativeai as genai
from audit_logger import log_audit
import config

# --- LLM Configuration ---
# Configure the generative AI library with the API key from config
if not config.GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set. Please set it in your environment.")

genai.configure(api_key=config.GEMINI_API_KEY)

def load_all_skills():
    """Loads all markdown skill definitions from both Business and Personal vaults."""
    skills_text = ""
    # Add Business Skills
    biz_skills_dir = config.BUSINESS_PATHS["skills"]
    if os.path.exists(biz_skills_dir):
        for filename in os.listdir(biz_skills_dir):
            if filename.endswith(".md"):
                with open(os.path.join(biz_skills_dir, filename), 'r', encoding='utf-8') as f:
                    skills_text += f"\n--- BUSINESS SKILL: {filename} ---\n"
                    skills_text += f.read() + "\n"
    
    # Add Personal Skills
    pers_skills_dir = config.PERSONAL_PATHS["skills"]
    if os.path.exists(pers_skills_dir):
        for filename in os.listdir(pers_skills_dir):
            if filename.endswith(".md"):
                with open(os.path.join(pers_skills_dir, filename), 'r', encoding='utf-8') as f:
                    skills_text += f"\n--- PERSONAL SKILL: {filename} ---\n"
                    skills_text += f.read() + "\n"
    
    return skills_text

# --- Constants ---
# This is the prompt that instructs the LLM how to behave.
PLANNING_PROMPT = """
You are an expert project planner for an autonomous AI agent.
Your task is to break down a high-level user request into a sequence of precise, actionable steps for the agent.

The agent has access to the following **Skills** (instruction manuals). You MUST follow the logic defined in these skills:
{skills_context}

The agent can perform actions via MCP servers like:
- "Email": send_email, fetch_inbox
- "Meta": post_message, fetch_recent_posts, generate_performance_summary
- "Twitter": post_tweet, fetch_recent_tweets, generate_engagement_summary
- "Odoo": fetch_profit_loss, fetch_cash_flow, fetch_invoices, fetch_expenses, create_invoice
- "System": ask_approval, archive_task

Based on the task description below, generate a list of steps for the agent to follow.
Each step must start with "- [ ]".
If an action is sensitive (like posting to social media or sending an email), you MUST include an "Ask for Approval (Sensitive Action)" step before it.
The final step should almost always be "Archive Task".

Here is the task:
---
{task_content}
---

Provide only the list of steps. Do not add any other text or explanation.
"""

REASONING_LOOP_PROMPT = """
You are the Reasoning Heart of an autonomous AI agent (the Ralph Wiggum loop).
Your goal is to execute a single STEP from a PLAN.

**Available Skills (Manuals):**
{skills_context}

**Current Task Context:**
{task_context}

**Current Plan Progress:**
{plan_context}

**Current Step to Execute:**
"{step_description}"

**Your Objective:**
1. **THINK:** Analyze the step and the available skills. Which skill or MCP action is required?
2. **ACT:** Identify the correct MCP tool (email, meta, twitter, odoo) and the specific action.
3. **VERIFY:** If previous results are provided, verify they were successful.

**Instructions:**
- If the step is "Ask for Approval", the system handles it via the file system. Return "ACTION: ask_approval".
- If the step is "Archive Task", return "ACTION: archive_task".
- For MCP actions, return in the format: "TOOL: [mcp_name], ACTION: [action_name], PAYLOAD: [json_payload]".
- If you need to "Think" before acting, explain your reasoning briefly.

Return your response in this structured format:
THOUGHT: [Your reasoning]
ACTION_CALL: [The TOOL/ACTION/PAYLOAD or ask_approval/archive_task]
"""

def generate_plan_from_llm(task_content: str, domain: str) -> list[str]:
    """
    Uses the Gemini LLM to generate a multi-step plan from a task description.
    """
    genai.configure(api_key=config.GEMINI_API_KEY)
    log_audit("LLM_PLAN_GENERATION_START", {"task_snippet": task_content[:150], "model": config.GEMINI_MODEL}, domain=domain)
    skills = load_all_skills()

    try:
        model = genai.GenerativeModel(config.GEMINI_MODEL)
        prompt = PLANNING_PROMPT.format(skills_context=skills, task_content=task_content)
        response = model.generate_content(prompt)
        generated_text = response.text.strip()
        plan_steps = generated_text.splitlines()

        if not plan_steps or not all(step.strip().startswith("- [ ]") for step in plan_steps):
            log_audit("LLM_PLAN_GENERATION_FAILED", {"error": "Invalid format from LLM", "response": generated_text}, domain=domain)
            return ["- [ ] Analyze task requirements", "- [ ] Create draft response", "- [ ] Archive Task"]

        log_audit("LLM_PLAN_GENERATION_SUCCESS", {"steps_generated": len(plan_steps)}, domain=domain)
        return plan_steps
    except Exception as e:
        log_audit("LLM_PLAN_GENERATION_ERROR", {"error": str(e)}, domain=domain)
        return ["- [ ] Analyze task requirements", "- [ ] Create draft response", "- [ ] Archive Task"]

def execute_step_with_reasoning(step_description, task_context, plan_context, domain):
    """
    The 'Ralph Wiggum' loop: Think -> Act -> Verify.
    Uses the LLM to decide which MCP tool to call based on the step and available skills.
    """
    genai.configure(api_key=config.GEMINI_API_KEY)
    log_audit("LLM_REASONING_START", {"step": step_description, "model": config.GEMINI_MODEL}, domain=domain)
    skills = load_all_skills()

    try:
        model = genai.GenerativeModel(config.GEMINI_MODEL)
        prompt = REASONING_LOOP_PROMPT.format(
            skills_context=skills,
            task_context=task_context,
            plan_context=plan_context,
            step_description=step_description
        )
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        log_audit("LLM_REASONING_COMPLETED", {"response": response_text}, domain=domain)
        return response_text
    except Exception as e:
        log_audit("LLM_REASONING_ERROR", {"error": str(e)}, domain=domain)
        return f"THOUGHT: Error occurred: {str(e)}. \nACTION_CALL: archive_task"
