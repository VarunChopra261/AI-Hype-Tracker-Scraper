"""
Apify Actor Entry Point for AI Hype Tracker
This module runs the scraper as an Apify Actor
"""

import os
import sys
import json
from datetime import datetime

# Ensure the scrapers module is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scrapers.github_scraper import get_all_github_data
from scrapers.huggingface_scraper import get_all_huggingface_data
from scrapers.news_scraper import get_all_news_data
from virality_scorer import rank_all_items, get_summary_stats
from dashboard_generator import generate_html_dashboard, generate_markdown_dashboard

# Try to import Apify SDK, fallback for local testing
try:
    from apify import Actor
    APIFY_AVAILABLE = True
except ImportError:
    APIFY_AVAILABLE = False
    print("Apify SDK not available, running in local mode")


async def run_actor():
    """Main actor logic"""
    
    if APIFY_AVAILABLE:
        async with Actor:
            await main_scrape_logic()
    else:
        # Local testing - use defaults
        await main_scrape_logic()


async def main_scrape_logic():
    """Core scraping logic - runs inside Actor context"""
    
    if APIFY_AVAILABLE:
        actor_input = await Actor.get_input() or {}
    else:
        actor_input = {}
    
    # Parse input options
    scrape_github = actor_input.get("scrapeGithub", True)
    scrape_huggingface = actor_input.get("scrapeHuggingFace", True)
    scrape_news = actor_input.get("scrapeNews", True)
    english_only = actor_input.get("englishOnly", True)
    max_items = actor_input.get("maxItems", 0)  # 0 = unlimited
    output_format = actor_input.get("outputFormat", "all")
    
    print(f"🚀 AI Hype Tracker starting...")
    print(f"   GitHub: {scrape_github}")
    print(f"   Hugging Face: {scrape_huggingface}")
    print(f"   News: {scrape_news}")
    print(f"   English Only: {english_only}")
    print(f"   Max Items: {max_items}")
    
    all_items = []
    
    # Scrape sources
    if scrape_github:
        try:
            github_data = get_all_github_data()
            all_items.extend(github_data)
            print(f"✅ GitHub: {len(github_data)} repos")
        except Exception as e:
            print(f"❌ GitHub error: {e}")
    
    if scrape_huggingface:
        try:
            hf_data = get_all_huggingface_data()
            all_items.extend(hf_data)
            print(f"✅ Hugging Face: {len(hf_data)} models")
        except Exception as e:
            print(f"❌ Hugging Face error: {e}")
    
    if scrape_news:
        try:
            news_data = get_all_news_data()
            all_items.extend(news_data)
            print(f"✅ News: {len(news_data)} articles")
        except Exception as e:
            print(f"❌ News error: {e}")
    
    # Score and rank
    print("📊 Calculating virality scores...")
    ranked_items = rank_all_items(all_items)
    stats = get_summary_stats(ranked_items)
    
    # Limit results if specified
    if max_items > 0:
        ranked_items = ranked_items[:max_items]
    
    print(f"📈 Total items ranked: {len(ranked_items)}")
    print(f"🔥 Viral: {stats.get('viral_count', 0)}")
    print(f"📈 Hot: {stats.get('hot_count', 0)}")
    
    # Prepare output
    output = {
        "scraped_at": datetime.now().isoformat(),
        "stats": stats,
        "items": ranked_items,
    }
    
    # Generate dashboard formats
    if output_format in ["html", "all"]:
        output["html_dashboard"] = generate_html_dashboard(ranked_items, stats)
    
    if output_format in ["markdown", "all"]:
        output["markdown_dashboard"] = generate_markdown_dashboard(ranked_items, stats)
    
    # Save to Apify dataset
    if APIFY_AVAILABLE:
        # Push main results
        await Actor.push_data(output)
        
        # Also push individual items for easier processing
        for item in ranked_items:
            await Actor.push_data(item)
        
        # Save dashboards as key-value store
        store = await Actor.open_key_value_store()
        
        if "html_dashboard" in output:
            await store.set_value("dashboard.html", output["html_dashboard"], content_type="text/html")
        
        if "markdown_dashboard" in output:
            await store.set_value("dashboard.md", output["markdown_dashboard"], content_type="text/markdown")
        
        await store.set_value("stats.json", json.dumps(stats, indent=2), content_type="application/json")
        
        print("✅ Data saved to Apify dataset and key-value store")
    else:
        # Local mode - save to files
        os.makedirs("output", exist_ok=True)
        
        with open("output/results.json", "w", encoding="utf-8") as f:
            # Don't include full HTML in JSON for readability
            json_output = {**output}
            json_output.pop("html_dashboard", None)
            json_output.pop("markdown_dashboard", None)
            json.dump(json_output, f, indent=2, default=str)
        
        if "html_dashboard" in output:
            with open("output/dashboard.html", "w", encoding="utf-8") as f:
                f.write(output["html_dashboard"])
        
        if "markdown_dashboard" in output:
            with open("output/dashboard.md", "w", encoding="utf-8") as f:
                f.write(output["markdown_dashboard"])
        
        print("✅ Data saved to output/ folder")
    
    print("🎉 AI Hype Tracker complete!")
    
    return output


# Entry point
if __name__ == "__main__":
    import asyncio
    asyncio.run(run_actor())
