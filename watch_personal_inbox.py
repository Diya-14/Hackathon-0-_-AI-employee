# This script is a direct parallel to watch_business_inbox.py
# It demonstrates the multi-domain capability of the Gold Tier architecture.

import os
import time
import logging
from config import PERSONAL_PATHS
from audit_logger import log_audit
from datetime import datetime

# --- Configuration ---
INBOX_PATH = PERSONAL_PATHS["inbox"]
LOGS_PATH = PERSONAL_PATHS["logs"]
NEEDS_ACTION_PATH = PERSONAL_PATHS["needs_action"]
WATCHER_LOG = os.path.join(LOGS_PATH, "watcher_personal.log")
POLL_INTERVAL = 7  # Use a different interval to differentiate in logs

# --- Setup Logging ---
if not os.path.exists(LOGS_PATH):
    os.makedirs(LOGS_PATH)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.FileHandler(WATCHER_LOG), logging.StreamHandler()])

def create_task_from_file(file_path):
    """Creates a new personal task in the Needs_Action folder."""
    try:
        file_name = os.path.basename(file_path)
        task_id = f"task_pers_{int(time.time())}_{file_name.split('.')[0]}"
        task_file_name = f"{task_id}.md"
        task_path = os.path.join(NEEDS_ACTION_PATH, task_file_name)

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        task_content = f"""# 🛠️ Task: Process Personal Inbox Item
**ID:** {task_id}
**Domain:** Personal
**Priority:** P3 | **Category:** INBOX | **Created:** {datetime.fromtimestamp(time.time()).strftime('%Y-%m-%d %H:%M:%S')}

## 📋 Objective
Analyze and action the item received in the personal inbox.

## 📝 Context/Source
- **Original File:** {file_name}
- **Content:**
{content[:1000]}
"""
        with open(task_path, 'w', encoding='utf-8') as f:
            f.write(task_content)

        log_audit("TASK_CREATED", {
            "domain": "Personal",
            "task_id": task_id,
            "source_file": file_name,
            "trigger": os.path.basename(__file__)
        })
        logging.info(f"Created task {task_id} from {file_name}")

        processed_dir = os.path.join(INBOX_PATH, "processed")
        if not os.path.exists(processed_dir):
            os.makedirs(processed_dir)
        os.rename(file_path, os.path.join(processed_dir, file_name))

    except Exception as e:
        logging.error(f"Failed to create task from {file_path}: {e}")
        log_audit("ERROR", {"error": str(e), "source_script": os.path.basename(__file__)})


def watch_personal_inbox():
    logging.info(f"Starting Personal Inbox Watcher on: {INBOX_PATH}")
    if not os.path.exists(INBOX_PATH):
        os.makedirs(INBOX_PATH)
    if not os.path.exists(NEEDS_ACTION_PATH):
        os.makedirs(NEEDS_ACTION_PATH)

    try:
        while True:
            files = [f for f in os.listdir(INBOX_PATH) if os.path.isfile(os.path.join(INBOX_PATH, f))]
            
            for file_name in files:
                file_path = os.path.join(INBOX_PATH, file_name)
                logging.info(f"New personal file detected: {file_name}")
                create_task_from_file(file_path)
            
            time.sleep(POLL_INTERVAL)
    except KeyboardInterrupt:
        logging.info("Personal Inbox Watcher stopped by user.")

if __name__ == "__main__":
    watch_personal_inbox()
