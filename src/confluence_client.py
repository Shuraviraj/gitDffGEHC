from atlassian import Confluence
from .config import CONFLUENCE_URL, CONFLUENCE_USERNAME, CONFLUENCE_API_TOKEN

class ConfluenceClient:
    def __init__(self):
        if not CONFLUENCE_URL or not CONFLUENCE_USERNAME or not CONFLUENCE_API_TOKEN:
            self.confluence = None
            print("Confluence credentials not found. Confluence features disabled.")
            return

        self.confluence = Confluence(
            url=CONFLUENCE_URL.rstrip('/'),
            username=CONFLUENCE_USERNAME,
            password=CONFLUENCE_API_TOKEN,
            cloud=True,
            verify_ssl=False
        )

    def search_pages(self, query, limit=5):
        if not self.confluence:
            return "Confluence client not initialized. Check credentials."
        
        try:
            # Simple CQL search
            cql = f'text ~ "{query}"'
            results = self.confluence.cql(cql, limit=limit)
            
            output = []
            for result in results.get("results", []):
                title = result.get("content", {}).get("title", "No Title")
                link = result.get("content", {}).get("_links", {}).get("webui", "")
                full_link = f"{CONFLUENCE_URL.rstrip('/')}{link}"
                
                # We can also get a snippet or body
                output.append(f"Title: {title}\nLink: {full_link}\n")
            
            if not output:
                return f"No results found for query: {query}"
                
            return "\n---\n".join(output)
            
        except Exception as e:
            return f"Error searching Confluence: {str(e)}"

    def extract_page_id_from_url(self, url):
        """Extracts the page ID from a Confluence URL."""
        import re
        # Pattern 1: /pages/123/Title
        match = re.search(r'pages/(\d+)', url)
        if match:
            return match.group(1)
        
        # Pattern 2: ?pageId=123
        match = re.search(r'pageId=(\d+)', url)
        if match:
            return match.group(1)
            
        return None

    def get_page_content(self, page_id_or_url):
        if not self.confluence:
             return "Confluence client not initialized."

        # If it looks like a URL, try to extract the ID
        if str(page_id_or_url).startswith("http"):
            extracted_id = self.extract_page_id_from_url(page_id_or_url)
            if not extracted_id:
                return f"Could not extract Page ID from URL: {page_id_or_url}"
            page_id = extracted_id
        else:
            page_id = page_id_or_url
             
        try:
            page = self.confluence.get_page_by_id(page_id, expand='body.storage')
            title = page.get('title', 'Unknown Title')
            body = page.get('body', {}).get('storage', {}).get('value', 'No content')
            return f"Title: {title}\n\nContent:\n{body}"
        except Exception as e:
            return f"Error fetching page {page_id}: {str(e)}"
