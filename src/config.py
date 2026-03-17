import os
from dotenv import load_dotenv

load_dotenv()

GITLAB_URL = os.getenv("GITLAB_URL")
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN")

CONFLUENCE_URL = os.getenv("CONFLUENCE_URL")
CONFLUENCE_USERNAME = os.getenv("CONFLUENCE_USERNAME")
CONFLUENCE_API_TOKEN = os.getenv("CONFLUENCE_API_TOKEN")

# Jenkins Config
JENKINS_USER = os.getenv("JENKINS_USER")
JENKINS_LAB_URL = os.getenv("JENKINS_LAB_URL")
JENKINS_LAB_TOKEN = os.getenv("JENKINS_LAB_TOKEN")

JENKINS_PROD_URL = os.getenv("JENKINS_PROD_URL")
JENKINS_PROD_TOKEN = os.getenv("JENKINS_PROD_TOKEN")

if not GITLAB_URL or not GITLAB_TOKEN:
    raise ValueError("GITLAB_URL and GITLAB_TOKEN must be set in .env file")
