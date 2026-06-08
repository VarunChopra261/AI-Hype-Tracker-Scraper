# AI Hype Tracker 🚀

A comprehensive scraper that tracks the pulse of AI innovation across multiple platforms, ranks items by virality score, and generates beautiful daily dashboards with a modern React frontend.

## Features

- **📦 GitHub Trending**: Scrapes trending AI/ML repositories
- **🚀 Product Hunt**: Tracks AI product launches
- **🤗 Hugging Face**: Monitors new and trending models
- **📰 AI News**: Aggregates news from TechCrunch, VentureBeat, Hacker News, and more
- **📊 Virality Scoring**: Ranks all items using a sophisticated scoring algorithm
- **📈 Beautiful Dashboards**: Generates HTML and Markdown reports
- **🌐 React Frontend**: Modern dashboard UI with filtering, search, and export features
- **🔌 REST API**: Flask backend for real-time data access

## Perfect For

- 📧 **Newsletter writers** - Get daily AI trends to share with your audience
- 🎬 **YouTube creators** - Find hot topics for your next video
- ✍️ **Medium bloggers** - Discover trending AI projects to write about
- 🔬 **Researchers** - Stay updated on the latest AI developments

## Quick Start

### Option 1: Run with Dashboard UI (Recommended)

**Windows:**
```bash
start.bat
```

**Mac/Linux:**
```bash
./start.sh
```

Then open http://localhost:3000 in your browser.

### Option 2: Manual Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
pip install flask flask-cors
```

2. Install frontend dependencies:
```bash
cd frontend
npm install
```

3. Start the backend API:
```bash
python api/server.py
```

4. In another terminal, start the frontend:
```bash
cd frontend
npm run dev
```

5. Open http://localhost:3000

## Command Line Usage

### Run the full tracker:

```bash
python main.py
```

This will:
1. Scrape all sources (GitHub, Product Hunt, Hugging Face, News)
2. Calculate virality scores for each item
3. Generate HTML and Markdown dashboards in the `output/` folder

### Run individual scrapers:

```bash
# GitHub only
python -m scrapers.github_scraper

# Product Hunt only
python -m scrapers.producthunt_scraper

# Hugging Face only
python -m scrapers.huggingface_scraper

# News only
python -m scrapers.news_scraper
```

## Output Files

After running, you'll find in the `output/` folder:

| File | Description |
|------|-------------|
| `ai_hype_dashboard_YYYY-MM-DD.html` | Beautiful HTML dashboard |
| `ai_hype_dashboard_YYYY-MM-DD.md` | Markdown version for newsletters |
| `ai_hype_dashboard_latest.html` | Always the latest HTML |
| `ai_hype_dashboard_latest.md` | Always the latest Markdown |
| `raw_data_YYYY-MM-DD.json` | Raw scraped data |
| `ranked_data_YYYY-MM-DD.json` | Scored and ranked data |

## Virality Scoring

The virality score is calculated using multiple signals:

### GitHub Repos
- ⭐ Total stars (log scale)
- 🍴 Forks count
- 📈 Stars gained today (strong viral signal)
- 🤖 AI-related bonus

### Product Hunt
- 👍 Upvotes
- 💬 Comments (high engagement indicator)
- 🏷️ AI topic tags

### Hugging Face Models
- ❤️ Likes
- 📥 Downloads
- 🔥 Model type (LLM, Image Gen get bonuses)
- 🆕 Recency bonus for new models

### News Articles
- 🕐 Recency (newer = better)
- ▲ Points/upvotes (HN, Reddit)
- 💬 Comments
- 🏢 Entity mentions (OpenAI, Anthropic, etc.)

## Configuration

Edit `config.py` to customize:

- `VIRALITY_WEIGHTS`: Adjust scoring weights
- `AI_NEWS_FEEDS`: Add/remove RSS feeds
- `GITHUB_AI_TOPICS`: Customize tracked topics
- `OUTPUT_DIR`: Change output location

## Project Structure

```
AI Hype Tracker Scraper/
├── main.py                    # Main runner script
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── virality_scorer.py         # Scoring algorithm
├── dashboard_generator.py     # HTML/Markdown generation
├── scrapers/
│   ├── __init__.py
│   ├── github_scraper.py      # GitHub trending scraper
│   ├── producthunt_scraper.py # Product Hunt scraper
│   ├── huggingface_scraper.py # Hugging Face scraper
│   └── news_scraper.py        # News aggregator
└── output/                    # Generated dashboards
```

## Scheduling (Optional)

To run daily, you can set up a scheduled task:

### Windows Task Scheduler
```
schtasks /create /tn "AI Hype Tracker" /tr "python C:\path\to\main.py" /sc daily /st 09:00
```

### Linux/Mac Cron
```bash
0 9 * * * cd /path/to/project && python main.py
```

## Example Dashboard

The generated HTML dashboard includes:

- 📊 Summary statistics cards
- 🏆 Top 10 most viral items overall
- 📦 Top GitHub repositories
- 🤗 Top Hugging Face models
- 🚀 Top Product Hunt launches
- 📰 Latest AI news and announcements

## Tips for Content Creators

1. **Run daily** to catch trends early
2. **Check "Viral" and "Hot" tiers** for the most newsworthy items
3. **Use the Markdown output** directly in your newsletter
4. **Star repos** that look promising for follow-up content
5. **Cross-reference** items appearing in multiple sources

## License

MIT License - Feel free to use and modify!

---

Built with ❤️ for the AI community
