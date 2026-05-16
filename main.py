#!/usr/bin/env python3
"""
Missouri Lottery Scratch-Off Expected Value Analyzer

This script scrapes Missouri Lottery scratch-off games, calculates expected values,
and generates an HTML report suitable for static web deployment.

Usage:
    python main.py                    # Run full analysis and generate report
    python main.py --test             # Run with minimal data for testing
    python main.py --output FILE      # Specify custom output file
    python main.py --verbose          # Enable verbose logging

For cron execution, add to crontab:
    0 2 * * 0 /path/to/main.py --quiet  # Run weekly at 2 AM Sunday
"""
import argparse
import logging
import sys
from pathlib import Path
from typing import Optional

# Add scraper package to path
sys.path.insert(0, str(Path(__file__).parent))

from scraper.lottery_scraper import LotteryScraper
from scraper.data_processor import DataProcessor
from scraper.html_generator import HtmlGenerator
from scraper.models import ScraperConfig, OutputConfig


def setup_logging(verbose: bool = False, quiet: bool = False):
    """Configure logging based on verbosity level."""
    if quiet:
        level = logging.WARNING
    elif verbose:
        level = logging.DEBUG
    else:
        level = logging.INFO

    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Missouri Lottery Scratch-Off Expected Value Analyzer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='Run in test mode with limited games for validation'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output HTML file path (default: lottery_analysis.html)'
    )

    parser.add_argument(
        '--template-dir', '-t',
        type=str,
        default='templates',
        help='Template directory path (default: templates)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress all output except errors'
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(verbose=args.verbose, quiet=args.quiet)

    logger = logging.getLogger(__name__)

    try:
        logger.info("Starting Missouri Lottery analysis")

        # Initialize components
        scraper_config = ScraperConfig()
        if args.test:
            # Reduce delays and retries for testing
            scraper_config.delay_between_requests = 0.1
            scraper_config.max_retries = 1
            scraper_config.max_games = 5  # Limit to avoid hammering the site during testing

        scraper = LotteryScraper(scraper_config)
        processor = DataProcessor()

        output_config = OutputConfig()
        if args.output:
            output_config.output_file = args.output

        generator = HtmlGenerator(args.template_dir, output_config)

        # Scrape game data
        logger.info("Beginning web scraping")
        games = scraper.scrape_all_games()

        if not games:
            logger.error("No games were successfully scraped")
            sys.exit(1)

        # Process data
        logger.info("Processing game data for expected value calculations")
        processed_games = processor.process_games(games)

        # Generate summary stats
        summary_stats = processor.generate_summary_stats(processed_games)

        # Generate HTML report
        logger.info("Generating HTML report")
        html_content = generator.generate_report(processed_games, summary_stats)

        # Save report
        output_path = generator.save_report(html_content)

        logger.info("Analysis complete!")
        logger.info(f"Report saved to: {output_path}")
        logger.info(f"Analyzed {len(processed_games)} games")
        logger.info(f"Found {sum(1 for g in processed_games if g.is_profitable)} profitable games")

        if not args.quiet:
            print(f"Report generated: {output_path}")

        return 0

    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())