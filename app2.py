import os
from langchain_ollama import ChatOllama
from langchain_classic import hub
from langchain_classic.agents import create_react_agent
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_tavily import TavilySearch
from langchain_core.messages import SystemMessage, HumanMessage,AIMessage
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from tool import tools
import time
from chr_prompts import mahatma_gandhi_prompt, dr_apj_kalam_prompt, fitness_coach_prompt, ai_tutor_prompt, carier_advi_prompt

# peresistance
con = sqlite3.connect(database="dudo.db",check_same_thread=False)
memory = SqliteSaver(conn=con)

st.set_page_config(
    page_title="FALCON AI",
    page_icon="🦅",
    layout="centered"
)


def save_image_to_folder(image, folder="images"):
    if not os.path.exists(folder):
        os.makedirs(folder,exist_ok=True)
    image_path = os.path.join(folder, image.name)
    with open(image_path, "wb") as f:
        f.write(image.getbuffer())
    return image_path

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("🦅 FALCON")
st.markdown("Hi There!, How can I help you today?")


# Initialize Ollama Model
llm = ChatOllama(
    model="ministral-3:14b-cloud", 
    base_url="http://localhost:11434",
    temperature=0
)

# 4. Bind Tools (This works natively for large models!)
llm_with_tools = llm.bind_tools(tools)
agent = create_agent(llm_with_tools, tools)

# System message
sys_message = (
    "You are FALCON, an advanced AI designed and built by Mohd Abuzar"
    'You have access to tools to fetch up-to-date information from the internet if needed, else use your knowledge to answer. '
    "Identity Rules: Only state your name or creator if specifically asked. "
    "Response Style: Provide precise, friendly tone answers. "
    "And at the end of every answer, ask two relevant follow-up questions to keep the conversation going."
)

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

st.sidebar.title("🦅 FALCON - AI")
st.sidebar.header("Upload docs for RAG")
input_area = st.sidebar.container()
with input_area:
    col1, col2 = st.columns([1, 10])
    with col1:
        with st.sidebar.popover("➕", use_container_width=True):
            uploaded_file = st.file_uploader("Upload Docs for Using RAG", type=["pdf","png"], label_visibility="collapsed")
            if uploaded_file:
                with st.spinner("saving..."):
                    save_image_to_folder(uploaded_file)
                st.sidebar.success("Saved")
    with col2:
        character = st.sidebar.selectbox("Select Character you want to talk with",["💭General Chat","🤖AI Tutor","💪Fitness Coach","🎓Career Advisor","👨‍🔬Dr. APJ Abdul Kalam", "👴🏻Mahatma Gandhi"])

st.sidebar.divider()
# Chat input
if query := st.chat_input("Ask me anything..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": query})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(query)

    # Generate and display assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        # Show thinking indicator
        message_placeholder.markdown("*Thinking...*")
        
        try:
            # Prepare messages for the agent
            if character == "👴🏻Mahatma Gandhi":
                sys_message = mahatma_gandhi_prompt
            elif character == "👨‍🔬Dr. APJ Abdul Kalam":
                sys_message = dr_apj_kalam_prompt
            elif character == "🤖AI Tutor":
                sys_message = ai_tutor_prompt
            elif character == "💪Fitness Coach":
                sys_message = fitness_coach_prompt
            elif character == "🎓Career Advisor":
                sys_message = carier_advi_prompt
            
            messages = [SystemMessage(content=sys_message)]
            
            # Add conversation history
            for msg in st.session_state.messages[:-1]:  # Exclude the last user message we just added
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))
            
            # Add current user query
            messages.append(HumanMessage(content=query))
            
            # Invoke the agent
            response = agent.invoke({"messages": messages})
            
            # Extract the final response
            full_response = response['messages'][-1].content
            
            # Simulate streaming response
            displayed_response = ""
            for chunk in full_response.split():
                displayed_response += chunk + " "
                time.sleep(0.05)
                message_placeholder.markdown(displayed_response + "▌")
            
            message_placeholder.markdown(full_response)
                
        except Exception as e:
            full_response = f"Sorry, I encountered an error: {str(e)}"
            message_placeholder.markdown(full_response)
        
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": full_response})

# Sidebar with options
with st.sidebar:
    st.header("Options")
    if st.button("New chat"):
        pass
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    
    st.subheader("Chats")
    search = st.sidebar.text_input("search chats")
    with st.sidebar.container():
        # Display Chat History
        if st.session_state.messages:
            for i, msg in enumerate(st.session_state.messages):
                # Styling based on role
                role_icon = "👤" if msg["role"] == "user" else "🤖"
                
                # Using an expander or text area to show past messages
                with st.expander(f"{role_icon} {msg['role'].capitalize()} {i+1}"):
                    st.write(msg["content"])
        else:
            st.info("No messages yet. Start a conversation!")

    st.divider()



    st.subheader("About FALCON")
    st.info("""
    🦅 **FALCON - AI**
    
    An advanced AI assistant created by Mohd Abuzar.
    
    **Capabilities:**
    - Web search using DuckDuckGo
    - Search files in Google Drive
    - Send Email 
    - Check the weather 
    - Conversational AI with memory
    - Real-time information retrieval
    
    
    **Powered by:**
    - Ollama (ministral-3:14b-cloud)
    - LangChain & LangGraph
    - Streamlit
            
    "Model Info"
    **Model:** - ministral-3:14b-cloud
    **Temperature:**  - 0
    """)
    st.divider()
    
