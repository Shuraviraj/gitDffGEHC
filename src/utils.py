import re
from typing import Optional, Tuple

def parse_mr_url(url: str) -> Tuple[Optional[str], Optional[int]]:
    """
    Parses a GitLab MR URL to extract (project_path, mr_iid).
    Expected format: .../namespace/project/-/merge_requests/123
    """
    if not url:
        return None, None
        
    # Pattern explanation:
    # 1. capture group 1: (?:https?://[^/]+/)? -> optional scheme and domain
    # 2. capture group 2: (.+?) -> project identifier (lazy match)
    # 3. /-/merge_requests/ -> separator (GitLab standard)
    # 4. capture group 3: (\d+) -> MR IID
    # It seems robust to look for the /-/merge_requests/ anchor
    
    match = re.search(r"(?P<project>.+)/-/merge_requests/(?P<iid>\d+)", url)
    if match:
        project_path = match.group("project")
        # cleanup protocol/domain if present in project_path
        # If the input was full URL, regex above captures everything before /-/merge_requests/
        # so we strip the prefix up to the TLD/path
        
        # Heuristic: split by .com/, .net/, .org/ or just protocol ://
        # Actually simplest is to rely on user input often being a clean URL
        # Let's use a split approach to be safe against various domains
        
        parts = project_path.split("://")
        if len(parts) > 1:
            project_path = parts[1] # remove protocol
            
        # Remove domain and first slash
        # e.g., gitlab.apps.ge-healthcare.net/img-platform-hue/...
        if "/" in project_path:
            # find first slash and take everything after
            project_path = project_path.split("/", 1)[1]
            
        return project_path, int(match.group("iid"))
        
    return None, None
