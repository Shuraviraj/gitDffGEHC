import jenkins
import urllib.parse
import re
from src import config

class JenkinsClient:
    def __init__(self):
        # Disable SSL warnings for internal servers
        import requests
        from requests.packages.urllib3.exceptions import InsecureRequestWarning
        requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
        
        self.clients = {}
        self._init_client("lab", config.JENKINS_LAB_URL, config.JENKINS_USER, config.JENKINS_LAB_TOKEN)
        self._init_client("prod", config.JENKINS_PROD_URL, config.JENKINS_USER, config.JENKINS_PROD_TOKEN)

    def _init_client(self, key, url, user, token):
        if url and user and token:
            try:
                # Initialize and disable SSL verification
                j = jenkins.Jenkins(url, username=user, password=token)
                j._session.verify = False
                self.clients[key] = j
                self.clients[key + "_url"] = url.rstrip('/')
            except Exception as e:
                print(f"Failed to initialize Jenkins client for {key}: {e}")

    def _get_client_and_info(self, url):
        """
        Determines which client to use based on the URL and extracts job/build info.
        """
        # Normalize URL
        url = url.strip()
        
        selected_client = None
        server_url = None
        
        # Identify server
        if config.JENKINS_LAB_URL and config.JENKINS_LAB_URL in url:
            selected_client = self.clients.get("lab")
            server_url = config.JENKINS_LAB_URL
        elif config.JENKINS_PROD_URL and config.JENKINS_PROD_URL in url:
            selected_client = self.clients.get("prod")
            server_url = config.JENKINS_PROD_URL
            
        if not selected_client:
            raise ValueError(f"URL does not match any configured Jenkins server: {url}")

        # Parse Job Name and Build Number
        # Expected format: .../job/Folder/job/JobName/123/
        # Remove base URL
        path = url.replace(server_url, "").strip("/")
        
        # Split logic is tricky with nested jobs. 
        # Pattern: (job/[^/]+/)+(\d+)/?
        # Let's try to extract the build number from the end first.
        parts = path.split('/')
        if parts[-1] == '': parts.pop() # Remove trailing empty string
        
        build_number = None
        job_path_parts = []

        try:
            build_number = int(parts[-1])
            # Everything before the number is the job path parts
            job_path_parts = parts[:-1]
        except ValueError:
            # No valid integer at end, assume it is a JOB URL
            job_path_parts = parts
            flag_fetch_last_build = True
        
        # Reconstruct job name. python-jenkins expects "Folder/Job" format usually.
        # The URL has structure /job/Folder/job/SubJob/...
        # We need to filter out the "job" segments.
        clean_parts = [p for p in job_path_parts if p != 'job']
        
        # Handle URL decoding for parts (e.g. %2F -> /)
        # In the user example: usr%252Fgunja... -> usr%2Fgunja -> usr/gunja
        # It seems like double encoding or just specific encoding.
        # urllib.parse.unquote handles %25 -> % and %2F -> /
        
        decoded_parts = []
        for p in clean_parts:
            # First decode
            # User provided URL might have double encoding (common in Jenkins for branch names)
            # e.g. usr%252Fgunja... -> usr%2Fgunja...
            # We want to keep the single encoding (%2F) so python-jenkins treats it as a single node
            # and not a folder structure.
            d = urllib.parse.unquote(p)
            decoded_parts.append(d)
            
        job_name = "/".join(decoded_parts)
        
        if build_number is None:
             # Fetch last build number details
             try:
                 print(f"DEBUG: resolving last build for {job_name}")
                 job_info = selected_client.get_job_info(job_name)
                 if job_info and 'lastBuild' in job_info and job_info['lastBuild']:
                     build_number = job_info['lastBuild']['number']
                 else:
                     raise ValueError("No last build found for this job.")
             except Exception as e:
                 raise ValueError(f"Could not resolve last build for job '{job_name}': {e}")
        
        return selected_client, job_name, build_number

    def get_build_console_output(self, build_url):
        client, job_name, build_number = self._get_client_and_info(build_url)
        try:
            # Limit the output size for context verification? 
            # python-jenkins returns the whole string.
            output = client.get_build_console_output(job_name, build_number)
            return output
        except Exception as e:
            return f"Error fetching logs for {job_name} #{build_number}: {str(e)}"

    def get_build_info(self, build_url):
        client, job_name, build_number = self._get_client_and_info(build_url)
        try:
            info = client.get_build_info(job_name, build_number)
            return info
        except Exception as e:
            return {"error": str(e)}
