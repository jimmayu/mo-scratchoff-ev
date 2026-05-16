# Missouri Lottery Scratch-Off Expected Value Analyzer

A Python-based tool that scrapes Missouri Lottery scratch-off games, calculates expected value (EV) for each game, and generates a sortable HTML report. Designed for nginx deployment and automated weekly execution via cron.

**Live site**: [rosick.com/lottery](https://rosick.com/lottery)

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

This project is deployed using Docker nginx and automated via cron.

### nginx (Docker)

The nginx container mounts a host directory to serve static files:

```bash
docker run -d \
  --name nginx-rosick.com \
  -v /path/to/html:/usr/share/nginx/html \
  -v /path/to/nginx.conf:/etc/nginx/nginx.conf \
  nginx:latest
```

The report is served at the `/lottery` endpoint via `index.html`.

### Cron (Weekly)

Runs every Tuesday at 2:55 AM using the provided script:

```
55 2 * * 2 /path/to/mo-scratchoff-ev/run_daily_scrapers.sh
```

The script activates the project's virtual environment, runs the full analysis, and copies the output to the nginx web root.

## License

MIT
