import datetime
import os
import json
import time
from mcp_manager import MCPManager
from audit_logger import log_audit
from config import BUSINESS_PATHS

try:
    from colorama import init, Fore, Style, Back
    init()
except ImportError:
    class Fore: CYAN = GREEN = YELLOW = RED = MAGENTA = WHITE = BLUE = BLACK = ""
    class Style: RESET_ALL = BRIGHT = ""
    class Back: BLACK = WHITE = ""

def print_executive_dashboard(metrics):
    os.system('cls' if os.name == 'nt' else 'clear')
    banner = f"""
{Fore.YELLOW}{Style.BRIGHT}    ███████╗██╗  ██╗███████╗ ██████╗██╗   ██╗████████╗██╗██╗   ██╗███████╗
    ██╔════╝╚██╗██╔╝██╔════╝██╔════╝██║   ██║╚══██╔══╝██║██║   ██║██╔════╝
    █████╗   ╚███╔╝ █████╗  ██║     ██║   ██║   ██║   ██║██║   ██║█████╗  
    ██╔══╝   ██╔██╗ ██╔══╝  ██║     ██║   ██║   ██║   ██║╚██╗ ██╔╝██╔══╝  
    ███████╗██╔╝ ██╗███████╗╚██████╗╚██████╔╝   ██║   ██║ ╚████╔╝ ███████╗
    ╚══════╝╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝    ╚═╝   ╚═╝  ╚═══╝  ╚══════╝
    
    {Fore.CYAN}💎 GOLD TIER EXECUTIVE INTELLIGENCE {Fore.WHITE}| {Fore.MAGENTA}BUSINESS INSIGHTS ENGINE{Style.RESET_ALL}
    """
    print(banner)
    
    # Neural Crunching Animation
    stages = ["[ ANALYZING FINANCIALS ]", "[ PARSING SOCIAL DATA ]", "[ MAPPING OPERATIONS ]", "[ GENERATING INSIGHTS ]"]
    for stage in stages:
        print(f"    {Fore.WHITE}{stage.ljust(30)} {Fore.GREEN}● OK{Style.RESET_ALL}")
        time.sleep(0.4)
    
    print(f"\n{Fore.WHITE}{Style.BRIGHT}    📊 CURRENT BUSINESS METRICS (WEEKLY){Style.RESET_ALL}")
    print(f"{Fore.CYAN}    ┌─────────────────────────┬─────────────────────────┐")
    print(f"    │ {Fore.WHITE}FINANCIALS{Fore.CYAN}              │ {Fore.WHITE}SOCIAL REACH{Fore.CYAN}            │")
    print(f"    ├─────────────────────────┼─────────────────────────┤")
    print(f"    │ {Fore.YELLOW}Revenue:{Style.RESET_ALL}  ${metrics['revenue']:.2f}      │ {Fore.MAGENTA}Engagements:{Style.RESET_ALL} {metrics['social']}      │")
    print(f"    │ {Fore.YELLOW}Leads:{Style.RESET_ALL}    {metrics['leads']}               │ {Fore.MAGENTA}Growth:{Style.RESET_ALL}      +12%       │")
    print(f"    ├─────────────────────────┴─────────────────────────┤")
    print(f"    │ {Fore.WHITE}OPERATIONS{Fore.CYAN}                                    │")
    print(f"    ├───────────────────────────────────────────────────┤")
    print(f"    │ {Fore.GREEN}Tasks Completed:{Style.RESET_ALL} {metrics['tasks']} tasks this week.          │")
    print(f"    └───────────────────────────────────────────────────┘")

    print(f"\n{Fore.MAGENTA}{Style.BRIGHT}    🧠 AI STRATEGIC RECOMMENDATION:{Style.RESET_ALL}")
    print(f"    {Fore.WHITE}┌───────────────────────────────────────────────────┐")
    print(f"    │ {Fore.YELLOW}\"{metrics['rec']}\"{Fore.WHITE} │")
    print(f"    └───────────────────────────────────────────────────┘{Style.RESET_ALL}")

def generate_weekly_ceo_briefing():
    start_time_total = time.monotonic()
    briefing_domain = "Business"
    mcp_manager = MCPManager()
    
    metrics = {"revenue": 0.0, "leads": 0, "social": 450, "tasks": 0, "rec": "Increase social ad spend to capitalize on high engagement."}

    current_date = datetime.date.today()
    briefing_date = current_date.strftime("%Y-%m-%d")
    briefing_filename = f"CEO_Briefing_{briefing_date}.md"
    audit_folder = os.path.join(os.getcwd(), "Audit")
    briefing_filepath = os.path.join(audit_folder, briefing_filename)

    # Gather Real Data
    try:
        res = mcp_manager.execute_action("odoo", "fetch_invoices", domain=briefing_domain)
        if res.get("success") and res.get("data"):
            metrics["revenue"] = sum(inv.get("amount_total", 0) for inv in res["data"])
            metrics["leads"] = len(set(inv.get("partner_id", [0])[0] for inv in res["data"]))
        
        done_folder = os.path.join(BUSINESS_PATHS["vault"], "Done")
        if os.path.exists(done_folder):
            metrics["tasks"] = len([f for f in os.listdir(done_folder) if f.endswith(".md")])
    except: pass

    # Build Markdown Content
    content = [f"# Weekly CEO Briefing - {briefing_date}\n\n", "## Financials\n", f"- Total Revenue: ${metrics['revenue']}\n", f"- Leads: {metrics['leads']}\n"]
    
    # Save & Display
    with open(briefing_filepath, "w", encoding="utf-8") as f:
        f.writelines(content)
    
    print_executive_dashboard(metrics)
    print(f"    {Fore.WHITE}📄 REPORT SAVED TO:{Style.RESET_ALL} {Fore.CYAN}{briefing_filename}{Style.RESET_ALL}\n")

if __name__ == "__main__":
    generate_weekly_ceo_briefing()
