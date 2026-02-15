import os
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from langchain.agents import create_agent
from dotenv import load_dotenv

# Use the dedicated google-drive package paths
from langchain_googledrive.utilities.google_drive import GoogleDriveAPIWrapper
from langchain_googledrive.tools.google_drive.tool import GoogleDriveSearchTool

load_dotenv()

# 1. Configuration
api_path = r"E:\GEN AI PROJECT\graph-caht bot\LangGraph-Chat-Bot\client_secrets.json"
token_p = r"E:\GEN AI PROJECT\graph-caht bot\LangGraph-Chat-Bot\token.json"
os.environ["GOOGLE_ACCOUNT_FILE"] = api_path

# Initialize Cloud Model
llm = ChatOllama(
    model="ministral-3:14b-cloud", 
    base_url="http://localhost:11434",
    temperature=0
)
# 3. Initialize Tools properly
api_wrapper = GoogleDriveAPIWrapper(gdrive_token_path=token_p) 
drive_tool = GoogleDriveSearchTool(api_wrapper=api_wrapper)
tools = [drive_tool]

# 4. Define System Message
sys_message = (
    "You are FALCON, an advanced AI designed and built by Mohd Abuzar. "
    "You have access to tools to fetch information from Google Drive. "
    "Identity Rules: Only state your name or creator if specifically asked. "
    "Response Style: Provide precise, friendly answers. "
    "At the end of every answer, ask one relevant follow-up question."
)

# 5. Create the Agent
# langgraph's create_react_agent is the current standard for "llm + tools"
agent_executor = create_agent(llm, tools)

# 6. Execution Loop
query = input("You: ")
if query:
    # The agent expects a list of messages
    inputs = {"messages": [HumanMessage(content=query)]}
    
    # Use stream or invoke to get the result
    result = agent_executor.invoke(inputs)
    
    # The last message in the state will be the AI's final response
    print(f"\nFALCON: {result['messages'][-1].content}")