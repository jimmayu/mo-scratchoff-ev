"""
Configuration settings for Missouri Lottery Analyzer
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
SCRAPER_DIR = PROJECT_ROOT / "scraper"
TEMPLATES_DIR = PROJECT_ROOT / "templates"

# Output configuration
DEFAULT_OUTPUT_FILE = PROJECT_ROOT / "lottery_analysis.html"

# Scraper settings
REQUEST_TIMEOUT = 30  # seconds
DELAY_BETWEEN_REQUESTS = 1.0  # seconds
MAX_RETRIES = 3
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# URLs
LOTTERY_BASE_URL = "https://www.molottery.com"
SCRATCHERS_LIST_URL = "https://www.molottery.com/scratchers-list.do"

# Data validation thresholds
MAX_REALISTIC_EV = 10.0  # Maximum reasonable expected value
MIN_REALISTIC_EV = -1.0  # Minimum reasonable expected value
MAX_TICKETS_REALISTIC = 10000000  # Maximum realistic number of tickets

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Cron job settings (for documentation)
CRON_EXPRESSION = "0 2 * * 0"  # Every Sunday at 2 AM
CRON_COMMAND = "cd /path/to/molottery_v2 && python main.py"

# Development settings
DEBUG_MODE = os.getenv("DEBUG", "false").lower() == "true"
TEST_MODE_LIMIT = 3  # Number of games to scrape in test mode
