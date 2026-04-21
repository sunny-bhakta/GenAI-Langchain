from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from tools import scrap_url, web_search

# Load environment variables
load_dotenv()

# Shared LLM config
MODEL = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)


def build_search_agent():
    """Agent responsible for web search."""
    return create_agent(
        model=MODEL,
        tools=[web_search],
    )


def build_reader_agent():
    """Agent responsible for reading/scraping URLs."""
    return create_agent(
        model=MODEL,
        tools=[scrap_url],
    )


writer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert research writer. Write clear, structured and insightful reports.",
        ),
        (
            "human",
            """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional.""",
        ),
    ]
)

writer_chain = writer_prompt | MODEL | StrOutputParser()


critic_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a sharp and constructive research critic. Be honest and specific.",
        ),
        (
            "human",
            """Report:
{report}

Response in below exact format:
Strengths:
- ...

Weaknesses:
- ...

One line verdict:
...""",
        ),
    ]
)

critic_prompt_chain = critic_prompt | MODEL | StrOutputParser()