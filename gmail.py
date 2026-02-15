
import os
from langchain_google_community import GmailToolkit
from langchain_google_community.gmail.utils import build_resource_service, get_gmail_credentials


# 1. Setup Gmail Credentials
# This will open a browser window for login the first time you run it
credentials = get_gmail_credentials(
    token_file="token.json",
    scopes=["https://mail.google.com/"], # Full access, or use more specific scopes
    client_secrets_file="client_secrets.json" # Your OAuth JSON file
)
api_resource = build_resource_service(credentials=credentials)
gmail_toolkit = GmailToolkit(api_resource=api_resource)

# 2. Combine Gmail tools with your existing tools
drive_tools = tools # from your previous code
gmail_tools = gmail_toolkit.get_tools()
all_tools = drive_tools + gmail_tools

# 3. Re-initialize the agent with all tools
agent_executor = create_react_agent(llm, all_tools, state_modifier=sys_message)