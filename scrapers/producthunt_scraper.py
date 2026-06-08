"""
Product Hunt Scraper
Scrapes AI-related product launches
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict
import re
from config import HEADERS, PRODUCT_HUNT_URL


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
        return int(re.sub(r"[^\d]", "", text))
    except ValueError:
        return 0


def check_ai_related(name: str, tagline: str, topics: List[str]) -> bool:
    """Check if a product is AI/ML related"""
    ai_keywords = [
        "ai", "artificial intelligence", "machine learning", "ml", "gpt",
        "llm", "chatgpt", "openai", "claude", "gemini", "copilot",
        "automation", "neural", "deep learning", "nlp", "computer vision",
        "generative", "diffusion", "stable diffusion", "midjourney",
        "langchain", "vector", "embedding", "rag", "agent", "assistant",
        "chatbot", "prompt", "model", "inference", "training"
    ]
    
    text = f"{name} {tagline} {' '.join(topics)}".lower()
    return any(keyword in text for keyword in ai_keywords)


def scrape_producthunt_homepage() -> List[Dict]:
    """Scrape Product Hunt homepage for today's launches"""
    products = []
    
    try:
        response = requests.get(PRODUCT_HUNT_URL, headers=HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "lxml")
        
        # Find product cards - PH uses various selectors
        product_sections = soup.select("[data-test='post-item']")
        
        # Fallback: try different selectors
        if not product_sections:
            product_sections = soup.select("div[class*='styles_item']")
        
        if not product_sections:
            # Try to find any links to posts
            product_links = soup.select("a[href*='/posts/']")
            for link in product_links[:30]:
                href = link.get("href", "")
                if "/posts/" in href and href not in [p.get("url", "") for p in products]:
                    name_elem = link.select_one("h3") or link.select_one("strong") or link
                    name = name_elem.get_text(strip=True) if name_elem else ""
                    
                    if name and len(name) > 2:
                        products.append({
                            "source": "producthunt",
                            "type": "product",
                            "name": name[:100],
                            "url": f"https://www.producthunt.com{href}" if href.startswith("/") else href,
                            "tagline": "",
                            "upvotes": 0,
                            "comments": 0,
                            "topics": [],
                            "is_ai_related": check_ai_related(name, "", []),
                            "scraped_at": datetime.now().isoformat(),
                        })
        
        for section in product_sections:
            try:
                product_data = extract_product_data(section)
                if product_data:
                    products.append(product_data)
            except Exception as e:
                print(f"Error parsing product: {e}")
                continue
                
    except requests.RequestException as e:
        print(f"Error fetching Product Hunt: {e}")
    
    return products


def extract_product_data(element) -> Dict:
    """Extract product data from a DOM element"""
    
    # Get product name
    name_elem = element.select_one("h3") or element.select_one("strong") or element.select_one("a")
    name = name_elem.get_text(strip=True) if name_elem else ""
    
    if not name:
        return None
    
    # Get URL
    link_elem = element.select_one("a[href*='/posts/']") or element.select_one("a")
    url = ""
    if link_elem:
        href = link_elem.get("href", "")
        url = f"https://www.producthunt.com{href}" if href.startswith("/") else href
    
    # Get tagline
    tagline_elem = element.select_one("p") or element.select_one("[class*='tagline']")
    tagline = tagline_elem.get_text(strip=True) if tagline_elem else ""
    
    # Get upvotes
    upvote_elem = element.select_one("[class*='vote']") or element.select_one("button")
    upvotes = 0
    if upvote_elem:
        upvote_text = upvote_elem.get_text(strip=True)
        upvotes = parse_number(upvote_text)
    
    # Get comment count
    comment_elem = element.select_one("[class*='comment']") or element.select_one("a[href*='#comments']")
    comments = 0
    if comment_elem:
        comment_text = comment_elem.get_text(strip=True)
        comments = parse_number(comment_text)
    
    # Get topics/tags
    topic_elems = element.select("[class*='topic']") or element.select("[class*='tag']")
    topics = [t.get_text(strip=True) for t in topic_elems]
    
    return {
        "source": "producthunt",
        "type": "product",
        "name": name,
        "url": url,
        "tagline": tagline,
        "upvotes": upvotes,
        "comments": comments,
        "topics": topics,
        "is_ai_related": check_ai_related(name, tagline, topics),
        "scraped_at": datetime.now().isoformat(),
    }


def scrape_producthunt_ai_topics() -> List[Dict]:
    """Scrape Product Hunt AI-related topics"""
    products = []
    ai_topics = ["artificial-intelligence", "machine-learning", "chatgpt", "ai-tools", "generative-ai"]
    
    for topic in ai_topics:
        try:
            url = f"{PRODUCT_HUNT_URL}/topics/{topic}"
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")
            
            # Find product links
            product_links = soup.select("a[href*='/posts/']")
            
            for link in product_links[:10]:  # Top 10 per topic
                href = link.get("href", "")
                if "/posts/" not in href:
                    continue
                
                name_elem = link.select_one("h3") or link.select_one("strong") or link
                name = name_elem.get_text(strip=True) if hasattr(name_elem, 'get_text') else str(name_elem)
                
                if name and len(name) > 2:
                    products.append({
                        "source": "producthunt",
                        "type": "topic_product",
                        "topic": topic,
                        "name": name[:100],
                        "url": f"https://www.producthunt.com{href}" if href.startswith("/") else href,
                        "tagline": "",
                        "upvotes": 0,
                        "comments": 0,
                        "topics": [topic],
                        "is_ai_related": True,
                        "scraped_at": datetime.now().isoformat(),
                    })
                    
        except requests.RequestException as e:
            print(f"Error fetching PH topic {topic}: {e}")
            continue
    
    # Remove duplicates by URL
    seen = set()
    unique_products = []
    for product in products:
        if product["url"] not in seen:
            seen.add(product["url"])
            unique_products.append(product)
    
    return unique_products


def get_all_producthunt_data() -> List[Dict]:
    """Get all Product Hunt data"""
    print("🚀 Scraping Product Hunt launches...")
    
    homepage_products = scrape_producthunt_homepage()
    print(f"   Found {len(homepage_products)} products on homepage")
    
    # Filter to AI-related
    ai_products = [p for p in homepage_products if p.get("is_ai_related", False)]
    print(f"   {len(ai_products)} are AI-related")
    
    print("🔍 Scraping Product Hunt AI topics...")
    topic_products = scrape_producthunt_ai_topics()
    print(f"   Found {len(topic_products)} products from AI topics")
    
    # Combine and deduplicate
    all_products = ai_products + homepage_products[:15]  # Top 15 regardless
    seen = set()
    for product in topic_products:
        if product["url"] not in seen and product["url"]:
            all_products.append(product)
            seen.add(product["url"])
    
    return all_products


if __name__ == "__main__":
    products = get_all_producthunt_data()
    print(f"\n✅ Total Product Hunt products collected: {len(products)}")
    for product in products[:5]:
        print(f"   - {product['name']}: 👍 {product.get('upvotes', 0)}")
