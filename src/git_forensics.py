import os
import git
from datetime import datetime
from collections import Counter

class CodeArchaeologist:
    def __init__(self, workspace_root=None):
        # We no longer strictly need workspace_root at init, 
        # but keep it for backward compat if needed.
        self.default_root = workspace_root

    def _get_repo_for_file(self, file_path):
        """
        Finds the git repository containing the specific file.
        """
        try:
            # Start searching from the file's directory
            directory = os.path.dirname(os.path.abspath(file_path))
            return git.Repo(directory, search_parent_directories=True)
        except (git.InvalidGitRepositoryError, ValueError):
            return None

    def investigate_line(self, file_path, start_line, end_line=None):
        repo = self._get_repo_for_file(file_path)
        
        if not repo:
             return f"ERROR: Could not locate git repository for file: {file_path}. Are you sure it's in a git repo?"
        
        if end_line is None:
            end_line = start_line

        # Ensure file path is relative to repo root
        try:
            # On Windows, paths might have different casing, abspath helps normalization
            abs_file_path = os.path.abspath(file_path)
            abs_repo_path = os.path.abspath(repo.working_dir)
            rel_path = os.path.relpath(abs_file_path, abs_repo_path)
        except ValueError:
             return f"Error: Path calculation failed for {file_path}"

        # 1. Blame Analysis (Current State)
        try:
            # git blame -L start,end file
            blame_data = []
            for commit, lines in repo.blame(None, rel_path, L=f"{start_line},{end_line}"):
                for line in lines:
                    blame_data.append({
                        "commit": commit.hexsha[:8],
                        "author": commit.author.name,
                        "date": datetime.fromtimestamp(commit.committed_date).strftime('%Y-%m-%d %H:%M:%S'),
                        "message": commit.message.strip(),
                        "line": line.strip()
                    })
        except Exception as e:
            return f"Error running git blame: {e}"

        # 2. Deep History (Evolution)
        # We want to see how this file/section evolved.
        # git log -L start,end:file
        history = []
        unique_authors = set()
        
        try:
            # Using raw git command for -L as GitPython support for it is complex
            # Note: We must run this command with the repo's working dir as CWD or explicit path handling
            log_args = ["-L", f"{start_line},{end_line}:{rel_path}", "--no-patch", "--format=%h|%an|%ad|%s"]
            raw_log = repo.git.log(*log_args)
            
            for line in raw_log.splitlines():
                if "|" in line:
                    parts = line.split("|", 3)
                    if len(parts) == 4:
                        sha, author, date_str, msg = parts
                        unique_authors.add(author)
                        history.append({
                            "sha": sha,
                            "author": author,
                            "date": date_str, # Git default format
                            "message": msg
                        })
        except Exception as e:
             history.append({"error": f"Could not fetch deep history (git log -L): {e}"})

        # 3. Analyze Patterns
        authors = [d['author'] for d in blame_data]
        author_counts = Counter(authors)
        primary_author = author_counts.most_common(1)[0] if author_counts else ("Unknown", 0)
        
        # 4. Generate Narrative
        report = []
        report.append(f"# 🕵️ Code Archaeology Report")
        report.append(f"**File**: `{rel_path}` (Lines {start_line}-{end_line})")
        report.append(f"**Primary Architect**: {primary_author[0]} (Wrote {primary_author[1]} lines in current version)")
        report.append(f"**Total Contributors**: {len(unique_authors)} unique people have touched this logic.")
        
        report.append(f"\n## 🧬 Current State (Blame)")
        for item in blame_data:
            report.append(f"- `Line`: {item['line']}")
            report.append(f"  - ✍️ **{item['author']}** on {item['date']}")
            report.append(f"  - 📝 *{item['message']}* (`{item['commit']}`)")

        if history:
            report.append(f"\n## 📜 Evolution History")
            report.append(f"Changes affecting this block over time:")
            for h in history[:10]: # Limit to last 10 
                 report.append(f"- **{h['date']}** by **{h['author']}**: {h['message']} (`{h['sha']}`)")
        
        # 5. Fun/Crazy Insights
        # Check for Friday commits
        fridays = 0
        for b in blame_data:
             dt = datetime.strptime(b['date'], '%Y-%m-%d %H:%M:%S')
             if dt.weekday() == 4: # Friday
                 fridays += 1
        
        if fridays > 0:
             report.append(f"\n> ⚠️ **Friday Deploy Detector**: {fridays} lines were last modified on a Friday. Tread carefully.")

        return "\n".join(report)

