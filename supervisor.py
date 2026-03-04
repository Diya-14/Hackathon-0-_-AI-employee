"""Supervisor script to start and monitor all core AI Employee processes.

This script acts as a simple yet robust process manager. It is responsible for
launching all the necessary background services (MCP servers, watchers, and the
planner) and ensuring they stay running. If a process crashes, the supervisor
will automatically detect the termination and restart it.
"""
import os
import subprocess
import time
import logging
import json # Import json for reading config
from audit_logger import log_audit
from config import (
    BUSINESS_PATHS, PERSONAL_PATHS, INTEGRATIONS_PATH, ROOT_PATH # Import ROOT_PATH
)

try:
    from colorama import init, Fore, Style, Back
    init()
except ImportError:
    class Fore: CYAN = GREEN = YELLOW = RED = MAGENTA = WHITE = BLUE = BLACK = ""
    class Style: RESET_ALL = BRIGHT = ""
    class Back: BLACK = WHITE = ""

# --- Configuration ---
LOG_DIR = os.path.join(BUSINESS_PATHS["vault"], "Logs") # Supervisor logs go here
SUPERVISOR_LOG = os.path.join(LOG_DIR, "supervisor.log")
PROCESS_CONFIG_FILE = os.path.join(ROOT_PATH, "processes.json") # Path to the process config file

# Ensure log directory exists
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Setup basic logging for the supervisor itself
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(SUPERVISOR_LOG),
        logging.StreamHandler()
    ]
)

def print_supervisor_banner():
    banner = f"""
{Fore.BLUE}{Style.BRIGHT}    ╔════════════════════════════════════════════════════════════╗
    ║                                                            ║
    ║   {Fore.CYAN}🛡️  AI EMPLOYEE PROCESS SHIELD{Fore.BLUE} - {Fore.WHITE}GOLD TIER{Fore.BLUE}         ║
    ║   {Fore.CYAN}Status: {Fore.GREEN}MONITORING{Fore.BLUE}  |  {Fore.CYAN}Uptime: {Fore.GREEN}STABLE{Fore.BLUE}               ║
    ║                                                            ║
    ╚════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
    """
    print(banner)

def load_process_config():
    """Loads process configurations from the processes.json file."""
    if not os.path.exists(PROCESS_CONFIG_FILE):
        logging.error(f"Process configuration file not found: {PROCESS_CONFIG_FILE}")
        return []
    with open(PROCESS_CONFIG_FILE, 'r', encoding='utf-8') as f:
        processes = json.load(f)
        # Add 'process': None placeholder to each
        for p in processes:
            p['process'] = None
        return processes

# Load processes to supervise from the JSON file
PROCESSES_TO_SUPERVISE = load_process_config()

def get_absolute_cwd(relative_cwd):
    """Converts a relative CWD from the config to an absolute path."""
    if relative_cwd is None:
        return ROOT_PATH # If None, assume project root
    elif relative_cwd.startswith("Integrations/"):
        # Handle paths like "Integrations/mcp-email-server"
        return os.path.join(ROOT_PATH, relative_cwd)
    else:
        # For other relative paths, join from ROOT_PATH
        return os.path.join(ROOT_PATH, relative_cwd)


def start_process(p_config):
    """Starts a single background process based on its configuration."""
    try:
        name = p_config['name']
        command = p_config['command']
        print(f"{Fore.CYAN}  ▶ STARTING: {Fore.WHITE}{name.ljust(20)}{Style.RESET_ALL} {Fore.BLACK}{Style.BRIGHT}({command}){Style.RESET_ALL}")
        
        # Resolve the current working directory
        process_cwd = get_absolute_cwd(p_config.get('cwd'))

        process = subprocess.Popen(
            p_config['command'],
            cwd=process_cwd,
            stdout=subprocess.DEVNULL, # Suppress stdout to avoid clutter
            stderr=subprocess.DEVNULL, # Suppress stderr to avoid clutter
        )
        p_config['process'] = process
        log_audit("PROCESS_STARTED", {"name": name, "pid": process.pid})
    except Exception as e:
        print(f"{Fore.RED}  ❌ FAILED:   {name} - {str(e)}{Style.RESET_ALL}")
        log_audit("PROCESS_START_FAILED", {"name": p_config['name'], "error": str(e)})

def monitor_processes():
    """Monitors all registered processes in an infinite loop and restarts them if they crash."""
    print(f"\n{Fore.BLACK}{Back.WHITE}  MONITORING  {Style.RESET_ALL} {Fore.CYAN}Shield Active. Pulse Check every 5s...{Style.RESET_ALL}\n")
    while True:
        for p_config in PROCESSES_TO_SUPERVISE:
            process = p_config['process']
            if process and process.poll() is not None:  # Process has terminated
                print(f"{Fore.YELLOW}  ⚠️  CRASHED:  {Fore.WHITE}{p_config['name'].ljust(20)}{Style.RESET_ALL} {Fore.RED}Restarting...{Style.RESET_ALL}")
                log_audit("PROCESS_TERMINATED", {"name": p_config['name'], "pid": process.pid, "exit_code": process.poll()})
                p_config['process'] = None  # Clear the old process object
                start_process(p_config)
            elif not process:  # Process was never started or failed to start
                start_process(p_config)
        time.sleep(5)  # Check every 5 seconds

if __name__ == "__main__":
    print_supervisor_banner()
    log_audit("SUPERVISOR_INITIALIZING", {})

    # Start all processes initially
    for p_config in PROCESSES_TO_SUPERVISE:
        start_process(p_config)

    # Begin monitoring them
    monitor_processes()
