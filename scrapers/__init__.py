"""
Scrapers package for AI Hype Tracker
"""

from .github_scraper import get_all_github_data, scrape_github_trending
from .producthunt_scraper import get_all_producthunt_data
from .huggingface_scraper import get_all_huggingface_data
from .news_scraper import get_all_news_data

__all__ = [
    "get_all_github_data",
    "scrape_github_trending",
    "get_all_producthunt_data",
    "get_all_huggingface_data",
    "get_all_news_data",
]
