// server.js
const express = require('express');
const axios = require('axios');
require('dotenv').config(); // Load environment variables from .env file
const path = require('path');
const fs = require('fs');

const app = express();
const port = process.env.PORT || 3003; // Using port 3003 to avoid conflicts

// --- Configuration ---
// Adjust project root calculation for its new location within Integrations/
const PROJECT_ROOT = path.join(__dirname, '..', '..');
const LOG_DIR = path.join(PROJECT_ROOT, 'Business', 'Vault', 'Logs'); // Log file in Business Vault
const AUDIT_LOG_FILE = path.join(PROJECT_ROOT, 'Audit', 'audit_log.jsonl'); // Central audit log

// Meta Credentials from .env
const META_APP_ID = process.env.META_APP_ID;
const META_APP_SECRET = process.env.META_APP_SECRET;
const META_USER_ACCESS_TOKEN = process.env.META_USER_ACCESS_TOKEN; // User token with required permissions
const META_PAGE_ID = process.env.META_PAGE_ID; // The Facebook Page ID
const META_PAGE_ACCESS_TOKEN = process.env.META_PAGE_ACCESS_TOKEN; // Page-specific access token

const GRAPH_API_VERSION = process.env.GRAPH_API_VERSION || 'v19.0';
const GRAPH_API_BASE_URL = `https://graph.facebook.com/${GRAPH_API_VERSION}`;


// Ensure log directories exist
const ensureDirectoryExists = (dirPath) => {
    if (!fs.existsSync(dirPath)){
        fs.makedirs(dirPath, { recursive: true });
    }
};
ensureDirectoryExists(LOG_DIR);
ensureDirectoryExists(path.dirname(AUDIT_LOG_FILE));


const MCP_LOG_FILE = path.join(LOG_DIR, 'mcp-meta-server.log');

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

// Middleware to parse JSON request bodies
app.use(express.json());

// --- Meta Graph API Helpers ---
const verifyCredentials = () => {
    if (!META_APP_ID || !META_APP_SECRET || !META_USER_ACCESS_TOKEN || !META_PAGE_ID || !META_PAGE_ACCESS_TOKEN) {
        logger.error("Meta credentials are not fully configured in .env file.");
        logger.audit("META_ERROR", {
            action: "credentials_missing",
            reason: "Missing Meta API credentials in .env"
        });
        return false;
    }
    return true;
};

// --- Unified /execute Endpoint ---
app.post('/execute', async (req, res) => {
    const { action, payload } = req.body;

    logger.info(`Received execute request: Action=${action}`);
    logger.audit("MCP_EXECUTE_RECEIVED", {
        mcp: "mcp-meta-server",
        action: action,
        payload_snippet: JSON.stringify(payload || {}).substring(0, 100)
    });

    const isSimulated = !verifyCredentials();
    if (isSimulated) {
        logger.info(`Running in SIMULATED MODE for action: ${action}`);
    }

    try {
        switch (action) {
            case 'post_message':
                const { message, link, image_url, post_to_fb, post_to_ig } = payload;
                
                if (!message && !image_url) {
                    return res.status(400).json({ success: false, error: "Message or image_url is required for posting." });
                }

                if (isSimulated) {
                    return res.status(200).json({
                        success: true,
                        simulated: true,
                        message: "Post simulated successfully.",
                        results: {
                            facebook: post_to_fb ? { success: true, post_id: "sim_fb_" + Date.now() } : null,
                            instagram: post_to_ig ? { success: true, post_id: "sim_ig_" + Date.now() } : null
                        }
                    });
                }

                if (!post_to_fb && !post_to_ig) {
                    return res.status(400).json({ success: false, error: "Must specify to post_to_fb or post_to_ig (or both)." });
                }

                let results = { facebook: null, instagram: null };

                // --- Post to Facebook Page ---
                if (post_to_fb) {
                    try {
                        const fbPostUrl = `${GRAPH_API_BASE_URL}/${META_PAGE_ID}/feed`;
                        const fbPayload = { message, link, access_token: META_PAGE_ACCESS_TOKEN };
                        const fbResponse = await axios.post(fbPostUrl, fbPayload);
                        results.facebook = { success: true, post_id: fbResponse.data.id };
                        logger.audit("MCP_EXECUTE_SUCCESS", { action: "post_message_facebook", post_id: fbResponse.data.id });
                    } catch (error) {
                        results.facebook = { success: false, error: error.response?.data?.error || error.message };
                        logger.error(`Error posting to Facebook: ${error.message}`);
                        logger.audit("MCP_EXECUTE_FAILED", { action: "post_message_facebook", error: error.message, details: error.response?.data });
                    }
                }

                // --- Post to Instagram Business Account ---
                if (post_to_ig) {
                    if (!image_url) {
                        results.instagram = { success: false, error: "Image URL is required for Instagram posts." };
                        logger.error("Instagram post attempted without image_url.");
                    } else {
                        try {
                            const igContainerUrl = `${GRAPH_API_BASE_URL}/${META_PAGE_ID}/media`;
                            const igContainerPayload = {
                                image_url: image_url,
                                caption: message || '',
                                access_token: META_PAGE_ACCESS_TOKEN
                            };
                            const containerResponse = await axios.post(igContainerUrl, igContainerPayload);
                            const creationId = containerResponse.data.id;
                            
                            const igPublishUrl = `${GRAPH_API_BASE_URL}/${META_PAGE_ID}/media_publish`;
                            const igPublishPayload = {
                                creation_id: creationId,
                                access_token: META_PAGE_ACCESS_TOKEN
                            };
                            const publishResponse = await axios.post(igPublishUrl, igPublishPayload);
                            results.instagram = { success: true, post_id: publishResponse.data.id };
                            logger.audit("MCP_EXECUTE_SUCCESS", { action: "post_message_instagram", post_id: publishResponse.data.id });

                        } catch (error) {
                            results.instagram = { success: false, error: error.response?.data?.error || error.message };
                            logger.error(`Error posting to Instagram: ${error.message}`);
                            logger.audit("MCP_EXECUTE_FAILED", { action: "post_message_instagram", error: error.message, details: error.response?.data });
                        }
                    }
                }

                if ((results.facebook && results.facebook.success) || (results.instagram && results.instagram.success)) {
                    res.status(200).json({ success: true, message: "Post attempt successful.", results });
                } else {
                    res.status(500).json({ success: false, message: "All post attempts failed.", results });
                }
                break;

            case 'fetch_recent_posts':
                if (isSimulated) {
                    return res.status(200).json({
                        success: true,
                        simulated: true,
                        posts: [
                            { id: "sim_1", message: "Hello from Simulated Meta!", created_time: new Date().toISOString() },
                            { id: "sim_2", message: "Building an AI Employee #GoldTier", created_time: new Date().toISOString() }
                        ]
                    });
                }
                const limit = payload.limit || 5;
                const postsUrl = `${GRAPH_API_BASE_URL}/${META_PAGE_ID}/posts`;
                const params = {
                    fields: 'id,message,created_time,likes.summary(true),comments.summary(true),shares',
                    access_token: META_PAGE_ACCESS_TOKEN,
                    limit: limit
                };
                const response = await axios.get(postsUrl, { params });
                logger.audit("MCP_EXECUTE_SUCCESS", { action: "fetch_recent_posts", count: response.data.data.length });
                res.status(200).json({ success: true, posts: response.data.data });
                break;

            case 'generate_performance_summary':
                const insightsUrl = `${GRAPH_API_BASE_URL}/${META_PAGE_ID}/insights`;
                const insightsParams = {
                    metric: 'page_post_engagements,page_impressions_unique',
                    period: 'week',
                    access_token: META_PAGE_ACCESS_TOKEN
                };
                const insightsResponse = await axios.get(insightsUrl, { params: insightsParams });
                logger.audit("MCP_EXECUTE_SUCCESS", { action: "generate_performance_summary", data_count: insightsResponse.data.data.length });
                res.status(200).json({ success: true, summary: insightsResponse.data.data, disclaimer: "Simplified summary." });
                break;

            default:
                const errorMessage = `Unknown action: ${action}`;
                logger.error(errorMessage);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-meta-server",
                    action: action,
                    reason: errorMessage
                });
                res.status(400).json({ success: false, error: errorMessage });
                break;
        }
    } catch (error) {
        logger.error(`Error processing action ${action}: ${error.message}`);
        logger.audit("MCP_EXECUTE_ERROR", {
            mcp: "mcp-meta-server",
            action: action,
            error: error.message
        });
        res.status(500).json({ success: false, error: `Error processing action ${action}: ${error.message}` });
    }
});


// --- Server Start ---
app.listen(port, () => {
    logger.info(`MCP Meta Server running on http://localhost:${port}`);
    logger.info(`Logging to: ${MCP_LOG_FILE}`);
    
    if (verifyCredentials()) {
        logger.audit("MCP_STARTED", { mcp: "mcp-meta-server", port: port, status: "credentials_ok" });
    } else {
        logger.audit("MCP_STARTED", { mcp: "mcp-meta-server", port: port, status: "credentials_missing" });
        logger.error("Meta server started but credentials are not fully configured. Please check .env file.");
    }
});