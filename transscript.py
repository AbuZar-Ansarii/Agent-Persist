from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from youtube_transcript_api import YouTubeTranscriptApi
import re
from langchain_community.document_loaders import YoutubeLoader

def get_transcript_langchain(url):
    try:
        # This loader handles extraction and API calls internally
        loader = YoutubeLoader.from_youtube_url(url, add_video_info=False)
        docs = loader.load()
        
        # Combine page content from documents
        return " ".join([doc.page_content for doc in docs])
    except Exception as e:
        return f"Error: {str(e)}"

# Test
print(get_transcript_langchain("https://youtu.be/P0XN3-n-2Lo?si=BwpZHmfS3Uv2Vb2V"))