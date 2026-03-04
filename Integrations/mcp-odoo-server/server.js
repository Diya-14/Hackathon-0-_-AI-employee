// server.js
const express = require('express');
const axios = require('axios');
require('dotenv').config(); // Load environment variables from .env file
const path = require('path');
const fs = require('fs');

const app = express();
const port = process.env.PORT || 3002; // Using port 3002 to avoid conflicts

// --- Configuration ---
// Adjust project root calculation for its new location within Integrations/
const PROJECT_ROOT = path.join(__dirname, '..', '..');
const LOG_DIR = path.join(PROJECT_ROOT, 'Business', 'Vault', 'Logs'); // Log file in Business Vault
const AUDIT_LOG_FILE = path.join(PROJECT_ROOT, 'Audit', 'audit_log.jsonl'); // Central audit log

// Odoo Credentials from .env
const ODOO_HOST = process.env.ODOO_HOST || 'http://localhost:8069';
const ODOO_DB = process.env.ODOO_DB;
const ODOO_USERNAME = process.env.ODOO_USERNAME;
const ODOO_PASSWORD = process.env.ODOO_PASSWORD;

// Ensure log directories exist
const ensureDirectoryExists = (dirPath) => {
    if (!fs.existsSync(dirPath)){
        fs.mkdirSync(dirPath, { recursive: true });
    }
};
ensureDirectoryExists(LOG_DIR);
ensureDirectoryExists(path.dirname(AUDIT_LOG_FILE));


const MCP_LOG_FILE = path.join(LOG_DIR, 'mcp-odoo-server.log');

// Custom logger to write to file and console, and to the central audit log
const logger = {
    info: (message) => {
        const logMessage = `${new Date().toISOString()} - INFO - ${message}`;
        fs.appendFile(MCP_LOG_FILE, logMessage + '\n', (err) => { if (err) console.error('MCP Log write error:', err); });
        console.log(logMessage);
    },
    error: (message) => {
        const logMessage = `${new Date().toISOString()} - ERROR - ${message}`;
        fs.appendFile(MCP_LOG_FILE, logMessage + '\n', (err) => { if (err) console.error('MCP Log write error:', err); });
        console.error(logMessage);
    },
    audit: (event_type, event_data) => {
        const log_entry = {
            "timestamp": new Date().toISOString(),
            "event_type": event_type,
            "data": event_data
        };
        fs.appendFile(AUDIT_LOG_FILE, JSON.stringify(log_entry) + '\n', (err) => {
            if (err) console.error('Audit Log write error:', err);
        });
    }
};

// --- Odoo JSON-RPC Helper ---
let odooUid = null; // Odoo User ID
let odooSessionId = null; // Odoo Session ID

const authenticateOdoo = async () => {
    if (!ODOO_DB || !ODOO_USERNAME || !ODOO_PASSWORD) {
        logger.error("Odoo credentials are not fully configured in .env file.");
        logger.audit("ODOO_ERROR", {
            action: "authentication_failed",
            reason: "Missing credentials in .env",
            details: { ODOO_DB: ODOO_DB, ODOO_USERNAME: ODOO_USERNAME ? '***' : 'missing' }
        });
        return false;
    }

    try {
        const authUrl = `${ODOO_HOST}/web/session/authenticate`;
        const payload = {
            jsonrpc: "2.0",
            method: "call",
            params: {
                db: ODOO_DB,
                login: ODOO_USERNAME,
                password: ODOO_PASSWORD
            },
            id: 1
        };
        logger.info(`Attempting to authenticate with Odoo at ${authUrl}...`);
        const response = await axios.post(authUrl, payload, {
            headers: { 'Content-Type': 'application/json' }
        });

        if (response.data && response.data.result) {
            odooUid = response.data.result.uid;
            odooSessionId = response.data.result.session_id;
            
            if (!odooSessionId && response.headers['set-cookie']) {
                const sessionCookie = response.headers['set-cookie'].find(cookie => cookie.startsWith('sid='));
                if (sessionCookie) {
                    odooSessionId = sessionCookie.split(';')[0].split('=')[1];
                }
            }

            logger.info(`Odoo authentication successful for UID: ${odooUid}`);
            logger.audit("ODOO_AUTH_SUCCESS", { odoo_db: ODOO_DB, odoo_uid: odooUid });
            return true;
        } else if (response.data.error) {
            logger.error(`Odoo authentication failed: ${response.data.error.message}`);
            logger.audit("ODOO_AUTH_FAILED", {
                odoo_db: ODOO_DB,
                reason: response.data.error.message,
                data: response.data.error.data
            });
            return false;
        }
    } catch (error) {
        logger.error(`Error during Odoo authentication: ${error.message}`);
        logger.audit("ODOO_ERROR", { action: "authentication_failed", error: error.message, details: error.response?.data });
        return false;
    }
    return false;
};

// Middleware to ensure Odoo is authenticated for relevant routes
app.use('/execute', async (req, res, next) => { // Apply to /execute endpoint
    const { action } = req.body;
    // Allow simulation for P&L and Cash Flow even without auth
    if (action === 'fetch_profit_loss' || action === 'fetch_cash_flow') {
        return next();
    }

    if (!ODOO_DB || !ODOO_USERNAME || !ODOO_PASSWORD) {
        logger.info(`Simulating Odoo action: ${action} (Missing credentials)`);
        return next();
    }

    if (!odooUid) {
        const isAuthenticated = await authenticateOdoo();
        if (!isAuthenticated) {
            // If auth fails but we are calling a searchable action, we might still want to simulate
            logger.warning(`Auth failed, but continuing to simulate action: ${action}`);
        }
    }
    next();
});

// Middleware to parse JSON request bodies
app.use(express.json());

// --- Odoo API Helpers ---
const callOdooMethod = async (model, method, args = [], kwargs = {}, reqId = 2) => {
    const jsonRpcUrl = `${ODOO_HOST}/web/dataset/call_kw`;
    const payload = {
        jsonrpc: "2.0",
        method: "call",
        params: {
            model: model,
            method: method,
            args: args,
            kwargs: kwargs,
            db: ODOO_DB,
            uid: odooUid,
            password: ODOO_PASSWORD
        },
        id: reqId
    };

    try {
        const headers = { 'Content-Type': 'application/json' };
        if (odooSessionId) {
            headers['Cookie'] = `session_id=${odooSessionId}`;
        }

        const response = await axios.post(jsonRpcUrl, payload, { headers });

        if (response.data.error) {
            logger.error(`Odoo method ${model}.${method} failed: ${response.data.error.message}`);
            logger.audit("ODOO_API_CALL_FAILED", {
                model: model, method: method, args: args, kwargs: kwargs,
                error: response.data.error.message, details: response.data.error.data
            });
            return { success: false, error: response.data.error };
        }
        return { success: true, result: response.data.result };
    } catch (error) {
        logger.error(`Error calling Odoo method ${model}.${method}: ${error.message}`);
        logger.audit("ODOO_API_CALL_ERROR", { model: model, method: method, error: error.message, details: error.response?.data });
        return { success: false, error: error.message };
    }
};

// --- Unified /execute Endpoint ---
app.post('/execute', async (req, res) => {
    const { action, payload } = req.body;

    logger.info(`Received execute request: Action=${action}`);
    logger.audit("MCP_EXECUTE_RECEIVED", {
        mcp: "mcp-odoo-server",
        action: action,
        payload_snippet: JSON.stringify(payload || {}).substring(0, 100)
    });

    try {
        let odooRes;
        switch (action) {
            case 'fetch_invoices':
                if (!odooUid) {
                    return res.status(200).json({
                        success: true,
                        simulated: true,
                        invoices: [
                            { name: "INV/2026/0001", amount_total: 1200.50, invoice_date: "2026-03-01", state: "posted" },
                            { name: "INV/2026/0002", amount_total: 450.00, invoice_date: "2026-03-03", state: "draft" }
                        ]
                    });
                }
                const { domain: invDomain = [], fields: invFields = [] } = payload;
                odooRes = await callOdooMethod('account.move', 'search_read', [invDomain, invFields]);
                if (odooRes.success) {
                    res.status(200).json({ success: true, invoices: odooRes.result });
                } else {
                    res.status(500).json(odooRes);
                }
                break;
            case 'fetch_expenses':
                const { domain: expDomain = [], fields: expFields = [] } = payload;
                odooRes = await callOdooMethod('account.move', 'search_read', [expDomain, expFields]);
                if (odooRes.success) {
                    res.status(200).json({ success: true, expenses: odooRes.result });
                } else {
                    res.status(500).json(odooRes);
                }
                break;
            case 'create_invoice':
                const invoiceData = payload;
                odooRes = await callOdooMethod('account.move', 'create', [invoiceData]);
                if (odooRes.success) {
                    const postRes = await callOdooMethod('account.move', 'action_post', [[odooRes.result]]);
                    if (postRes.success) {
                        res.status(200).json({ success: true, invoice_id: odooRes.result, message: "Invoice created and validated." });
                    } else {
                        res.status(500).json({ success: false, error: "Invoice created but failed to validate.", details: postRes.error });
                    }
                } else {
                    res.status(500).json(odooRes);
                }
                break;
            case 'fetch_profit_loss':
                // Simplified/Simulated
                res.status(200).json({
                    success: true,
                    report: { period: "Last Month", income: 15000.00, expenses: 8000.00, profit_loss: 7000.00, currency: "USD", disclaimer: "Simulated data. Actual Odoo integration requires specific report calls." }
                });
                break;
            case 'fetch_cash_flow':
                // Simplified/Simulated
                res.status(200).json({
                    success: true,
                    report: { period: "Last Month", cash_in: 16000.00, cash_out: 9000.00, net_cash_flow: 7000.00, currency: "USD", disclaimer: "Simulated data. Actual Odoo integration requires specific report calls." }
                });
                break;
            default:
                const errorMessage = `Unknown action: ${action}`;
                logger.error(errorMessage);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-odoo-server",
                    action: action,
                    reason: errorMessage
                });
                res.status(400).json({ success: false, error: errorMessage });
                break;
        }
    } catch (error) {
        logger.error(`Error processing action ${action}: ${error.message}`);
        logger.audit("MCP_EXECUTE_ERROR", {
            mcp: "mcp-odoo-server",
            action: action,
            error: error.message
        });
        res.status(500).json({ success: false, error: `Error processing action ${action}: ${error.message}` });
    }
});


// --- Server Start ---
app.listen(port, async () => {
    logger.info(`MCP Odoo Server running on http://localhost:${port}`);
    logger.info(`Logging to: ${MCP_LOG_FILE}`);
    
    // Attempt authentication on startup
    const isAuthenticated = await authenticateOdoo();
    if (isAuthenticated) {
        logger.audit("MCP_STARTED", { mcp: "mcp-odoo-server", port: port, status: "authenticated" });
    } else {
        logger.audit("MCP_STARTED", { mcp: "mcp-odoo-server", port: port, status: "unauthenticated" });
        logger.error("Odoo server started but failed to authenticate on startup. Please check .env credentials and Odoo host.");
    }
});
