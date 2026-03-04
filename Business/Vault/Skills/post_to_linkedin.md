# Agent Skill: Post to LinkedIn
**ID:** SKL-004 | **Category:** Marketing | **Status:** Operational

## 1. Purpose
To publish approved content to a LinkedIn profile (simulated) via the Central MCP Manager.

## 2. When to Use
- Triggered when a plan step requires "Post to LinkedIn".
- **Pre-requisite:** Content must be approved by a human.

## 3. Logic
1.  **Get Content:** Retrieve the approved text from the task or plan.
2.  **Execute via MCPManager:** Call `MCPManager.execute_action("linkedin", "post_update", {"content": <approved_content>})`.
3.  **Verify:** Check the structured JSON response from `MCPManager` for `success: true`.
4.  **Log:** The `MCPManager` will handle logging the action.

## 4. Output
- A structured JSON response indicating the success or failure of the post.
- The LinkedIn content will be simulated as a new entry in the social media log and outbox by the `linkedin_api.py`.
