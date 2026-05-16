# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Missouri Lottery Scratch-Off Expected Value Analyzer** (`mo-scratchoff-ev`)

A Python-based web scraper that analyzes Missouri Lottery scratch-off games to calculate Expected Value (EV) and identify statistically profitable games. Generates static HTML reports suitable for nginx deployment.

### Core Architecture

The project follows a modular pipeline architecture:

1. **Data Collection**: `LotteryScraper` scrapes individual game pages from molottery.com using `requests` + `BeautifulSoup4`, iterating over a pre-populated list of known active game IDs
2. **Data Processing**: `DataProcessor` calculates expected value using probability theory (total_tickets = winning_tickets / probability)
3. **Report Generation**: `HtmlGenerator` creates sortable HTML reports using Jinja2 templates with Pico CSS v2 styling

#### Key Data Flow
```
scrape_games_list() → scrape_game_details() → process_games() → generate_report()
     ↓                        ↓                        ↓                    ↓
Known game IDs → LotteryGame objects → EV calculations → HTML table with sortable columns
```

### Common Commands

#### Core Execution
```bash
# Using the project venv
venv/bin/python main.py

# Full analysis (scrapes ~85 active games, calculates EV, generates HTML report)
python main.py

# Test mode (limits to 5 games for quick validation)
python main.py --test

# Full output with debug logging
python main.py --verbose

# Custom output location
python main.py --output /path/to/report.html --quiet
```

#### Installation & Setup
```bash
pip install -r requirements.txt
python main.py --test  # Verify installation
```

### Data Models & Calculations

#### LotteryGame Class (from models.py)
- **ticket_price**: Game cost in dollars
- **probability**: Decimal win probability (1/odds)
- **total_winning_tickets**: Originally printed winning tickets
- **remaining_winning_tickets**: Winning tickets still available
- **remaining_prize_value**: Total prize money remaining

#### Expected Value Formula
```
total_tickets_printed = winning_tickets / probability
expected_value = remaining_prize_value / (remaining_tickets × ticket_price)
percentage_profit = (expected_value / ticket_price) - 1.0
```
Games with expected_value > ticket_price are statistically profitable.

### Project Structure Insights

#### Key Modules
- **main.py**: CLI interface with argparse (test/verbose/quiet/output options)
- **scraper/lottery_scraper.py**: Web scraping engine with retry logic, pre-populated game ID list (85 games)
- **scraper/data_processor.py**: EV calculation pipeline
- **scraper/html_generator.py**: Jinja2 ReportEngine with sortable table JS
- **config.py**: Global settings (timeouts, delays, thresholds)
- **run_daily_scrapers.sh**: Production cron script for automated weekly runs

#### URL Patterns & Scraping
- Game list: Pre-populated list of 85 known game IDs (no dynamic list scraping needed)
- Individual games: `https://www.molottery.com/scratchers.do?method=d&game={id}`
- Extraction: BeautifulSoup4 with `html.parser` (not `lxml`)
- No Selenium or browser automation required

### Development Patterns

#### Configuration Override
Use `ScraperConfig()` or `OutputConfig()` dataclasses to modify behavior:
```python
scraper_config = ScraperConfig(delay_between_requests=0.1, max_retries=1)  # For testing
scraper = LotteryScraper(scraper_config)
```

#### Data Validation Thresholds (config.py)
- EV must be between -1.0 and 10.0
- Total tickets ≤ 10M (realistic limits)
- Warnings logged for unrealistic calculations

#### Template System
HTML outputs use Jinja2 templates from `templates/` directory. Modify `base.html` for layout, `styles.css` for custom styling (gradient background, profit/loss badges). Data passed as: `{games: List[LotteryGame], summary_stats: Dict}`

### Nginx Deployment

For static web hosting with Docker:
```nginx
location /lottery {
    alias /usr/share/nginx/html/lottery/index.html;
}
```

Run weekly via cron (Tuesdays at 2:55 AM):
```
55 2 * * 2 /path/to/mo-scratchoff-ev/run_daily_scrapers.sh
```

The script activates the project venv, runs the full analysis, and copies the report to the nginx web root.

## Current Repository State

This section is updated by the AI during development sessions for continuity.

### Git History (as of last session)
- 4 commits on `main`, clean working tree
- Author: `jimmayu <jimmayu@users.noreply.github.com>`
- 22 tracked files

### Commands to Resume
```bash
# Run full analysis
venv/bin/python main.py

# Run tests
python -m pytest tests/ -v

# Lint check
python3 -m ruff check .

# Format
python3 -m ruff format .

# Production cron trigger
./run_daily_scrapers.sh
```

### Active Production Setup
- **Host**: Docker nginx on local server
- **URL**: https://rosick.com/lottery
- **Cron**: Tuesdays 2:55 AM via crontab
- **Script**: `/mnt/data/docker/code-server/project/mo-scratchoff-ev/run_daily_scrapers.sh`

### Known Limitations
- Game IDs are pre-populated (list may need updating when Missouri Lottery adds/removes games)
- Expired games (19 of 85) lack prize tables and return no EV
- Rate limiting: 1s delay between requests, ~90s for full scrape
