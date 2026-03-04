# Agent Skill: Manage Odoo Accounting
**ID:** BIZ-SKL-003 | **Category:** Finance | **Status:** Operational

## 1. Purpose
To interact with Odoo Community for accounting operations, including fetching financial data and creating records.

## 2. When to Use
- Triggered by tasks requiring financial data retrieval (e.g., weekly financial audit).
- Triggered by tasks requiring invoice generation (e.g., client payment due).
- Can be invoked manually for specific Odoo queries.

## 3. Logic
This skill utilizes the `mcp-odoo-server` to perform the following actions:

1.  **Fetch Invoices:** Retrieve a list of customer invoices based on specified criteria (e.g., status, date range).
2.  **Fetch Expenses:** Retrieve a list of vendor bills/expenses based on specified criteria.
3.  **Create Invoice:** Generate and validate a new customer invoice.
4.  **Fetch Profit & Loss:** Obtain data for the Profit and Loss report.
5.  **Fetch Cash Flow:** Obtain data for the Cash Flow report.

All interactions are logged to the central audit system.

## 4. Input Parameters (Examples)
- **fetch_invoices:** `{"domain": [["state", "=", "posted"]], "fields": ["name", "amount_total"]}`
- **create_invoice:** `{ "partner_id": 1, "move_type": "out_invoice", "invoice_line_ids": [...] }`

## 5. Output
- JSON data containing requested financial records or report summaries.
- Status of record creation.
- Detailed audit log entries for all Odoo interactions.
