"""
Actor module - Generates actions to accomplish subtasks
Based on the ASSISTGUI paper's Actor component
"""

import logging
from typing import Dict, Any, Optional

from .llm_client import LLMClient
from .critic import CriticFeedback

logger = logging.getLogger(__name__)


class Actor:
    """
    Actor module that generates actions to accomplish subtasks

    Based on the ASSISTGUI paper, the Actor:
    1. Receives current subtask and milestone
    2. Analyzes GUI state
    3. Considers previous action and Critic feedback
    4. Generates PyAutoGUI code to accomplish the subtask
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm = llm_client or LLMClient()

    def generate_action(
        self,
        subtask_description: str,
        milestone_description: str,
        gui_state: str,
        previous_action: Optional[str] = None,
        critic_feedback: Optional[CriticFeedback] = None
    ) -> str:
        """
        Generate action code to accomplish the subtask

        Args:
            subtask_description: Description of the current subtask
            milestone_description: Description of the parent milestone
            gui_state: Current GUI state as text
            previous_action: Previously attempted action (if any)
            critic_feedback: Feedback from Critic about previous action

        Returns:
            Python code string using PyAutoGUI
        """

        # Build the prompt
        prompt_parts = [
            "Generate Python code using PyAutoGUI to control the computer's mouse and keyboard to complete the given task.",
            "",
            f"Milestone: {milestone_description}",
            f"Current Task (Subtask): {subtask_description}",
            "",
            "Current GUI State:",
            gui_state[:2000],  # Limit GUI state to avoid token limits
            ""
        ]

        # Include previous action and feedback if available
        if previous_action and critic_feedback:
            prompt_parts.extend([
                "Previous Action Attempted:",
                previous_action,
                "",
                f"Critic Feedback: {critic_feedback.reason}",
                f"Action Success: {critic_feedback.success}",
                "",
                "Please adjust your approach based on the feedback above.",
                ""
            ])

        prompt_parts.extend([
            "Instructions:",
            "1. Generate Python code using the PyAutoGUI library",
            "2. Available functions: moveTo(x,y), click(x,y), doubleClick(x,y), rightClick(x,y),",
            "   write('text'), press('key'), hotkey('ctrl', 'c'), scroll(amount), dragTo(x,y,duration=1)",
            "3. Use coordinates from the GUI State above to locate elements",
            "4. Include comments explaining each step",
            "5. Generate ONLY executable Python code, no markdown formatting",
            "6. Be precise with coordinates based on element positions in GUI State",
            "",
            "Example format:",
            "# Click on the File menu",
            "click(50, 30)",
            "# Select Open option",
            "click(50, 60)",
            "",
            "Now generate the action code:"
        ])

        prompt = "\n".join(prompt_parts)

        system_prompt = """You are an expert at GUI automation. Generate precise, executable Python code using PyAutoGUI.
Only output Python code, no explanations or markdown formatting.
Use the exact coordinates from the GUI state provided."""

        try:
            response = self.llm.generate(
                prompt,
                system_prompt=system_prompt,
                temperature=0.5  # Moderate temperature for balanced creativity/consistency
            )

            # Clean the response (remove markdown code blocks if present)
            action_code = self._clean_code_response(response)

            logger.info(f"Generated action code ({len(action_code)} chars)")
            logger.debug(f"Action code:\n{action_code}")

            return action_code

        except Exception as e:
            logger.error(f"Failed to generate action: {e}")
            raise

    def _clean_code_response(self, response: str) -> str:
        """
        Clean LLM response to extract just the code

        Args:
            response: Raw response from LLM

        Returns:
            Cleaned Python code
        """
        # Remove markdown code blocks
        if "```python" in response:
            start = response.find("```python") + 9
            end = response.find("```", start)
            if end != -1:
                response = response[start:end]
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            if end != -1:
                response = response[start:end]

        # Remove any leading/trailing whitespace
        response = response.strip()

        return response

    def decide_next_step(
        self,
        critic_feedback: CriticFeedback,
        current_subtask: str
    ) -> Dict[str, Any]:
        """
        Decide what to do next based on Critic feedback

        Args:
            critic_feedback: Feedback from the Critic
            current_subtask: Current subtask description

        Returns:
            Dictionary with decision: 'continue', 'retry', or 'next'
        """
        decision = {
            "action": "continue",  # continue, retry, next
            "reason": ""
        }

        if critic_feedback.finished:
            # Subtask is complete, move to next
            decision["action"] = "next"
            decision["reason"] = "Subtask completed successfully"

        elif not critic_feedback.success:
            # Action failed, retry with adjustments
            decision["action"] = "retry"
            decision["reason"] = f"Previous action failed: {critic_feedback.reason}"

        else:
            # Action succeeded but subtask not finished, continue
            decision["action"] = "continue"
            decision["reason"] = "Action successful, continue with subtask"

        return decision
