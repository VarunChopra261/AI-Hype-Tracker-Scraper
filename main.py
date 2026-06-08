"""
AI Hype Tracker - Main Runner
Orchestrates all scrapers and generates the daily dashboard
"""

import sys
import os
import json
import time
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scrapers.github_scraper import get_all_github_data
from scrapers.producthunt_scraper import get_all_producthunt_data
from scrapers.huggingface_scraper import get_all_huggingface_data
from scrapers.news_scraper import get_all_news_data
from virality_scorer import rank_all_items, get_summary_stats
from dashboard_generator import save_dashboards
from config import OUTPUT_DIR

console = Console()


def print_banner():
    """Print the application banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║   🚀 AI HYPE TRACKER 🚀                                   ║
    ║                                                           ║
    ║   Tracking the pulse of AI innovation                     ║
    ║   GitHub • Product Hunt • Hugging Face • News             ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    console.print(Panel(banner, style="bold blue"))
    console.print(f"📅 Date: {datetime.now().strftime('%B %d, %Y')}\n")


def run_scrapers() -> dict:
    """Run all scrapers and collect data"""
    all_data = {
        "github": [],
        "producthunt": [],
        "huggingface": [],
        "news": [],
    }
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        
        # GitHub
        task = progress.add_task("[cyan]Scraping GitHub trending...", total=None)
        try:
            all_data["github"] = get_all_github_data()
            progress.update(task, description=f"[green]✓ GitHub: {len(all_data['github'])} repos")
        except Exception as e:
            progress.update(task, description=f"[red]✗ GitHub failed: {str(e)[:50]}")
            console.print_exception()
        time.sleep(1)  # Rate limiting
        
        # Product Hunt
        task = progress.add_task("[cyan]Scraping Product Hunt...", total=None)
        try:
            all_data["producthunt"] = get_all_producthunt_data()
            progress.update(task, description=f"[green]✓ Product Hunt: {len(all_data['producthunt'])} products")
        except Exception as e:
            progress.update(task, description=f"[red]✗ Product Hunt failed: {str(e)[:50]}")
            console.print_exception()
        time.sleep(1)
        
        # Hugging Face
        task = progress.add_task("[cyan]Scraping Hugging Face...", total=None)
        try:
            all_data["huggingface"] = get_all_huggingface_data()
            progress.update(task, description=f"[green]✓ Hugging Face: {len(all_data['huggingface'])} models")
        except Exception as e:
            progress.update(task, description=f"[red]✗ Hugging Face failed: {str(e)[:50]}")
            console.print_exception()
        time.sleep(1)
        
        # News
        task = progress.add_task("[cyan]Scraping AI news...", total=None)
        try:
            all_data["news"] = get_all_news_data()
            progress.update(task, description=f"[green]✓ News: {len(all_data['news'])} articles")
        except Exception as e:
            progress.update(task, description=f"[red]✗ News failed: {str(e)[:50]}")
            console.print_exception()
    
    return all_data


def display_top_items(items: list, limit: int = 10):
    """Display top items in a table"""
    table = Table(title=f"🏆 Top {limit} Most Viral Items", show_header=True, header_style="bold magenta")
    
    table.add_column("Rank", style="cyan", width=6)
    table.add_column("Source", style="blue", width=12)
    table.add_column("Name/Title", style="white", width=50)
    table.add_column("Score", style="yellow", width=8)
    table.add_column("Tier", style="green", width=14)
    
    for i, item in enumerate(items[:limit], 1):
        name = (item.get("name") or item.get("title") or 
                item.get("model_id") or item.get("full_name") or "Unknown")
        if len(name) > 47:
            name = name[:47] + "..."
        
        table.add_row(
            f"#{i}",
            item.get("source", "").upper(),
            name,
            str(item.get("virality_score", 0)),
            item.get("virality_tier", ""),
        )
    
    console.print(table)


def display_stats(stats: dict):
    """Display summary statistics"""
    table = Table(title="📊 Dashboard Statistics", show_header=True, header_style="bold cyan")
    
    table.add_column("Metric", style="white", width=25)
    table.add_column("Value", style="yellow", width=15)
    
    table.add_row("Total Items Tracked", str(stats.get("total_items", 0)))
    table.add_row("🔥 Viral Items", str(stats.get("viral_count", 0)))
    table.add_row("📈 Hot Items", str(stats.get("hot_count", 0)))
    table.add_row("✨ Trending Items", str(stats.get("trending_count", 0)))
    table.add_row("Average Score", str(stats.get("avg_score", 0)))
    table.add_row("Max Score", str(stats.get("max_score", 0)))
    
    console.print(table)
    
    # Source breakdown
    breakdown = stats.get("breakdown", {})
    if breakdown:
        bd_table = Table(title="📈 Source Breakdown", show_header=True, header_style="bold green")
        bd_table.add_column("Source", style="white", width=15)
        bd_table.add_column("Count", style="cyan", width=10)
        bd_table.add_column("Avg Score", style="yellow", width=12)
        bd_table.add_column("Top Score", style="magenta", width=12)
        
        for source, data in breakdown.items():
            bd_table.add_row(
                source.capitalize(),
                str(data.get("count", 0)),
                str(data.get("avg_score", 0)),
                str(data.get("top_score", 0)),
            )
        
        console.print(bd_table)


def save_raw_data(all_data: dict, ranked_items: list):
    """Save raw scraped data as JSON"""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # Save raw data
    raw_path = os.path.join(OUTPUT_DIR, f"raw_data_{date_str}.json")
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, default=str)
    
    # Save ranked data
    ranked_path = os.path.join(OUTPUT_DIR, f"ranked_data_{date_str}.json")
    with open(ranked_path, "w", encoding="utf-8") as f:
        json.dump(ranked_items, f, indent=2, default=str)
    
    return raw_path, ranked_path


def main():
    """Main entry point"""
    start_time = time.time()
    
    print_banner()
    
    # Step 1: Run all scrapers
    console.print("\n[bold blue]Step 1: Collecting data from all sources...[/bold blue]\n")
    all_data = run_scrapers()
    
    # Combine all items
    all_items = []
    for source, items in all_data.items():
        all_items.extend(items)
    
    console.print(f"\n[green]✅ Total items collected: {len(all_items)}[/green]\n")
    
    if not all_items:
        console.print("[red]❌ No data collected. Please check your internet connection.[/red]")
        return
    
    # Step 2: Score and rank items
    console.print("[bold blue]Step 2: Calculating virality scores...[/bold blue]\n")
    ranked_items = rank_all_items(all_items)
    stats = get_summary_stats(ranked_items)
    
    display_stats(stats)
    console.print()
    display_top_items(ranked_items)
    
    # Step 3: Generate dashboards
    console.print("\n[bold blue]Step 3: Generating dashboards...[/bold blue]\n")
    dashboard_paths = save_dashboards(ranked_items, stats)
    
    # Step 4: Save raw data
    raw_path, ranked_path = save_raw_data(all_data, ranked_items)
    
    # Summary
    elapsed = time.time() - start_time
    
    console.print("\n" + "=" * 60)
    console.print("\n[bold green]✅ AI Hype Tracker Complete![/bold green]\n")
    console.print(f"⏱️  Time elapsed: {elapsed:.1f} seconds")
    console.print(f"📊 Items tracked: {len(ranked_items)}")
    console.print(f"\n📁 Output files:")
    console.print(f"   • HTML Dashboard: {dashboard_paths['html']}")
    console.print(f"   • Markdown Dashboard: {dashboard_paths['markdown']}")
    console.print(f"   • Raw Data: {raw_path}")
    console.print(f"   • Ranked Data: {ranked_path}")
    console.print(f"\n💡 Open the HTML file in a browser to view your dashboard!")
    console.print(f"📝 Use the Markdown file for newsletters and Medium posts!")
    console.print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
