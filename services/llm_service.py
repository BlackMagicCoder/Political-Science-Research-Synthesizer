from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

from services.prompt_service import RESEARCH_PROMPT


def create_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0
    )


def build_research_chain(llm):
    return RESEARCH_PROMPT | llm | StrOutputParser()
