# 🚀 AI Hype Tracker

A comprehensive, automated scraping engine and modern dashboard that tracks the pulse of AI innovation. It aggregates trending items from **GitHub, Hugging Face, Product Hunt, and AI News**, scores their relative popularity using a custom virality algorithm, and displays them on a beautiful React-based dashboard.

---

## 📊 System Architecture

The project consists of three main components: a python-based scraper/ranking engine, a lightweight Flask REST API, and a modern React frontend dashboard.

```mermaid
graph TD
    %% Scrapers & Aggregation
    A1[GitHub Scraper] -->|Raw Data| B[Virality Scorer]
    A2[Hugging Face Scraper] -->|Raw Data| B
    A3[Product Hunt Scraper] -->|Raw Data| B
    A4[RSS News Feeds] -->|Raw Data| B

    %% Processing & Outputs
    B -->|Calculates 0-100 Score| C{Output Generator}
    C -->|Generate static reports| D1[output/ai_hype_dashboard.html]
    C -->|Generate markdown reports| D2[output/ai_hype_dashboard.md]
    C -->|Cache data| D3[output/ranked_data_*.json]

    %% Serve & Display
    D3 -->|Loaded by| E[Flask Backend API]
    E -->|JSON REST API| F[React Frontend Dashboard]
```

---

## ✨ Features

- **📦 GitHub Trending Tracker**: Monitors trending AI/ML repositories, capturing total stars, forks, and the velocity of stars gained today.
- **🚀 Product Hunt Monitor**: Follows new AI products, tracking launch upvotes and community comment engagement.
- **🤗 Hugging Face Tracker**: Queries popular AI models and space parameters, capturing likes, downloads, and model types.
- **📰 News Aggregator**: Ingests articles from TechCrunch, VentureBeat, and custom RSS feeds.
- **📈 Virality Scoring Engine**: Ranks entries using multi-signal weighted formulas specific to each platform's engagement type.
- **🌐 React Frontend**: Interactive user interface to filter by source, search keywords, sort by metrics, and inspect metadata.
- **🔌 Flask API Server**: Backend that runs fresh scraping jobs on-demand or serves cached data.

---

## ⚡ Quick Start

### Option 1: Start with Scripts (Recommended)

Run the root scripts to start both the Python Flask backend and React frontend development servers concurrently:

*   **Windows (Command Prompt / PowerShell):**
    ```bash
    start.bat
    ```
*   **macOS / Linux:**
    ```bash
    chmod +x start.sh
    ./start.sh
    ```

Once started:
- **Frontend Dashboard:** [http://localhost:3000](http://localhost:3000)
- **Backend API Server:** [http://localhost:5000](http://localhost:5000)

---

### Option 2: Manual Setup

#### 1. Setup the Python Backend
First, ensure Python 3.8+ is installed. Navigate to the root directory:

```bash
# Install dependencies
pip install -r requirements.txt
pip install flask flask-cors
```

Run a scrape to generate the initial data files:
```bash
python main.py
```

Start the API server:
```bash
python api/server.py
```

#### 2. Setup the React Frontend
Navigate to the frontend directory:

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server
npm run dev
```

---

## ⚙️ Configuration & Customization

You can customize topics, weights, and rss feeds inside [config.py](file:///c:/Users/varun/Documents/AI%20Hype%20Tracker%20Scraper/config.py):

*   **`VIRALITY_WEIGHTS`**: Fine-tune the scoring algorithm weights for each platform (e.g., how much weight a GitHub star has vs. a star today, or HF likes vs. downloads).
*   **`GITHUB_AI_TOPICS`**: Customize the tags tracked on GitHub (e.g., `llm`, `generative-ai`, `transformers`).
*   **`AI_NEWS_FEEDS`**: Add or remove RSS feed URLs to scrape news from your favorite sites.

---

## 📊 Virality Scoring Signals

Our algorithm standardizes engagement signals to score items between `0` and `100`:

| Source | Signals Monitored | Bonus Rules |
| :--- | :--- | :--- |
| **GitHub** | Total Stars, Forks, Stars Gained Today | Boosts for specific AI/ML tags |
| **Hugging Face** | Likes, Downloads | Category boosts (e.g. LLM, Image/Diffusers) |
| **Product Hunt** | Upvotes, Comments count | Post weight calculations |
| **AI News** | Headline keywords, Recency hours | Exponential time decay penalty |

---

## 📅 Scheduling Scrapes

To keep your dashboard current, you can schedule `main.py` to run automatically:

### Linux / macOS (Cron Job)
Add this to your crontab (`crontab -e`) to run every day at 9:00 AM:
```bash
0 9 * * * cd /absolute/path/to/project && python main.py
```

### Windows Task Scheduler
Run this command in PowerShell to run the tracker daily at 9:00 AM:
```powershell
schtasks /create /tn "AI Hype Tracker" /tr "python C:\path\to\main.py" /sc daily /st 09:00
```

---

## 🔌 API Documentation

The Flask server provides the following endpoints:

- `GET /api/data`: Returns cached ranked data and summary statistics.
- `GET /api/scrape`: Directs the server to perform an active scraper run and return fresh data.
- `GET /api/stats`: Returns summary counts and average virality statistics.
- `GET /api/source/<source>`: Get data filtered by platform (`github`, `huggingface`, `producthunt`, `news`).
- `GET /api/top/<limit>`: Get the top `N` viral items across all platforms.
- `GET /health`: Health status endpoint.

---

## ☁️ Apify Actor Support

This project is fully compatible with **Apify Actors**!
- To view configuration details or deploy as an actor, check [ACTOR_README.md](file:///c:/Users/varun/Documents/AI%20Hype%20Tracker%20Scraper/ACTOR_README.md).
- Actor settings and input parameters are defined in [INPUT_SCHEMA.json](file:///c:/Users/varun/Documents/AI%20Hype%20Tracker%20Scraper/INPUT_SCHEMA.json).

---

## 📝 License

This project is licensed under the **MIT License**. Feel free to use, fork, and modify.
