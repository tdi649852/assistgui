"""
Main ASSISTGUI Agent - Orchestrates all components
"""

import logging
import time
from typing import Optional, Dict, Any
from pathlib import Path

from .config import config
from .llm_client import LLMClient
from .planner import Planner, Plan
from .gui_parser import GUIParser
from .actor import Actor
from .critic import Critic, CriticFeedback
from .action_executor import ActionExecutor
from .screen_capture import ScreenCapture
from .video_processor import VideoProcessor

logger = logging.getLogger(__name__)


class AssistGUIAgent:
    """
    Main ASSISTGUI Agent

    Orchestrates the Actor-Critic Embodied Agent framework:
    1. Planner: Creates hierarchical plan from query and video
    2. GUI Parser: Observes and parses GUI state
    3. Critic: Assesses action success
    4. Actor: Generates actions based on plan and feedback
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_iterations: int = 100,
        max_retries_per_subtask: int = 3
    ):
        # Initialize LLM client
        self.llm = LLMClient(api_key=api_key, model=model)

        # Initialize components
        self.planner = Planner(llm_client=self.llm)
        self.gui_parser = GUIParser(
            use_ocr=config.use_ocr,
            use_icon_detection=config.use_icon_detection,
            use_object_detection=config.use_object_detection
        )
        self.actor = Actor(llm_client=self.llm)
        self.critic = Critic(llm_client=self.llm)
        self.action_executor = ActionExecutor(
            action_delay=config.action_delay,
            mouse_duration=config.mouse_duration
        )
        self.screen_capture = ScreenCapture(screenshot_dir=config.screenshot_dir)
        self.video_processor = VideoProcessor()

        # Configuration
        self.max_iterations = max_iterations
        self.max_retries_per_subtask = max_retries_per_subtask

        # State
        self.current_plan: Optional[Plan] = None
        self.iteration_count = 0
        self.execution_log = []

    def run(
        self,
        user_query: str,
        video_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a task based on user query

        Args:
            user_query: User's task description
            video_path: Optional path to instructional video

        Returns:
            Execution results
        """
        logger.info(f"Starting ASSISTGUI Agent")
        logger.info(f"User Query: {user_query}")

        start_time = time.time()

        try:
            # Stage 1: Planning
            logger.info("=" * 60)
            logger.info("STAGE 1: PLANNING")
            logger.info("=" * 60)

            video_subtitles = None
            if video_path:
                logger.info(f"Processing video: {video_path}")
                video_subtitles = self.video_processor.extract_subtitles(video_path)
                if video_subtitles:
                    logger.info(f"Extracted subtitles ({len(video_subtitles)} chars)")
                else:
                    logger.warning("No subtitles extracted from video")

            logger.info("Creating plan...")
            self.current_plan = self.planner.create_plan(user_query, video_subtitles)
            logger.info(f"Plan created with {len(self.current_plan.milestones)} milestones")

            # Stage 2: Iterative Execution
            logger.info("=" * 60)
            logger.info("STAGE 2: EXECUTION")
            logger.info("=" * 60)

            self.iteration_count = 0
            retries = 0

            while not self.current_plan.is_complete() and self.iteration_count < self.max_iterations:
                self.iteration_count += 1

                # Get current milestone and subtask
                milestone = self.current_plan.get_current_milestone()
                subtask = self.current_plan.get_current_subtask()

                if not milestone or not subtask:
                    logger.warning("No current milestone/subtask, stopping")
                    break

                logger.info(f"\n--- Iteration {self.iteration_count} ---")
                logger.info(f"Milestone: {milestone.description}")
                logger.info(f"Subtask: {subtask.description}")

                # Observe GUI (before action)
                logger.info("Observing GUI state...")
                gui_before = self._observe_gui()

                # Generate action
                logger.info("Generating action...")
                previous_action = None
                critic_feedback = None

                if retries > 0 and self.execution_log:
                    # Get previous attempt for retry
                    previous_log = self.execution_log[-1]
                    previous_action = previous_log.get("action_code")
                    critic_feedback = previous_log.get("critic_feedback")

                action_code = self.actor.generate_action(
                    subtask_description=subtask.description,
                    milestone_description=milestone.description,
                    gui_state=gui_before,
                    previous_action=previous_action,
                    critic_feedback=critic_feedback
                )

                # Execute action
                logger.info("Executing action...")
                logger.info(f"Action code:\n{action_code}")

                execution_result = self.action_executor.execute_action_code(action_code)

                if not execution_result["success"]:
                    logger.error(f"Action execution failed: {execution_result['error']}")
                    retries += 1

                    if retries >= self.max_retries_per_subtask:
                        logger.error(f"Max retries reached for subtask, skipping")
                        self.current_plan.advance_to_next_subtask()
                        retries = 0

                    continue

                # Wait a bit for UI to update
                time.sleep(0.5)

                # Observe GUI (after action)
                gui_after = self._observe_gui()

                # Assess action
                logger.info("Assessing action with Critic...")
                feedback = self.critic.assess_action(
                    subtask_description=subtask.description,
                    action_code=action_code,
                    gui_before=gui_before,
                    gui_after=gui_after
                )

                logger.info(f"Critic: success={feedback.success}, finished={feedback.finished}")
                logger.info(f"Reason: {feedback.reason}")

                # Log iteration
                self.execution_log.append({
                    "iteration": self.iteration_count,
                    "milestone": milestone.description,
                    "subtask": subtask.description,
                    "action_code": action_code,
                    "execution_result": execution_result,
                    "critic_feedback": feedback
                })

                # Decide next step
                decision = self.actor.decide_next_step(feedback, subtask.description)
                logger.info(f"Decision: {decision['action']} - {decision['reason']}")

                if decision["action"] == "next" or (decision["action"] == "continue" and feedback.finished):
                    # Move to next subtask
                    advanced = self.current_plan.advance_to_next_subtask()
                    retries = 0

                    if not advanced:
                        logger.info("Plan completed!")
                        break

                elif decision["action"] == "retry":
                    retries += 1
                    if retries >= self.max_retries_per_subtask:
                        logger.warning(f"Max retries reached, moving to next subtask")
                        self.current_plan.advance_to_next_subtask()
                        retries = 0

            # Execution complete
            end_time = time.time()
            duration = end_time - start_time

            results = {
                "success": self.current_plan.is_complete(),
                "iterations": self.iteration_count,
                "duration": duration,
                "plan": self.current_plan.to_dict() if self.current_plan else None,
                "execution_log": self.execution_log
            }

            logger.info("=" * 60)
            logger.info("EXECUTION COMPLETE")
            logger.info(f"Success: {results['success']}")
            logger.info(f"Iterations: {results['iterations']}")
            logger.info(f"Duration: {duration:.2f} seconds")
            logger.info("=" * 60)

            return results

        except Exception as e:
            logger.error(f"Agent execution failed: {e}", exc_info=True)
            raise

    def _observe_gui(self) -> str:
        """
        Observe and parse current GUI state

        Returns:
            Formatted GUI state as text
        """
        gui_data = self.gui_parser.parse_gui()
        gui_text = self.gui_parser.format_gui_as_text(gui_data)
        return gui_text

    def get_execution_summary(self) -> str:
        """
        Get a human-readable summary of execution

        Returns:
            Formatted summary string
        """
        if not self.execution_log:
            return "No execution log available"

        lines = ["EXECUTION SUMMARY", "=" * 60, ""]

        for entry in self.execution_log:
            lines.append(f"Iteration {entry['iteration']}:")
            lines.append(f"  Milestone: {entry['milestone']}")
            lines.append(f"  Subtask: {entry['subtask']}")
            lines.append(f"  Action executed: {entry['execution_result']['success']}")

            feedback = entry['critic_feedback']
            lines.append(f"  Critic: success={feedback.success}, finished={feedback.finished}")
            lines.append(f"  Reason: {feedback.reason}")
            lines.append("")

        return "\n".join(lines)
