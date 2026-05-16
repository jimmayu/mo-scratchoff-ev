# Missouri Lottery Scratch-Off Expected Value Analyzer

[![Deploy to GitHub Pages](https://github.com/jimmayu/mo-scratchoff-ev/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/jimmayu/mo-scratchoff-ev/actions/workflows/deploy-pages.yml)
[![CI](https://github.com/jimmayu/mo-scratchoff-ev/actions/workflows/ci.yml/badge.svg)](https://github.com/jimmayu/mo-scratchoff-ev/actions/workflows/ci.yml)

A Python-based tool that scrapes Missouri Lottery scratch-off games, calculates expected value (EV) for each game, and generates a sortable HTML report.  
**Live report:** [jimmayu.github.io/mo-scratchoff-ev](https://jimmayu.github.io/mo-scratchoff-ev/)

## Features

- Scrapes all active Missouri Lottery scratch-off games (~85 games)
- Calculates expected value using actual prize tables and odds
- Identifies statistically profitable games (EV > ticket price)
- Generates static HTML reports with sortable columns and color-coded profitability
- Rate-limited requests with retry logic (respectful to the source website)
- Pico CSS v2 styling for clean, responsive presentation

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Test with limited games (5 games, quick validation)
python main.py --test

# Full analysis (scrapes all games, may take ~90 seconds)
python main.py
```

The generated report (`lottery_analysis.html`) can be served by any static web server.

## Usage

```
python main.py [OPTIONS]

Options:
  --test         Limit to 5 games for testing
  --verbose      Show debug-level log output
  --quiet        Suppress non-essential output
  --output FILE  Custom output path (default: lottery_analysis.html)
```

## Example

```bash
# Full analysis with custom output
python main.py --output /var/www/html/lottery-report.html --quiet

# Debug mode to see all scraped data
python main.py --test --verbose
```

## How It Works

1. **Scraping**: Requests game detail pages from `molottery.com` using `requests` + `BeautifulSoup`. Extracts ticket price, overall odds, and prize table (prize levels, total prizes, unclaimed prizes).

2. **Calculation**: For each game, computes:
   - `total_tickets = winning_tickets / probability`
   - `expected_value = remaining_prize_value / (remaining_tickets * ticket_price)`
   - `profit_percentage = (EV / ticket_price) - 1.0`

3. **Reporting**: Generates a static HTML page with sortable columns, summary statistics, and color-coded EV (green for profitable, red for unprofitable).

## Requirements

- Python 3.10+
- `requests`, `beautifulsoup4`, `jinja2`

## Project Structure

```
.
├── main.py                        # CLI entry point
├── config.py                      # Global settings
├── requirements.txt
├── pyproject.toml                 # Project metadata and build config
├── run_daily_scrapers.sh          # Production cron script
├── scraper/
│   ├── lottery_scraper.py         # Web scraping engine
│   ├── data_processor.py          # EV calculation pipeline
│   ├── html_generator.py          # Jinja2 HTML report builder
│   └── models.py                  # Data classes (LotteryGame, configs)
├── templates/
│   ├── base.html                  # Jinja2 HTML template
│   └── styles.css                 # Custom CSS overrides
└── README.md
```

## Deployment

### GitHub Actions + Pages (Primary)

The report is automatically generated and deployed every Tuesday at 2:55 AM (and on every `main` branch push) via GitHub Actions:

1. The `deploy-pages.yml` workflow runs the scraper
2. Generates `lottery_analysis.html` and deploys it as the Pages site
3. Live at **[jimmayu.github.io/mo-scratchoff-ev](https://jimmayu.github.io/mo-scratchoff-ev/)**

You can also trigger a manual run from the [Actions tab](https://github.com/jimmayu/mo-scratchoff-ev/actions/workflows/deploy-pages.yml).

### Local nginx (Fallback)

For local testing or self-hosted deployment:

```bash
docker run -d \
  --name nginx-lottery \
  -v /path/to/html:/usr/share/nginx/html \
  nginx:latest
```

Then run the scraper and copy the output:

```bash
python main.py --quiet
cp lottery_analysis.html /path/to/html/index.html
```

The `run_daily_scrapers.sh` script automates this for cron-based setups.

## License

MIT
