from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import PromptTemplate, ChatPromptTemplate
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import os
load_dotenv()
import streamlit as st
import tempfile

# --- Configurations ---
PERSIST_DIRECTORY = "./faiss_db"

# --- Resource Initialization ---
@st.cache_resource
def init_resources():
    embeddings = OllamaEmbeddings(model="nomic-embed-text:v1.5")

    llm = ChatOllama(
    model="ministral-3:14b-cloud", 
    base_url="http://localhost:11434",
    temperature=0
    )

    
    # Prompt for RAG
    prompt = ChatPromptTemplate.from_template("""
    You are an exam assistant. Answer ONLY from the given context.
    If the answer is not in the context, say: "Not found in the syllabus."

    Context:
    {context}

    Question: {input}
    """)
    
    return {"llm": llm, "embeddings": embeddings, "prompt": prompt}

res = init_resources()

# --- Logic Functions ---
def load_process_pdf(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    loader = PyPDFLoader(tmp_path)
    pages = loader.load()
    os.remove(tmp_path)

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    return text_splitter.split_documents(pages)

# def save_vectorstore(uploaded_file):

#     chunks = load_process_pdf(uploaded_file)

#     if os.path.exists(PERSIST_DIRECTORY):
#         vectorstore = FAISS.load_local(PERSIST_DIRECTORY, res["embeddings"], allow_dangerous_deserialization=True)
#         vectorstore.add_documents(chunks)
#     else:
#         vectorstore = FAISS.from_documents(chunks, res["embeddings"])
#     vectorstore.save_local(PERSIST_DIRECTORY)
#     return vectorstore

def save_vectorstore(uploaded_file):
    chunks = load_process_pdf(uploaded_file)
    
    try:
        if os.path.exists(PERSIST_DIRECTORY):
            # Try to load existing
            vectorstore = FAISS.load_local(
                PERSIST_DIRECTORY, 
                res["embeddings"], 
                allow_dangerous_deserialization=True
            )
            # Try to add documents (this is where the error usually happens)
            vectorstore.add_documents(chunks)
        else:
            vectorstore = FAISS.from_documents(chunks, res["embeddings"])
            
    except AssertionError:
        # If dimensions don't match, create a fresh one
        st.warning("Embedding model changed. Resetting database...")
        vectorstore = FAISS.from_documents(chunks, res["embeddings"])
    
    vectorstore.save_local(PERSIST_DIRECTORY)
    return vectorstore

def get_rag_chain():
    if not os.path.exists(PERSIST_DIRECTORY):
        return None
    vectorstore = FAISS.load_local(PERSIST_DIRECTORY, res["embeddings"], allow_dangerous_deserialization=True)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    combine_docs_chain = create_stuff_documents_chain(res["llm"], res["prompt"])
    return create_retrieval_chain(retriever, combine_docs_chain)

# --- Streamlit UI ---
st.title("🦅 FALCON - Local AI with RAG")

# 1. Sidebar for Management
with st.sidebar:
    st.header("Settings")
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    st.info("Using Local Ollama (Llama3 + Nomic-Embed)")

# 2. Chat History Container (Fixed height to prevent floating)
if "messages" not in st.session_state:
    st.session_state.messages = []

chat_container = st.container(height=550, border=False)
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# 3. Input Area at the Bottom (Gemini-style with Plus Icon)
input_area = st.container()
with input_area:
    col1, col2 = st.columns([1, 10], vertical_alignment="bottom")
    with col1:
        with st.popover("➕", use_container_width=True):
            uploaded_file = st.file_uploader("Upload Syllabus PDF", type=["pdf"], label_visibility="collapsed")
            if uploaded_file:
                with st.spinner("Indexing..."):
                    save_vectorstore(uploaded_file)
                st.success("PDF Ready!")
    with col2:
        query = st.chat_input("Ask about the syllabus...")

# --- Process Input ---
if query:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": query})
    
    # Generate Response
    with st.chat_message("assistant"):
        chain = get_rag_chain()
        if chain:
            with st.spinner("Thinking..."):
                response = chain.invoke({"input": query})
                answer = response["answer"]
        else:
            answer = "Please click the ➕ icon to upload a syllabus PDF first!"
        
        st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
    
    st.rerun() # Refresh to keep messages in the scroll container