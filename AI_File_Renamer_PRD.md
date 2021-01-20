# Product Requirements Document (PRD)

**Project Title:** Day 001 - AI File Renamer
**Category:** Python - AI-Assisted OS & File Automation
**Target Audience:** Developers, Data Entry Workers, General Users dealing with messy downloads.

## 1. Executive Summary & Objective
The "AI File Renamer" is the foundational project of the 365 AI Projects repository. The core objective is to solve the universal problem of messy, generically named files (e.g., `IMG_1023.jpg`, `doc_final_v2_new.pdf`, `Screenshot 2024-05-12.png`). This Python-based CLI tool will scan a specified directory, use the OpenAI API to understand the context of the filename (and optionally, the file's text content for text-based files), and suggest a clean, semantic, and standardized new name. The tool operates strictly in a white-hat, user-approved capacity, never modifying system-critical files or directories.

## 2. Core Features & Capabilities
- **Semantic Understanding:** Uses LLM logic to convert a messy name like `report_final_final_2.docx` into a standard format like `2024_Financial_Report_V3.docx`.
- **Dry-Run Mode (Safe Mode):** By default, the script will only output a mapping of `Old Name -> Suggested Name` in the terminal without actually renaming any files. This ensures no accidental data loss or corruption.
- **Interactive Approval:** Before applying any file changes on the OS, the user must explicitly type `y` to confirm the renaming batch.
- **Extension Preservation:** The tool must strictly extract and preserve the original file extensions (e.g., `.jpg`, `.pdf`) and only modify the filename prefix.
- **Ignore Lists:** Automatically skips system files, hidden files (starting with `.`), and specific directories (`__pycache__`, `.git`).

## 3. Technical Specifications & Architecture
- **Language:** Python 3.9+
- **Paradigm:** Functional Programming (avoid heavy OOP classes for this specific project to establish natural coding evolution).
- **Argument Parsing:** Use Python's built-in `argparse` module to handle flags like `--path`, `--apply`, and `--dry-run`.
- **API Integration:** Use the `openai` Python SDK directly inside the script. Each project is self-contained — no shared utility folders required.
- **Dependencies:** `python-dotenv`, `openai`.

### 3.1 Required Directory Structure (Technology-Aware)
Since this is a Python project, it strictly follows the Python repository rules defined in `AGENTS.md`.
```text
Day_001_AI_File_Renamer/
├── Day_001_AI_File_Renamer_PRD.md
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── src/
│   ├── __init__.py
│   └── ai_renamer.py
└── tests/
    └── test_ai_renamer.py
```

## 4. Organic Git & Anti-Bot Strategy (Crucial)
To comply with the organic repository growth rule, the AI Agent executing this PRD must follow these specific instructions:
- **README Style:** Write the `README.md` using a "Corporate Tooling" template. Use headings like "Overview", "Prerequisites", and "Execution Guide". Include a mandatory "White-Hat Educational Disclaimer".
- **Commit Strategy (Backdating Script):**
  - **Commit 1:** Message: `Initial commit: Scaffold AI File Renamer tool`. (Includes folder structure, README, and `.gitignore`).
  - **Commit 2:** (Simulated 4 hours later). Message: `Implement core renaming logic using argparse and OpenAI`. (Includes the actual python code in `src/`).
  - **Commit 3:** (Simulated next day). Message: `Add unit tests for extension extraction`. (Includes the `tests/` folder).

## 5. Security & Edge Cases
- **Collision Handling:** If the AI suggests a name that already exists in the folder, the script must append a numerical suffix (e.g., `_1`) to prevent overwriting.
- **Path Traversal:** Ensure the script cannot traverse up (`../`) to parent directories to modify files outside the user-specified target path.
- **Permissions:** Catch and log `PermissionError` if a file is currently open in another program.
