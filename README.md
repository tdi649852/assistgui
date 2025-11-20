# AssistGUI: Task-Oriented Desktop Graphical User Interface Automation
Difei Gao, Lei Ji, Zechen Bai, Mingyu Ouyang, Peiran Li, Dongxing Mao, Qinchen Wu, Weichen Zhang, Peiyi Wang, Xiangwu Guo, Hengxu Wang, Luowei Zhou, Mike Zheng Shou

[![Project Website](https://img.shields.io/badge/Project-Website-orange)](https://showlab.github.io/assistgui/)

## :rocket: Introduction

![overview](./assets/fig1.gif)

AssistGUI is an LLM-based GUI assistant designed to automate operations within desktop productivity software. It achieves this by monitoring the user's screen and executing commands to control the mouse and keyboard, thereby enhancing efficiency and streamlining tasks.

## :newspaper: News
**Prototype Implementation Available!** This repository now contains a working prototype implementation of the ASSISTGUI system based on the published paper.

---

## :sparkles: Features

- **Hierarchical Planning**: Automatically decomposes complex tasks into milestones and subtasks
- **Intelligent GUI Parsing**: Extracts text and UI elements from screenshots using OCR
- **Actor-Critic Framework**: Generates actions and assesses their success iteratively
- **Video Instruction Support**: Can learn from instructional videos (with subtitles)
- **Cross-platform**: Works on Windows, macOS, and Linux (with varying levels of support)
- **Flexible LLM Backend**: Uses OpenRouter for access to various LLMs

---

## :computer: System Requirements

- Python 3.8 or higher
- Operating System: Windows 10/11, macOS 10.15+, or Linux
- OpenRouter API key ([Get one here](https://openrouter.ai/))
- Tesseract OCR (for text extraction)

---

## :package: Installation

### 1. Clone the Repository

```bash
git clone https://github.com/showlab/assistgui.git
cd assistgui
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Tesseract OCR

**Windows:**
- Download installer from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
- Add to PATH or set `TESSDATA_PREFIX` environment variable

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr
```

### 4. Set Up API Key

```bash
# Linux/macOS
export OPENROUTER_API_KEY="your-api-key-here"
export OPENROUTER_MODEL="x-ai/grok-beta"

# Windows (PowerShell)
$env:OPENROUTER_API_KEY="your-api-key-here"
$env:OPENROUTER_MODEL="x-ai/grok-beta"
```

Or create a `.env` file in the project root:
```
OPENROUTER_API_KEY=your-api-key-here
OPENROUTER_MODEL=x-ai/grok-beta
```

---

## :rocket: Quick Start

### Basic Usage

Run a simple task:

```bash
python main.py --query "Open calculator and compute 5 + 3"
```

### With Instructional Video

If you have an instructional video with subtitles:

```bash
python main.py \
  --query "Add blur effect to the video clip" \
  --video ./demos/blur_tutorial.mp4
```

**Note:** Video files should have accompanying subtitle files (`.srt` or `.txt`) in the same directory.

### Using Different Models

```bash
python main.py \
  --query "Create a new text document and type 'Hello World'" \
  --model "anthropic/claude-3.5-sonnet"
```

### Advanced Options

```bash
python main.py \
  --query "Your task description" \
  --video ./path/to/video.mp4 \
  --max-iterations 50 \
  --max-retries 5 \
  --log-level DEBUG \
  --log-file execution.log
```

---

## :book: Usage Examples

### Example 1: Simple Calculator Task

```bash
python main.py --query "Open the calculator app and calculate 15 * 23"
```

### Example 2: File Management

```bash
python main.py --query "Create a new folder called 'AssistGUI_Demo' on the desktop"
```

### Example 3: Document Editing

```bash
python main.py --query "Open Notepad, type 'ASSISTGUI is amazing!', and save it as demo.txt"
```

### Example 4: With Video Tutorial

```bash
python main.py \
  --query "Apply the effect shown in the video to my project" \
  --video ./tutorials/effect_demo.mp4
```

---

## :wrench: Python API

You can also use ASSISTGUI programmatically:

```python
from src.agent import AssistGUIAgent

# Initialize the agent
agent = AssistGUIAgent(
    api_key="your-openrouter-api-key",
    model="x-ai/grok-beta",
    max_iterations=100,
    max_retries_per_subtask=3
)

# Run a task
results = agent.run(
    user_query="Open calculator and add 5 + 3",
    video_path=None  # Optional: path to instructional video
)

# Check results
if results["success"]:
    print("Task completed successfully!")
    print(f"Completed in {results['iterations']} iterations")
else:
    print("Task did not complete")

# Get detailed summary
print(agent.get_execution_summary())
```

---

## :building_construction: Architecture

The system implements the **Actor-Critic Embodied Agent (ACE)** framework with four main components:

1. **Planner**: Decomposes tasks into hierarchical plans (milestones → subtasks)
2. **GUI Parser**: Converts screenshots to structured text using OCR and window metadata
3. **Actor**: Generates PyAutoGUI code to accomplish subtasks
4. **Critic**: Assesses action success and determines when subtasks are complete

See [IMPLEMENTATION.md](./IMPLEMENTATION.md) for detailed technical documentation.

---

## :page_facing_up: Configuration

Configuration can be set via environment variables or modified in `src/config.py`:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENROUTER_API_KEY` | Your OpenRouter API key | (required) |
| `OPENROUTER_MODEL` | LLM model to use | `x-ai/grok-beta` |
| `action_delay` | Delay between actions (seconds) | `0.5` |
| `mouse_duration` | Mouse movement duration | `0.3` |
| `use_ocr` | Enable OCR text extraction | `True` |
| `max_retries` | Max retries per subtask | `3` |

---

## :warning: Safety and Limitations

### Safety Features
- **PyAutoGUI FAILSAFE**: Move mouse to screen corner to abort
- **Action delays**: Prevents overwhelming the system
- **Execution logging**: Full history for debugging

### Current Limitations
1. **GUI Understanding**: OCR-based, may miss visual-only elements
2. **Platform Support**: Best on Windows, limited on macOS/Linux
3. **Video Processing**: Requires subtitle files
4. **Complex Tasks**: May struggle with multi-step workflows requiring precise timing
5. **Error Recovery**: Limited ability to recover from unexpected states

### Recommendations
- Start with simple tasks to test the system
- Provide clear, specific task descriptions
- Monitor execution and be ready to abort if needed
- Save important work before running automation

---

## :test_tube: Testing

Run a test task to verify installation:

```bash
python main.py --query "Move the mouse to the center of the screen" --max-iterations 5
```

---

## :book: Documentation

- [IMPLEMENTATION.md](./IMPLEMENTATION.md) - Detailed technical documentation
- [Published Paper (PDF)](./Published%20-%20ASSISTGUI%20Task-Oriented%20Desktop%20Graphical%20User%20Interface%20Automation.pdf)
- [Project Website](https://showlab.github.io/assistgui/)

---

## :chart_with_upwards_trend: Benchmark

As described in the paper, the ASSISTGUI benchmark includes:
- **100 tasks** across 9 applications
- **5 categories**: Design, Office, Widget, System Settings, File Management
- **Applications**: After Effects, Premiere Pro, PowerPoint, Word, Excel, and more

The best model (GPT-4 based) achieved a **46% success rate** on the full benchmark.

---

## :pray: Acknowledgments

This implementation is based on the research paper:

**ASSISTGUI: Task-Oriented Desktop Graphical User Interface Automation**
Difei Gao, Lei Ji, Zechen Bai, Mingyu Ouyang, Peiran Li, Dongxing Mao, Qinchen Wu,
Weichen Zhang, Peiyi Wang, Xiangwu Guo, Hengxu Wang, Luowei Zhou, Mike Zheng Shou
*Show Lab, National University of Singapore*

arXiv:2312.13108v2 [cs.CV] 1 Jan 2024

---

## :balance_scale: License

This prototype implementation is for research and educational purposes. Please refer to the original paper and repository for licensing information.

---

## :raising_hand: Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

---

## :email: Contact

For questions about the research paper, please contact the authors.
For questions about this implementation, please open an issue on GitHub.
