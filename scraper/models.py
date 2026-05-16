"""
Data models for Missouri Lottery Scratch-Off games
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class LotteryGame:
    """Represents a single scratch-off lottery game with all collected data."""
    game_id: str
    name: str
    game_url: str
    ticket_price: Optional[float] = None
    overall_odds: Optional[str] = None  # e.g., "1 in 4.17"
    probability: Optional[float] = None  # decimal probability (1/4.17)

    # Raw data from scraping
    total_winning_tickets: Optional[int] = None
    remaining_winning_tickets: Optional[int] = None
    total_prize_value: Optional[float] = None
    remaining_prize_value: Optional[float] = None

    # Calculated fields
    total_tickets_printed: Optional[int] = None
    remaining_tickets: Optional[int] = None
    expected_value: Optional[float] = None
    percentage_profit: Optional[float] = None
    is_profitable: bool = False

    # Metadata
    last_updated: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class ScraperConfig:
    """Configuration for the web scraper."""
    base_url: str = "https://www.molottery.com"
    games_list_url: str = "https://www.molottery.com/scratchers-list.do"
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    timeout: int = 30
    delay_between_requests: float = 1.0
    max_retries: int = 3
    max_games: Optional[int] = None  # Limit games scraped (for testing; None = all)


@dataclass
class OutputConfig:
    """Configuration for HTML output generation."""
    output_file: str = "lottery_analysis.html"
    template_file: str = "templates/base.html"
    css_file: str = "templates/styles.css"