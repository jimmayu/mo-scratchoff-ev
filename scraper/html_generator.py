"""
HTML generator for Missouri Lottery analysis report
"""

import logging
from typing import List, Optional
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .models import LotteryGame, OutputConfig

logger = logging.getLogger(__name__)


class HtmlGenerator:
    """Generates HTML report from processed lottery data."""

    def __init__(
        self, template_dir: str = "templates", config: Optional[OutputConfig] = None
    ):
        self.template_dir = Path(template_dir)
        self.config = config or OutputConfig()

        # Set up Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

        # Custom filters
        self.env.filters["currency"] = self._format_currency
        self.env.filters["ticket_price"] = self._format_ticket_price
        self.env.filters["percentage"] = self._format_percentage
        self.env.filters["number"] = self._format_number

    def generate_report(
        self, games: List[LotteryGame], summary_stats: dict = None
    ) -> str:
        """
        Generate HTML report from games data.

        Args:
            games: List of processed LotteryGame objects
            summary_stats: Optional summary statistics

        Returns:
            Complete HTML string
        """
        logger.info(f"Generating HTML report for {len(games)} games")

        try:
            template = self.env.get_template("base.html")

            # Sort games by expected value (highest first)
            sorted_games = sorted(
                [g for g in games if g.expected_value is not None],
                key=lambda x: x.expected_value,
                reverse=True,
            )

            # Separate profitable from non-profitable games
            profitable_games = [g for g in sorted_games if g.is_profitable]
            unprofitable_games = [g for g in sorted_games if not g.is_profitable]

            # Prepare template context
            context = {
                "profitable_games": profitable_games,
                "unprofitable_games": unprofitable_games,
                "all_games": sorted_games,
                "summary_stats": summary_stats or {},
                "total_games": len(games),
                "games_with_data": len(sorted_games),
                "profitable_count": len(profitable_games),
                "generated_at": self._get_current_datetime(),
                "styles": self._load_css(),
            }

            html_content = template.render(**context)
            logger.info("HTML report generated successfully")
            return html_content

        except Exception as e:
            logger.error(f"Error generating HTML report: {e}")
            raise

    def save_report(self, html_content: str, output_file: str = None) -> str:
        """Save HTML report to file."""
        output_path = Path(output_file or self.config.output_file)

        try:
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_content)

            logger.info(f"HTML report saved to {output_path}")
            return str(output_path)

        except Exception as e:
            logger.error(f"Error saving HTML report to {output_path}: {e}")
            raise

    def _load_css(self) -> str:
        """Load CSS content for inline styling."""
        css_path = self.template_dir / "styles.css"
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.warning(f"CSS file not found at {css_path}, using default styles")
            return self._get_default_css()

    def _get_default_css(self) -> str:
        """Return default CSS styles."""
        return """
        /* Missouri Lottery Analysis Styles */
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; margin-bottom: 30px; }
        .summary { background: #ecf0f1; padding: 15px; border-radius: 5px; margin-bottom: 30px; }
        table { width: 100%; border-collapse: collapse; margin-bottom: 30px; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #3498db; color: white; font-weight: bold; }
        tr:hover { background-color: #f8f9fa; }
        .profitable { background-color: #d4edda; color: #155724; }
        .profitable-row { background-color: #d4edda; }
        .unprofitable { background-color: #f8d7da; color: #721c24; }
        .game-link { color: #007bff; text-decoration: none; font-weight: 500; }
        .game-link:hover { text-decoration: underline; }
        .profit-indicator { font-weight: bold; padding: 4px 8px; border-radius: 3px; }
        .profit-indicator.profitable { background-color: #28a745; color: white; }
        .profit-indicator.unprofitable { background-color: #dc3545; color: white; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .stat-box { background: #f8f9fa; padding: 15px; border-radius: 5px; text-align: center; border: 1px solid #dee2e6; }
        .stat-value { font-size: 1.5em; font-weight: bold; color: #007bff; }
        .stat-label { color: #6c757d; margin-top: 5px; }
        .last-updated { text-align: center; color: #6c757d; margin-top: 30px; }
        @media (max-width: 768px) { .container { margin: 10px; padding: 10px; } table { font-size: 0.9em; } th, td { padding: 8px; } .stats-grid { grid-template-columns: 1fr; } }
        """

    def _format_currency(self, value: float) -> str:
        """Format number as currency with 2 decimal places (for expected values)."""
        if value is None:
            return "N/A"
        return f"${value:.2f}"

    def _format_ticket_price(self, value: float) -> str:
        """Format ticket price as currency with no decimal places."""
        if value is None:
            return "N/A"
        return f"${int(value)}"

    def _format_percentage(self, value: float) -> str:
        """Format number as percentage."""
        if value is None:
            return "N/A"
        return f"{value:.2%}"

    def _format_number(self, value: int) -> str:
        """Format number with commas."""
        if value is None:
            return "N/A"
        return f"{value:,}"

    def _get_current_datetime(self) -> str:
        """Get current datetime formatted for display."""
        from datetime import datetime

        return datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
