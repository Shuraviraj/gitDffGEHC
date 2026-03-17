from typing import Any
import mcp.types as types
from mcp.server import Server, NotificationOptions
from mcp.server.stdio import stdio_server

from src.gitlab_client import GitLabClient
from src.confluence_client import ConfluenceClient
from src.jenkins_client import JenkinsClient
from src.git_forensics import CodeArchaeologist
from src.utils import parse_mr_url
import os

# Initialize clients
try:
    gitlab_client = GitLabClient()
except Exception as e:
    print(f"Error initializing GitLab client: {e}")
    gitlab_client = None

try:
    confluence_client = ConfluenceClient()
except Exception as e:
    print(f"Error initializing Confluence client: {e}")
    confluence_client = None

try:
    jenkins_client = JenkinsClient()
except Exception as e:
    print(f"Error initializing Jenkins client: {e}")
    jenkins_client = None

# Initialize Code Archaeologist
# We assume the server is running in a way that it can access the repo we want to analyze.
# For simplicity in this setup, we'll try to use the current working directory or a configured path.
# In a real VSCode MCP setup, the "workspace" path is often dynamic, but for this standalone server,
# we might need to rely on the user passing absolute paths, or search from CWD.
try:
    forensics = CodeArchaeologist(os.getcwd())
except Exception as e:
    print(f"Error initializing Code Archaeologist: {e}")
    forensics = None

server = Server("gitlab-code-reviewer")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        # --- Projects & Repository ---
        types.Tool(
            name="list_projects",
            description="List GitLab projects with optional search.",
            inputSchema={
                "type": "object",
                "properties": {
                    "search": {"type": "string", "description": "Search query for project name"},
                    "limit": {"type": "integer", "description": "Max results (default 20)"}
                }
            }
        ),
        types.Tool(
            name="get_project",
            description="Get details of a specific project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path (namespace/project)"}
                },
                "required": ["project_id"]
            }
        ),
        types.Tool(
            name="get_repository_tree",
            description="List files and directories in a project repository.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "path": {"type": "string", "description": "Path inside repo (default root)"},
                    "ref": {"type": "string", "description": "Branch or tag (default master)"}
                },
                "required": ["project_id"]
            }
        ),
        types.Tool(
            name="get_file_content",
            description="Get raw content of a file from the repository.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "file_path": {"type": "string", "description": "Full path to file"},
                    "ref": {"type": "string", "description": "Branch or tag (default master)"}
                },
                "required": ["project_id", "file_path"]
            }
        ),
        # --- Merge Requests ---
        types.Tool(
            name="list_merge_requests",
            description="List Merge Requests for a project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "state": {"type": "string", "description": "State: opened, closed, merged, all (default opened)"},
                    "limit": {"type": "integer", "description": "Max results"}
                },
                "required": ["project_id"]
            }
        ),
        types.Tool(
            name="get_merge_request",
            description="Get details of a specific Merge Request.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "mr_iid": {"type": "integer", "description": "MR internal ID (e.g. 1)"}
                },
                "required": ["project_id", "mr_iid"]
            }
        ),
        types.Tool(
            name="create_merge_request",
            description="Create a new Merge Request.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "source_branch": {"type": "string", "description": "Source branch name"},
                    "target_branch": {"type": "string", "description": "Target branch name"},
                    "title": {"type": "string", "description": "MR Title"},
                    "description": {"type": "string", "description": "MR Description"}
                },
                "required": ["project_id", "source_branch", "target_branch", "title"]
            }
        ),
        types.Tool(
            name="update_merge_request",
            description="Update an existing Merge Request.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "mr_iid": {"type": "integer", "description": "MR IID"},
                    "title": {"type": "string", "description": "New Title"},
                    "description": {"type": "string", "description": "New Description"},
                    "state_event": {"type": "string", "description": "close or reopen"}
                },
                "required": ["project_id", "mr_iid"]
            }
        ),
        types.Tool(
            name="merge_merge_request",
            description="Merge an open Merge Request.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "mr_iid": {"type": "integer", "description": "MR IID"}
                },
                "required": ["project_id", "mr_iid"]
            }
        ),
        types.Tool(
            name="create_merge_request_note",
            description="Add a comment to a Merge Request.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "mr_iid": {"type": "integer", "description": "MR IID"},
                    "body": {"type": "string", "description": "Comment body"}
                },
                "required": ["project_id", "mr_iid", "body"]
            }
        ),
        types.Tool(
            name="get_merge_request_diff",
            description="Fetch the diff of a specific Merge Request from GitLab. You can provide either a full URL (recommended) or explicit project_id and mr_iid.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full URL of the Merge Request"},
                    "project_id": {"type": "string", "description": "The Project ID or path"},
                    "mr_iid": {"type": "string", "description": "The IID of the Merge Request"}
                },
                "required": []
            }
        ),
        types.Tool(
            name="get_merge_request_comments",
            description="Fetch review comments/discussions for a specific Merge Request.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full URL of the Merge Request"},
                    "project_id": {"type": "string", "description": "The Project ID or path"},
                    "mr_iid": {"type": "string", "description": "The IID of the Merge Request"}
                },
                "required": []
            }
        ),
        # --- Issues ---
        types.Tool(
            name="list_issues",
            description="List issues in a project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "state": {"type": "string", "description": "opened, closed, all"},
                    "limit": {"type": "integer", "description": "Max results"}
                },
                "required": ["project_id"]
            }
        ),
        types.Tool(
            name="get_issue",
            description="Get details of a specific issue.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "issue_iid": {"type": "integer", "description": "Issue IID"}
                },
                "required": ["project_id", "issue_iid"]
            }
        ),
        types.Tool(
            name="create_issue",
            description="Create a new issue.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "title": {"type": "string", "description": "Issue Title"},
                    "description": {"type": "string", "description": "Issue Description"}
                },
                "required": ["project_id", "title"]
            }
        ),
        types.Tool(
            name="update_issue",
            description="Update an existing issue.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "issue_iid": {"type": "integer", "description": "Issue IID"},
                    "title": {"type": "string", "description": "New Title"},
                    "description": {"type": "string", "description": "New Description"},
                    "state_event": {"type": "string", "description": "close or reopen"}
                },
                "required": ["project_id", "issue_iid"]
            }
        ),
        types.Tool(
            name="create_issue_note",
            description="Add a comment to an issue.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "issue_iid": {"type": "integer", "description": "Issue IID"},
                    "body": {"type": "string", "description": "Comment body"}
                },
                "required": ["project_id", "issue_iid", "body"]
            }
        ),
        # --- Pipelines ---
        types.Tool(
            name="list_pipelines",
            description="List pipelines for a project.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "Project ID or path"},
                    "limit": {"type": "integer", "description": "Max results"}
                },
                "required": ["project_id"]
            }
        ),
        # --- Other Tools ---
        types.Tool(
            name="search_confluence_pages",
            description="Search specific keywords in Confluence to retrieve relevant documentation pages.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Keywords or search term to find in Confluence."}
                },
                "required": ["query"]
            }
        ),
        types.Tool(
            name="get_confluence_page",
            description="Get the full content of a Confluence page using its URL or Page ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full URL of the Confluence page"},
                    "page_id": {"type": "string", "description": "The ID of the page"}
                },
                "required": []
            }
        ),
        types.Tool(
            name="get_jenkins_build_log",
            description="Fetch the console output log for a specific Jenkins build using its full URL. Useful for RCA of build failures.",
            inputSchema={
                "type": "object",
                "properties": {
                    "build_url": {"type": "string", "description": "Full URL of the Jenkins build (e.g. 'https://jenkins.../job/MyJob/123/')"}
                },
                "required": ["build_url"]
            }
        ),
        types.Tool(
            name="get_jenkins_build_status",
            description="Fetch the status and details of a specific Jenkins build.",
            inputSchema={
                "type": "object",
                "properties": {
                    "build_url": {"type": "string", "description": "Full URL of the Jenkins build"}
                },
                "required": ["build_url"]
            }
        ),
        types.Tool(
            name="investigate_code_history",
            description="Performs deep 'archaeology' on a specific section of code. Traces line history, authorship, and patterns (e.g. 'Friday deploys').",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Absolute path to the file to investigate."},
                    "start_line": {"type": "integer", "description": "Starting line number (1-based)."},
                    "end_line": {"type": "integer", "description": "Ending line number (optional, defaults to start_line)."}
                },
                "required": ["file_path", "start_line"]
            }
        ),
        types.Tool(
            name="get_gitlab_file_blame",
            description="Fetch git blame/authorship for a remote file in GitLab. Useful for finding who wrote specific lines in an MR.",
            inputSchema={
                "type": "object",
                "properties": {
                    "project_id": {"type": "string", "description": "The Project ID or 'namespace/project_name'"},
                    "file_path": {"type": "string", "description": "Path to the file inside the repo"},
                    "ref": {"type": "string", "description": "Branch, tag or commit SHA (default 'master')"},
                    "start_line": {"type": "integer", "description": "Start line"},
                    "end_line": {"type": "integer", "description": "End line"}
                },
                "required": ["project_id", "file_path"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict[str, Any] | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    
    if name == "get_confluence_page":
        if not confluence_client:
            return [types.TextContent(type="text", text="Confluence client not initialized.")]
        if not arguments:
             return [types.TextContent(type="text", text="Error: No arguments provided.")]
        
        url = arguments.get("url")
        page_id = arguments.get("page_id")
        
        target = url if url else page_id
        if not target:
             return [types.TextContent(type="text", text="Error: Provide 'url' or 'page_id'.")]
             
        content = confluence_client.get_page_content(target)
        return [types.TextContent(type="text", text=content)]

    # --- Project & Repository Tools ---
    elif name == "list_projects":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        search = arguments.get("search")
        limit = arguments.get("limit", 20)
        return [types.TextContent(type="text", text=gitlab_client.list_projects(search, limit))]

    elif name == "get_project":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments: return [types.TextContent(type="text", text="Error: 'project_id' is required.")]
        return [types.TextContent(type="text", text=gitlab_client.get_project(arguments["project_id"]))]

    elif name == "get_repository_tree":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments: return [types.TextContent(type="text", text="Error: 'project_id' is required.")]
        return [types.TextContent(type="text", text=gitlab_client.get_repository_tree(
            arguments["project_id"], 
            arguments.get("path", "/"), 
            arguments.get("ref", "master")
        ))]

    elif name == "get_file_content":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "file_path" not in arguments: 
            return [types.TextContent(type="text", text="Error: 'project_id' and 'file_path' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.get_file_content(
            arguments["project_id"], 
            arguments["file_path"], 
            arguments.get("ref", "master")
        ))]

    # --- Merge Request Tools ---
    elif name == "list_merge_requests":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments: return [types.TextContent(type="text", text="Error: 'project_id' is required.")]
        return [types.TextContent(type="text", text=gitlab_client.list_merge_requests(
            arguments["project_id"], 
            arguments.get("state", "opened"), 
            arguments.get("limit", 20)
        ))]

    elif name == "get_merge_request":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "mr_iid" not in arguments: 
            return [types.TextContent(type="text", text="Error: 'project_id' and 'mr_iid' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.get_merge_request(arguments["project_id"], arguments["mr_iid"]))]

    elif name == "create_merge_request":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        required = ["project_id", "source_branch", "target_branch", "title"]
        if not arguments or not all(k in arguments for k in required):
            return [types.TextContent(type="text", text=f"Error: Required arguments: {required}")]
        return [types.TextContent(type="text", text=gitlab_client.create_merge_request(
            arguments["project_id"], arguments["source_branch"], arguments["target_branch"], 
            arguments["title"], arguments.get("description", "")
        ))]

    elif name == "update_merge_request":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "mr_iid" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id' and 'mr_iid' are required.")]
        
        kwargs = {k: v for k, v in arguments.items() if k not in ["project_id", "mr_iid"]}
        return [types.TextContent(type="text", text=gitlab_client.update_merge_request(
            arguments["project_id"], arguments["mr_iid"], **kwargs
        ))]

    elif name == "merge_merge_request":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "mr_iid" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id' and 'mr_iid' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.merge_merge_request(arguments["project_id"], arguments["mr_iid"]))]

    elif name == "create_merge_request_note":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "mr_iid" not in arguments or "body" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id', 'mr_iid', and 'body' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.create_merge_request_note(
            arguments["project_id"], arguments["mr_iid"], arguments["body"]
        ))]

    elif name == "get_merge_request_diff":
        if not gitlab_client:
            return [types.TextContent(type="text", text="GitLab client not initialized properly check logs/env.")]
        if not arguments:
             return [types.TextContent(type="text", text="Error: No arguments provided.")]
             
        url = arguments.get("url")
        mr_iid = arguments.get("mr_iid")
        project_id = arguments.get("project_id")
        
        if url:
            parsed_project, parsed_iid = parse_mr_url(url)
            if parsed_project and parsed_iid:
                project_id = parsed_project
                mr_iid = parsed_iid
        
        if not mr_iid or not project_id:
            return [types.TextContent(type="text", text="Error: Missing requirements. Provide 'url' OR 'project_id' and 'mr_iid'.")]
        
        try:
            mr_iid = int(mr_iid)
        except (ValueError, TypeError):
             return [types.TextContent(type="text", text=f"Error: mr_iid must be a valid integer, got {mr_iid}")]

        diff = gitlab_client.get_merge_request_diff(project_id, mr_iid)
        return [types.TextContent(type="text", text=diff)]

    elif name == "get_merge_request_comments":
        if not gitlab_client:
            return [types.TextContent(type="text", text="GitLab client not initialized properly check logs/env.")]
        if not arguments:
             return [types.TextContent(type="text", text="Error: No arguments provided.")]

        url = arguments.get("url")
        mr_iid = arguments.get("mr_iid")
        project_id = arguments.get("project_id")
        
        if url:
            parsed_project, parsed_iid = parse_mr_url(url)
            if parsed_project and parsed_iid:
                project_id = parsed_project
                mr_iid = parsed_iid
        
        if not mr_iid or not project_id:
            return [types.TextContent(type="text", text="Error: Missing requirements. Provide 'url' OR 'project_id' and 'mr_iid'.")]

        try:
            mr_iid = int(mr_iid)
        except (ValueError, TypeError):
             return [types.TextContent(type="text", text=f"Error: mr_iid must be a valid integer, got {mr_iid}")]
             
        comments = gitlab_client.get_merge_request_comments(project_id, mr_iid)
        return [types.TextContent(type="text", text=comments)]

    # --- Issue Tools ---
    elif name == "list_issues":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments: return [types.TextContent(type="text", text="Error: 'project_id' is required.")]
        return [types.TextContent(type="text", text=gitlab_client.list_issues(
            arguments["project_id"], 
            arguments.get("state", "opened"), 
            arguments.get("limit", 20)
        ))]

    elif name == "get_issue":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "issue_iid" not in arguments: 
            return [types.TextContent(type="text", text="Error: 'project_id' and 'issue_iid' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.get_issue(arguments["project_id"], arguments["issue_iid"]))]

    elif name == "create_issue":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "title" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id' and 'title' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.create_issue(
            arguments["project_id"], arguments["title"], arguments.get("description", "")
        ))]

    elif name == "update_issue":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "issue_iid" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id' and 'issue_iid' are required.")]
        
        kwargs = {k: v for k, v in arguments.items() if k not in ["project_id", "issue_iid"]}
        return [types.TextContent(type="text", text=gitlab_client.update_issue(
            arguments["project_id"], arguments["issue_iid"], **kwargs
        ))]

    elif name == "create_issue_note":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "issue_iid" not in arguments or "body" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id', 'issue_iid', and 'body' are required.")]
        return [types.TextContent(type="text", text=gitlab_client.create_issue_note(
            arguments["project_id"], arguments["issue_iid"], arguments["body"]
        ))]

    # --- Pipeline Tools ---
    elif name == "list_pipelines":
        if not gitlab_client: return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments: return [types.TextContent(type="text", text="Error: 'project_id' is required.")]
        return [types.TextContent(type="text", text=gitlab_client.list_pipelines(
            arguments["project_id"], arguments.get("limit", 10)
        ))]

    elif name == "search_confluence_pages":
        if not confluence_client:
            return [types.TextContent(type="text", text="Confluence client not initialized. Check credentials.")]
        if not arguments or "query" not in arguments:
             return [types.TextContent(type="text", text="Error: 'query' argument is required.")]
        
        query = arguments.get("query")
        results = confluence_client.search_pages(query)
        return [types.TextContent(type="text", text=results)]

    elif name == "get_jenkins_build_log":
        if not jenkins_client:
             return [types.TextContent(type="text", text="Jenkins client not initialized. Check credentials.")]
        if not arguments or "build_url" not in arguments:
             return [types.TextContent(type="text", text="Error: 'build_url' is required.")]
        
        build_url = arguments.get("build_url")
        log = jenkins_client.get_build_console_output(build_url)
        # return text content, maybe truncated if needed, but for now full log
        return [types.TextContent(type="text", text=log)]

    elif name == "get_jenkins_build_status":
        if not jenkins_client:
             return [types.TextContent(type="text", text="Jenkins client not initialized.")]
        if not arguments or "build_url" not in arguments:
             return [types.TextContent(type="text", text="Error: 'build_url' is required.")]
        
        build_url = arguments.get("build_url")
        info = jenkins_client.get_build_info(build_url)
        return [types.TextContent(type="text", text=str(info))]

    elif name == "investigate_code_history":
         if not forensics:
             return [types.TextContent(type="text", text="Code Archaeologist not initialized (Git repo not found?).")]
         if not arguments or "file_path" not in arguments or "start_line" not in arguments:
             return [types.TextContent(type="text", text="Error: 'file_path' and 'start_line' are required.")]
         
         file_path = arguments.get("file_path")
         start_line = arguments.get("start_line")
         end_line = arguments.get("end_line")
         
         report = forensics.investigate_line(file_path, start_line, end_line)
         return [types.TextContent(type="text", text=report)]

    elif name == "get_gitlab_file_blame":
        if not gitlab_client:
             return [types.TextContent(type="text", text="GitLab client not initialized.")]
        if not arguments or "project_id" not in arguments or "file_path" not in arguments:
             return [types.TextContent(type="text", text="Error: 'project_id' and 'file_path' are required.")]

        project_id = arguments.get("project_id")
        file_path = arguments.get("file_path")
        ref = arguments.get("ref", "master")
        start_line = arguments.get("start_line", 1)
        end_line = arguments.get("end_line")
        
        blame = gitlab_client.get_file_blame(project_id, file_path, ref, start_line, end_line)
        return [types.TextContent(type="text", text=blame)]

    raise ValueError(f"Unknown tool: {name}")

async def main():
    # Run the server using stdin/stdout streams
    from mcp.server import InitializationOptions
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="gitlab-reviewer",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                )
            )
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
