# 🚀 Your Supercharged MCP Toolkit
**Unlock the power of GitLab & Confluence directly inside VS Code!**

Welcome to your new developer assistant. This MCP server connects your AI context to your real work environment.

---

## 🛠️ What Can It Do?

### 1. 🦊 GitLab Code Reviewer
Stop context-switching to the browser to see diffs.
*   **Diff Fetcher**: Get the raw code changes of any Merge Request.
*   **Discussion Reader**: Read previous comments to avoid repeating feedback.

**Example Prompt:**
> "Review the changes in this MR: `https://gitlab.../merge_requests/123`, check the comments, and suggest improvements."

### 2. 📘 Confluence Knowledge Base (New!)
Your AI now has access to your team's documentation. Don't guess—verify against your wiki.
*   **Smart Search**: Find relevant pages by keyword.
*   **Context Aware**: Retrieve guidelines, architectural decisions, and onboarding docs.
*   **Direct Access**: Have a URL? Use the tool to read `https://ge-hc.atlassian.net/.../Import+Export` directly.

**Example Prompt:**
> "I need to implement the new logging standard. Search Confluence for 'logging guidelines' and tell me the requirements."
> "Here is a page URL: `.../pages/123/Title`. Read it and summarize the key points."

---


## ⚡ Quick Setup (VS Code)

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure Secrets**:
    Create a `.env` file (if you haven't already) and add your keys:
    ```ini
    GITLAB_URL=...
    GITLAB_TOKEN=...
    CONFLUENCE_URL=...
    CONFLUENCE_USERNAME=...
    CONFLUENCE_API_TOKEN=...
    ```

3.  **Connect to VS Code**:
    Edit your **MCP Config** (Command Palette -> "MCP: Configure MCP Servers") and add:
    ```json
    {
      "mcpServers": {
        "dev-assistant": {
          "command": "path/to/venv/python.exe",
          "args": ["-m", "src.main"],
          "env": {
             "PYTHONPATH": "path/to/project_root"
          }
        }
      }
    }
    ```
    *(Note: If you use the portable setup script, this JSON is generated for you!)*

---

## 🎯 Pro Tips
*   **Be Specific**: When searching Confluence, use specific terms like "Project X API" instead of just "API".
*   **Combine Powers**: "Check the MR diff and see if it aligns with the 'Project X Style Guide' on Confluence."

**Enjoy your enhanced coding workflow!** 🚀
