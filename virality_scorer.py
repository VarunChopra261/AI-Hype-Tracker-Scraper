"""
Virality Scoring System
Ranks all scraped items by their virality/hype potential
"""

from datetime import datetime
from typing import List, Dict, Tuple
import math
from config import VIRALITY_WEIGHTS


def calculate_github_score(item: Dict) -> float:
    """Calculate virality score for GitHub repos"""
    weights = VIRALITY_WEIGHTS["github"]
    
    stars = item.get("stars", 0)
    forks = item.get("forks", 0)
    stars_today = item.get("stars_today", 0)
    
    # Base score from total stars (log scale to prevent mega-repos from dominating)
    base_score = math.log10(stars + 1) * weights["stars"] * 10
    
    # Fork engagement
    fork_score = math.log10(forks + 1) * weights["forks"] * 5
    
    # Stars today is a strong viral signal
    today_score = stars_today * weights["stars_today"]
    
    # Bonus for AI-related repos
    ai_bonus = 20 if item.get("is_ai_related", False) else 0
    
    # Velocity bonus (stars today relative to total)
    velocity = (stars_today / max(stars, 1)) * 100
    velocity_bonus = min(velocity * 2, 50)  # Cap at 50
    
    total = base_score + fork_score + today_score + ai_bonus + velocity_bonus
    
    return round(total, 2)


def calculate_producthunt_score(item: Dict) -> float:
    """Calculate virality score for Product Hunt products"""
    weights = VIRALITY_WEIGHTS["producthunt"]
    
    upvotes = item.get("upvotes", 0)
    comments = item.get("comments", 0)
    
    # Upvote score
    upvote_score = math.log10(upvotes + 1) * weights["upvotes"] * 20
    
    # Comment score (comments indicate engagement)
    comment_score = math.log10(comments + 1) * weights["comments"] * 15
    
    # AI bonus
    ai_bonus = 25 if item.get("is_ai_related", False) else 0
    
    # Topic bonus
    topic_bonus = 0
    topics = item.get("topics", [])
    hot_topics = ["ai", "artificial-intelligence", "chatgpt", "generative-ai", "llm"]
    if any(t.lower() in hot_topics for t in topics):
        topic_bonus = 15
    
    total = upvote_score + comment_score + ai_bonus + topic_bonus
    
    return round(total, 2)


def calculate_huggingface_score(item: Dict) -> float:
    """Calculate virality score for Hugging Face models"""
    weights = VIRALITY_WEIGHTS["huggingface"]
    
    likes = item.get("likes", 0)
    downloads = item.get("downloads", 0)
    
    # Likes score
    likes_score = math.log10(likes + 1) * weights["likes"] * 25
    
    # Downloads score (log scale due to huge variance)
    downloads_score = math.log10(downloads + 1) * weights["downloads"] * 10
    
    # Model type bonuses
    type_bonus = 0
    model_type = item.get("model_type", "").lower()
    if "llm" in model_type or "text generation" in model_type:
        type_bonus = 20
    elif "image" in model_type:
        type_bonus = 15
    elif "embedding" in model_type:
        type_bonus = 10
    
    # Recency bonus for new models
    is_new = item.get("is_new", False)
    recency_bonus = 15 if is_new else 0
    
    # Author reputation bonus (known orgs)
    author_bonus = 0
    author = item.get("author", "").lower()
    top_authors = ["meta-llama", "mistralai", "google", "microsoft", "openai", "stabilityai", "huggingface"]
    if any(a in author for a in top_authors):
        author_bonus = 25
    
    total = likes_score + downloads_score + type_bonus + recency_bonus + author_bonus
    
    return round(total, 2)


def calculate_news_score(item: Dict) -> float:
    """Calculate virality score for news articles"""
    weights = VIRALITY_WEIGHTS["news"]
    
    # Recency score (newer = better)
    hours_ago = item.get("hours_ago", 999)
    recency_score = max(0, 50 - (hours_ago * abs(weights["recency_hours"])))
    
    # Engagement score for Reddit/HN
    points = item.get("points", 0)
    comments = item.get("comments", 0)
    engagement_score = math.log10(points + 1) * 10 + math.log10(comments + 1) * 8
    
    # Source weight
    source_bonus = 0
    news_source = item.get("news_source", "").lower()
    if "hacker news" in news_source:
        source_bonus = 15
    elif any(s in news_source for s in ["techcrunch", "venturebeat"]):
        source_bonus = 12
    elif "reddit" in news_source:
        source_bonus = 10
    
    # Entity bonus (mentions of hot companies)
    entities = item.get("entities", [])
    hot_entities = ["openai", "anthropic", "google", "nvidia", "chatgpt", "gpt-4", "claude"]
    entity_bonus = sum(5 for e in entities if e.lower() in hot_entities)
    entity_bonus = min(entity_bonus, 25)  # Cap at 25
    
    total = recency_score + engagement_score + source_bonus + entity_bonus
    
    return round(total, 2)


def calculate_virality_score(item: Dict) -> float:
    """Calculate virality score based on item source"""
    source = item.get("source", "")
    
    if source == "github":
        return calculate_github_score(item)
    elif source == "producthunt":
        return calculate_producthunt_score(item)
    elif source == "huggingface":
        return calculate_huggingface_score(item)
    elif source == "news":
        return calculate_news_score(item)
    else:
        return 0.0


def get_virality_tier(score: float) -> Tuple[str, str]:
    """Get virality tier label and emoji"""
    if score >= 100:
        return "🔥 VIRAL", "viral"
    elif score >= 70:
        return "📈 HOT", "hot"
    elif score >= 40:
        return "✨ TRENDING", "trending"
    elif score >= 20:
        return "👀 NOTABLE", "notable"
    else:
        return "📋 TRACKED", "tracked"


def rank_all_items(items: List[Dict]) -> List[Dict]:
    """
    Rank all items by virality score
    
    Args:
        items: List of scraped items from all sources
    
    Returns:
        Sorted list with virality scores added (deduplicated)
    """
    # First deduplicate by unique identifier
    seen = set()
    unique_items = []
    
    for item in items:
        # Create unique key based on source
        source = item.get("source", "")
        if source == "github":
            key = f"github:{item.get('full_name', '')}"
        elif source == "huggingface":
            key = f"hf:{item.get('model_id', '')}"
        elif source == "producthunt":
            key = f"ph:{item.get('url', '')}"
        elif source == "news":
            key = f"news:{item.get('title', '')[:50]}"
        else:
            key = f"{source}:{item.get('url', '')}"
        
        if key not in seen and key != f"{source}:":
            seen.add(key)
            unique_items.append(item)
    
    scored_items = []
    
    for item in unique_items:
        score = calculate_virality_score(item)
        tier_label, tier_class = get_virality_tier(score)
        
        item_with_score = {
            **item,
            "virality_score": score,
            "virality_tier": tier_label,
            "virality_class": tier_class,
        }
        scored_items.append(item_with_score)
    
    # Sort by virality score (descending)
    scored_items.sort(key=lambda x: x["virality_score"], reverse=True)
    
    # Add rank
    for i, item in enumerate(scored_items, 1):
        item["rank"] = i
    
    return scored_items


def get_top_by_source(items: List[Dict], source: str, limit: int = 10) -> List[Dict]:
    """Get top items from a specific source"""
    source_items = [i for i in items if i.get("source") == source]
    return source_items[:limit]


def get_category_breakdown(items: List[Dict]) -> Dict[str, Dict]:
    """Get breakdown of items by category/source"""
    breakdown = {
        "github": {"count": 0, "avg_score": 0, "top_score": 0},
        "producthunt": {"count": 0, "avg_score": 0, "top_score": 0},
        "huggingface": {"count": 0, "avg_score": 0, "top_score": 0},
        "news": {"count": 0, "avg_score": 0, "top_score": 0},
    }
    
    for source in breakdown.keys():
        source_items = [i for i in items if i.get("source") == source]
        if source_items:
            scores = [i.get("virality_score", 0) for i in source_items]
            breakdown[source] = {
                "count": len(source_items),
                "avg_score": round(sum(scores) / len(scores), 2),
                "top_score": max(scores),
            }
    
    return breakdown


def get_summary_stats(items: List[Dict]) -> Dict:
    """Get summary statistics for all items"""
    if not items:
        return {}
    
    scores = [i.get("virality_score", 0) for i in items]
    
    viral_count = sum(1 for i in items if i.get("virality_class") == "viral")
    hot_count = sum(1 for i in items if i.get("virality_class") == "hot")
    trending_count = sum(1 for i in items if i.get("virality_class") == "trending")
    
    return {
        "total_items": len(items),
        "avg_score": round(sum(scores) / len(scores), 2),
        "max_score": max(scores),
        "min_score": min(scores),
        "viral_count": viral_count,
        "hot_count": hot_count,
        "trending_count": trending_count,
        "breakdown": get_category_breakdown(items),
    }


if __name__ == "__main__":
    # Test with sample data
    sample_items = [
        {"source": "github", "name": "test-repo", "stars": 5000, "forks": 500, "stars_today": 200, "is_ai_related": True},
        {"source": "huggingface", "model_id": "test/model", "likes": 100, "downloads": 50000, "model_type": "LLM"},
        {"source": "producthunt", "name": "AI Tool", "upvotes": 500, "comments": 50, "is_ai_related": True, "topics": ["ai"]},
        {"source": "news", "title": "OpenAI announces GPT-5", "hours_ago": 2, "points": 1000, "comments": 500, "entities": ["OpenAI", "GPT-5"]},
    ]
    
    ranked = rank_all_items(sample_items)
    print("Sample ranking:")
    for item in ranked:
        print(f"  {item['rank']}. [{item['source']}] Score: {item['virality_score']} - {item['virality_tier']}")
