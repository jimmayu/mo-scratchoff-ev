"""
Web scraper for Missouri Lottery Scratch-Off games
"""

import time
import logging
import re
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
from .models import LotteryGame, ScraperConfig

logger = logging.getLogger(__name__)


class LotteryScraper:
    """Scrapes data from Missouri Lottery website."""

    def __init__(self, config: Optional[ScraperConfig] = None):
        self.config = config or ScraperConfig()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": self.config.user_agent,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate",
                "Connection": "keep-alive",
            }
        )

    def _make_request(
        self, url: str, max_retries: Optional[int] = None
    ) -> Optional[BeautifulSoup]:
        """Make HTTP request with retry logic."""
        retries = max_retries or self.config.max_retries

        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=self.config.timeout)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, "html.parser")
                logger.info(f"Successfully fetched {url}")
                return soup

            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(2**attempt)  # Exponential backoff
                continue

        logger.error(f"Failed to fetch {url} after {retries} attempts")
        return None

    def _get_all_game_urls(self) -> List[str]:
        """Return URLs for all known active Missouri Lottery games."""
        logger.info("Using pre-populated list of known active game IDs")
        known_game_ids = [
            "21",
            "343",
            "359",
            "375",
            "405",
            "409",
            "421",
            "429",
            "436",
            "439",
            "446",
            "448",
            "450",
            "451",
            "452",
            "453",
            "455",
            "456",
            "459",
            "461",
            "462",
            "463",
            "464",
            "466",
            "469",
            "471",
            "472",
            "474",
            "476",
            "477",
            "479",
            "486",
            "487",
            "488",
            "489",
            "490",
            "491",
            "492",
            "493",
            "494",
            "495",
            "496",
            "497",
            "498",
            "499",
            "500",
            "501",
            "502",
            "503",
            "504",
            "505",
            "506",
            "507",
            "508",
            "509",
            "510",
            "511",
            "512",
            "513",
            "514",
            "515",
            "516",
            "517",
            "518",
            "519",
            "520",
            "521",
            "522",
            "523",
            "525",
            "527",
            "528",
            "529",
            "530",
            "531",
            "532",
            "533",
            "534",
            "535",
            "539",
            "540",
            "541",
            "542",
            "543",
            "551",
        ]

        game_urls = []
        for game_id in known_game_ids:
            game_url = f"{self.config.base_url}/scratchers.do?method=d&game={game_id}"
            game_urls.append(game_url)

        return game_urls

    def scrape_games_list(self) -> List[str]:
        """Return game URLs, respecting max_games config limit."""
        all_urls = self._get_all_game_urls()

        if self.config.max_games and len(all_urls) > self.config.max_games:
            limited = all_urls[: self.config.max_games]
            logger.info(
                "Limiting to %d games (max_games=%d, total available=%d)",
                len(limited),
                self.config.max_games,
                len(all_urls),
            )
            return limited

        logger.info(f"Using all {len(all_urls)} known game URLs")
        return all_urls

    def scrape_game_details(self, game_url: str) -> Optional[LotteryGame]:
        """Scrape detailed information for a single game."""
        logger.info(f"Scraping game details from {game_url}")

        soup = self._make_request(game_url)
        if not soup:
            return None

        try:
            # Extract game ID from URL
            game_id = self._extract_game_id(game_url)

            # Extract game name
            name = self._extract_game_name(soup, game_url)

            # Add delay between requests
            if self.config.delay_between_requests > 0:
                time.sleep(self.config.delay_between_requests)

            game = LotteryGame(game_id=game_id, name=name, game_url=game_url)

            # Extract ticket price
            ticket_price = self._extract_ticket_price(soup)
            if ticket_price:
                game.ticket_price = ticket_price

            # Extract overall odds
            overall_odds = self._extract_overall_odds(soup)
            if overall_odds:
                game.overall_odds = overall_odds
                game.probability = self._parse_probability(overall_odds)

            # Extract prize data
            self._extract_prize_data(soup, game)

            logger.info(f"Successfully scraped data for game: {name}")
            return game

        except Exception as e:
            logger.error(f"Error scraping game {game_url}: {e}")
            return None

    def _extract_game_id(self, url: str) -> str:
        """Extract game ID from URL."""
        if "game=" in url:
            return url.split("game=")[1].split("&")[0]
        elif "/" in url:
            # Extract last part of URL path
            parts = url.rstrip("/").split("/")
            return parts[-1] if parts[-1] else parts[-2]
        return "unknown"

    def _extract_game_name(self, soup: BeautifulSoup, game_url: str) -> str:
        """Extract game name from page, matching the working scraper pattern.

        Strategy (from working scraper_details.py):
        1. Look for '# '-prefixed text lines
        2. Find the line before a 'Game #' marker
        3. Fallback to <h1> tag
        4. Fallback to <h2>/<h3>/<h4> tags
        5. Fallback to <title> tag
        6. Last resort: derive from game ID
        """
        invalid_names = {
            "search",
            "top line",
            "scratchers",
            "home",
            "",
            "game details",
            "missouri lottery",
        }

        text = soup.get_text()
        lines = text.split("\n")

        # Strategy 1: Look for lines starting with "# "
        for line in lines:
            line = line.strip()
            if line.startswith("# ") and len(line) > 2:
                potential_name = line[2:].strip()
                if potential_name.lower() not in invalid_names:
                    logger.debug(
                        f"Found game name from '# ' prefix: '{potential_name}'"
                    )
                    return potential_name

        # Strategy 2: Find the line before "Game #"
        for i, line in enumerate(lines):
            if "Game #" in line and i > 0:
                prev_line = lines[i - 1].strip()
                if prev_line.startswith("# "):
                    potential_name = prev_line[2:].strip()
                else:
                    potential_name = prev_line
                if potential_name.lower() not in invalid_names:
                    logger.debug(f"Found game name before 'Game #': '{potential_name}'")
                    return potential_name

        # Strategy 3: Look for <h1> tag
        name_tag = soup.find("h1")
        if name_tag:
            name = name_tag.get_text(strip=True)
            if name.startswith("# "):
                name = name[2:].strip()
            if name.lower() not in invalid_names:
                logger.debug(f"Found game name from <h1>: '{name}'")
                return name

        # Strategy 4: Look for h2/h3/h4 tags
        for tag in ["h2", "h3", "h4"]:
            name_tag = soup.find(tag)
            if name_tag:
                name = name_tag.get_text(strip=True)
                if name.lower() not in invalid_names:
                    logger.debug(f"Found game name from <{tag}>: '{name}'")
                    return name

        # Strategy 5: Fallback to page title
        title_tag = soup.find("title")
        if title_tag:
            title_text = title_tag.get_text(strip=True)
            if " - " in title_text:
                potential_name = title_text.split(" - ")[0].strip()
                if potential_name.lower() not in invalid_names:
                    logger.debug(f"Found game name from <title>: '{potential_name}'")
                    return potential_name
            if title_text.lower() not in invalid_names:
                logger.debug(f"Found game name from <title> (full): '{title_text}'")
                return title_text

        # Last resort
        game_id = self._extract_game_id(game_url)
        logger.warning(f"Could not extract game name for ID {game_id}, using fallback")
        return f"Game {game_id}"

    def _extract_ticket_price(self, soup: BeautifulSoup) -> Optional[float]:
        """Extract ticket price using the working scraper's pattern.

        Finds a <div> containing 'Ticket Price:' text, then gets
        the next sibling <div> for the price value.
        """
        price_tag = soup.find("div", string=re.compile(r"Ticket Price:"))
        if price_tag:
            price_value = price_tag.find_next("div").get_text(strip=True)
            return self._parse_price(price_value)

        logger.debug("Could not find 'Ticket Price:' div on page")
        return None

    def _extract_overall_odds(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract overall odds using the working scraper's pattern.

        Finds a <div> containing 'Average Chances' text, then gets
        the next sibling <div> for the odds value.
        """
        chances_tag = soup.find("div", string=re.compile(r"Average Chances"))
        if chances_tag:
            chances_value = chances_tag.find_next("div").get_text(strip=True)
            logger.debug(f"Found average chances: {chances_value}")
            return chances_value

        logger.debug("Could not find 'Average Chances' div on page")
        return None

    def _extract_prize_data(self, soup: BeautifulSoup, game: LotteryGame):
        """Extract prize and winning tickets data from the prize table.

        Finds the first <table> on the page and parses its rows.
        Expected columns: Prize Amount | Total Tickets | Remaining Tickets
        """
        table = soup.find("table")
        if table:
            rows = table.find_all("tr")
            self._parse_prize_table(rows, game)
        else:
            logger.debug(f"No prize table found for {game.name}")

    def _parse_prize_table(self, rows, game: LotteryGame):
        """Parse prize table data matching the working scraper's approach.

        Columns expected: Prize Amount ($), Total Winning Tickets, Remaining Winning Tickets.
        """
        total_winning = 0
        remaining_winning = 0
        total_value = 0.0

        for row in rows[1:]:  # Skip header row
            cols = row.find_all("td")
            if len(cols) >= 3:
                prize_value = self._parse_price(cols[0].get_text(strip=True))
                total_tickets = self._parse_number(cols[1].get_text(strip=True))
                remaining_tickets = self._parse_number(cols[2].get_text(strip=True))

                if prize_value and prize_value > 0:
                    total_winning += total_tickets or 0
                    remaining_winning += remaining_tickets or 0
                    total_value += prize_value * (remaining_tickets or 0)

        game.total_winning_tickets = total_winning if total_winning > 0 else None
        game.remaining_winning_tickets = (
            remaining_winning if remaining_winning > 0 else None
        )
        game.remaining_prize_value = total_value if total_value > 0 else None

    def _parse_price(self, text: str) -> Optional[float]:
        """Parse price from text (e.g., '$5.00', '$10')."""
        import re

        if not text:
            return None

        # Remove currency symbols and find numbers
        clean = re.sub(r"[^\d\.]", "", text.strip())
        try:
            return float(clean)
        except ValueError:
            return None

    def _parse_number(self, text: str) -> Optional[int]:
        """Parse number from text, handling commas."""
        import re

        if not text:
            return None

        clean = re.sub(r"[^\d]", "", text.strip())
        try:
            return int(clean)
        except ValueError:
            return None

    def _parse_probability(self, odds_str: str) -> Optional[float]:
        """Convert odds string like '1 in 4.17' to decimal probability."""
        import re

        if not odds_str:
            return None

        # Extract number after "in"
        match = re.search(r"in\s+([\d,\.]+)", odds_str, re.IGNORECASE)
        if match:
            try:
                denominator = float(match.group(1).replace(",", ""))
                return 1.0 / denominator
            except ValueError:
                return None

        return None

    def scrape_all_games(self) -> List[LotteryGame]:
        """Scrape all available games."""
        logger.info("Starting full scrape of all games")

        game_urls = self.scrape_games_list()
        if not game_urls:
            logger.error("No game URLs found - check website structure")
            return []

        games = []
        for i, url in enumerate(game_urls, 1):
            logger.info(f"Processing game {i}/{len(game_urls)}: {url}")

            game = self.scrape_game_details(url)
            if game:
                games.append(game)
            else:
                logger.warning(f"Failed to scrape game: {url}")

        logger.info(f"Successfully scraped {len(games)} out of {len(game_urls)} games")
        return games
