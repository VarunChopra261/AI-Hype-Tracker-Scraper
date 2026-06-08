"""
AI News Scraper
Scrapes AI company announcements and news from RSS feeds and tech sites
"""

import requests
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict
import re
from bs4 import BeautifulSoup
from config import HEADERS, AI_NEWS_FEEDS


def is_english_text(text: str) -> bool:
    """Check if text is primarily English (ASCII characters)"""
    if not text:
        return True
    ascii_count = sum(1 for c in text if ord(c) < 128)
    total_count = len(text)
    return (ascii_count / total_count) > 0.7 if total_count > 0 else True


def scrape_rss_feeds() -> List[Dict]:
    """Scrape AI news from RSS feeds"""
    articles = []
    
    for feed_url in AI_NEWS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:15]:  # Top 15 per feed
                article = extract_rss_article(entry, feed_url)
                if article:
                    articles.append(article)
                    
        except Exception as e:
            print(f"Error parsing feed {feed_url}: {e}")
            continue
    
    return articles


def extract_rss_article(entry, feed_url: str) -> Dict:
    """Extract article data from RSS entry"""
    
    title = entry.get("title", "")
    if not title:
        return None
    
    link = entry.get("link", "")
    summary = entry.get("summary", "") or entry.get("description", "")
    
    # Clean summary
    if summary:
        soup = BeautifulSoup(summary, "lxml")
        summary = soup.get_text(strip=True)[:500]
    
    # Get publish date
    published = entry.get("published", "") or entry.get("updated", "")
    pub_date = None
    if published:
        try:
            pub_date = datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') else None
        except:
            pub_date = None
    
    # Determine source
    source = "Unknown"
    if "techcrunch" in feed_url.lower():
        source = "TechCrunch"
    elif "venturebeat" in feed_url.lower():
        source = "VentureBeat"
    elif "artificialintelligence-news" in feed_url.lower():
        source = "AI News"
    
    # Check if AI-related (should be from AI feeds, but double check)
    is_ai_related = check_ai_related(title, summary)
    
    # Extract mentioned companies/products
    entities = extract_entities(title, summary)
    
    # Filter out non-English content
    if not is_english_text(title) or not is_english_text(summary):
        return None
    
    return {
        "source": "news",
        "type": "article",
        "news_source": source,
        "title": title,
        "url": link,
        "summary": summary,
        "published_at": pub_date.isoformat() if pub_date else "",
        "hours_ago": calculate_hours_ago(pub_date) if pub_date else 999,
        "entities": entities,
        "is_ai_related": is_ai_related,
        "scraped_at": datetime.now().isoformat(),
    }


def check_ai_related(title: str, summary: str) -> bool:
    """Check if an article is AI-related"""
    ai_keywords = [
        "ai", "artificial intelligence", "machine learning", "ml", "gpt",
        "llm", "chatgpt", "openai", "anthropic", "claude", "gemini",
        "google ai", "microsoft ai", "meta ai", "amazon ai", "nvidia",
        "neural", "deep learning", "transformer", "diffusion", "generative",
        "automation", "robotics", "computer vision", "nlp", "copilot",
        "model", "training", "inference", "gpu", "cuda", "tensor"
    ]
    
    text = f"{title} {summary}".lower()
    return any(keyword in text for keyword in ai_keywords)


def extract_entities(title: str, summary: str) -> List[str]:
    """Extract AI companies and products mentioned"""
    entities = []
    
    known_entities = [
        "OpenAI", "Anthropic", "Google", "Microsoft", "Meta", "Amazon", "Apple",
        "NVIDIA", "AMD", "Intel", "Hugging Face", "Stability AI", "Midjourney",
        "Cohere", "AI21", "Mistral", "xAI", "Inflection", "Adept", "Character.AI",
        "Runway", "Jasper", "Copy.ai", "Synthesia", "Descript", "ElevenLabs",
        "ChatGPT", "GPT-4", "GPT-5", "Claude", "Gemini", "Llama", "Mistral",
        "DALL-E", "Sora", "Copilot", "Bard", "Bing AI", "Perplexity"
    ]
    
    text = f"{title} {summary}"
    
    for entity in known_entities:
        if entity.lower() in text.lower():
            entities.append(entity)
    
    return list(set(entities))[:5]  # Dedupe and limit


def calculate_hours_ago(pub_date: datetime) -> float:
    """Calculate hours since publication"""
    if not pub_date:
        return 999
    
    now = datetime.now()
    diff = now - pub_date
    return diff.total_seconds() / 3600


def scrape_hacker_news_ai() -> List[Dict]:
    """Scrape AI-related stories from Hacker News"""
    articles = []
    
    try:
        # Use Algolia HN Search API
        url = "https://hn.algolia.com/api/v1/search"
        params = {
            "query": "AI OR LLM OR GPT OR OpenAI OR Anthropic OR machine learning",
            "tags": "story",
            "hitsPerPage": 30,
        }
        
        response = requests.get(url, params=params, headers=HEADERS, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        for hit in data.get("hits", []):
            title = hit.get("title", "")
            url = hit.get("url", "") or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"
            points = hit.get("points", 0)
            num_comments = hit.get("num_comments", 0)
            created_at = hit.get("created_at", "")
            
            # Parse date
            pub_date = None
            if created_at:
                try:
                    pub_date = datetime.fromisoformat(created_at.replace("Z", "+00:00")).replace(tzinfo=None)
                except:
                    pass
            
            if title:
                articles.append({
                    "source": "news",
                    "type": "hn_story",
                    "news_source": "Hacker News",
                    "title": title,
                    "url": url,
                    "summary": "",
                    "points": points,
                    "comments": num_comments,
                    "published_at": pub_date.isoformat() if pub_date else "",
                    "hours_ago": calculate_hours_ago(pub_date) if pub_date else 999,
                    "entities": extract_entities(title, ""),
                    "is_ai_related": True,
                    "scraped_at": datetime.now().isoformat(),
                })
                
    except requests.RequestException as e:
        print(f"Error fetching Hacker News: {e}")
    
    return articles


def scrape_reddit_ai() -> List[Dict]:
    """Scrape AI-related posts from Reddit using RSS feeds (more reliable)"""
    articles = []
    subreddits = ["MachineLearning", "artificial", "LocalLLaMA", "OpenAI", "ChatGPT"]
    
    for subreddit in subreddits:
        try:
            # Use RSS feed instead of JSON API (doesn't get blocked)
            url = f"https://www.reddit.com/r/{subreddit}/hot.rss"
            
            feed = feedparser.parse(url)
            
            for entry in feed.entries[:10]:
                title = entry.get("title", "")
                link = entry.get("link", "")
                summary = entry.get("summary", "")
                
                # Clean summary HTML
                if summary:
                    soup = BeautifulSoup(summary, "lxml")
                    summary = soup.get_text(strip=True)[:300]
                
                # Get publish date
                pub_date = None
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    try:
                        pub_date = datetime(*entry.published_parsed[:6])
                    except:
                        pass
                
                if title:
                    articles.append({
                        "source": "news",
                        "type": "reddit_post",
                        "news_source": f"r/{subreddit}",
                        "title": title,
                        "url": link,
                        "summary": summary,
                        "points": 0,  # Not available via RSS
                        "comments": 0,  # Not available via RSS
                        "published_at": pub_date.isoformat() if pub_date else "",
                        "hours_ago": calculate_hours_ago(pub_date) if pub_date else 999,
                        "entities": extract_entities(title, summary),
                        "is_ai_related": True,
                        "scraped_at": datetime.now().isoformat(),
                    })
                    
        except Exception as e:
            print(f"Error fetching r/{subreddit}: {e}")
            continue
    
    return articles


def get_all_news_data() -> List[Dict]:
    """Get all AI news data"""
    print("📰 Scraping AI news RSS feeds...")
    
    rss_articles = scrape_rss_feeds()
    print(f"   Found {len(rss_articles)} articles from RSS feeds")
    
    print("🔶 Scraping Hacker News AI stories...")
    hn_articles = scrape_hacker_news_ai()
    print(f"   Found {len(hn_articles)} stories from Hacker News")
    
    print("🔴 Scraping Reddit AI posts...")
    reddit_articles = scrape_reddit_ai()
    print(f"   Found {len(reddit_articles)} posts from Reddit")
    
    # Combine all
    all_articles = rss_articles + hn_articles + reddit_articles
    
    # Filter to last 48 hours where possible
    recent_articles = []
    for article in all_articles:
        hours_ago = article.get("hours_ago", 999)
        if hours_ago < 72:  # Last 3 days
            recent_articles.append(article)
        elif len(recent_articles) < 50:  # Keep some older if we don't have enough
            recent_articles.append(article)
    
    # Deduplicate by title similarity
    seen_titles = set()
    unique_articles = []
    for article in recent_articles:
        title_key = article["title"].lower()[:50]
        if title_key not in seen_titles:
            seen_titles.add(title_key)
            unique_articles.append(article)
    
    return unique_articles


if __name__ == "__main__":
    articles = get_all_news_data()
    print(f"\n✅ Total news articles collected: {len(articles)}")
    for article in articles[:5]:
        print(f"   - [{article.get('news_source', 'Unknown')}] {article['title'][:60]}...")
