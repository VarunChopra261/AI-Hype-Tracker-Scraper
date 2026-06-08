"""
Configuration settings for AI Hype Tracker
"""

# User Agent for web requests
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Request headers
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}

# GitHub settings
GITHUB_TRENDING_URL = "https://github.com/trending"
GITHUB_AI_TOPICS = ["machine-learning", "deep-learning", "artificial-intelligence", "llm", "generative-ai", "transformers"]

# Product Hunt settings
PRODUCT_HUNT_URL = "https://www.producthunt.com"

# Hugging Face settings
HUGGINGFACE_API_URL = "https://huggingface.co/api/models"
HUGGINGFACE_MODELS_URL = "https://huggingface.co/models"

# AI News sources (RSS feeds)
AI_NEWS_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.artificialintelligence-news.com/feed/",
    "https://venturebeat.com/category/ai/feed/",
]

# Virality scoring weights
VIRALITY_WEIGHTS = {
    "github": {
        "stars": 1.0,
        "forks": 2.0,
        "stars_today": 5.0,
    },
    "producthunt": {
        "upvotes": 1.0,
        "comments": 3.0,
    },
    "huggingface": {
        "likes": 1.0,
        "downloads": 0.001,
    },
    "news": {
        "recency_hours": -0.5,  # Newer is better
        "source_weight": 1.0,
    }
}

# Output settings
OUTPUT_DIR = "output"
DASHBOARD_FILENAME = "ai_hype_dashboard"
