import os
import requests
from langchain_ollama import ChatOllama
from langchain_classic import hub
from langchain_classic.agents import create_react_agent
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_tavily import TavilySearch
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.tools import tool
from dotenv import load_dotenv
load_dotenv()

from langchain_google_community import GmailToolkit
from langchain_google_community.gmail.utils import build_resource_service, get_gmail_credentials

credentials = get_gmail_credentials(
    token_file="token.json",
    scopes=["https://mail.google.com/"],
)
api_resource = build_resource_service(credentials=credentials)
gmail_toolkit = GmailToolkit(api_resource=api_resource)

gmail_tools = gmail_toolkit.get_tools()

# toolist
web_browser = TavilySearch(max_results=2)

@tool
def web_search(query: str) -> str:
    """this tool can search anything on web for current information."""
    results = web_browser.run(query)
    return results

@tool
def get_weather(city):
    '''this tool gives the current weather for a given city.'''
    # 1. convert city → lat/lon using Open-Meteo geocoding (free)
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}"
    geo_res = requests.get(geo_url).json()

    if "results" not in geo_res:
        return "City not found."

    lat = geo_res["results"][0]["latitude"]
    lon = geo_res["results"][0]["longitude"]

    # 2. get weather
    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    weather_res = requests.get(weather_url).json()

    temp = weather_res["current_weather"]["temperature"]
    wind = weather_res["current_weather"]["windspeed"]

    return f"Weather in {city}:\nTemperature: {temp}°C\nWind Speed: {wind} km/h"


# tools
tools = [get_weather,web_search, gmail_tools]

# llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# 3. Initialize Cloud Model
llm = ChatOllama(
    model="ministral-3:14b-cloud", 
    base_url="http://localhost:11434",
    temperature=0
)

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

query = input("You: ",)

mes = [SystemMessage(content=sys_message), HumanMessage(content=query)]
response = agent.invoke({'messages': mes})
print("AI: \n",response['messages'][-1].content)
