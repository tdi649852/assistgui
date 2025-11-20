#!/usr/bin/env python3
"""
Simple demo of ASSISTGUI
Demonstrates basic usage without video
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent import AssistGUIAgent
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    # Check API key
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable not set")
        print("Please set it with: export OPENROUTER_API_KEY='your-key'")
        sys.exit(1)

    print("=" * 60)
    print("ASSISTGUI Simple Demo")
    print("=" * 60)
    print()

    # Example tasks (choose one or modify)
    example_tasks = [
        "Move the mouse to the center of the screen",
        "Open calculator (if available)",
        "Type the text 'Hello from ASSISTGUI' (in whatever is focused)",
    ]

    print("Example tasks:")
    for i, task in enumerate(example_tasks, 1):
        print(f"  {i}. {task}")
    print()

    # Use a simple, safe task by default
    task = example_tasks[0]
    print(f"Running task: {task}")
    print()

    try:
        # Initialize agent
        agent = AssistGUIAgent(
            api_key=api_key,
            model=os.getenv("OPENROUTER_MODEL", "x-ai/grok-beta"),
            max_iterations=10,  # Limited for demo
            max_retries_per_subtask=2
        )

        # Run the task
        print("Starting execution...")
        results = agent.run(
            user_query=task,
            video_path=None
        )

        # Display results
        print()
        print("=" * 60)
        print("RESULTS")
        print("=" * 60)
        print(f"Success: {results['success']}")
        print(f"Iterations: {results['iterations']}")
        print(f"Duration: {results['duration']:.2f} seconds")
        print()

        # Display execution summary
        print(agent.get_execution_summary())

    except KeyboardInterrupt:
        print("\nDemo interrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
