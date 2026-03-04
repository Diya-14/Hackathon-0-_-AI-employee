// server.js
const express = require('express');
const axios = require('axios');
require('dotenv').config(); // Load environment variables from .env file
const path = require('path');
const fs = require('fs');
const OAuth = require('oauth-1.0a');
const CryptoJS = require('crypto-js'); // Make sure this is imported if used directly or for hash_function

const app = express();
const port = process.env.PORT || 3004; // Using port 3004 to avoid conflicts

// --- Configuration ---
// Adjust project root calculation for its new location within Integrations/
const PROJECT_ROOT = path.join(__dirname, '..', '..');
const LOG_DIR = path.join(PROJECT_ROOT, 'Business', 'Vault', 'Logs'); // Log file in Business Vault
const AUDIT_LOG_FILE = path.join(PROJECT_ROOT, 'Audit', 'audit_log.jsonl'); // Central audit log

// Twitter Credentials from .env
const TWITTER_CONSUMER_KEY = process.env.TWITTER_CONSUMER_KEY;
const TWITTER_CONSUMER_SECRET = process.env.TWITTER_CONSUMER_SECRET;
const TWITTER_ACCESS_TOKEN = process.env.TWITTER_ACCESS_TOKEN;
const TWITTER_ACCESS_TOKEN_SECRET = process.env.TWITTER_ACCESS_TOKEN_SECRET;
const TWITTER_BEARER_TOKEN = process.env.TWITTER_BEARER_TOKEN; // App-only bearer token for public read access


const TWITTER_API_VERSION = process.env.TWITTER_API_VERSION || '2';
const TWITTER_API_BASE_URL = `https://api.twitter.com/${TWITTER_API_VERSION}`; // API v2 endpoint

// Ensure log directories exist
const ensureDirectoryExists = (dirPath) => {
    if (!fs.existsSync(dirPath)){
        fs.makedirs(dirPath, { recursive: true });
    }
};
ensureDirectoryExists(LOG_DIR);
ensureDirectoryExists(path.dirname(AUDIT_LOG_FILE));


const MCP_LOG_FILE = path.join(LOG_DIR, 'mcp-twitter-server.log');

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

// --- Twitter API v2 Helpers ---
const oauth = OAuth({
    consumer: {
        key: TWITTER_CONSUMER_KEY,
        secret: TWITTER_CONSUMER_SECRET
    },
    signature_method: 'HMAC-SHA1',
    hash_function: (base_string, key) => CryptoJS.HmacSHA1(base_string, key).toString(CryptoJS.enc.Base64)
});

const token = {
    key: TWITTER_ACCESS_TOKEN,
    secret: TWITTER_ACCESS_TOKEN_SECRET
};

const verifyCredentials = (needsWriteAccess = false) => {
    if (!TWITTER_CONSUMER_KEY || !TWITTER_CONSUMER_SECRET) {
        logger.error("Twitter App credentials (Consumer Key/Secret) are missing in .env.");
        logger.audit("TWITTER_ERROR", {
            action: "credentials_missing",
            reason: "Missing Consumer Key/Secret"
        });
        return false;
    }
    if (needsWriteAccess && (!TWITTER_ACCESS_TOKEN || !TWITTER_ACCESS_TOKEN_SECRET)) {
        logger.error("Twitter User Access Tokens (Access Token/Secret) are missing for write operations in .env.");
        logger.audit("TWITTER_ERROR", {
            action: "credentials_missing",
            reason: "Missing User Access Tokens for write"
        });
        return false;
    }
    if (!needsWriteAccess && !TWITTER_BEARER_TOKEN && (!TWITTER_ACCESS_TOKEN || !TWITTER_ACCESS_TOKEN_SECRET)) {
        logger.error("Twitter Bearer Token or User Access Tokens are missing for read operations in .env.");
        logger.audit("TWITTER_ERROR", {
            action: "credentials_missing",
            reason: "Missing Bearer Token or User Access Tokens for read"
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
        mcp: "mcp-twitter-server",
        action: action,
        payload_snippet: JSON.stringify(payload || {}).substring(0, 100)
    });

    const isSimulated = !verifyCredentials(false);
    if (isSimulated) {
        logger.info(`Running in SIMULATED MODE for action: ${action}`);
    }

    try {
        switch (action) {
            case 'post_tweet':
                const { text } = payload;
                if (!text) {
                    return res.status(400).json({ success: false, error: "Text is required for posting a tweet." });
                }

                if (isSimulated) {
                    return res.status(200).json({
                        success: true,
                        simulated: true,
                        tweet: { id: "sim_tweet_" + Date.now(), text: text }
                    });
                }

                if (!verifyCredentials(true)) { // Needs write access
                    return res.status(500).json({ success: false, error: "Twitter API credentials for write access missing." });
                }
                
                const postRequestData = {
                    url: `${TWITTER_API_BASE_URL}/tweets`,
                    method: 'POST',
                    data: { "text": text }
                };

                const postAuthHeader = oauth.toHeader(oauth.authorize(postRequestData, token));
                
                const postResponse = await axios.post(postRequestData.url, postRequestData.data, {
                    headers: {
                        ...postAuthHeader,
                        'Content-Type': 'application/json'
                    }
                });
                
                logger.audit("MCP_EXECUTE_SUCCESS", { action: "post_tweet", tweet_id: postResponse.data.data.id });
                res.status(200).json({ success: true, tweet: postResponse.data.data });
                break;

            case 'fetch_recent_tweets':
                if (isSimulated) {
                    return res.status(200).json({
                        success: true,
                        simulated: true,
                        tweets: [
                            { id: "sim_1", text: "AI is the future! #Automation", created_at: new Date().toISOString() },
                            { id: "sim_2", text: "Just automated my entire business. #Efficiency", created_at: new Date().toISOString() }
                        ]
                    });
                }
                if (!verifyCredentials(false)) { // Read access only
                    return res.status(500).json({ success: false, error: "Twitter API credentials for read access missing." });
                }
                const { user_id, limit = 5 } = payload;
                if (!user_id) {
                    return res.status(400).json({ success: false, error: "user_id is required to fetch recent tweets." });
                }
                
                const tweetsUrl = `${TWITTER_API_BASE_URL}/users/${user_id}/tweets`;
                const tweetsParams = {
                    'tweet.fields': 'created_at,author_id,public_metrics,lang',
                    'max_results': limit
                };

                const tweetsHeaders = TWITTER_BEARER_TOKEN ? { 'Authorization': `Bearer ${TWITTER_BEARER_TOKEN}` } : oauth.toHeader(oauth.authorize({ url: tweetsUrl, method: 'GET', data: tweetsParams }, token));

                const tweetsResponse = await axios.get(tweetsUrl, { headers: tweetsHeaders, params: tweetsParams });
                
                logger.audit("MCP_EXECUTE_SUCCESS", { action: "fetch_recent_tweets", count: tweetsResponse.data.data?.length || 0 });
                res.status(200).json({ success: true, tweets: tweetsResponse.data.data || [] });
                break;

            case 'generate_engagement_summary':
                if (!verifyCredentials(false)) { // Read access only
                    return res.status(500).json({ success: false, error: "Twitter API credentials for read access missing." });
                }
                const { user_id: summary_user_id, limit: summary_limit = 10 } = payload;
                if (!summary_user_id) {
                    return res.status(400).json({ success: false, error: "user_id is required for engagement summary." });
                }

                const summaryTweetsUrl = `${TWITTER_API_BASE_URL}/users/${summary_user_id}/tweets`;
                const summaryTweetsParams = {
                    'tweet.fields': 'public_metrics',
                    'max_results': summary_limit
                };
                const summaryTweetsHeaders = TWITTER_BEARER_TOKEN ? { 'Authorization': `Bearer ${TWITTER_BEARER_TOKEN}` } : oauth.toHeader(oauth.authorize({ url: summaryTweetsUrl, method: 'GET', data: summaryTweetsParams }, token));
                
                const summaryTweetsResponse = await axios.get(summaryTweetsUrl, { headers: summaryTweetsHeaders, params: summaryTweetsParams });
                const tweets = summaryTweetsResponse.data.data || [];

                let totalLikes = 0;
                let totalRetweets = 0;
                let totalReplies = 0;
                let totalQuotes = 0;
                let summaryTweetsCount = 0;

                tweets.forEach(tweet => {
                    if (tweet.public_metrics) {
                        totalLikes += tweet.public_metrics.like_count || 0;
                        totalRetweets += tweet.public_metrics.retweet_count || 0;
                        totalReplies += tweet.public_metrics.reply_count || 0;
                        totalQuotes += tweet.public_metrics.quote_count || 0;
                        summaryTweetsCount++;
                    }
                });

                const summary = {
                    analyzed_tweets_count: summaryTweetsCount,
                    total_likes: totalLikes,
                    total_retweets: totalRetweets,
                    total_replies: totalReplies,
                    total_quotes: totalQuotes,
                    average_likes_per_tweet: summaryTweetsCount > 0 ? (totalLikes / summaryTweetsCount).toFixed(2) : 0,
                    average_retweets_per_tweet: summaryTweetsCount > 0 ? (totalRetweets / summaryTweetsCount).toFixed(2) : 0,
                    disclaimer: "Summary based on recent public metrics of user's tweets. For deeper insights, consider historical data and more advanced metrics."
                };
                
                logger.audit("MCP_EXECUTE_SUCCESS", { action: "generate_engagement_summary", user_id: summary_user_id, summary: summary });
                res.status(200).json({ success: true, summary: summary });
                break;

            default:
                const errorMessage = `Unknown action: ${action}`;
                logger.error(errorMessage);
                logger.audit("MCP_EXECUTE_FAILED", {
                    mcp: "mcp-twitter-server",
                    action: action,
                    reason: errorMessage
                });
                res.status(400).json({ success: false, error: errorMessage });
                break;
        }
    } catch (error) {
        logger.error(`Error processing action ${action}: ${error.message}`);
        logger.audit("MCP_EXECUTE_ERROR", {
            mcp: "mcp-twitter-server",
            action: action,
            error: error.message
        });
        res.status(500).json({ success: false, error: `Error processing action ${action}: ${error.message}` });
    }
});


// --- Server Start ---
app.listen(port, () => {
    logger.info(`MCP Twitter Server running on http://localhost:${port}`);
    logger.info(`Logging to: ${MCP_LOG_FILE}`);
    
    if (verifyCredentials(false)) { // Check read credentials on startup
        logger.audit("MCP_STARTED", { mcp: "mcp-twitter-server", port: port, status: "credentials_ok" });
    } else {
        logger.audit("MCP_STARTED", { mcp: "mcp-twitter-server", port: port, status: "credentials_missing_or_invalid" });
        logger.error("Twitter server started but credentials are not fully configured or invalid. Please check .env file.");
    }
});