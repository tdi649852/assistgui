"""
GUI Parser module - Parses screenshot into structured text
Based on the ASSISTGUI paper's GUI Parser component
"""

import logging
from typing import Dict, Any, List, Optional
from PIL import Image

from .screen_capture import ScreenCapture

logger = logging.getLogger(__name__)


class GUIElement:
    """Represents a GUI element with its properties"""

    def __init__(self, element_type: str, text: str, bbox: tuple, **kwargs):
        self.element_type = element_type  # text, button, icon, panel, etc.
        self.text = text
        self.bbox = bbox  # (left, top, width, height)
        self.center = self._calculate_center()
        self.properties = kwargs

    def _calculate_center(self) -> tuple:
        """Calculate center coordinates of element"""
        left, top, width, height = self.bbox
        return (left + width // 2, top + height // 2)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "type": self.element_type,
            "text": self.text,
            "bbox": self.bbox,
            "center": self.center,
            **self.properties
        }


class GUIParser:
    """
    GUI Parser that converts screenshots into structured text representation

    Based on the ASSISTGUI paper, the GUI Parser:
    1. Uses window metadata for panel segmentation
    2. Uses OCR to extract text
    3. Uses vision models for icon/object detection
    4. Organizes information panel by panel
    """

    def __init__(
        self,
        use_ocr: bool = True,
        use_icon_detection: bool = False,
        use_object_detection: bool = False
    ):
        self.use_ocr = use_ocr
        self.use_icon_detection = use_icon_detection
        self.use_object_detection = use_object_detection
        self.screen_capture = ScreenCapture()

    def parse_gui(
        self,
        screenshot: Optional[Image.Image] = None,
        window_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Parse GUI from screenshot and metadata

        Args:
            screenshot: PIL Image of screenshot (if None, will capture)
            window_metadata: Window metadata (if None, will extract)

        Returns:
            Structured GUI representation
        """
        # Capture screenshot if not provided
        if screenshot is None:
            screenshot, _ = self.screen_capture.capture_screenshot(save=False)

        # Get window metadata if not provided
        if window_metadata is None:
            window_metadata = self.screen_capture.get_window_metadata()

        # Parse GUI elements
        gui_data = {
            "metadata": window_metadata,
            "panels": [],
            "elements": [],
            "text_content": ""
        }

        # Extract text using OCR
        if self.use_ocr:
            ocr_results = self.screen_capture.extract_ocr_text(screenshot)
            gui_data["ocr_results"] = ocr_results

            # Convert OCR results to GUI elements
            for ocr_elem in ocr_results.get("elements", []):
                element = GUIElement(
                    element_type="text",
                    text=ocr_elem["text"],
                    bbox=(ocr_elem["left"], ocr_elem["top"],
                          ocr_elem["width"], ocr_elem["height"]),
                    confidence=ocr_elem["confidence"]
                )
                gui_data["elements"].append(element)

            gui_data["text_content"] = ocr_results.get("text", "")

        # Organize elements by panels (windows)
        if window_metadata and "windows" in window_metadata:
            for window in window_metadata["windows"]:
                panel = {
                    "name": window.get("title", "Unknown"),
                    "rectangle": [
                        window.get("left", 0),
                        window.get("top", 0),
                        window.get("width", 0),
                        window.get("height", 0)
                    ],
                    "elements": self._get_elements_in_panel(
                        gui_data["elements"],
                        window
                    )
                }
                gui_data["panels"].append(panel)

        # TODO: Add icon detection (requires additional models)
        if self.use_icon_detection:
            logger.warning("Icon detection not yet implemented")

        # TODO: Add object detection (requires additional models)
        if self.use_object_detection:
            logger.warning("Object detection not yet implemented")

        return gui_data

    def _get_elements_in_panel(
        self,
        elements: List[GUIElement],
        panel: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Get elements within a panel's boundaries"""
        panel_left = panel.get("left", 0)
        panel_top = panel.get("top", 0)
        panel_width = panel.get("width", 0)
        panel_height = panel.get("height", 0)
        panel_right = panel_left + panel_width
        panel_bottom = panel_top + panel_height

        panel_elements = []

        for elem in elements:
            cx, cy = elem.center
            if (panel_left <= cx <= panel_right and
                panel_top <= cy <= panel_bottom):
                panel_elements.append(elem.to_dict())

        return panel_elements

    def format_gui_as_text(self, gui_data: Dict[str, Any]) -> str:
        """
        Format parsed GUI data as readable text

        Args:
            gui_data: Parsed GUI data

        Returns:
            Formatted text representation
        """
        lines = []

        # Add metadata
        if gui_data.get("metadata"):
            metadata = gui_data["metadata"]
            lines.append(f"Platform: {metadata.get('platform', 'Unknown')}")

            if metadata.get("active_window"):
                active = metadata["active_window"]
                lines.append(f"Active Window: {active.get('title', 'Unknown')}")
                lines.append("")

        # Add panels and their elements
        if gui_data.get("panels"):
            lines.append("GUI Structure:")
            lines.append("=" * 50)

            for panel in gui_data["panels"]:
                name = panel.get("name", "Unknown Panel")
                rect = panel.get("rectangle", [0, 0, 0, 0])
                lines.append(f"\nPanel: {name}")
                lines.append(f"Rectangle: {rect}")

                elements = panel.get("elements", [])
                if elements:
                    lines.append("Elements:")
                    for elem in elements:
                        text = elem.get("text", "")
                        center = elem.get("center", [0, 0])
                        elem_type = elem.get("type", "unknown")
                        lines.append(f"  - {elem_type}: \"{text}\" at {center}")
        else:
            # Fallback: just list all text elements
            lines.append("Text Content:")
            lines.append("=" * 50)
            lines.append(gui_data.get("text_content", "No text detected"))

        return "\n".join(lines)
