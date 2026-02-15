from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from typing import TypedDict, Annotated
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint, HuggingFaceEmbeddings
import sqlite3
# from dotenv import load_dotenv
# load_dotenv()


llm_engine = HuggingFaceEndpoint(
    repo_id="meta-llama/Llama-3.2-3B-Instruct", 
    task="text-generation",
    max_new_tokens=512,
    do_sample=False,
    repetition_penalty=1.03,
)


class ChatBot_State(TypedDict):
    messages : Annotated[list[BaseMessage], add_messages]

chat_llm = ChatHuggingFace(llm=llm_engine)

cnn = sqlite3.connect(database="Chat_DataBase.db",check_same_thread=False)

chekpointer = SqliteSaver(conn=cnn)

def chat_response(state: ChatBot_State):
    
    messages = state["messages"]
    
    response = chat_llm.invoke(messages)

    return{
        "messages" : [AIMessage(content=response.content)]
    }

graph = StateGraph(ChatBot_State)

graph.add_node('chat_response', chat_response)

graph.add_edge(START,'chat_response')
graph.add_edge('chat_response',END)

chat_bot = graph.compile(checkpointer=chekpointer)

# def get_all_threads():
#     all_threads = set()
#     for check in chekpointer.list(None):
#         all_threads.add(check.config['configurable']['thread_id'])
#     return list(all_threads)

def get_all_threads(connection):
    """Directly queries the database to bypass serializer errors."""
    cursor = connection.cursor()
    # Unique thread_ids from the system table 'checkpoints'
    cursor.execute("SELECT DISTINCT thread_id FROM checkpoints")
    # Extract IDs from the list of tuples returned
    return [row[0] for row in cursor.fetchall()]

# Usage with your existing connection
print(get_all_threads(cnn))
