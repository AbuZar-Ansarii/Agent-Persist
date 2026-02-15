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


# speech imports
import whisper
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

fs = 44100
seconds = 5

print("Speak")
audio = sd.rec(int(seconds* fs),samplerate=fs,channels=1)
sd.wait()
write("input.wav", fs, audio)

model = WhisperModel("small", device="cpu", compute_type="int8")

def transcribe_audio(file_path):
    segments, info = model.transcribe(file_path, beam_size=5)
    return "".join([s.text for s in segments])

print(transcribe_audio("input.wav"))

# result = model.transcribe("input.wav")

# text = result['text']
# print("You Said: ", text)


# st.title("States Of Model")
# cnn = sqlite3.connect(database="testing.db",check_same_thread=False)

# memory = SqliteSaver(conn=cnn)
# # st.title("Peesistance ChatBot")

# @st.cache_resource
# def load_model():
#     # 1. Setup the Model
#     model = ChatOllama(model="ministral-3:14b-cloud",temperature=0.8)
#     return model


# user_id = str(uuid4())

# llm = load_model()
# tools = []
# tools = [search]
# agent = create_react_agent(model= llm,tools= tools, checkpointer=memory)

# config = {"configurable": {"thread_id": "user_123"}}

# state = memory.get(config=config)

# # if state:
# #     # 3. Extract messages from the state
# #     messages = state.get("channel_values", {}).get("messages", [])
    
# #     st.subheader("Conversation History")
# #     for msg in messages:
# #         # Check type (HumanMessage vs AIMessage)
# #         role = "User" if msg.type == "human" else "AI"
# #         st.markdown(f"**{role}:** {msg.content}")
# # else:
# #     st.info("No history found for this thread.")



# # if st.button("Use Audio"):
# #     # 4. Chat Loop
# #     aud = st.audio_input("speak...")
# # else:
# #     query = st.text_input("ask... ")

# #     if st.button("Send"):
# #         response = agent.invoke(
# #                             {"messages": query},config=config
# #                         )
# #         st.write(response["messages"][-1].content)