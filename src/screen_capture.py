"""
Screen capture and metadata extraction module
"""

import os
import logging
import time
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
from PIL import Image
import io

logger = logging.getLogger(__name__)


class ScreenCapture:
    """Handles screen capturing and metadata extraction"""

    def __init__(self, screenshot_dir: str = "./screenshots"):
        self.screenshot_dir = screenshot_dir
        os.makedirs(self.screenshot_dir, exist_ok=True)

    def capture_screenshot(self, save: bool = True) -> Tuple[Image.Image, str]:
        """
        Capture the current screen

        Args:
            save: Whether to save the screenshot to disk

        Returns:
            Tuple of (PIL Image, filepath)
        """
        try:
            import pyautogui

            # Capture screenshot
            screenshot = pyautogui.screenshot()

            filepath = ""
            if save:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                filepath = os.path.join(self.screenshot_dir, f"screenshot_{timestamp}.png")
                screenshot.save(filepath)
                logger.debug(f"Screenshot saved to {filepath}")

            return screenshot, filepath

        except Exception as e:
            logger.error(f"Failed to capture screenshot: {e}")
            raise

    def get_screen_size(self) -> Tuple[int, int]:
        """Get the screen size"""
        try:
            import pyautogui
            return pyautogui.size()
        except Exception as e:
            logger.error(f"Failed to get screen size: {e}")
            return (1920, 1080)  # Default fallback

    def get_window_metadata(self) -> Dict[str, Any]:
        """
        Get metadata about active windows (platform-specific)

        Returns:
            Dictionary containing window metadata
        """
        metadata = {
            "platform": "unknown",
            "windows": [],
            "active_window": None
        }

        try:
            import platform
            system = platform.system()
            metadata["platform"] = system

            if system == "Windows":
                metadata = self._get_windows_metadata()
            elif system == "Darwin":  # macOS
                metadata = self._get_macos_metadata()
            elif system == "Linux":
                metadata = self._get_linux_metadata()

        except Exception as e:
            logger.warning(f"Failed to get window metadata: {e}")

        return metadata

    def _get_windows_metadata(self) -> Dict[str, Any]:
        """Get window metadata on Windows"""
        metadata = {"platform": "Windows", "windows": [], "active_window": None}

        try:
            import pygetwindow as gw

            all_windows = gw.getAllWindows()
            active = gw.getActiveWindow()

            if active:
                metadata["active_window"] = {
                    "title": active.title,
                    "left": active.left,
                    "top": active.top,
                    "width": active.width,
                    "height": active.height
                }

            for window in all_windows:
                if window.title:  # Only include windows with titles
                    metadata["windows"].append({
                        "title": window.title,
                        "left": window.left,
                        "top": window.top,
                        "width": window.width,
                        "height": window.height,
                        "is_minimized": window.isMinimized,
                        "is_maximized": window.isMaximized,
                        "is_active": window.isActive
                    })

        except ImportError:
            logger.warning("pygetwindow not available, window metadata will be limited")
        except Exception as e:
            logger.error(f"Error getting Windows metadata: {e}")

        return metadata

    def _get_macos_metadata(self) -> Dict[str, Any]:
        """Get window metadata on macOS"""
        metadata = {"platform": "macOS", "windows": [], "active_window": None}
        # TODO: Implement macOS-specific window detection using pyobjc
        logger.warning("macOS window metadata not fully implemented")
        return metadata

    def _get_linux_metadata(self) -> Dict[str, Any]:
        """Get window metadata on Linux"""
        metadata = {"platform": "Linux", "windows": [], "active_window": None}
        # TODO: Implement Linux-specific window detection using Xlib or similar
        logger.warning("Linux window metadata not fully implemented")
        return metadata

    def extract_ocr_text(self, image: Image.Image) -> Dict[str, Any]:
        """
        Extract text from image using OCR

        Args:
            image: PIL Image to extract text from

        Returns:
            Dictionary containing text and bounding boxes
        """
        ocr_results = {
            "text": "",
            "elements": []
        }

        try:
            import pytesseract

            # Get OCR data with bounding boxes
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 30:  # Confidence threshold
                    text = data['text'][i].strip()
                    if text:
                        ocr_results["elements"].append({
                            "text": text,
                            "left": data['left'][i],
                            "top": data['top'][i],
                            "width": data['width'][i],
                            "height": data['height'][i],
                            "confidence": data['conf'][i]
                        })
                        ocr_results["text"] += text + " "

            ocr_results["text"] = ocr_results["text"].strip()

        except ImportError:
            logger.warning("pytesseract not available, OCR disabled")
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")

        return ocr_results
