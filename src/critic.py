"""
Critic module - Assesses action success
Based on the ASSISTGUI paper's Critic component
"""

import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass

from .llm_client import LLMClient

logger = logging.getLogger(__name__)


@dataclass
class CriticFeedback:
    """Feedback from the Critic"""
    success: bool  # Was the action executed correctly?
    finished: bool  # Is the current subtask completed?
    reason: str  # Explanation of the assessment


class Critic:
    """
    Critic module that assesses action success

    Based on the ASSISTGUI paper, the Critic:
    1. Compares GUI state before and after action
    2. Determines if action was executed correctly
    3. Determines if current subtask is completed
    4. Provides explanations for failures
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm = llm_client or LLMClient()

    def assess_action(
        self,
        subtask_description: str,
        action_code: str,
        gui_before: str,
        gui_after: str,
        gui_diff: Optional[str] = None
    ) -> CriticFeedback:
        """
        Assess if an action successfully accomplished the subtask

        Args:
            subtask_description: Description of the current subtask
            action_code: The action code that was executed
            gui_before: GUI state before action
            gui_after: GUI state after action
            gui_diff: Optional pre-computed difference

        Returns:
            CriticFeedback with assessment results
        """

        # Calculate difference if not provided
        if gui_diff is None:
            gui_diff = self._calculate_gui_diff(gui_before, gui_after)

        prompt = f"""
Assess if the user's actions achieved the intended results by comparing the GUI before and after the action.

Main Goal (Subtask): {subtask_description}

Action Executed:
{action_code}

GUI State Before Action:
{gui_before[:1000]}  # Truncate to avoid token limits

GUI State After Action:
{gui_after[:1000]}

GUI Differences:
{gui_diff[:500]}

Analyze whether:
1. The action was executed correctly (Success)
2. The subtask goal has been achieved (Finished)
3. If there were any issues, explain what went wrong (Reason)

Respond with JSON in this format:
{{
    "success": true/false,
    "finished": true/false,
    "reason": "Explanation of what happened and any issues"
}}

Guidelines:
- "success" should be true if the action executed without errors and had the expected effect on the GUI
- "finished" should be true if the subtask goal has been completely achieved
- "reason" should explain the assessment, especially if success is false
"""

        try:
            response = self.llm.generate_json(
                prompt,
                system_prompt="You are an expert at assessing GUI automation actions. Analyze carefully and provide accurate assessments.",
                temperature=0.3  # Lower temperature for more consistent assessments
            )

            feedback = CriticFeedback(
                success=response.get("success", False),
                finished=response.get("finished", False),
                reason=response.get("reason", "No reason provided")
            )

            logger.info(f"Critic assessment: success={feedback.success}, finished={feedback.finished}")
            logger.info(f"Reason: {feedback.reason}")

            return feedback

        except Exception as e:
            logger.error(f"Critic assessment failed: {e}")
            # Return a conservative assessment on error
            return CriticFeedback(
                success=False,
                finished=False,
                reason=f"Critic assessment failed: {str(e)}"
            )

    def _calculate_gui_diff(self, gui_before: str, gui_after: str) -> str:
        """
        Calculate textual difference between GUI states

        Args:
            gui_before: GUI state before action
            gui_after: GUI state after action

        Returns:
            String describing the differences
        """
        # Simple line-based diff
        before_lines = set(gui_before.split('\n'))
        after_lines = set(gui_after.split('\n'))

        added = after_lines - before_lines
        removed = before_lines - after_lines

        diff_parts = []

        if removed:
            diff_parts.append("Removed:")
            for line in list(removed)[:5]:  # Limit to 5 items
                diff_parts.append(f"  - {line}")

        if added:
            diff_parts.append("Added:")
            for line in list(added)[:5]:  # Limit to 5 items
                diff_parts.append(f"  + {line}")

        if not added and not removed:
            diff_parts.append("No changes detected in GUI")

        return "\n".join(diff_parts)

    def simple_success_check(self, gui_before: str, gui_after: str) -> bool:
        """
        Simple heuristic check for action success without LLM

        Args:
            gui_before: GUI state before action
            gui_after: GUI state after action

        Returns:
            True if there were changes (likely success), False otherwise
        """
        return gui_before != gui_after
