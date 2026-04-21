from dotenv import load_dotenv
from bs4 import BeautifulSoup
from langchain.tools import tool
from rich import print
from tavily import TavilyClient

load_dotenv()
client = TavilyClient()


@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information on a topic.
    Returns titles, URLs, and snippets.
    """
    search_results = client.search(query=query, num_results=1)
    output_lines = []

    for index, result in enumerate(search_results["results"], start=1):
        title = result["title"]
        url = result["url"]
        snippet = result["content"][:300]
        output_lines.append(f"{index}. {title} - {url}\n{snippet}")

    return "\n".join(output_lines)


@tool
def scrap_url(url: str) -> str:
    """
    Scrape and return clean text content from a given URL for deeper reading.
    """
    try:
        print(f"Scraping URL: {url}")
        response = client.get(url=url)
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unwanted sections
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        return soup.get_text(separator=" ", strip=True)

    except Exception as error:
        print(f"Error occurred while scraping {url}: {error}")
        return f"Could not scrape URL: {error}"