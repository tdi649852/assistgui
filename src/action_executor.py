"""
Action executor module - executes PyAutoGUI actions
"""

import logging
import time
from typing import Dict, Any, Optional
import re

logger = logging.getLogger(__name__)


class ActionExecutor:
    """Executes desktop actions using PyAutoGUI"""

    def __init__(self, action_delay: float = 0.5, mouse_duration: float = 0.3):
        self.action_delay = action_delay
        self.mouse_duration = mouse_duration
        self.action_history = []

        try:
            import pyautogui
            self.pyautogui = pyautogui
            # Safety setting - move mouse to corner to abort
            pyautogui.FAILSAFE = True
        except ImportError:
            logger.error("pyautogui not installed")
            raise ImportError("Please install pyautogui: pip install pyautogui")

    def execute_action_code(self, code: str) -> Dict[str, Any]:
        """
        Execute action code (Python code using pyautogui)

        Args:
            code: Python code string to execute

        Returns:
            Dictionary with execution status and any errors
        """
        result = {
            "success": False,
            "error": None,
            "code": code
        }

        try:
            # Create a safe execution environment
            safe_globals = {
                "pyautogui": self.pyautogui,
                "moveTo": self.pyautogui.moveTo,
                "click": self.pyautogui.click,
                "doubleClick": self.pyautogui.doubleClick,
                "rightClick": self.pyautogui.rightClick,
                "write": self.pyautogui.write,
                "press": self.pyautogui.press,
                "hotkey": self.pyautogui.hotkey,
                "keyDown": self.pyautogui.keyDown,
                "keyUp": self.pyautogui.keyUp,
                "scroll": self.pyautogui.scroll,
                "dragTo": self.pyautogui.dragTo,
                "mouseDown": self.pyautogui.mouseDown,
                "mouseUp": self.pyautogui.mouseUp,
                "typewrite": self.pyautogui.typewrite,
                "time": time,
                "__builtins__": {
                    "range": range,
                    "len": len,
                    "str": str,
                    "int": int,
                    "float": float,
                }
            }

            # Clean code (remove comments and extra whitespace)
            cleaned_code = self._clean_code(code)

            logger.info(f"Executing action code:\n{cleaned_code}")

            # Execute the code
            exec(cleaned_code, safe_globals)

            # Add delay after action
            time.sleep(self.action_delay)

            result["success"] = True
            self.action_history.append({
                "code": code,
                "timestamp": time.time(),
                "success": True
            })

        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            result["error"] = str(e)
            self.action_history.append({
                "code": code,
                "timestamp": time.time(),
                "success": False,
                "error": str(e)
            })

        return result

    def _clean_code(self, code: str) -> str:
        """Clean and validate action code"""
        lines = []
        for line in code.split('\n'):
            # Remove comments
            if '#' in line:
                line = line[:line.index('#')]

            line = line.strip()
            if line:
                lines.append(line)

        return '\n'.join(lines)

    def move_mouse(self, x: int, y: int, duration: Optional[float] = None) -> bool:
        """Move mouse to coordinates"""
        try:
            duration = duration or self.mouse_duration
            self.pyautogui.moveTo(x, y, duration=duration)
            return True
        except Exception as e:
            logger.error(f"Failed to move mouse: {e}")
            return False

    def click(self, x: Optional[int] = None, y: Optional[int] = None,
              button: str = 'left', clicks: int = 1) -> bool:
        """Click mouse at coordinates"""
        try:
            if x is not None and y is not None:
                self.pyautogui.click(x, y, clicks=clicks, button=button)
            else:
                self.pyautogui.click(clicks=clicks, button=button)
            return True
        except Exception as e:
            logger.error(f"Failed to click: {e}")
            return False

    def type_text(self, text: str, interval: float = 0.05) -> bool:
        """Type text"""
        try:
            self.pyautogui.write(text, interval=interval)
            return True
        except Exception as e:
            logger.error(f"Failed to type text: {e}")
            return False

    def press_key(self, key: str) -> bool:
        """Press a key"""
        try:
            self.pyautogui.press(key)
            return True
        except Exception as e:
            logger.error(f"Failed to press key: {e}")
            return False

    def hotkey(self, *keys) -> bool:
        """Press a hotkey combination"""
        try:
            self.pyautogui.hotkey(*keys)
            return True
        except Exception as e:
            logger.error(f"Failed to press hotkey: {e}")
            return False

    def get_mouse_position(self) -> tuple:
        """Get current mouse position"""
        return self.pyautogui.position()

    def get_action_history(self) -> list:
        """Get history of executed actions"""
        return self.action_history.copy()
