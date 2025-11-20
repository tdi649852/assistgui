#!/usr/bin/env python3
"""
ASSISTGUI - Task-Oriented Desktop Graphical User Interface Automation
Main entry point

Based on the paper: "ASSISTGUI: Task-Oriented Desktop Graphical User Interface Automation"
by Gao et al., 2023
"""

import argparse
import logging
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent import AssistGUIAgent
from src.config import config


def setup_logging(log_level: str = "INFO", log_file: str = None):
    """Setup logging configuration"""
    level = getattr(logging, log_level.upper(), logging.INFO)

    handlers = [logging.StreamHandler(sys.stdout)]

    if log_file:
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def main():
    """Main entry point"""

    parser = argparse.ArgumentParser(
        description="ASSISTGUI - Task-Oriented Desktop GUI Automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with just a query
  python main.py --query "Create a new text document and type 'Hello World'"

  # Run with a query and instructional video
  python main.py --query "Add blur effect to video" --video ./demo_video.mp4

  # Run with custom model
  python main.py --query "Open calculator and compute 5 + 3" --model "anthropic/claude-3.5-sonnet"

Environment Variables:
  OPENROUTER_API_KEY - Your OpenRouter API key (required)
  OPENROUTER_MODEL   - Model to use (default: x-ai/grok-beta)
        """
    )

    parser.add_argument(
        "--query",
        "-q",
        required=True,
        help="User query describing the task to perform"
    )

    parser.add_argument(
        "--video",
        "-v",
        help="Path to instructional video (optional)"
    )

    parser.add_argument(
        "--api-key",
        help="OpenRouter API key (can also be set via OPENROUTER_API_KEY env var)"
    )

    parser.add_argument(
        "--model",
        help="Model to use (default: from config or env)"
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=100,
        help="Maximum number of iterations (default: 100)"
    )

    parser.add_argument(
        "--max-retries",
        type=int,
        default=3,
        help="Maximum retries per subtask (default: 3)"
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level (default: INFO)"
    )

    parser.add_argument(
        "--log-file",
        help="Log file path (optional)"
    )

    parser.add_argument(
        "--no-ocr",
        action="store_true",
        help="Disable OCR for text extraction"
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.log_level, args.log_file)

    logger = logging.getLogger(__name__)

    # Check API key
    api_key = args.api_key or os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        logger.error("OPENROUTER_API_KEY not set. Please set it via --api-key or environment variable.")
        sys.exit(1)

    # Update config if needed
    if args.no_ocr:
        config.use_ocr = False

    # Display configuration
    logger.info("=" * 60)
    logger.info("ASSISTGUI - Desktop GUI Automation Agent")
    logger.info("=" * 60)
    logger.info(f"User Query: {args.query}")
    if args.video:
        logger.info(f"Video: {args.video}")
    logger.info(f"Model: {args.model or config.openrouter_model}")
    logger.info(f"Max Iterations: {args.max_iterations}")
    logger.info(f"Max Retries: {args.max_retries}")
    logger.info(f"OCR Enabled: {config.use_ocr}")
    logger.info("=" * 60)

    try:
        # Initialize agent
        agent = AssistGUIAgent(
            api_key=api_key,
            model=args.model,
            max_iterations=args.max_iterations,
            max_retries_per_subtask=args.max_retries
        )

        # Run agent
        results = agent.run(
            user_query=args.query,
            video_path=args.video
        )

        # Display results
        logger.info("\n" + agent.get_execution_summary())

        # Exit with appropriate code
        if results["success"]:
            logger.info("Task completed successfully!")
            sys.exit(0)
        else:
            logger.warning("Task did not complete successfully")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\nExecution interrupted by user")
        sys.exit(130)

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
