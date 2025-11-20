# ASSISTGUI Implementation Documentation

## Overview

This is a prototype implementation of **ASSISTGUI: Task-Oriented Desktop Graphical User Interface Automation** based on the research paper by Gao et al., 2023.

ASSISTGUI is an LLM-based GUI assistant designed to automate operations within desktop productivity software by monitoring the user's screen and executing commands to control the mouse and keyboard.

## Architecture

The system implements the Actor-Critic Embodied Agent (ACE) framework with four main components:

### 1. Planner
- **Purpose**: Decomposes user queries into hierarchical plans
- **Input**: User query + optional instructional video subtitles
- **Output**: Hierarchical plan with milestones and subtasks
- **Implementation**: `src/planner.py`

The Planner:
1. Extracts steps from video subtitles (if provided)
2. Refines steps based on user query
3. Creates a tree structure with milestones and subtasks
4. Provides traversal mechanism for sequential execution

### 2. GUI Parser
- **Purpose**: Converts screenshots into structured text representation
- **Input**: Screenshot + window metadata
- **Output**: Structured GUI data (text, elements, positions)
- **Implementation**: `src/gui_parser.py`

The GUI Parser uses:
- Window metadata for panel segmentation
- OCR (pytesseract) for text extraction
- Element positioning and organization

**Note**: Advanced features like icon detection and object detection are placeholders for future implementation.

### 3. Actor
- **Purpose**: Generates actions to accomplish subtasks
- **Input**: Current subtask, GUI state, previous feedback
- **Output**: PyAutoGUI code to execute
- **Implementation**: `src/actor.py`

The Actor:
1. Analyzes current GUI state
2. Considers previous action and Critic feedback
3. Generates Python code using PyAutoGUI functions
4. Decides next step based on feedback

### 4. Critic
- **Purpose**: Assesses action success and subtask completion
- **Input**: Before/after GUI states, action executed
- **Output**: CriticFeedback (success, finished, reason)
- **Implementation**: `src/critic.py`

The Critic:
1. Compares GUI state before and after action
2. Determines if action executed correctly
3. Determines if subtask is completed
4. Provides explanations for failures

## Supporting Modules

### LLM Client
- **File**: `src/llm_client.py`
- **Purpose**: Interface to OpenRouter API for LLM calls
- **Features**: Chat completion, JSON generation, error handling

### Action Executor
- **File**: `src/action_executor.py`
- **Purpose**: Executes PyAutoGUI commands safely
- **Features**: Code execution, safety checks, action history

### Screen Capture
- **File**: `src/screen_capture.py`
- **Purpose**: Captures screenshots and window metadata
- **Features**: Screenshot capture, OCR integration, window detection

### Video Processor
- **File**: `src/video_processor.py`
- **Purpose**: Extracts subtitles from instructional videos
- **Features**: SRT parsing, subtitle extraction

### Configuration
- **File**: `src/config.py`
- **Purpose**: Centralized configuration management
- **Features**: API settings, feature flags, logging config

## Action Space

The system uses PyAutoGUI for desktop automation with the following actions:

- **Mouse Movement**: `moveTo(x, y, duration)`
- **Mouse Clicks**: `click(x, y)`, `doubleClick(x, y)`, `rightClick(x, y)`
- **Keyboard**: `write('text')`, `press('key')`, `hotkey('ctrl', 'c')`
- **Scrolling**: `scroll(amount)`
- **Drag and Drop**: `dragTo(x, y, duration)`
- **Mouse/Key Hold**: `mouseDown()`, `mouseUp()`, `keyDown()`, `keyUp()`

## Workflow

1. **Planning Stage**:
   - User provides query and optional video
   - Video processor extracts subtitles (if video provided)
   - Planner creates hierarchical plan

2. **Execution Loop** (iterative):
   ```
   For each subtask:
     1. GUI Parser observes current state
     2. Actor generates action code
     3. Action Executor runs the code
     4. GUI Parser observes new state
     5. Critic assesses the action
     6. Decide: retry, continue, or advance to next subtask
   ```

3. **Termination**:
   - Plan completes successfully, OR
   - Max iterations reached, OR
   - Critical error occurs

## Configuration

Configuration is managed through environment variables and the `src/config.py` file:

```bash
# Required
export OPENROUTER_API_KEY="your-api-key"

# Optional
export OPENROUTER_MODEL="x-ai/grok-beta"
```

Key configuration options:
- `openrouter_api_key`: API key for OpenRouter
- `openrouter_model`: LLM model to use
- `action_delay`: Delay between actions (default: 0.5s)
- `max_retries`: Max retries per subtask (default: 3)
- `use_ocr`: Enable/disable OCR (default: True)

## Usage

### Basic Usage

```bash
# Simple query
python main.py --query "Open calculator and compute 5 + 3"

# With instructional video
python main.py --query "Add blur effect to video" --video ./demo.mp4
```

### Python API

```python
from src.agent import AssistGUIAgent

agent = AssistGUIAgent(
    api_key="your-api-key",
    model="x-ai/grok-beta"
)

results = agent.run(
    user_query="Create a new text document",
    video_path=None  # Optional
)

print(agent.get_execution_summary())
```

## Limitations and Future Work

### Current Limitations

1. **GUI Understanding**:
   - OCR-based text extraction (can miss visual elements)
   - No icon/button detection beyond OCR
   - Limited object detection in application footage

2. **Platform Support**:
   - Windows metadata extraction most complete
   - macOS and Linux support limited

3. **Video Processing**:
   - Requires subtitle files (.srt or .txt)
   - No automatic speech recognition

4. **Action Generation**:
   - Depends on LLM quality
   - May generate incorrect coordinates
   - Limited error recovery

### Future Improvements

1. **Enhanced GUI Parser**:
   - Implement icon detection using vision models
   - Add object detection for UI elements
   - Improve element localization

2. **Better Video Processing**:
   - Automatic speech recognition
   - Frame extraction and analysis
   - Visual demonstration understanding

3. **Advanced Planning**:
   - Multi-path planning with backtracking
   - Learning from past executions
   - User preference incorporation

4. **Robustness**:
   - Better error handling
   - State recovery mechanisms
   - Adaptive retry strategies

5. **Evaluation**:
   - Implement metrics from the paper
   - Benchmark suite for testing
   - Performance monitoring

## Dependencies

Core:
- Python 3.8+
- requests (API calls)
- Pillow (image processing)
- pyautogui (GUI automation)
- pytesseract (OCR)

Optional:
- pygetwindow (Windows metadata)
- opencv-python (video processing)
- moviepy (video processing)

## Safety Considerations

1. **PyAutoGUI FAILSAFE**: Moving mouse to screen corner aborts execution
2. **Action delays**: Prevent system overwhelm
3. **Code sandboxing**: Limited execution environment for safety
4. **Logging**: Full execution history for debugging

## Research Paper Reference

This implementation is based on:

**ASSISTGUI: Task-Oriented Desktop Graphical User Interface Automation**
Difei Gao, Lei Ji, Zechen Bai, Mingyu Ouyang, Peiran Li, Dongxing Mao, Qinchen Wu,
Weichen Zhang, Peiyi Wang, Xiangwu Guo, Hengxu Wang, Luowei Zhou, Mike Zheng Shou

arXiv:2312.13108v2 [cs.CV] 1 Jan 2024

Paper highlights:
- Novel benchmark for desktop GUI automation
- 100 tasks across 9 applications
- Actor-Critic Embodied Agent framework
- Advanced GUI parser with multiple tools
- Hierarchical planning mechanism
- Best model achieved 46% success rate

## License

This prototype implementation is for research and educational purposes.
Please refer to the original paper and respect all applicable licenses.
