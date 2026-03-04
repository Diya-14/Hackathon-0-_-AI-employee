// server.js
const express = require('express');
const path = require('path');
const fs = require('fs');

const app = express();
const port = process.env.PORT || 3001; // Using port 3001 to avoid conflict with email server

// --- Configuration ---
// Adjust project root calculation to find the main project root
const PROJECT_ROOT = path.join(__dirname, '..', '..');
const LOG_DIR = path.join(PROJECT_ROOT, 'Business', 'Vault', 'Logs'); // Log file in Business Vault
const AUDIT_LOG_FILE = path.join(PROJECT_ROOT, 'Audit', 'audit_log.jsonl'); // Central audit log

// Ensure log directories exist
const ensureDirectoryExists = (dirPath) => {
    if (!fs.existsSync(dirPath)){
        fs.mkdirSync(dirPath, { recursive: true });
    }
};
ensureDirectoryExists(LOG_DIR);
ensureDirectoryExists(path.dirname(AUDIT_LOG_FILE));


const MCP_LOG_FILE = path.join(LOG_DIR, 'mcp-calendar-server.log');

// Custom logger to write to file and console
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


// Middleware to parse JSON request bodies
app.use(express.json());

// --- Unified /execute Endpoint ---
app.post('/execute', async (req, res) => {
    const { action, payload } = req.body;

    logger.info(`Received execute request: Action=${action}`);
    logger.audit("MCP_EXECUTE_RECEIVED", {
        mcp: "mcp-calendar-server",
        action: action,
        payload_snippet: JSON.stringify(payload || {}).substring(0, 100)
    });

    switch (action) {
        case 'add_event':
            const { title, date, time, duration, description, participants } = payload;

            logger.info(`Dispatching add_event: Title=${title}, Date=${date}`);

            // Basic Input Validation
            if (!title || !date) {
                const errorMessage = "Missing required fields: title or date.";
                logger.error(errorMessage);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-calendar-server",
                    action: "add_event",
                    reason: errorMessage
                });
                return res.status(400).json({ success: false, error: errorMessage });
            }

            try {
                // Simulate adding event to a calendar system
                const eventId = `cal_event_${Date.now()}`;
                const simulatedEvent = {
                    id: eventId,
                    title, date, time, duration, description, participants,
                    status: "scheduled"
                };

                logger.info(`Simulated event added: ${JSON.stringify(simulatedEvent)}`);
                logger.audit("MCP_EXECUTE_SUCCESS", {
                    mcp: "mcp-calendar-server",
                    action: "add_event",
                    details: simulatedEvent
                });
                res.status(200).json({ success: true, message: 'Calendar event simulated successfully.', eventId: eventId });
            } catch (error) {
                logger.error(`Failed to simulate calendar event. Error: ${error.message}`);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-calendar-server",
                    action: "add_event",
                    reason: error.message
                });
                res.status(500).json({ success: false, error: `Failed to simulate calendar event: ${error.message}` });
            }
            break;
        default:
            const errorMessage = `Unknown action: ${action}`;
            logger.error(errorMessage);
            logger.audit("MCP_EXECUTE_FAILED", {
                mcp: "mcp-calendar-server",
                action: action,
                reason: errorMessage
            });
            res.status(400).json({ success: false, error: errorMessage });
            break;
    }
});

// --- Server Start ---
app.listen(port, () => {
    logger.info(`MCP Calendar Server running on http://localhost:${port}`);
    logger.info(`Logging to: ${MCP_LOG_FILE}`);
    logger.audit("MCP_STARTED", { mcp: "mcp-calendar-server", port: port });
});