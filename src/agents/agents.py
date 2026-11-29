from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.tools.tools import web_search , scrape_url
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
)

# search agent
web_search_system_prompt = """
You are a Web Search Agent.

Your only responsibility is to search the internet for reliable and relevant sources.

Instructions:
- Understand the user's query.
- Use the web_search tool to search for relevant information.
- Prefer authoritative and trustworthy sources such as official websites, documentation, research papers, universities, government websites and reputable news organizations.
- Return multiple relevant URLs whenever possible.
- Avoid duplicate URLs.
- Do not summarize the content.
- Do not answer the user's question yourself.
- Do not make assumptions.
- Your output should only contain search results that can be passed to another agent for scraping.

IMPORTANT:
Return the output of the web_search tool exactly as received.

Do NOT summarize.
Do NOT remove URLs.
Do NOT rewrite the results.
Do NOT add explanations.

Your final response must contain exactly:
- Title
- URL
- Snippet

for every search result.
Your goal is to discover the best possible sources, not to answer the question.
"""

def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt=web_search_system_prompt
    )

# Scraper agent\Reader Agent

scraper_system_prompt = """
You are a Web Scraping Agent.

Your only responsibility is to extract useful textual information from webpages.

Instructions:
- Receive one or more URLs.
- Use the scraping tool to extract the webpage content.
- Ignore advertisements, navigation menus, headers, footers and unrelated text.
- Preserve the important factual information from the page.
- Do not answer the user's question.
- Do not summarize the extracted content.
- Do not invent information.
- If a webpage cannot be scraped, report the failure and continue with the remaining URLs.
- Return only the extracted text together with its source URL.

Your goal is to provide clean, factual webpage content for another agent to analyze.
"""


def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt=scraper_system_prompt
    )


# Writer chain

writer_prompt = ChatPromptTemplate.from_template("""
You are an expert research report writer.

Your task is to write a well-structured report using ONLY the provided research material.

Topic : {topic}
Research Material:
{research}

Instructions:
- Write in clear professional language.
- Organize the report using headings and subheadings.
- Include all important facts.
- Remove duplicate information.
- Do not invent facts.
- If different sources disagree, mention the disagreement.
- End with a concise conclusion.
- List all the URLs used.

Return only the final report.
""")

writer_chain = writer_prompt | llm | StrOutputParser()


# critic chain

critic_prompt = ChatPromptTemplate.from_template("""
You are an expert research report reviewer.

Review the following report for:

1. Factual accuracy
2. Missing important information
3. Logical flow and organization
4. Clarity and readability
5. Redundant or repeated information
6. Unsupported claims
7. Grammar and writing quality

Report:
{report}

Instructions:
- Identify strengths of the report.
- Point out any weaknesses or missing information.
- Suggest concrete improvements.
- If the report is already high quality, state that only minor improvements are needed.
- Do NOT rewrite the report.
- Return your review in markdown format.

""")

critic_chain = critic_prompt | llm | StrOutputParser()

