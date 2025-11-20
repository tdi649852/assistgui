"""
Configuration module for ASSISTGUI
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class AssistGUIConfig:
    """Configuration for ASSISTGUI system"""

    # OpenRouter API Configuration
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_model: str = os.getenv("OPENROUTER_MODEL", "x-ai/grok-beta")
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    # Screen capture settings
    screenshot_dir: str = "./screenshots"
    screenshot_quality: int = 85

    # Action execution settings
    action_delay: float = 0.5  # Delay between actions in seconds
    mouse_duration: float = 0.3  # Duration for mouse movements

    # GUI Parser settings
    use_ocr: bool = True
    use_icon_detection: bool = True
    use_object_detection: bool = False  # Requires additional models

    # Planner settings
    max_milestones: int = 10
    max_subtasks_per_milestone: int = 10

    # Critic settings
    max_retries: int = 3

    # Video processing settings
    extract_subtitles: bool = True
    video_frame_rate: int = 1  # Extract 1 frame per second

    # Logging
    log_level: str = "INFO"
    log_file: Optional[str] = "./assistgui.log"

    def __post_init__(self):
        """Validate configuration"""
        if not self.openrouter_api_key:
            raise ValueError("OPENROUTER_API_KEY must be set")

        # Create screenshot directory if it doesn't exist
        os.makedirs(self.screenshot_dir, exist_ok=True)


# Global config instance
config = AssistGUIConfig()
