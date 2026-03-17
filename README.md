# gitDffGEHC

Python MCP server for GitLab, Confluence, Jenkins, and local git forensics workflows.

This project exposes MCP tools that help with:

- Browsing GitLab projects, issues, repositories, and merge requests
- Fetching merge request diffs and comments for review workflows
- Reading Confluence content for implementation or review context
- Accessing Jenkins build information
- Running local git history and code archaeology analysis

## Project Structure

- `src/main.py`: MCP server entry point and tool registration
- `src/gitlab_client.py`: GitLab API integration
- `src/confluence_client.py`: Confluence API integration
- `src/jenkins_client.py`: Jenkins integration
- `src/git_forensics.py`: Local repository history and forensics helpers
- `src/config.py`: Environment and configuration loading

## Requirements

- Python 3.10+
- A virtual environment is recommended
- Credentials for the services you want to use

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root and add the values you need.

Example:

```ini
GITLAB_URL=https://gitlab.example.com
GITLAB_TOKEN=your_gitlab_token
CONFLUENCE_URL=https://your-domain.atlassian.net
CONFLUENCE_USERNAME=you@example.com
CONFLUENCE_API_TOKEN=your_confluence_api_token
JENKINS_URL=https://jenkins.example.com
JENKINS_USERNAME=your_jenkins_username
JENKINS_API_TOKEN=your_jenkins_api_token
```

## Run Locally

```bash
python -m src.main
```

## MCP Configuration

Point your MCP client at the project interpreter and module entry point.

Example:

```json
{
  "mcpServers": {
    "gitDffGEHC": {
      "command": "path/to/python",
      "args": ["-m", "src.main"],
      "env": {
        "PYTHONPATH": "path/to/project"
      }
    }
  }
}
```

See `MCP_TOOLS_GUIDE.md` for a higher-level overview of the available workflows.

## Build

Windows and shell build scripts are included:

- `build.bat`
- `build.sh`

There is also a PyInstaller spec file at `gitlab-mcp.spec` for packaging.