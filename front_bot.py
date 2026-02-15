import streamlit as st
from back_bot import chat_bot, get_all_threads
import uuid
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_core.messages import HumanMessage, SystemMessage

# ******************* UTILITY FUNCTIONS ********************************

cnn = sqlite3.connect(database="Chat_DataBase.db",check_same_thread=False)

chekpointer = SqliteSaver(conn=cnn)


def create_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    thread_id = create_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(thread_id)
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

# def load_conversation(thread_id):
#     state = chat_bot.get_state(config={'configurable': {"thread_id": thread_id}}).values
#     return state.get('messages', [])  

# def get_thread_title(thread_id):
#     """Return the first message content as thread title, fallback to thread_id."""
#     messages = load_conversation(thread_id)
#     if messages:
#         return messages[0].content[:30] + ("..." if len(messages[0].content) > 30 else "")
#     return f"Chat {thread_id[:12]}"

def load_conversation(thread_id):
    # Ensure thread_id is passed in the standard 2026 config format
    config = {'configurable': {"thread_id": thread_id}}
    state_snapshot = chat_bot.get_state(config)
    
    # Snapshot values will be empty if the thread has no history
    return state_snapshot.values.get('messages', [])

def get_thread_title(thread_id):

    thread_title = f"Chat {thread_id[:8]}"
    return thread_title
    # messages = load_conversation(thread_id)
    # if messages:
    #     # Get the first HumanMessage's content
    #     first_msg = messages[0]
    #     content = getattr(first_msg, 'content', str(first_msg))
    #     return content[:30] + ("..." if len(content) > 30 else "")
    # return f"Chat {thread_id[:8]}"



# ************************ ESSENTIAL STUFF *****************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = create_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state['chat_threads'] = get_all_threads(cnn)

add_thread(st.session_state['thread_id'])

CONFIG = {'configurable': {"thread_id": st.session_state['thread_id']}}

# ************************* SIDEBAR ************************************

st.sidebar.title("🦅FALCON")

if st.sidebar.button("💬New Chat"):
    reset_chat()

st.sidebar.header("Recent Chats")

for thread_id in st.session_state['chat_threads'][::-1]:
    thread_title = get_thread_title(thread_id)
    if st.sidebar.button(thread_title, key=f"btn_{thread_id}"):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []
        for msg in messages:
            role = 'user' if isinstance(msg, HumanMessage) else 'assistant'
            temp_messages.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = temp_messages

# ************************ MAIN SCREEN **********************************



# Display chat history before input
for msg in st.session_state['message_history']:
    with st.chat_message(msg['role']):
        st.markdown(msg['content'])

user_input = st.chat_input("Ask Me Anything...")



if not user_input:
    st.title("🦅 HI THERE, I'M FALCON")

sys_message = """You are FALCON, an advanced AI designed and built by Mohd Abuzar, an AI student. "
        "Identity Rules: Only state your name or creator if specifically asked. "
        "Response Style: Provide precise, 'friedly tone answers. "
        "Avoid conversational filler, introductory phrases, or repetitive explanations. "
        "If a direct answer is possible, provide only that."""

if user_input:
    # Store and display user message
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)

    with st.chat_message('assistant'):
        for msg in st.session_state['message_history']:

            ai_response = st.write_stream(msg_chunk.content for msg_chunk, medadata in chat_bot.stream(
                {'messages':[SystemMessage(content=sys_message),HumanMessage(content=user_input)]},config=CONFIG,stream_mode='messages'
                ))
    # store ai response
    st.session_state['message_history'].append({'role':'assistant','content':ai_response})

