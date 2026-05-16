# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Missouri Lottery Scratch-Off Expected Value Analyzer**

A Python-based web scraper that analyzes Missouri Lottery scratch-off games to calculate Expected Value (EV) and identify statistically profitable games. Generates static HTML reports suitable for nginx deployment.

### Core Architecture

The project follows a modular pipeline architecture:

1. **Data Collection**: `LotteryScraper` crawls missourilottery.com/scratchers-list.do to find game URLs, then scrapes individual game pages using BeautifulSoup4
2. **Data Processing**: `DataProcessor` calculates expected value using probability theory (total_tickets = winning_tickets / probability)
3. **Report Generation**: `HtmlGenerator` creates sortable HTML tables using Jinja2 templates

#### Key Data Flow
```
scrape_games_list() → scrape_game_details() → process_games() → generate_report()
     ↓                        ↓                        ↓                    ↓
URLs of games → LotteryGame objects → EV calculations → HTML table with sortable columns
```

### Common Commands

#### Core Execution
```bash
# Full analysis (scrapes all available games from browse API, calculates EV, generates HTML report)
python main.py

# Test mode (limits to 3 games for validation/testing)
python main.py --test

# Full output with debug logging (shows all scraped data)
python main.py --verbose

# Custom output location (nginx-compatible static files)
python main.py --output /var/www/html/lottery-analysis.html --quiet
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
- **scraper/lottery_scraper.py**: Web scraping engine with retry logic
- **scraper/data_processor.py**: EV calculation pipeline using pandas for aggregations
- **scraper/html_generator.py**: Jinja2 ReportEngine with sortable table JS
- **config.py**: Global settings (timeouts, delays, thresholds)

#### URL Patterns & Scraping
- Primary: Browse API queries to `https://www.molottery.com/games/browse.do` with pagination (pageNumber, maximumRowCount parameters)
- Individual games: `https://www.molottery.com/scratchers.do?method=d&game={id}`
- Desired but not implemented: Selenium-based scraping of `https://www.molottery.com/scratchers-list.do` for dynamic content (requires Chrome browser)
- Currently finds ~11 games from browse API (vs ~80 expected - pagination may be limited by API)

### Development Patterns

#### Configuration Override
Use ScraperConfig() or OutputConfig() dataclasses to modify behavior:
```python
scraper_config = ScraperConfig(delay_between_requests=0.1, max_retries=1)  # For testing
scraper = LotteryScraper(scraper_config)
```

#### Data Validation Thresholds (config.py)
- EV must be between -1.0 and 10.0
- Total tickets ≤ 10M (realistic limits)
- Warnings logged for unrealistic calculations

#### Template System
HTML outputs use Jinja2 templates from `templates/` directory. Modify `base.html` for layout changes, CSS for styling. Data passed as: `{games: List[LotteryGame], summary_stats: Dict}`

### Nginx Deployment

For static web hosting:
```nginx
location /lottery-analysis {
    alias /path/to/molottery_v2/lottery_analysis.html;
}
```
Run weekly via cron: `0 2 * * 0 cd /path/to/molottery_v2 && python main.py --quiet`