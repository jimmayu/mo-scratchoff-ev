"""Tests for HTML report generation."""

from scraper.models import LotteryGame
from scraper.html_generator import HtmlGenerator


class TestHtmlGenerator:
    """Test that the HTML generator can render without errors."""

    def test_empty_report(self):
        generator = HtmlGenerator()
        html = generator.generate_report(games=[])
        assert "<!DOCTYPE html>" in html
        assert "Missouri Lottery" in html

    def test_report_with_games(self):
        games = [
            LotteryGame(
                game_id="500",
                name="Test Game",
                game_url="https://example.com",
                ticket_price=10.0,
                probability=0.24,
                expected_value=8.50,
                is_profitable=False,
                total_winning_tickets=1000,
                remaining_winning_tickets=500,
            )
        ]
        generator = HtmlGenerator()
        html = generator.generate_report(games=games)
        assert "Test Game" in html
        assert "$8.50" in html or "$8.5" in html

    def test_profitable_game_color(self):
        profitable = LotteryGame(
            game_id="503",
            name="100X",
            game_url="https://example.com",
            ticket_price=10.0,
            probability=0.5,
            expected_value=15.0,
            is_profitable=True,
            total_winning_tickets=1000,
            remaining_winning_tickets=500,
        )
        generator = HtmlGenerator()
        html = generator.generate_report(games=[profitable])
        assert "profitable" in html.lower() or "Profitable" in html
