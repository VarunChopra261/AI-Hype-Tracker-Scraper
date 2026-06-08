"""
GitHub Trending Repositories Scraper
Scrapes trending repos with AI/ML focus
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional
import re
from config import HEADERS, GITHUB_TRENDING_URL, GITHUB_AI_TOPICS


def is_english_text(text: str) -> bool:
    """Check if text is primarily English (ASCII characters)"""
    if not text:
        return True
    # Count ASCII letters vs non-ASCII characters
    ascii_count = sum(1 for c in text if ord(c) < 128)
    total_count = len(text)
    # If more than 70% ASCII, consider it English
    return (ascii_count / total_count) > 0.7 if total_count > 0 else True


def parse_number(text: str) -> int:
    """Parse numbers like '1.2k' to integers"""
    if not text:
        return 0
    text = text.strip().lower().replace(",", "")
    if "k" in text:
        return int(float(text.replace("k", "")) * 1000)
    if "m" in text:
        return int(float(text.replace("m", "")) * 1000000)
    try:
        return int(text)
    except ValueError:
        return 0


def scrape_github_trending(time_range: str = "daily", language: str = "") -> List[Dict]:
    """
    Scrape GitHub trending repositories
    
    Args:
        time_range: 'daily', 'weekly', or 'monthly'
        language: Filter by programming language (e.g., 'python')
    
    Returns:
        List of trending repository data
    """
    repos = []
    
    # Build URL
    url = GITHUB_TRENDING_URL
    if language:
        url += f"/{language}"
    url += f"?since={time_range}"
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "lxml")
        
        # Find all repository articles
        repo_articles = soup.select("article.Box-row")
        
        for article in repo_articles:
            try:
                repo_data = extract_repo_data(article)
                if repo_data:
                    repos.append(repo_data)
            except Exception as e:
                print(f"Error parsing repo: {e}")
                continue
                
    except requests.RequestException as e:
        print(f"Error fetching GitHub trending: {e}")
    
    return repos


def extract_repo_data(article) -> Optional[Dict]:
    """Extract repository data from an article element"""
    
    # Get repo name and URL
    repo_link = article.select_one("h2 a")
    if not repo_link:
        return None
    
    repo_path = repo_link.get("href", "").strip("/")
    if not repo_path:
        return None
    
    parts = repo_path.split("/")
    if len(parts) < 2:
        return None
    
    owner, name = parts[0], parts[1]
    
    # Get description
    description_elem = article.select_one("p")
    description = description_elem.get_text(strip=True) if description_elem else ""
    
    # Get language
    language_elem = article.select_one("[itemprop='programmingLanguage']")
    language = language_elem.get_text(strip=True) if language_elem else "Unknown"
    
    # Get stars
    stars_elem = article.select_one("a[href*='/stargazers']")
    stars = parse_number(stars_elem.get_text(strip=True)) if stars_elem else 0
    
    # Get forks
    forks_elem = article.select_one("a[href*='/forks']")
    forks = parse_number(forks_elem.get_text(strip=True)) if forks_elem else 0
    
    # Get stars today
    stars_today_elem = article.select_one("span.d-inline-block.float-sm-right")
    stars_today_text = stars_today_elem.get_text(strip=True) if stars_today_elem else "0"
    stars_today_match = re.search(r"([\d,]+)", stars_today_text)
    stars_today = parse_number(stars_today_match.group(1)) if stars_today_match else 0
    
    # Get built by (contributors)
    contributors = []
    contrib_imgs = article.select("a[data-hovercard-type='user'] img")
    for img in contrib_imgs[:5]:  # Limit to 5
        alt = img.get("alt", "").replace("@", "")
        if alt:
            contributors.append(alt)
    
    # Check if AI-related
    is_ai_related = check_ai_related(name, description)
    
    # Filter out non-English content
    if not is_english_text(description) or not is_english_text(name):
        return None
    
    return {
        "source": "github",
        "type": "repository",
        "owner": owner,
        "name": name,
        "full_name": f"{owner}/{name}",
        "url": f"https://github.com/{repo_path}",
        "description": description,
        "language": language,
        "stars": stars,
        "forks": forks,
        "stars_today": stars_today,
        "contributors": contributors,
        "is_ai_related": is_ai_related,
        "scraped_at": datetime.now().isoformat(),
    }


def check_ai_related(name: str, description: str) -> bool:
    """Check if a repository is AI/ML related"""
    ai_keywords = [
        "ai", "ml", "machine-learning", "deep-learning", "neural", "gpt",
        "llm", "transformer", "bert", "diffusion", "stable", "midjourney",
        "openai", "anthropic", "langchain", "llama", "mistral", "gemini",
        "copilot", "chatbot", "nlp", "computer-vision", "pytorch", "tensorflow",
        "huggingface", "model", "training", "inference", "embedding", "vector",
        "rag", "agent", "autonomous", "generative", "prompt", "fine-tune"
    ]
    
    text = f"{name} {description}".lower()
    return any(keyword in text for keyword in ai_keywords)


def scrape_github_ai_topics() -> List[Dict]:
    """Scrape repositories from AI-related topics"""
    all_repos = []
    
    for topic in GITHUB_AI_TOPICS:
        try:
            url = f"https://github.com/topics/{topic}?o=desc&s=updated"
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")
            
            # Find repository cards
            repo_cards = soup.select("article.border")
            
            for card in repo_cards[:10]:  # Top 10 per topic
                try:
                    repo_link = card.select_one("h3 a")
                    if not repo_link:
                        continue
                    
                    repo_path = repo_link.get("href", "").strip("/")
                    parts = repo_path.split("/")
                    if len(parts) < 2:
                        continue
                    
                    desc_elem = card.select_one("p")
                    description = desc_elem.get_text(strip=True) if desc_elem else ""
                    
                    stars_elem = card.select_one("a[href*='/stargazers']")
                    stars = parse_number(stars_elem.get_text(strip=True)) if stars_elem else 0
                    
                    all_repos.append({
                        "source": "github",
                        "type": "topic_repo",
                        "topic": topic,
                        "owner": parts[0],
                        "name": parts[1],
                        "full_name": f"{parts[0]}/{parts[1]}",
                        "url": f"https://github.com/{repo_path}",
                        "description": description,
                        "stars": stars,
                        "is_ai_related": True,
                        "scraped_at": datetime.now().isoformat(),
                    })
                except Exception as e:
                    continue
                    
        except requests.RequestException as e:
            print(f"Error fetching topic {topic}: {e}")
            continue
    
    # Remove duplicates
    seen = set()
    unique_repos = []
    for repo in all_repos:
        if repo["full_name"] not in seen:
            seen.add(repo["full_name"])
            unique_repos.append(repo)
    
    return unique_repos


def get_all_github_data() -> List[Dict]:
    """Get all GitHub trending data (trending + AI topics)"""
    print("📦 Scraping GitHub trending repositories...")
    
    trending = scrape_github_trending()
    print(f"   Found {len(trending)} trending repos")
    
    # Filter to AI-related
    ai_trending = [r for r in trending if r.get("is_ai_related", False)]
    print(f"   {len(ai_trending)} are AI-related")
    
    print("🔬 Scraping GitHub AI topics...")
    topic_repos = scrape_github_ai_topics()
    print(f"   Found {len(topic_repos)} repos from AI topics")
    
    # Combine and deduplicate properly
    seen = set()
    unique_repos = []
    
    # First add AI trending repos
    for repo in ai_trending:
        if repo["full_name"] not in seen:
            seen.add(repo["full_name"])
            unique_repos.append(repo)
    
    # Then add top trending (even if not AI)
    for repo in trending[:20]:
        if repo["full_name"] not in seen:
            seen.add(repo["full_name"])
            unique_repos.append(repo)
    
    # Finally add topic repos
    for repo in topic_repos:
        if repo["full_name"] not in seen:
            seen.add(repo["full_name"])
            unique_repos.append(repo)
    
    return unique_repos


if __name__ == "__main__":
    repos = get_all_github_data()
    print(f"\n✅ Total GitHub repos collected: {len(repos)}")
    for repo in repos[:5]:
        print(f"   - {repo['full_name']}: ⭐ {repo.get('stars', 0)}")
