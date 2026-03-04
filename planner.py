import os
import time
import re
import shutil
import logging
from datetime import datetime

# Gold Tier Imports
import config
from audit_logger import log_audit, _create_recovery_task # Import _create_recovery_task
from mcp_manager import MCPManager # Import MCPManager
import llm_api # Import the new LLM API module

# Colorama for attractive console output
try:
    from colorama import init, Fore, Style, Back
    init()
except ImportError:
    class Fore: GREEN = YELLOW = CYAN = RED = MAGENTA = WHITE = BLUE = ""
    class Style: RESET_ALL = BRIGHT = ""
    class Back: BLACK = ""

def print_banner():
    os.system('cls' if os.name == 'nt' else 'clear')
    banner = f"""
{Fore.BLUE}{Style.BRIGHT}    ██████╗  ██████╗ ██╗     ██████╗     ████████╗██╗███████╗██████╗ 
    ██╔══██╗██╔═══██╗██║     ██╔══██╗    ╚══██╔══╝██║██╔════╝██╔══██╗
    ██████╔╝██║   ██║██║     ██║  ██║       ██║   ██║█████╗  ██████╔╝
    ██╔══██╗██║   ██║██║     ██║  ██║       ██║   ██║██╔══╝  ██╔══██╗
    ██████╔╝╚██████╔╝███████╗██████╔╝       ██║   ██║███████╗██║  ██║
    ╚══════╝  ╚═════╝ ╚══════╝╚═════╝        ╚═╝   ╚═╝╚══════╝╚═╝  ╚═╝
    
    {Fore.MAGENTA}✨ MISSION CONTROL{Fore.BLUE} | {Fore.YELLOW}GOLD TIER AUTONOMY{Fore.BLUE} | {Fore.WHITE}v2.0.0{Style.RESET_ALL}
    """
    print(banner)
    
    print(f"{Fore.CYAN}    [SYSTEM] Initializing Neural reasoning core...{Style.RESET_ALL}")
    time.sleep(0.5)
    print(f"{Fore.CYAN}    [SYSTEM] Loading Agent Skills from Vault...{Style.RESET_ALL}")
    time.sleep(0.5)
    print(f"{Fore.GREEN}    [READY] Autonomy Loop Engaged.{Style.RESET_ALL}\n")

# --- Gold Tier Configuration ---
logging.basicConfig(level=logging.INFO, format=f'{Fore.BLACK}{Style.BRIGHT}%(asctime)s{Style.RESET_ALL} - %(message)s')

STUCK_THRESHOLD = 3  # Number of cycles before a task is considered stuck and escalated

# Initialize MCPManager globally for use in execute_step
mcp_manager = MCPManager()

def check_cross_domain_triggers():
    """Scans for trigger files in domain inboxes."""
    log_audit("CROSS_DOMAIN_TRIGGER_CHECK_STARTED", {}, domain="System")

    # Business -> Personal
    business_inbox = config.BUSINESS_PATHS["inbox"]
    trigger_revenue_drop_file = os.path.join(business_inbox, "trigger_revenue_drop.txt")
    if os.path.exists(trigger_revenue_drop_file):
        task_id = f"task_pers_review_spending_{int(time.time())}"
        task_path = os.path.join(config.PERSONAL_PATHS["needs_action"], f"{task_id}.md")
        with open(task_path, 'w', encoding='utf-8') as f: f.write(f"# Task: Review Spending\nID: {task_id}")
        log_audit("CROSS_DOMAIN_TRIGGERED", {"type": "revenue_drop"}, domain="System")
        shutil.move(trigger_revenue_drop_file, os.path.join(business_inbox, "processed", os.path.basename(trigger_revenue_drop_file)))

    log_audit("CROSS_DOMAIN_TRIGGER_CHECK_COMPLETED", {}, domain="System")

def get_plan_metadata(plan_path):
    metadata = {}
    if not os.path.exists(plan_path): return metadata
    with open(plan_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip(): break
            match = re.match(r"\*\*([\w-]+):\*\*\s*(.+)", line)
            if match:
                key, value = match.groups()
                metadata[key.lower()] = value.strip()
    return metadata

def update_plan_file(plan_path, updated_lines, log_message, domain):
    with open(plan_path, 'w', encoding='utf-8') as f: f.write('\n'.join(updated_lines))
    log_audit("PLAN_UPDATED", {"plan_path": plan_path, "message": log_message}, domain=domain)

def generate_plan(task_path, domain_paths):
    filename = os.path.basename(task_path)
    plan_path = os.path.join(domain_paths["plans"], f"Plan_{filename}")
    domain_name = os.path.basename(domain_paths['root'])
    if os.path.exists(plan_path): return plan_path

    print(f"    {Fore.YELLOW}📝 PLANNING:{Style.RESET_ALL} Designing strategy for {filename}...")
    with open(task_path, 'r', encoding='utf-8') as f: content = f.read()
    steps = llm_api.generate_plan_from_llm(content, domain_name)

    plan_content_lines = [f"# Plan for {filename}", f"**Task:** {task_path}", f"**Domain:** {domain_name}", f"**Status:** In Progress", f"**Stuck-Cycles:** 0", f"**Last-Step-Attempted:** None", "", "## Steps"]
    plan_content_lines.extend(steps)
    plan_content_lines.extend(["", "## Execution Log", f"- [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Plan generated."])
    update_plan_file(plan_path, plan_content_lines, "Plan generated", domain_name)
    return plan_path

def execute_step(plan_path, step, domain_paths):
    """Executes a single step with a high-end Action Card UI."""
    start_time = time.monotonic()
    domain_name = os.path.basename(domain_paths['root'])
    
    print(f"{Fore.WHITE}{Style.BRIGHT}    ┌──────────────────────────────────────────────────────────┐")
    print(f"    │  {Fore.YELLOW}STEP:{Style.RESET_ALL} {step[:50].ljust(50)} │")
    print(f"    ├──────────────────────────────────────────────────────────┘")
    
    task_path = get_plan_metadata(plan_path).get("task")
    task_context = ""
    if task_path and os.path.exists(task_path):
        with open(task_path, 'r', encoding='utf-8') as f: task_context = f.read()
    with open(plan_path, 'r', encoding='utf-8') as f: plan_context = f.read()

    print(f"    │  {Fore.MAGENTA}🧠 THINKING...{Style.RESET_ALL}", end="\r")
    try:
        reasoning_response = llm_api.execute_step_with_reasoning(step, task_context, plan_context, domain_name)
    except Exception as e:
        reasoning_response = f"THOUGHT: API Error occurred: {str(e)}. \nACTION_CALL: wait"

    thought = "Analysis complete."
    action_call = "Processing..."
    if "THOUGHT:" in reasoning_response:
        thought = reasoning_response.split("THOUGHT:")[1].split("ACTION_CALL:")[0].strip()
    if "ACTION_CALL:" in reasoning_response:
        action_call = reasoning_response.split("ACTION_CALL:")[1].strip()

    print(f"    │  {Fore.MAGENTA}🧠 THOUGHT:{Style.RESET_ALL} {Fore.WHITE}{thought[:48]}...{Style.RESET_ALL}")
    
    if "Error occurred" in thought:
        print(f"    │  {Fore.RED}⚠️  HALTED:{Style.RESET_ALL} API Quota Limit. Pausing for cooldown.      │")
        print(f"    └──────────────────────────────────────────────────────────┘")
        return False, f"LLM Reasoning failed."

    print(f"    │  {Fore.CYAN}🚀 ACTION:{Style.RESET_ALL}  {Fore.GREEN}{Style.BRIGHT}{action_call[:48]}{Style.RESET_ALL}")
    print(f"    └──────────────────────────────────────────────────────────┘")

    success = True
    outcome_message = f"Action: {action_call}"

    try:
        if "wait" in action_call.lower(): return False, "Waiting..."
        if "ask_approval" in action_call.lower():
            task_name = os.path.basename(plan_path).replace("Plan_", "")
            approval_file = os.path.join(config.APPROVALS_PATH, f"Approve_{task_name}")
            if not os.path.exists(approval_file):
                with open(approval_file, 'w', encoding='utf-8') as f: f.write(f"# Approval Request\n**Status:** PENDING")
                return False, "Waiting for approval..."
            with open(approval_file, 'r', encoding='utf-8') as f: content = f.read()
            if "**Status:** APPROVED" in content: outcome_message = "Approved."
            else: return False, "Pending approval..."
        elif "archive_task" in action_call.lower():
            if task_path and os.path.exists(task_path):
                shutil.move(task_path, os.path.join(domain_paths["done"], os.path.basename(task_path)))
                shutil.move(plan_path, os.path.join(domain_paths["done"], os.path.basename(plan_path)))
                outcome_message = "Archived."
        elif "TOOL:" in action_call:
            import json
            tool_part = action_call.split("TOOL:")[1].split(",")[0].strip().lower()
            action_part = action_call.split("ACTION:")[1].split(",")[0].strip().lower()
            payload = {}
            try: payload = json.loads(action_call.split("PAYLOAD:")[1].strip())
            except: pass
            response = mcp_manager.execute_action(tool_part, action_part, payload, domain=domain_name)
            if response.get("success"): outcome_message = "Success."
            else: success = False; outcome_message = "Failed."
    except Exception as e:
        success = False; outcome_message = str(e)

    return success, outcome_message

def process_domain(domain_paths):
    domain_name = os.path.basename(domain_paths['root'])
    needs_action_path = domain_paths["needs_action"]
    if os.path.exists(needs_action_path):
        for task in [f for f in os.listdir(needs_action_path) if f.endswith(".md")]:
            generate_plan(os.path.join(needs_action_path, task), domain_paths)

    plans_path = domain_paths["plans"]
    if os.path.exists(plans_path):
        for plan_name in [f for f in os.listdir(plans_path) if f.endswith(".md")]:
            plan_path = os.path.join(plans_path, plan_name)
            metadata = get_plan_metadata(plan_path)
            if metadata.get("status") == "Completed": continue
            
            with open(plan_path, 'r', encoding='utf-8') as f: plan_lines = f.read().splitlines()
            for i, line in enumerate(plan_lines):
                if line.strip().startswith("- [ ]"):
                    step = line.replace("- [ ]", "").strip()
                    success, msg = execute_step(plan_path, step, domain_paths)
                    if success:
                        plan_lines[i] = plan_lines[i].replace("- [ ]", "- [x]")
                        plan_lines.append(f"- [{datetime.now().strftime('%H:%M:%S')}] {step}: {msg}")
                        update_plan_file(plan_path, plan_lines, "Step complete", domain_name)
                    break

def main_loop():
    print_banner()
    while True:
        try:
            for domain_paths in config.ALL_DOMAINS: process_domain(domain_paths)
            check_cross_domain_triggers()
        except Exception as e: print(f"{Fore.RED}❌ ERROR: {e}{Style.RESET_ALL}")
        print(f"\n    {Fore.BLACK}{Back.WHITE}  STATUS  {Style.RESET_ALL} {Fore.GREEN}System Online. Pulse stable. (Cooldown 30s){Style.RESET_ALL}")
        time.sleep(30)

if __name__ == "__main__":
    main_loop()
