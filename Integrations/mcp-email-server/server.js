// server.js
const express = require('express');
const nodemailer = require('nodemailer');
require('dotenv').config(); // Load environment variables from .env file
const path = require('path');
const fs = require('fs');

const app = express();
const port = process.env.PORT || 3000; // Port for the server

// --- Configuration ---
// Adjust project root calculation for its new location within Integrations/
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


const MCP_LOG_FILE = path.join(LOG_DIR, 'mcp-email-server.log');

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

// Nodemailer transporter setup
const transporter = nodemailer.createTransport({
    host: process.env.EMAIL_HOST,
    port: parseInt(process.env.EMAIL_PORT || '587', 10),
    secure: process.env.EMAIL_SECURE === 'true', // true for 465, false for other ports (like 587 with STARTTLS)
    auth: {
        user: process.env.EMAIL_USER,
        pass: process.env.EMAIL_PASS,
    },
});

// Verify that the transporter can connect to the email service
transporter.verify((error, success) => {
    if (error) {
        logger.error(`SMTP Connection Error: ${error.message}`);
        logger.error("Please check your email credentials and server settings in the .env file.");
        logger.audit("MCP_ERROR", {
            mcp: "mcp-email-server",
            action: "smtp_verify_failed",
            error: error.message
        });
    } else {
        logger.info("Email server is ready to take our messages.");
        logger.audit("MCP_STARTED", { mcp: "mcp-email-server", port: port });
    }
});

// Middleware to parse JSON request bodies
app.use(express.json());

// --- Unified /execute Endpoint ---
app.post('/execute', async (req, res) => {
    const { action, payload } = req.body;

    logger.info(`Received execute request: Action=${action}`);
    logger.audit("MCP_EXECUTE_RECEIVED", {
        mcp: "mcp-email-server",
        action: action,
        payload_snippet: JSON.stringify(payload || {}).substring(0, 100)
    });

    switch (action) {
        case 'send_email':
            const { recipient, subject, body } = payload;
            const senderEmail = process.env.DEFAULT_SENDER_EMAIL;

            logger.info(`Dispatching send_email: To=${recipient}, Subject=${subject}`);

            // Basic Input Validation
            if (!recipient || !subject || !body || !senderEmail) {
                const errorMessage = "Missing required fields: recipient, subject, body, or sender email configuration.";
                logger.error(errorMessage);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-email-server",
                    action: "send_email",
                    reason: errorMessage
                });
                return res.status(400).json({ success: false, error: errorMessage });
            }

            // Professional HTML Template with Indigo Theme
            const htmlTemplate = `
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background-color: #f4f4f9; color: #333; }
                    .container { max-width: 600px; margin: 40px auto; background-color: #ffffff; border-radius: 8px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
                    .header { background-color: #4b0082; color: #ffffff; padding: 30px; text-align: center; }
                    .header h1 { margin: 0; font-size: 24px; font-weight: 600; letter-spacing: 1px; }
                    .content { padding: 40px 30px; line-height: 1.6; color: #4a5568; }
                    .footer { background-color: #e2e8f0; color: #718096; padding: 20px; text-align: center; font-size: 12px; }
                    .btn { display: inline-block; background-color: #4b0082; color: #ffffff; padding: 12px 24px; text-decoration: none; border-radius: 5px; font-weight: bold; margin-top: 20px; }
                    .btn:hover { background-color: #3a006b; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>${process.env.APP_NAME || 'AI Assistant'} Notification</h1>
                    </div>
                    <div class="content">
                        ${body}
                    </div>
                    <div class="footer">
                        <p>&copy; ${new Date().getFullYear()} AI Employee System. All rights reserved.</p>
                        <p>Generated by your Digital Assistant.</p>
                    </div>
                </div>
            </body>
            </html>
            `;

            // Email options for Nodemailer
            const mailOptions = {
                from: `"${process.env.APP_NAME || 'AI Employee'}" <${senderEmail}>`, // Sender address
                to: recipient, // List of receivers
                subject: subject, // Subject line
                html: htmlTemplate, // HTML body
            };

            try {
                const info = await transporter.sendMail(mailOptions);
                logger.info(`Email sent successfully to ${recipient}. Message ID: ${info.messageId}`);
                logger.audit("MCP_EXECUTE_SUCCESS", {
                    mcp: "mcp-email-server",
                    action: "send_email",
                    details: { recipient, subject, messageId: info.messageId }
                });
                res.status(200).json({ success: true, message: 'Email sent successfully.', messageId: info.messageId });
            } catch (error) {
                logger.error(`Failed to send email to ${recipient}. Error: ${error.message}`);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-email-server",
                    action: "send_email",
                    details: { recipient, subject, error: error.message }
                });
                res.status(500).json({ success: false, error: `Failed to send email: ${error.message}` });
            }
            break;
        default:
            const errorMessage = `Unknown action: ${action}`;
            logger.error(errorMessage);
            logger.audit("MCP_EXECUTE_FAILED", {
                mcp: "mcp-email-server",
                action: action,
                reason: errorMessage
            });
            res.status(400).json({ success: false, error: errorMessage });
            break;
    }
});

// --- Server Start ---
app.listen(port, () => {
    logger.info(`MCP Email Server running on http://localhost:${port}`);
    logger.info(`Logging to: ${MCP_LOG_FILE}`);
});