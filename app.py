import os
from langchain_ollama import ChatOllama
from langchain_classic import hub
from langchain_classic.agents import create_react_agent
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_tavily import TavilySearch
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.tools import tool
from langchain.agents import create_agent
from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from tool import tools
import time

st.set_page_config(
    page_title="Simple Chatbot",
    page_icon="💬",
    layout="centered"
)

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []


st.title("🦅 FALCON - AI")
st.caption("Chat Agent that can access Google Drive and Web")
# 3. Initialize Cloud Model

llm = ChatOllama(
    model="ministral-3:14b-cloud", 
    base_url="http://localhost:11434",
    temperature=0
)


# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Bind Tools (This works natively for large models!)
llm_with_tools = llm.bind_tools(tools)
agent = create_agent(llm_with_tools, tools)

sys_message = (
    "You are FALCON, an advanced AI designed and built by Mohd Abuzar, an AI student. "
    'You have access to tools to fetch up-to-date information from the internet if need else user your knowledge to answer. '
    "Identity Rules: Only state your name or creator if specifically asked. "
    "Response Style: Provide precise, friendly tone answers. "
    "And at the end of every answer, ask two relevant follow-up questions to keep the conversation going."
)


if query := st.chat_input("Ask me anything..."):
    mes = [SystemMessage(content=sys_message), HumanMessage(content=query)]
    st.session_state.messages.append({"role": "user", "content": mes[1].content})
    # Display user message
    with st.chat_message("user"):
        st.markdown(query)

    # Generate and display assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        # Show thinking indicator
        message_placeholder.markdown("🤔 *Thinking...*")
        time.sleep(1)
        # Simulate LLM response (replace this with actual LLM API call)
        response = agent.invoke({'messages': mes})
        full_response = response['messages'][-1].content
        
        # Simulate streaming response
        displayed_response = ""
        for chunk in full_response.split():
            displayed_response += chunk + " "
            time.sleep(0.05)
            message_placeholder.markdown(displayed_response + "▌")
        
        message_placeholder.markdown(full_response)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})


# Sidebar with options
with st.sidebar:
    st.header("Options")
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    
    st.subheader("About")
    st.info("""
    This is a simple chatbot UI template. 
    
    To integrate a real LLM:
    1. Install the LLM SDK (e.g., `openai`, `anthropic`)
    2. Add your API key
    3. Replace the placeholder response with an actual API call
    """)
    
    st.divider()

        
