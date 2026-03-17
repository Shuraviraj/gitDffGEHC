import gitlab
from .config import GITLAB_URL, GITLAB_TOKEN

class GitLabClient:
    def __init__(self):
        self.gl = gitlab.Gitlab(GITLAB_URL, private_token=GITLAB_TOKEN)
        self.gl.auth()

    def _get_project(self, project_id):
        """Helper to get project by ID or Path."""
        return self.gl.projects.get(project_id)

    # --- Project & Repository ---
    def list_projects(self, search=None, limit=20):
        try:
            projects = self.gl.projects.list(search=search, per_page=limit)
            return "\n".join([f"- {p.name_with_namespace} (ID: {p.id}) - {p.web_url}" for p in projects])
        except Exception as e:
            return f"Error listing projects: {e}"

    def get_project(self, project_id):
        try:
            p = self._get_project(project_id)
            return f"Project: {p.name_with_namespace}\nID: {p.id}\nWeb: {p.web_url}\nDescription: {p.description}"
        except Exception as e:
            return f"Error fetching project {project_id}: {e}"

    def get_repository_tree(self, project_id, path='/', ref='master'):
        try:
            p = self._get_project(project_id)
            items = p.repository_tree(path=path, ref=ref, all=True)
            return "\n".join([f"{'[DIR]' if i['type']=='tree' else '[FILE]'} {i['name']} ({i['path']})" for i in items])
        except Exception as e:
            return f"Error fetching tree for {project_id}: {e}"

    def get_file_content(self, project_id, file_path, ref='master'):
        try:
            p = self._get_project(project_id)
            f = p.files.get(file_path=file_path, ref=ref)
            return f.decode().decode('utf-8')
        except Exception as e:
            return f"Error fetching file {file_path}: {e}"

    # --- Merge Requests ---
    def list_merge_requests(self, project_id, state='opened', limit=20):
        try:
            p = self._get_project(project_id)
            mrs = p.mergerequests.list(state=state, per_page=limit)
            return "\n".join([f"- [!{mr.iid}] {mr.title} ({mr.author['name']}) - {mr.web_url}" for mr in mrs])
        except Exception as e:
            return f"Error listing MRs for {project_id}: {e}"

    def get_merge_request(self, project_id, mr_iid):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.get(mr_iid)
            return f"Title: {mr.title}\nDescription: {mr.description}\nState: {mr.state}\nAuthor: {mr.author['name']}\nWeb: {mr.web_url}"
        except Exception as e:
            return f"Error fetching MR {mr_iid}: {e}"

    def create_merge_request(self, project_id, source_branch, target_branch, title, description):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.create({
                'source_branch': source_branch,
                'target_branch': target_branch,
                'title': title,
                'description': description
            })
            return f"MR Created: {mr.web_url}"
        except Exception as e:
            return f"Error creating MR: {e}"

    def update_merge_request(self, project_id, mr_iid, **kwargs):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.get(mr_iid)
            for k, v in kwargs.items():
                setattr(mr, k, v)
            mr.save()
            return f"MR !{mr_iid} updated."
        except Exception as e:
            return f"Error updating MR {mr_iid}: {e}"

    def merge_merge_request(self, project_id, mr_iid):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.get(mr_iid)
            mr.merge()
            return f"MR !{mr_iid} merged."
        except Exception as e:
            return f"Error merging MR {mr_iid}: {e}"

    def get_merge_request_diff(self, project_id, mr_iid):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.get(mr_iid)
            changes = mr.changes()
            diffs = []
            for change in changes['changes']:
                diff_text = f"File: {change['new_path']}\n"
                diff_text += f"Values:\n{change['diff']}\n"
                diffs.append(diff_text)
            return "\n---\n".join(diffs)
        except Exception as e:
            return f"Error fetching MR {mr_iid} diff: {e}"

    def get_merge_request_comments(self, project_id, mr_iid):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.get(mr_iid)
            discussions = mr.discussions.list(all=True)
            formatted_comments = []
            for discussion in discussions:
                for note in discussion.attributes['notes']:
                    if note.get('system', False): continue
                    author = note['author']['name']
                    body = note['body']
                    created_at = note['created_at']
                    formatted_comments.append(f"Author: {author}\nDate: {created_at}\nContent:\n{body}\n")
            if not formatted_comments: return "No comments found."
            return "\n---\n".join(formatted_comments)
        except Exception as e:
            return f"Error fetching comments for MR {mr_iid}: {e}"

    def create_merge_request_note(self, project_id, mr_iid, body):
        try:
            p = self._get_project(project_id)
            mr = p.mergerequests.get(mr_iid)
            note = mr.notes.create({'body': body})
            return f"Comment added to MR !{mr_iid}: {note.body}"
        except Exception as e:
            return f"Error commenting on MR {mr_iid}: {e}"

    # --- Issues ---
    def list_issues(self, project_id, state='opened', limit=20):
        try:
            p = self._get_project(project_id)
            issues = p.issues.list(state=state, per_page=limit)
            return "\n".join([f"- #{i.iid} {i.title} ({i.state}) - {i.web_url}" for i in issues])
        except Exception as e:
            return f"Error listing issues for {project_id}: {e}"

    def get_issue(self, project_id, issue_iid):
        try:
            p = self._get_project(project_id)
            issue = p.issues.get(issue_iid)
            return f"Title: {issue.title}\nDescription: {issue.description}\nState: {issue.state}\nWeb: {issue.web_url}"
        except Exception as e:
            return f"Error fetching Issue #{issue_iid}: {e}"

    def create_issue(self, project_id, title, description):
        try:
            p = self._get_project(project_id)
            issue = p.issues.create({'title': title, 'description': description})
            return f"Issue Created: {issue.web_url}"
        except Exception as e:
            return f"Error creating issue: {e}"

    def update_issue(self, project_id, issue_iid, **kwargs):
        try:
            p = self._get_project(project_id)
            issue = p.issues.get(issue_iid)
            for k, v in kwargs.items():
                setattr(issue, k, v)
            issue.save()
            return f"Issue #{issue_iid} updated."
        except Exception as e:
            return f"Error updating Issue #{issue_iid}: {e}"

    def create_issue_note(self, project_id, issue_iid, body):
        try:
            p = self._get_project(project_id)
            issue = p.issues.get(issue_iid)
            note = issue.notes.create({'body': body})
            return f"Comment added to Issue #{issue_iid}: {note.body}"
        except Exception as e:
            return f"Error commenting on Issue #{issue_iid}: {e}"

    # --- Pipelines ---
    def list_pipelines(self, project_id, limit=10):
        try:
            p = self._get_project(project_id)
            pipelines = p.pipelines.list(per_page=limit)
            return "\n".join([f"- #{pl.id} {pl.status} ({pl.ref}) - {pl.web_url}" for pl in pipelines])
        except Exception as e:
            return f"Error listing pipelines for {project_id}: {e}"

    def get_file_blame(self, project_id, file_path, ref='master', start_line=1, end_line=None):
        try:
            p = self._get_project(project_id)
            # define range
            kwargs = {'file_path': file_path, 'ref': ref}
            blame = p.files.blame(**kwargs)
            
            result = []
            result.append(f"# 🕵️ Remote Code Blame")
            result.append(f"**File**: `{file_path}` (Ref: `{ref}`)\n")
            
            lines_captured = 0
            current_line_num = 1
            
            for group in blame:
                commit = group['commit']
                author = commit['author_name']
                date = commit['committed_date']
                
                for line in group['lines']:
                    if end_line and current_line_num > end_line:
                        break
                    
                    if current_line_num >= start_line:
                        result.append(f"`L{current_line_num}`: {line}  — {author} ({date})")
                        lines_captured += 1
                        
                    current_line_num += 1
                
                if end_line and current_line_num > end_line:
                    break
            
            if lines_captured == 0:
                return f"No lines found in range {start_line}-{end_line}."
                
            return "\n".join(result)
        except Exception as e:
            return f"Error running blame on {file_path}: {e}"

if __name__ == "__main__":
    # fast test
    client = GitLabClient()
    print("Project fetched:", client.project.name if client.project else "None")
    # print(client.get_merge_request_diff(813)) 
