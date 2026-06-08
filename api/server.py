"""
Flask API Backend for AI Hype Tracker
Serves scraped data to the React frontend
"""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime

# Import scrapers
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scrapers.github_scraper import get_all_github_data
from scrapers.huggingface_scraper import get_all_huggingface_data
from scrapers.news_scraper import get_all_news_data
from virality_scorer import rank_all_items, get_summary_stats

app = Flask(__name__)
CORS(app)

# Cache for scraped data
DATA_CACHE = {
    "items": [],
    "stats": {},
    "last_updated": None
}

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")


def load_cached_data():
    """Load data from the most recent JSON file"""
    try:
        # Find the most recent ranked_data file
        files = [f for f in os.listdir(OUTPUT_DIR) if f.startswith("ranked_data_") and f.endswith(".json")]
        if files:
            files.sort(reverse=True)
            latest_file = os.path.join(OUTPUT_DIR, files[0])
            with open(latest_file, "r", encoding="utf-8") as f:
                items = json.load(f)
            
            # Calculate stats
            stats = get_summary_stats(items)
            
            DATA_CACHE["items"] = items
            DATA_CACHE["stats"] = stats
            DATA_CACHE["last_updated"] = datetime.now().isoformat()
            
            return True
    except Exception as e:
        print(f"Error loading cached data: {e}")
    return False


def scrape_fresh_data():
    """Run all scrapers and update cache"""
    all_items = []
    
    try:
        print("🔄 Scraping GitHub...")
        github_data = get_all_github_data()
        all_items.extend(github_data)
        print(f"   ✅ Got {len(github_data)} repos")
    except Exception as e:
        print(f"   ❌ GitHub error: {e}")
    
    try:
        print("🔄 Scraping Hugging Face...")
        hf_data = get_all_huggingface_data()
        all_items.extend(hf_data)
        print(f"   ✅ Got {len(hf_data)} models")
    except Exception as e:
        print(f"   ❌ Hugging Face error: {e}")
    
    try:
        print("🔄 Scraping News...")
        news_data = get_all_news_data()
        all_items.extend(news_data)
        print(f"   ✅ Got {len(news_data)} articles")
    except Exception as e:
        print(f"   ❌ News error: {e}")
    
    if all_items:
        # Rank items
        ranked_items = rank_all_items(all_items)
        stats = get_summary_stats(ranked_items)
        
        # Update cache
        DATA_CACHE["items"] = ranked_items
        DATA_CACHE["stats"] = stats
        DATA_CACHE["last_updated"] = datetime.now().isoformat()
        
        # Save to file
        date_str = datetime.now().strftime("%Y-%m-%d")
        output_file = os.path.join(OUTPUT_DIR, f"ranked_data_{date_str}.json")
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(ranked_items, f, indent=2, default=str)
        
        return True
    return False


@app.route("/api/data")
def get_data():
    """Get cached scraped data"""
    if not DATA_CACHE["items"]:
        load_cached_data()
    
    return jsonify({
        "items": DATA_CACHE["items"],
        "stats": DATA_CACHE["stats"],
        "last_updated": DATA_CACHE["last_updated"]
    })


@app.route("/api/scrape")
def trigger_scrape():
    """Trigger a fresh scrape and return data"""
    success = scrape_fresh_data()
    
    if success:
        return jsonify({
            "success": True,
            "items": DATA_CACHE["items"],
            "stats": DATA_CACHE["stats"],
            "last_updated": DATA_CACHE["last_updated"]
        })
    else:
        # Return cached data if scrape failed
        return jsonify({
            "success": False,
            "message": "Scrape failed, returning cached data",
            "items": DATA_CACHE["items"],
            "stats": DATA_CACHE["stats"],
            "last_updated": DATA_CACHE["last_updated"]
        }), 500


@app.route("/api/stats")
def get_stats():
    """Get summary statistics"""
    if not DATA_CACHE["stats"]:
        load_cached_data()
    
    return jsonify(DATA_CACHE["stats"])


@app.route("/api/source/<source>")
def get_by_source(source):
    """Get items filtered by source"""
    if not DATA_CACHE["items"]:
        load_cached_data()
    
    filtered = [item for item in DATA_CACHE["items"] if item.get("source") == source]
    return jsonify({
        "items": filtered,
        "count": len(filtered)
    })


@app.route("/api/top/<int:limit>")
def get_top(limit):
    """Get top N items"""
    if not DATA_CACHE["items"]:
        load_cached_data()
    
    return jsonify({
        "items": DATA_CACHE["items"][:limit]
    })


@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "items_cached": len(DATA_CACHE["items"]),
        "last_updated": DATA_CACHE["last_updated"]
    })


if __name__ == "__main__":
    # Load cached data on startup
    print("🚀 Starting AI Hype Tracker API...")
    load_cached_data()
    print(f"📊 Loaded {len(DATA_CACHE['items'])} items from cache")
    
    # Run the server
    app.run(host="0.0.0.0", port=5000, debug=True)
