from langchain.tools import tool
import requests
from dotenv import load_dotenv
import os
from tavily import TavilyClient
from rich import print
from bs4 import BeautifulSoup
from readability import Document
import trafilatura
import re 


load_dotenv()

tavily = TavilyClient(api_key= os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query : str) -> str:
    """
    Search on the web for latest and reliable information for a query.
    Return titles , URLs and snippets.
    """

    results = tavily.search(query=query ,max_results=5)
    out = []

    for result in results["results"]:
        out.append(f"Title :{result['title']}\nURL : {result['url']}\nSnippet :{result['content'][:350]}\n")

    return "\n".join(out)



@tool
def scrape_url(url: str) -> str:
    """
    Scrape and extract clean readable content from a webpage.

    Extraction strategy:
    1. Trafilatura (best for articles/blogs)
    2. Readability (extracts the main article)
    3. BeautifulSoup fallback (extract everything visible)
    """

    # Headers make our request look like it is coming from a real browser.
    # Many websites reject requests without a User-Agent.
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/",
    }

    try:
       
        # Step 1 : Download the webpage
        
        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        # Raise an exception for HTTP errors (404, 403, 500, etc.)
        response.raise_for_status()

        # HTML source code of the webpage
        html = response.text

        
        # Strategy 1 : Trafilatura
        # Best for blogs, news articles and documentation pages.
        # It automatically removes ads, menus and boilerplate.
        
        extracted = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=False
        )

        # Accept only if meaningful content was extracted.
        if extracted and len(extracted.strip()) > 200:
            cleaned = re.sub(r"\s+", " ", extracted)
            return cleaned[:5000]

        
        # Strategy 2 : Readability
        # Tries to isolate the main article from the page.
        
        doc = Document(html)

        # Returns HTML containing mainly the article body
        clean_html = doc.summary()

        soup = BeautifulSoup(clean_html, "html.parser")

        # Remove unwanted HTML elements
        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form"
        ]):
            tag.decompose()

        # Extract only visible text
        text = soup.get_text(separator=" ", strip=True)

        if text and len(text.strip()) > 200:
            cleaned = re.sub(r"\s+", " ", text)
            return cleaned[:5000]

        
        # Strategy 3 : BeautifulSoup Fallback
        # If everything else fails, extract all visible text.
        
        soup = BeautifulSoup(html, "html.parser")

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form"
        ]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)

        # Replace multiple spaces/newlines/tabs with a single space
        cleaned = re.sub(r"\s+", " ", text)

        if cleaned:
            return cleaned[:5000]

        return "Could not extract meaningful content from the page."

    # Request took too long
    except requests.exceptions.Timeout:
        return "Request timed out while scraping the URL."

    # HTTP errors like 403, 404, 500
    except requests.exceptions.HTTPError as e:
        return f"HTTP Error: {e}"

    # Network-related errors
    except requests.exceptions.RequestException as e:
        return f"Request Error: {e}"

    # Any unexpected error
    except Exception as e:
        return f"Unexpected Error: {e}"