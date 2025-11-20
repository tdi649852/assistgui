"""
Planner module - Hierarchical task decomposition
Based on the ASSISTGUI paper's Planner component
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

from .llm_client import LLMClient

logger = logging.getLogger(__name__)


@dataclass
class Subtask:
    """Represents a subtask"""
    description: str
    status: str = "pending"  # pending, in_progress, completed, failed
    index: int = 0


@dataclass
class Milestone:
    """Represents a milestone with subtasks"""
    description: str
    subtasks: List[Subtask]
    status: str = "pending"  # pending, in_progress, completed, failed
    index: int = 0


class Plan:
    """Hierarchical plan with milestones and subtasks"""

    def __init__(self, milestones: List[Milestone]):
        self.milestones = milestones
        self.current_milestone_idx = 0
        self.current_subtask_idx = 0

    def get_current_subtask(self) -> Optional[Subtask]:
        """Get the current subtask"""
        if self.current_milestone_idx < len(self.milestones):
            milestone = self.milestones[self.current_milestone_idx]
            if self.current_subtask_idx < len(milestone.subtasks):
                return milestone.subtasks[self.current_subtask_idx]
        return None

    def get_current_milestone(self) -> Optional[Milestone]:
        """Get the current milestone"""
        if self.current_milestone_idx < len(self.milestones):
            return self.milestones[self.current_milestone_idx]
        return None

    def advance_to_next_subtask(self) -> bool:
        """
        Advance to next subtask

        Returns:
            True if advanced, False if plan is complete
        """
        current_milestone = self.get_current_milestone()
        if not current_milestone:
            return False

        # Mark current subtask as completed
        if self.current_subtask_idx < len(current_milestone.subtasks):
            current_milestone.subtasks[self.current_subtask_idx].status = "completed"

        self.current_subtask_idx += 1

        # Check if we need to move to next milestone
        if self.current_subtask_idx >= len(current_milestone.subtasks):
            current_milestone.status = "completed"
            self.current_milestone_idx += 1
            self.current_subtask_idx = 0

            # Check if plan is complete
            if self.current_milestone_idx >= len(self.milestones):
                return False

            # Mark new milestone as in_progress
            new_milestone = self.get_current_milestone()
            if new_milestone:
                new_milestone.status = "in_progress"

        # Mark new subtask as in_progress
        new_subtask = self.get_current_subtask()
        if new_subtask:
            new_subtask.status = "in_progress"

        return True

    def is_complete(self) -> bool:
        """Check if plan is complete"""
        return self.current_milestone_idx >= len(self.milestones)

    def to_dict(self) -> Dict[str, Any]:
        """Convert plan to dictionary"""
        return {
            "milestones": [asdict(m) for m in self.milestones],
            "current_milestone_idx": self.current_milestone_idx,
            "current_subtask_idx": self.current_subtask_idx
        }


class Planner:
    """
    Planner module that decomposes tasks into hierarchical plans

    Based on the ASSISTGUI paper, the Planner:
    1. Extracts steps from instructional video subtitles
    2. Modifies steps based on user query
    3. Creates a hierarchical plan with milestones and subtasks
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm = llm_client or LLMClient()

    def create_plan(
        self,
        user_query: str,
        video_subtitles: Optional[str] = None
    ) -> Plan:
        """
        Create a hierarchical plan from user query and optional video subtitles

        Args:
            user_query: The user's task description
            video_subtitles: Optional instructional video subtitles

        Returns:
            Hierarchical Plan object
        """
        if video_subtitles:
            return self._create_plan_from_video(user_query, video_subtitles)
        else:
            return self._create_plan_from_query(user_query)

    def _create_plan_from_video(self, user_query: str, video_subtitles: str) -> Plan:
        """Create plan from video subtitles and user query"""

        # Step 1: Extract hierarchical steps from video subtitles
        raw_plan_prompt = f"""
Translate the following video subtitle into a structured hierarchical plan.
The plan should have Milestones (major steps) and Subtasks (detailed actions for each milestone).

Video Subtitle:
{video_subtitles}

Generate a JSON response in this format:
{{
    "milestones": [
        {{
            "description": "Milestone 1 description",
            "subtasks": [
                {{"description": "Subtask 1 for milestone 1"}},
                {{"description": "Subtask 2 for milestone 1"}}
            ]
        }},
        {{
            "description": "Milestone 2 description",
            "subtasks": [
                {{"description": "Subtask 1 for milestone 2"}}
            ]
        }}
    ]
}}
"""

        raw_plan_data = self.llm.generate_json(
            raw_plan_prompt,
            system_prompt="You are a task planning assistant. Extract structured steps from video instructions."
        )

        # Step 2: Refine plan based on user query
        refine_prompt = f"""
Refine the following plan to match the user's specific query.
Modify the subtasks to incorporate user-specific requirements while maintaining the overall structure.

Original Plan:
{raw_plan_data}

User Query:
{user_query}

Generate a refined JSON plan in the same format, adjusting descriptions and subtasks to match the user's query.
"""

        refined_plan_data = self.llm.generate_json(
            refine_prompt,
            system_prompt="You are a task planning assistant. Refine plans based on user requirements."
        )

        return self._parse_plan_json(refined_plan_data)

    def _create_plan_from_query(self, user_query: str) -> Plan:
        """Create plan from user query only (no video)"""

        prompt = f"""
Create a detailed hierarchical plan to accomplish the following task:

Task: {user_query}

Generate a JSON response with milestones and subtasks in this format:
{{
    "milestones": [
        {{
            "description": "Milestone description",
            "subtasks": [
                {{"description": "Detailed subtask description"}},
                {{"description": "Another subtask"}}
            ]
        }}
    ]
}}

Make the plan detailed and actionable, breaking down the task into clear steps.
"""

        plan_data = self.llm.generate_json(
            prompt,
            system_prompt="You are an expert task planning assistant for GUI automation. Create detailed, executable plans."
        )

        return self._parse_plan_json(plan_data)

    def _parse_plan_json(self, plan_data: Dict[str, Any]) -> Plan:
        """Parse JSON plan data into Plan object"""

        milestones = []

        for i, milestone_data in enumerate(plan_data.get("milestones", [])):
            subtasks = []

            for j, subtask_data in enumerate(milestone_data.get("subtasks", [])):
                subtask = Subtask(
                    description=subtask_data.get("description", ""),
                    status="pending",
                    index=j
                )
                subtasks.append(subtask)

            milestone = Milestone(
                description=milestone_data.get("description", ""),
                subtasks=subtasks,
                status="pending",
                index=i
            )
            milestones.append(milestone)

        # Mark first milestone and first subtask as in_progress
        if milestones:
            milestones[0].status = "in_progress"
            if milestones[0].subtasks:
                milestones[0].subtasks[0].status = "in_progress"

        plan = Plan(milestones)

        logger.info(f"Created plan with {len(milestones)} milestones")
        for milestone in milestones:
            logger.info(f"  - {milestone.description} ({len(milestone.subtasks)} subtasks)")

        return plan
