import os
from datetime import datetime
from audit_logger import log_audit
from config import BUSINESS_PATHS
from mcp_manager import MCPManager # Import the central MCP Manager

def generate_weekly_financial_audit():
    """
    Generates a weekly financial audit report by fetching data from Odoo
    using the MCPManager and creating a markdown report in Business/Vault/Reports.
    """
    mcp_manager = MCPManager() # Instantiate the manager
    report_data = {}
    audit_results = []
    
    log_audit("FINANCIAL_AUDIT_INITIATED", {"period": "weekly", "source_script": os.path.basename(__file__)})

    print("--- Generating Weekly Financial Audit ---")

    # Fetch Profit & Loss
    pl_report = mcp_manager.execute_action("odoo", "fetch_profit_loss")
    if pl_report.get("success"):
        report_data["profit_loss"] = pl_report["report"]
        audit_results.append("Profit & Loss: SUCCESS")
    else:
        report_data["profit_loss"] = {"error": pl_report.get("error", "Failed to fetch P&L")}
        audit_results.append(f"Profit & Loss: FAILED ({pl_report.get('error')})")
        log_audit("FINANCIAL_AUDIT_ERROR", {"report": "Profit & Loss", "error": pl_report.get("error")})

    # Fetch Cash Flow
    cf_report = mcp_manager.execute_action("odoo", "fetch_cash_flow")
    if cf_report.get("success"):
        report_data["cash_flow"] = cf_report["report"]
        audit_results.append("Cash Flow: SUCCESS")
    else:
        report_data["cash_flow"] = {"error": cf_report.get("error", "Failed to fetch Cash Flow")}
        audit_results.append(f"Cash Flow: FAILED ({cf_report.get('error')})")
        log_audit("FINANCIAL_AUDIT_ERROR", {"report": "Cash Flow", "error": cf_report.get("error")})

    # Fetch recent Invoices (last 7 days, for example)
    invoices_payload = {"fields": ['name', 'amount_total', 'invoice_date', 'state']}
    invoices = mcp_manager.execute_action("odoo", "fetch_invoices", invoices_payload)
    if invoices.get("success"):
        report_data["invoices"] = invoices["invoices"]
        audit_results.append("Invoices: SUCCESS")
    else:
        report_data["invoices"] = {"error": invoices.get("error", "Failed to fetch Invoices")}
        audit_results.append(f"Invoices: FAILED ({invoices.get('error')})")
        log_audit("FINANCIAL_AUDIT_ERROR", {"report": "Invoices", "error": invoices.get("error")})
    
    # Generate Markdown Report
    report_dir = os.path.join(BUSINESS_PATHS["vault"], "Reports")
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)

    report_filename = f"Weekly_Financial_Audit_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.md"
    report_path = os.path.join(report_dir, report_filename)

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# Weekly Financial Audit Report - {datetime.now().strftime('%Y-%m-%d')}\n\n")
        f.write("## Executive Summary\n")
        f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Audit Status: {'SUCCESS' if all('SUCCESS' in r for r in audit_results) else 'WITH ISSUES'}\n")
        f.write("\n---\n\n")

        if "profit_loss" in report_data and not report_data["profit_loss"].get("error"):
            pl = report_data["profit_loss"]
            f.write(f"## Profit & Loss ({pl.get('period')})\n")
            f.write(f"- **Income:** {pl.get('income')} {pl.get('currency')}\n")
            f.write(f"- **Expenses:** {pl.get('expenses')} {pl.get('currency')}\n")
            f.write(f"- **Profit/Loss:** {pl.get('profit_loss')} {pl.get('currency')}\n")
            f.write(f"*(Disclaimer: {pl.get('disclaimer')})*\n\n")
        else:
            f.write(f"## Profit & Loss\n- Error: {report_data['profit_loss'].get('error', 'N/A')}\n\n")

        if "cash_flow" in report_data and not report_data["cash_flow"].get("error"):
            cf = report_data["cash_flow"]
            f.write(f"## Cash Flow ({cf.get('period')})\n")
            f.write(f"- **Cash In:** {cf.get('cash_in')} {cf.get('currency')}\n")
            f.write(f"- **Cash Out:** {cf.get('cash_out')} {cf.get('currency')}\n")
            f.write(f"- **Net Cash Flow:** {cf.get('net_cash_flow')} {cf.get('currency')}\n")
            f.write(f"*(Disclaimer: {cf.get('disclaimer')})*\n\n")
        else:
            f.write(f"## Cash Flow\n- Error: {report_data['cash_flow'].get('error', 'N/A')}\n\n")
        
        if "invoices" in report_data and not report_data["invoices"].get("error"):
            f.write(f"## Recent Invoices ({len(report_data['invoices'])} found)\n")
            if report_data['invoices']:
                f.write("| Name | Total Amount | Date | Status |\n")
                f.write("|---|---|---|---|\n")
                for inv in report_data['invoices']:
                    f.write(f"| {inv.get('name', 'N/A')} | {inv.get('amount_total', 'N/A')} | {inv.get('invoice_date', 'N/A')} | {inv.get('state', 'N/A')} |\n")
            else:
                f.write("- No recent invoices found.\n")
            f.write("\n")
        else:
            f.write(f"## Recent Invoices\n- Error: {report_data['invoices'].get('error', 'N/A')}\n\n")

        f.write("---\n")
        f.write("*(Note: Profit & Loss and Cash Flow data are currently simulated by the Odoo MCP server.)*")
    
    print(f"Weekly financial audit report generated: {report_path}")
    log_audit("FINANCIAL_AUDIT_COMPLETED", {"report_path": report_path, "status": "success"})


if __name__ == "__main__":
    generate_weekly_financial_audit()
