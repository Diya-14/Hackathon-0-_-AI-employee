import os
from audit_logger import log_audit
import config
import time # Import time for duration calculation

# --- Configuration ---
APPROVALS_PATH = config.APPROVALS_PATH

def list_approvals(domain="System"):
    start_time = time.monotonic()
    pending = []
    
    if not os.path.exists(APPROVALS_PATH):
        log_audit("APPROVAL_LIST_ERROR", {
            "error": "Approvals directory not found", 
            "path": APPROVALS_PATH, 
            "source_script": os.path.basename(__file__),
            "duration": time.monotonic() - start_time
        }, domain=domain)
        return []
        
    files = [f for f in os.listdir(APPROVALS_PATH) if f.startswith("Approve_")]
    
    for f in files:
        path = os.path.join(APPROVALS_PATH, f)
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
            if "**Status:** PENDING" in content:
                pending.append(path)
    
    log_audit("APPROVAL_LISTED", {
        "count": len(pending),
        "duration": time.monotonic() - start_time
    }, domain=domain)
    return pending

def approve(file_path, domain="System"):
    start_time = time.monotonic()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = content.replace("**Status:** PENDING", "**Status:** APPROVED")
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        log_audit("APPROVAL_ACTIONED", {
            "action": "approved", 
            "file": file_path, 
            "source_script": os.path.basename(__file__),
            "duration": time.monotonic() - start_time
        }, domain=domain)
        print(f"Approved: {file_path}")
    except Exception as e:
        log_audit("APPROVAL_ACTION_ERROR", {
            "action": "approve",
            "file": file_path,
            "error": str(e),
            "source_script": os.path.basename(__file__),
            "duration": time.monotonic() - start_time
        }, domain=domain)
        print(f"ERROR: Failed to approve {file_path}: {str(e)}")


def reject(file_path, domain="System"):
    start_time = time.monotonic()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        new_content = content.replace("**Status:** PENDING", "**Status:** REJECTED")
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        log_audit("APPROVAL_ACTIONED", {
            "action": "rejected", 
            "file": file_path, 
            "source_script": os.path.basename(__file__),
            "duration": time.monotonic() - start_time
        }, domain=domain)
        print(f"Rejected: {file_path}")
    except Exception as e:
        log_audit("APPROVAL_ACTION_ERROR", {
            "action": "reject",
            "file": file_path,
            "error": str(e),
            "source_script": os.path.basename(__file__),
            "duration": time.monotonic() - start_time
        }, domain=domain)
        print(f"ERROR: Failed to reject {file_path}: {str(e)}")


def main():
    print("Checking for pending approvals...")
    pending = list_approvals()
    
    if not pending:
        print("No pending approvals found.")
        return

    print("Pending Approvals:")
    for i, path in enumerate(pending):
        print(f"{i+1}. {os.path.basename(path)}")
        
    choice = input("Enter number to manage (or 'q' to quit): ")
    if choice.lower() == 'q':
        return
        
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(pending):
            action = input("Approve (a) or Reject (r)? ")
            if action.lower() == 'a':
                approve(pending[idx])
            elif action.lower() == 'r':
                reject(pending[idx])
            else:
                print("Invalid action.")
                log_audit("ERROR", {
                    "error": "Invalid approval action", 
                    "input": action, 
                    "source_script": os.path.basename(__file__)
                }, domain="System")
        else:
            print("Invalid number.")
            log_audit("ERROR", {
                "error": "Invalid approval number", 
                "input": choice, 
                "source_script": os.path.basename(__file__)
            }, domain="System")
    except ValueError:
        print("Invalid input.")
        log_audit("ERROR", {
            "error": "Non-numeric approval input", 
            "input": choice, 
            "source_script": os.path.basename(__file__)
        }, domain="System")

if __name__ == "__main__":
    main()