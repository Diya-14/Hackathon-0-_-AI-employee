# Agent Skill: Generate Meta Post (Facebook/Instagram)
**ID:** BIZ-SKL-004 | **Category:** Marketing | **Status:** Operational

## 1. Purpose
To create and publish messages, links, or images to connected Meta (Facebook/Instagram) accounts.

## 2. When to Use
- Triggered by tasks requiring social media updates.
- Can be invoked manually for ad-hoc posting.
- Always precedes an approval step for sensitive content.

## 3. Logic
This skill utilizes the `mcp-meta-server` to perform the following actions:

1.  **Draft Content:** Prepare the message, link, and/or image URL for the post.
2.  **Request Approval:** Submit the content to the human-in-the-loop approval workflow.
3.  **Post Message:** Publish the approved content to specified Meta platforms (Facebook Page, Instagram Business Account).
    *   Instagram posts require an `image_url`.

All interactions are logged to the central audit system.

## 4. Input Parameters (Examples)
- **message:** "Check out our new AI features!"
- **link:** "https://yourwebsite.com/new-features"
- **image_url:** "https://yourwebsite.com/image.jpg"
- **post_to_fb:** `true` / `false`
- **post_to_ig:** `true` / `false`

## 5. Output
- Confirmation of successful posting or error details.
- Audit log entries for all Meta interactions.
