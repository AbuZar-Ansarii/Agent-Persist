from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain.agents import create_agent
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import InMemorySaver
import streamlit as st
from langchain_community.tools import DuckDuckGoSearchResults
from uuid import uuid4
search = DuckDuckGoSearchResults()
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
import streamlit as st

st.title("States Of Model")
cnn = sqlite3.connect(database="testing.db",check_same_thread=False)

memory = SqliteSaver(conn=cnn)
# st.title("Peesistance ChatBot")

@st.cache_resource
def load_model():
    # 1. Setup the Model
    model = ChatOllama(model="ministral-3:14b-cloud",temperature=0.8)
    return model

user_id = str(uuid4())

llm = load_model()
tools = []
tools = [search]
agent = create_react_agent(model= llm,tools= tools, checkpointer=memory)

config = {"configurable": {"thread_id": "user_123"}}

state = memory.get(config=config)

if state:
    # 3. Extract messages from the state
    messages = state.get("channel_values", {}).get("messages", [])
    
    st.subheader("Conversation History")
    for msg in messages:
        # Check type (HumanMessage vs AIMessage)
        role = "User" if msg.type == "human" else "AI"
        st.markdown(f"**{role}:** {msg.content}")
else:
    st.info("No history found for this thread.")


# while True:
    
#     # 4. Chat Loop
#     query = input("ask... ")

#     response = agent.invoke(
#                     {"messages": query},config=config
#                 )
#     print(response["messages"][-1].content)

