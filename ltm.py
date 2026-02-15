import sqlite3
from langchain_ollama import ChatOllama
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.store.sqlite import SqliteStore 
from langchain.agents import create_agent
from uuid import uuid4
from langchain_community.tools import DuckDuckGoSearchRun

search = DuckDuckGoSearchRun()

user_id = str(uuid4())


llm = ChatOllama(model="ministral-3:14b-cloud",temperature=0.8)

con = sqlite3.connect("testing.db", check_same_thread=False)

memory = SqliteSaver(con)
store = SqliteStore(con)
store.setup()


tools = [search]
agent = create_agent(model= llm,tools= tools, checkpointer=memory, store=store)

config = {
    "configurable": {
        "thread_id": "current_chat_1", 
        "user_id": "user_123"
    }
}


system_prompt = """You are a helpful assistant with Long-Term Memory.
If the user tells you something personal (name, interests, preferences), 
you should remember it for future conversations. 

When you start a conversation, check your memory for any existing details about the user."""

response = agent.invoke({'messages':"what do you know about me"}, config=config)
print(response['messages'][-1].content)