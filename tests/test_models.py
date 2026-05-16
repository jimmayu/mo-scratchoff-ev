"""Tests for data models."""

from scraper.models import LotteryGame, ScraperConfig, OutputConfig


class TestLotteryGame:
    """Test LotteryGame dataclass creation and defaults."""

    def test_minimal_game(self):
        game = LotteryGame(game_id="500", name="Test Game", game_url="https://example.com")
        assert game.game_id == "500"
        assert game.name == "Test Game"
        assert game.ticket_price is None
        assert game.is_profitable is False

    def test_full_game(self):
        game = LotteryGame(
            game_id="501",
            name="Test Game",
            game_url="https://example.com",
            ticket_price=10.0,
            overall_odds="1 in 4.17",
            probability=0.24,
            expected_value=8.50,
            is_profitable=False,
        )
        assert game.ticket_price == 10.0
        assert game.expected_value == 8.50
        assert game.is_profitable is False  # EV < price

    def test_profitable_game(self):
        game = LotteryGame(
            game_id="502",
            name="Good Game",
            game_url="https://example.com",
            ticket_price=5.0,
            probability=0.2,
            expected_value=7.0,
            is_profitable=True,
        )
        assert game.is_profitable is True
        assert game.expected_value > game.ticket_price


class TestScraperConfig:
    """Test ScraperConfig defaults and overrides."""

    def test_defaults(self):
        config = ScraperConfig()
        assert config.delay_between_requests == 1.0
        assert config.max_retries == 3
        assert config.max_games is None

    def test_custom_values(self):
        config = ScraperConfig(delay_between_requests=0.1, max_retries=1, max_games=5)
        assert config.delay_between_requests == 0.1
        assert config.max_retries == 1
        assert config.max_games == 5


class TestOutputConfig:
    """Test OutputConfig defaults."""

    def test_defaults(self):
        config = OutputConfig()
        assert config.output_file == "lottery_analysis.html"
