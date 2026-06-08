"""
Dashboard Generator
Generates HTML and Markdown dashboards from scraped data
"""

import os
from datetime import datetime
from typing import List, Dict
from jinja2 import Template
from config import OUTPUT_DIR, DASHBOARD_FILENAME


# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Hype Tracker - {{ date }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container { max-width: 1400px; margin: 0 auto; }
        
        header {
            text-align: center;
            padding: 40px 20px;
            margin-bottom: 30px;
        }
        
        h1 {
            font-size: 3rem;
            background: linear-gradient(90deg, #00d4ff, #7c3aed, #f472b6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        
        .subtitle {
            color: #888;
            font-size: 1.1rem;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        
        .stat-card {
            background: rgba(255,255,255,0.05);
            border-radius: 16px;
            padding: 24px;
            text-align: center;
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .stat-number {
            font-size: 2.5rem;
            font-weight: bold;
            color: #00d4ff;
        }
        
        .stat-label { color: #888; margin-top: 8px; }
        
        .section {
            background: rgba(255,255,255,0.03);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 30px;
            border: 1px solid rgba(255,255,255,0.08);
        }
        
        .section-header {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 24px;
        }
        
        .section-icon { font-size: 1.8rem; }
        
        h2 {
            font-size: 1.5rem;
            color: #fff;
        }
        
        .items-list { list-style: none; }
        
        .item {
            display: flex;
            align-items: flex-start;
            padding: 16px;
            margin-bottom: 12px;
            background: rgba(255,255,255,0.02);
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.05);
            transition: all 0.2s;
        }
        
        .item:hover {
            background: rgba(255,255,255,0.05);
            border-color: rgba(255,255,255,0.1);
        }
        
        .rank {
            font-size: 1.4rem;
            font-weight: bold;
            color: #666;
            width: 40px;
            text-align: center;
        }
        
        .rank.top-3 { color: #ffd700; }
        
        .item-content { flex: 1; margin-left: 16px; }
        
        .item-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: #fff;
            text-decoration: none;
            display: block;
            margin-bottom: 6px;
        }
        
        .item-title:hover { color: #00d4ff; }
        
        .item-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            font-size: 0.85rem;
            color: #888;
        }
        
        .meta-item {
            display: flex;
            align-items: center;
            gap: 4px;
        }
        
        .item-description {
            margin-top: 8px;
            color: #aaa;
            font-size: 0.9rem;
            line-height: 1.5;
        }
        
        .score-badge {
            padding: 6px 14px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9rem;
            white-space: nowrap;
        }
        
        .score-badge.viral {
            background: linear-gradient(90deg, #ff6b6b, #ffa502);
            color: #000;
        }
        
        .score-badge.hot {
            background: linear-gradient(90deg, #7c3aed, #a855f7);
            color: #fff;
        }
        
        .score-badge.trending {
            background: linear-gradient(90deg, #00d4ff, #0ea5e9);
            color: #000;
        }
        
        .score-badge.notable {
            background: rgba(255,255,255,0.15);
            color: #fff;
        }
        
        .score-badge.tracked {
            background: rgba(255,255,255,0.08);
            color: #888;
        }
        
        .tag {
            background: rgba(124, 58, 237, 0.3);
            color: #c4b5fd;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.8rem;
        }
        
        footer {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        
        @media (max-width: 768px) {
            h1 { font-size: 2rem; }
            .section { padding: 20px; }
            .item { flex-direction: column; }
            .rank { width: auto; margin-bottom: 10px; }
            .item-content { margin-left: 0; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🚀 AI Hype Tracker</h1>
            <p class="subtitle">Daily AI Trends Dashboard • {{ date }}</p>
        </header>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{{ stats.total_items }}</div>
                <div class="stat-label">Total Items Tracked</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.viral_count }}</div>
                <div class="stat-label">🔥 Viral Items</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.hot_count }}</div>
                <div class="stat-label">📈 Hot Items</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.avg_score|round(1) }}</div>
                <div class="stat-label">Avg Virality Score</div>
            </div>
        </div>
        
        <!-- Top Overall -->
        <section class="section">
            <div class="section-header">
                <span class="section-icon">🏆</span>
                <h2>Top 10 Most Viral</h2>
            </div>
            <ul class="items-list">
                {% for item in top_items[:10] %}
                <li class="item">
                    <div class="rank {% if loop.index <= 3 %}top-3{% endif %}">#{{ loop.index }}</div>
                    <div class="item-content">
                        <a href="{{ item.url }}" target="_blank" class="item-title">
                            {{ item.name or item.title or item.model_id or item.full_name }}
                        </a>
                        <div class="item-meta">
                            <span class="meta-item">{{ item.source|upper }}</span>
                            {% if item.stars %}<span class="meta-item">⭐ {{ item.stars }}</span>{% endif %}
                            {% if item.likes %}<span class="meta-item">❤️ {{ item.likes }}</span>{% endif %}
                            {% if item.upvotes %}<span class="meta-item">👍 {{ item.upvotes }}</span>{% endif %}
                            {% if item.points %}<span class="meta-item">▲ {{ item.points }}</span>{% endif %}
                            {% if item.downloads %}<span class="meta-item">📥 {{ item.downloads }}</span>{% endif %}
                        </div>
                        {% if item.description or item.tagline or item.summary %}
                        <p class="item-description">{{ (item.description or item.tagline or item.summary)[:200] }}{% if (item.description or item.tagline or item.summary)|length > 200 %}...{% endif %}</p>
                        {% endif %}
                    </div>
                    <span class="score-badge {{ item.virality_class }}">{{ item.virality_tier }}</span>
                </li>
                {% endfor %}
            </ul>
        </section>
        
        <!-- GitHub Section -->
        <section class="section">
            <div class="section-header">
                <span class="section-icon">📦</span>
                <h2>GitHub Trending Repos</h2>
            </div>
            <ul class="items-list">
                {% for item in github_items[:10] %}
                <li class="item">
                    <div class="rank">#{{ loop.index }}</div>
                    <div class="item-content">
                        <a href="{{ item.url }}" target="_blank" class="item-title">{{ item.full_name }}</a>
                        <div class="item-meta">
                            <span class="meta-item">⭐ {{ item.stars }}</span>
                            <span class="meta-item">🍴 {{ item.forks }}</span>
                            {% if item.stars_today %}<span class="meta-item">📈 +{{ item.stars_today }} today</span>{% endif %}
                            {% if item.language %}<span class="tag">{{ item.language }}</span>{% endif %}
                        </div>
                        {% if item.description %}
                        <p class="item-description">{{ item.description[:200] }}</p>
                        {% endif %}
                    </div>
                    <span class="score-badge {{ item.virality_class }}">{{ item.virality_score }}</span>
                </li>
                {% endfor %}
            </ul>
        </section>
        
        <!-- Hugging Face Section -->
        <section class="section">
            <div class="section-header">
                <span class="section-icon">🤗</span>
                <h2>Hugging Face Models</h2>
            </div>
            <ul class="items-list">
                {% for item in huggingface_items[:10] %}
                <li class="item">
                    <div class="rank">#{{ loop.index }}</div>
                    <div class="item-content">
                        <a href="{{ item.url }}" target="_blank" class="item-title">{{ item.model_id }}</a>
                        <div class="item-meta">
                            <span class="meta-item">❤️ {{ item.likes }}</span>
                            <span class="meta-item">📥 {{ item.downloads }}</span>
                            {% if item.model_type %}<span class="tag">{{ item.model_type }}</span>{% endif %}
                            {% if item.pipeline_tag %}<span class="tag">{{ item.pipeline_tag }}</span>{% endif %}
                        </div>
                    </div>
                    <span class="score-badge {{ item.virality_class }}">{{ item.virality_score }}</span>
                </li>
                {% endfor %}
            </ul>
        </section>
        
        <!-- Product Hunt Section -->
        <section class="section">
            <div class="section-header">
                <span class="section-icon">🚀</span>
                <h2>Product Hunt Launches</h2>
            </div>
            <ul class="items-list">
                {% for item in producthunt_items[:10] %}
                <li class="item">
                    <div class="rank">#{{ loop.index }}</div>
                    <div class="item-content">
                        <a href="{{ item.url }}" target="_blank" class="item-title">{{ item.name }}</a>
                        <div class="item-meta">
                            <span class="meta-item">👍 {{ item.upvotes }}</span>
                            <span class="meta-item">💬 {{ item.comments }}</span>
                            {% for topic in item.topics[:3] %}<span class="tag">{{ topic }}</span>{% endfor %}
                        </div>
                        {% if item.tagline %}
                        <p class="item-description">{{ item.tagline }}</p>
                        {% endif %}
                    </div>
                    <span class="score-badge {{ item.virality_class }}">{{ item.virality_score }}</span>
                </li>
                {% endfor %}
            </ul>
        </section>
        
        <!-- News Section -->
        <section class="section">
            <div class="section-header">
                <span class="section-icon">📰</span>
                <h2>AI News & Announcements</h2>
            </div>
            <ul class="items-list">
                {% for item in news_items[:15] %}
                <li class="item">
                    <div class="rank">#{{ loop.index }}</div>
                    <div class="item-content">
                        <a href="{{ item.url }}" target="_blank" class="item-title">{{ item.title }}</a>
                        <div class="item-meta">
                            <span class="meta-item">📰 {{ item.news_source }}</span>
                            {% if item.points %}<span class="meta-item">▲ {{ item.points }}</span>{% endif %}
                            {% if item.comments %}<span class="meta-item">💬 {{ item.comments }}</span>{% endif %}
                            {% if item.hours_ago and item.hours_ago < 100 %}<span class="meta-item">🕐 {{ item.hours_ago|round(1) }}h ago</span>{% endif %}
                        </div>
                        {% if item.entities %}
                        <div style="margin-top: 6px;">
                            {% for entity in item.entities[:5] %}<span class="tag">{{ entity }}</span> {% endfor %}
                        </div>
                        {% endif %}
                    </div>
                    <span class="score-badge {{ item.virality_class }}">{{ item.virality_score }}</span>
                </li>
                {% endfor %}
            </ul>
        </section>
        
        <footer>
            <p>Generated by AI Hype Tracker • {{ datetime }}</p>
            <p style="margin-top: 8px;">Perfect for newsletters, YouTube content, and Medium posts 📝</p>
        </footer>
    </div>
</body>
</html>
"""

# Markdown Template
MARKDOWN_TEMPLATE = """# 🚀 AI Hype Tracker Dashboard

**Date:** {{ date }}  
**Generated:** {{ datetime }}

---

## 📊 Summary Stats

| Metric | Value |
|--------|-------|
| Total Items Tracked | {{ stats.total_items }} |
| 🔥 Viral Items | {{ stats.viral_count }} |
| 📈 Hot Items | {{ stats.hot_count }} |
| ✨ Trending Items | {{ stats.trending_count }} |
| Average Score | {{ stats.avg_score }} |

---

## 🏆 Top 10 Most Viral

{% for item in top_items[:10] %}
### {{ loop.index }}. {{ item.name or item.title or item.model_id or item.full_name }}

- **Source:** {{ item.source|upper }}
- **Score:** {{ item.virality_score }} {{ item.virality_tier }}
- **URL:** {{ item.url }}
{% if item.stars %}- **Stars:** {{ item.stars }}{% endif %}
{% if item.likes %}- **Likes:** {{ item.likes }}{% endif %}
{% if item.upvotes %}- **Upvotes:** {{ item.upvotes }}{% endif %}
{% if item.description or item.tagline or item.summary %}- **Description:** {{ (item.description or item.tagline or item.summary)[:200] }}{% endif %}

{% endfor %}

---

## 📦 Top GitHub Repos

| Rank | Repository | Stars | Today | Score |
|------|-----------|-------|-------|-------|
{% for item in github_items[:10] %}| {{ loop.index }} | [{{ item.full_name }}]({{ item.url }}) | ⭐ {{ item.stars }} | +{{ item.stars_today }} | {{ item.virality_score }} |
{% endfor %}

---

## 🤗 Top Hugging Face Models

| Rank | Model | Likes | Downloads | Type | Score |
|------|-------|-------|-----------|------|-------|
{% for item in huggingface_items[:10] %}| {{ loop.index }} | [{{ item.model_id }}]({{ item.url }}) | ❤️ {{ item.likes }} | 📥 {{ item.downloads }} | {{ item.model_type }} | {{ item.virality_score }} |
{% endfor %}

---

## 🚀 Top Product Hunt Launches

| Rank | Product | Upvotes | Comments | Score |
|------|---------|---------|----------|-------|
{% for item in producthunt_items[:10] %}| {{ loop.index }} | [{{ item.name }}]({{ item.url }}) | 👍 {{ item.upvotes }} | 💬 {{ item.comments }} | {{ item.virality_score }} |
{% endfor %}

---

## 📰 Latest AI News

{% for item in news_items[:15] %}
### {{ loop.index }}. {{ item.title }}

- **Source:** {{ item.news_source }}
{% if item.points %}- **Points:** {{ item.points }}{% endif %}
{% if item.hours_ago and item.hours_ago < 100 %}- **Posted:** {{ item.hours_ago|round(1) }} hours ago{% endif %}
{% if item.entities %}- **Mentions:** {{ item.entities|join(', ') }}{% endif %}
- **Link:** {{ item.url }}

{% endfor %}

---

## 📈 Source Breakdown

| Source | Count | Avg Score | Top Score |
|--------|-------|-----------|-----------|
{% for source, data in stats.breakdown.items() %}| {{ source|capitalize }} | {{ data.count }} | {{ data.avg_score }} | {{ data.top_score }} |
{% endfor %}

---

*Generated by AI Hype Tracker - Perfect for newsletters, YouTube content, and Medium posts! 📝*
"""


def ensure_output_dir():
    """Ensure output directory exists"""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)


def generate_html_dashboard(items: List[Dict], stats: Dict) -> str:
    """Generate HTML dashboard"""
    template = Template(HTML_TEMPLATE)
    
    # Separate items by source
    github_items = [i for i in items if i.get("source") == "github"]
    huggingface_items = [i for i in items if i.get("source") == "huggingface"]
    producthunt_items = [i for i in items if i.get("source") == "producthunt"]
    news_items = [i for i in items if i.get("source") == "news"]
    
    html = template.render(
        date=datetime.now().strftime("%B %d, %Y"),
        datetime=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        stats=stats,
        top_items=items,
        github_items=github_items,
        huggingface_items=huggingface_items,
        producthunt_items=producthunt_items,
        news_items=news_items,
    )
    
    return html


def generate_markdown_dashboard(items: List[Dict], stats: Dict) -> str:
    """Generate Markdown dashboard"""
    template = Template(MARKDOWN_TEMPLATE)
    
    # Separate items by source
    github_items = [i for i in items if i.get("source") == "github"]
    huggingface_items = [i for i in items if i.get("source") == "huggingface"]
    producthunt_items = [i for i in items if i.get("source") == "producthunt"]
    news_items = [i for i in items if i.get("source") == "news"]
    
    markdown = template.render(
        date=datetime.now().strftime("%B %d, %Y"),
        datetime=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        stats=stats,
        top_items=items,
        github_items=github_items,
        huggingface_items=huggingface_items,
        producthunt_items=producthunt_items,
        news_items=news_items,
    )
    
    return markdown


def save_dashboards(items: List[Dict], stats: Dict) -> Dict[str, str]:
    """Generate and save both HTML and Markdown dashboards"""
    ensure_output_dir()
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Generate HTML
    html_content = generate_html_dashboard(items, stats)
    html_path = os.path.join(OUTPUT_DIR, f"{DASHBOARD_FILENAME}_{date_str}.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    # Generate Markdown
    md_content = generate_markdown_dashboard(items, stats)
    md_path = os.path.join(OUTPUT_DIR, f"{DASHBOARD_FILENAME}_{date_str}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    
    # Also save latest versions
    latest_html = os.path.join(OUTPUT_DIR, f"{DASHBOARD_FILENAME}_latest.html")
    with open(latest_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    latest_md = os.path.join(OUTPUT_DIR, f"{DASHBOARD_FILENAME}_latest.md")
    with open(latest_md, "w", encoding="utf-8") as f:
        f.write(md_content)
    
    return {
        "html": html_path,
        "markdown": md_path,
        "latest_html": latest_html,
        "latest_md": latest_md,
    }


if __name__ == "__main__":
    # Test with sample data
    sample_items = [
        {"source": "github", "full_name": "test/repo", "url": "https://github.com/test/repo", 
         "stars": 1000, "forks": 100, "stars_today": 50, "description": "A test repo",
         "virality_score": 85, "virality_tier": "📈 HOT", "virality_class": "hot"},
    ]
    sample_stats = {"total_items": 1, "viral_count": 0, "hot_count": 1, "trending_count": 0, 
                    "avg_score": 85, "breakdown": {}}
    
    paths = save_dashboards(sample_items, sample_stats)
    print("Generated dashboards:")
    for key, path in paths.items():
        print(f"  {key}: {path}")
