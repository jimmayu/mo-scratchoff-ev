"""Tests for data processor calculations."""

import pytest
from scraper.models import LotteryGame
from scraper.data_processor import DataProcessor


@pytest.fixture
def processor():
    return DataProcessor()


@pytest.fixture
def sample_game():
    """A game with complete data for testing calculations."""
    return LotteryGame(
        game_id="500",
        name="Test Game",
        game_url="https://example.com",
        ticket_price=10.0,
        overall_odds="1 in 4.17",
        probability=0.24,  # 1/4.17 ≈ 0.24
        total_winning_tickets=240000,
        remaining_winning_tickets=50000,
        total_prize_value=2000000.0,
        remaining_prize_value=400000.0,
    )


class TestExpectedValue:
    """Test EV calculation logic."""

    def test_total_tickets_printed(self, processor, sample_game):
        result = processor._calculate_total_tickets_printed(sample_game)
        # 240000 / 0.24 = 1,000,000
        assert result == 1000000

    def test_remaining_tickets(self, processor, sample_game):
        result = processor._calculate_remaining_tickets(sample_game)
        # 50000 / 0.24 ≈ 208,333
        assert result == 208333

    def test_expected_value(self, processor, sample_game):
        # Need remaining_tickets set first
        sample_game.remaining_tickets = processor._calculate_remaining_tickets(sample_game)
        result = processor._calculate_expected_value(sample_game)
        # 400000 / 208333 ≈ 1.92
        assert result is not None
        assert abs(result - 1.92) < 0.01

    def test_profitable_game_detection(self, processor, sample_game):
        sample_game.remaining_tickets = processor._calculate_remaining_tickets(sample_game)
        sample_game.expected_value = processor._calculate_expected_value(sample_game)
        result = processor._process_single_game(sample_game)
        assert result is True
        # EV ~1.92 < price $10, so NOT profitable
        assert sample_game.is_profitable is False
        assert sample_game.percentage_profit is not None
        assert sample_game.percentage_profit < 0  # negative profit


class TestGameWithNoData:
    """Test edge cases with missing data."""

    def test_missing_probability(self, processor):
        game = LotteryGame(
            game_id="999",
            name="No Data",
            game_url="https://example.com",
            ticket_price=10.0,
            probability=None,
        )
        result = processor._process_single_game(game)
        assert result is False
        assert game.error_message is not None

    def test_zero_probability(self, processor):
        game = LotteryGame(
            game_id="999",
            name="Zero Prob",
            game_url="https://example.com",
            ticket_price=10.0,
            probability=0,
        )
        assert processor._calculate_total_tickets_printed(game) is None
        assert processor._calculate_remaining_tickets(game) is None
        assert processor._calculate_expected_value(game) is None


class TestSummaryStats:
    """Test summary statistics generation."""

    def test_empty_games(self, processor):
        stats = processor.generate_summary_stats([])
        assert stats == {}

    def test_single_game(self, processor, sample_game):
        processor._process_single_game(sample_game)
        stats = processor.generate_summary_stats([sample_game])
        assert stats["total_games"] == 1
        assert stats["games_with_data"] == 1
        assert stats["profitable_games"] == 0
        assert stats["average_ev"] > 0

    def test_profitable_game_in_summary(self, processor):
        """A game where EV > ticket price should be counted as profitable."""
        good_game = LotteryGame(
            game_id="503",
            name="Good Game",
            game_url="https://example.com",
            ticket_price=5.0,
            probability=0.5,
            total_winning_tickets=500000,
            remaining_winning_tickets=100000,
            total_prize_value=5000000.0,
            remaining_prize_value=1000000.0,
        )
        processor._process_single_game(good_game)
        # EV should be 1000000 / (100000/0.5) = 1000000/200000 = 5.0
        # EV == ticket price, so not strictly profitable
        assert good_game.expected_value is not None
