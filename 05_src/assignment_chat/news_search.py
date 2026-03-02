import sys
import os
import requests
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from langchain.tools import tool
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from utils.logger import get_logger

_logs = get_logger(__name__)
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.secrets'))

NEWS_URL = "https://news.google.com/rss/search"

class NewsArticle(BaseModel):
    """A recent news article about the queried creature."""
    headline: str = Field(..., description="Title of the news article.")
    source: str = Field(..., description="The news outlet or website domain.")
    date: str = Field(..., description="Date the article was published.")
    url: str = Field(..., description="Link to the full article.")

@tool
def recent_news(query: str) -> NewsArticle | str:
    """Search for recent news articles about a creature or species.
    Use this when the user asks about recent news, conservation updates, or current events."""
    response = requests.get(
        NEWS_URL,
        params={"q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"},
        headers={"User-Agent": "Mozilla/5.0"},
    )
    response.raise_for_status()

    root = ET.fromstring(response.content)
    items = root.findall(".//item")

    if not items:
        return f"No recent news found for '{query}'."

    item = items[0]
    return NewsArticle(
        headline=item.findtext("title") or "Unknown",
        source=item.findtext("source") or "Unknown",
        date=item.findtext("pubDate") or "Unknown",
        url=item.findtext("link") or "Unknown",
    )