"""
Data processor for Missouri Lottery Expected Value calculations
"""

import logging
from typing import List, Optional
from datetime import datetime
from .models import LotteryGame

logger = logging.getLogger(__name__)


class DataProcessor:
    """Processes scraped lottery data to compute expected value and profitability."""

    def __init__(self):
        self.current_timestamp = datetime.now().isoformat()

    def process_games(self, games: List[LotteryGame]) -> List[LotteryGame]:
        """Process all games to calculate derived statistics."""
        logger.info(f"Processing {len(games)} games for expected value calculations")

        processed_games = []
        for game in games:
            if self._process_single_game(game):
                processed_games.append(game)

        logger.info(f"Successfully processed {len(processed_games)} games")
        return processed_games

    def _process_single_game(self, game: LotteryGame) -> bool:
        """Process a single game. Returns True if processing was successful."""
        try:
            # Mark as updated
            game.last_updated = self.current_timestamp

            # Skip games without essential data
            if not game.probability or not game.ticket_price:
                game.error_message = "Missing probability or ticket price data"
                logger.warning(f"Skipping game {game.name}: {game.error_message}")
                return False

            # Calculate total tickets originally printed
            game.total_tickets_printed = self._calculate_total_tickets_printed(game)

            # Calculate remaining tickets
            game.remaining_tickets = self._calculate_remaining_tickets(game)

            # Calculate expected value
            game.expected_value = self._calculate_expected_value(game)

            # Calculate percentage profit
            if game.expected_value is not None:
                game.percentage_profit = (game.expected_value / game.ticket_price) - 1.0
                game.is_profitable = game.expected_value > game.ticket_price

            return True

        except Exception as e:
            game.error_message = f"Processing error: {str(e)}"
            logger.error(f"Error processing game {game.name}: {e}")
            return False

    def _calculate_total_tickets_printed(self, game: LotteryGame) -> Optional[int]:
        """
        Calculate total tickets originally printed.

        Formula: If we know the probability p and total winning tickets W:
        Total tickets T = (W + 1) / p

        This accounts for the fact that each winning ticket has 1/(1-p) losing tickets on average.
        """
        if not game.probability or not game.total_winning_tickets:
            return None

        try:
            p = game.probability  # probability of winning
            W = game.total_winning_tickets

            # Total tickets = winning tickets + losing tickets
            # Losing tickets = winning tickets / p - winning tickets = winning tickets * ((1-p)/p)
            # Total = W / p

            total_tickets = int(W / p)

            # Sanity check - total tickets should be reasonable
            if total_tickets < W or total_tickets > 10000000:
                logger.warning(
                    f"Unrealistic total tickets calculated for {game.name}: {total_tickets}"
                )
                return None

            return total_tickets

        except (ZeroDivisionError, TypeError):
            return None

    def _calculate_remaining_tickets(self, game: LotteryGame) -> Optional[int]:
        """
        Calculate remaining tickets available.

        This is trickier as we don't know exactly how many losing tickets remain.
        We can estimate based on remaining winning tickets and the overall probability.

        Formula: If remaining winning tickets R, then estimated remaining tickets ≈ R / p
        """
        if not game.probability or not game.remaining_winning_tickets:
            return None

        try:
            p = game.probability
            R = game.remaining_winning_tickets

            # Estimate remaining tickets
            remaining_tickets = int(R / p)

            return remaining_tickets

        except (ZeroDivisionError, TypeError):
            return None

    def _calculate_expected_value(self, game: LotteryGame) -> Optional[float]:
        """
        Calculate Expected Value (EV).

        EV = Remaining prize pool value / Number of remaining tickets

        This gives the expected dollar amount you would win from any remaining ticket,
        without considering the cost to purchase the ticket. The ROI/profit calculation
        then determines if this EV is worth the ticket price.
        """
        if (
            not game.remaining_prize_value
            or not game.remaining_tickets
            or game.remaining_tickets <= 0
        ):
            return None

        try:
            # Expected value is simply the average prize value per remaining ticket
            expected_value_absolute = (
                game.remaining_prize_value / game.remaining_tickets
            )

            # Sanity check - EV should be reasonable (greater than $0 and less than total prize pool)
            if (
                expected_value_absolute < 0
                or expected_value_absolute > game.remaining_prize_value
            ):
                logger.warning(
                    f"Unrealistic EV calculated for {game.name}: ${expected_value_absolute:.4f}"
                )
                return None

            return expected_value_absolute

        except (ZeroDivisionError, TypeError):
            return None

    def generate_summary_stats(self, games: List[LotteryGame]) -> dict:
        """Generate summary statistics for all processed games."""
        if not games:
            return {}

        valid_games = [g for g in games if g.expected_value is not None]
        profitable_games = [g for g in valid_games if g.is_profitable]

        summary = {
            "total_games": len(games),
            "games_with_data": len(valid_games),
            "profitable_games": len(profitable_games),
            "profitable_percentage": (len(profitable_games) / len(valid_games) * 100)
            if valid_games
            else 0,
            "highest_ev_game": max(valid_games, key=lambda g: g.expected_value)
            if valid_games
            else None,
            "lowest_ev_game": min(valid_games, key=lambda g: g.expected_value)
            if valid_games
            else None,
            "average_ev": sum(g.expected_value for g in valid_games) / len(valid_games)
            if valid_games
            else 0,
            "generated_at": self.current_timestamp,
        }

        return summary

    def validate_calculations(self, game: LotteryGame) -> List[str]:
        """Validate the mathematical consistency of calculations. Returns list of warnings."""
        warnings = []

        # Check probability is reasonable
        if game.probability is not None:
            if game.probability <= 0 or game.probability > 1:
                warnings.append(f"Invalid probability: {game.probability}")
            elif game.probability > 0.5:  # Very unlikely but possible for some games
                warnings.append(f"Very high probability: {game.probability}")

        # Check EV is reasonable
        if game.expected_value is not None:
            if game.expected_value < 0:
                warnings.append("Negative expected value")
            elif game.expected_value > 10:  # Very high EV might indicate data error
                warnings.append(f"Very high EV: ${game.expected_value:.2f}")
            elif game.expected_value > 2 and game.ticket_price > 1:
                warnings.append(
                    f"Unusually high EV compared to ticket price: ${game.expected_value:.2f} vs ${game.ticket_price}"
                )

        # Check ticket counts make sense
        if (
            game.total_tickets_printed
            and game.total_winning_tickets
            and game.total_tickets_printed < game.total_winning_tickets
        ):
            warnings.append("Total tickets printed less than winning tickets")

        if (
            game.remaining_tickets
            and game.remaining_winning_tickets
            and game.remaining_tickets < game.remaining_winning_tickets
        ):
            warnings.append("Remaining tickets less than remaining winning tickets")

        return warnings
