import streamlit as st

st.set_page_config(
    page_title="GUI testing",
    page_icon="📄",
    layout="wide" # Using wide layout helps the chat feel more open
)

# Custom CSS to force the chat area to be clean
st.markdown("""
    <style>
        .stMain {
            display: flex;
            flex-direction: column;
            height: 100vh;
        }
        /* Removes extra padding at the top */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
    </style>
""", unsafe_allow_html=True)

st.title("📄 Testing GUI")
st.markdown("This is a simple GUI to test Streamlit functionality.")

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR ---
st.sidebar.title("Instructions")
st.sidebar.divider()

def clean_all():
    st.session_state.messages = []

if st.sidebar.button("Clear Chat History"):
    clean_all()
    st.rerun() # Refresh to clear view immediately

st.sidebar.info("This is a test GUI built with Streamlit.")
st.sidebar.divider()
st.sidebar.header("Chat History")
st.sidebar.metric("Total Messages", len(st.session_state.messages))

# --- MAIN CHAT AREA ---
# Create a fixed-height container for messages. 
# This prevents messages from floating in the middle of the screen.
chat_container = st.container(height=500, border=False)

with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# --- INPUT AREA (At the bottom) ---
# Wrapping the input in a container ensures it stays at the bottom
input_area = st.container()

with input_area:
    col1, col2 = st.columns([1, 10], vertical_alignment="bottom")
    
    with col1:
        # The "Plus" button logic
        with st.popover("➕", use_container_width=True):
            uploaded_file = st.file_uploader("Attach a doc", type=["pdf"], label_visibility="collapsed")
            if uploaded_file:
                st.info(f"Attached: {uploaded_file.name}")
    
    with col2:
        user_input = st.chat_input("Say something...")

# --- LOGIC ---
if user_input:
    # Append user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Generate Assistant response
    response = f"You said: {user_input}"
    if uploaded_file:
        response += f" (with attachment: {uploaded_file.name})"
        
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Rerun to update the chat_container immediately
    st.rerun()