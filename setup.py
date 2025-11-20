"""
Setup script for ASSISTGUI
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = ""
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")

setup(
    name="assistgui",
    version="0.1.0",
    description="Task-Oriented Desktop Graphical User Interface Automation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Show Lab, National University of Singapore",
    url="https://showlab.github.io/assistgui/",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.31.0",
        "pillow>=10.0.0",
        "pyautogui>=0.9.54",
        "pytesseract>=0.3.10",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "black>=23.7.0",
            "flake8>=6.1.0",
        ],
        "video": [
            "opencv-python>=4.8.0",
            "moviepy>=1.0.3",
        ],
    },
    entry_points={
        "console_scripts": [
            "assistgui=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
