# AI File Renamer

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python) ![License](https://img.shields.io/badge/License-MIT-green) ![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-orange)

> **Day 001 of 365 AI Projects** — Give your messy files meaningful names automatically.

---

## Overview

**AI File Renamer** scans a directory, reads a short snippet of each file's content, and uses an OpenAI LLM to suggest a semantically meaningful, snake_case filename. It always runs in **dry-run mode by default**, so nothing is touched until you explicitly pass `--apply`.

## Features

- 🔍 **Content-aware** — reads up to 500 chars of text files; reports type/size for binaries
- 🤖 **AI-powered** — GPT-4o-mini produces descriptive snake_case names
- 🛡️ **Safe by default** — dry-run shows what *would* happen before committing
- ⏭️ **Extension filtering** — skip certain file types with `--skip`
- 📊 **Token tracking** — shows cumulative OpenAI token usage after each run

---

## Getting Started

### Prerequisites

- Python 3.10+
- An OpenAI API key

### Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/Day_001_AI_File_Renamer.git
cd Day_001_AI_File_Renamer

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set your API key
export OPENAI_API_KEY="sk-..."
```

---

## Usage

```bash
# Preview renames (safe — no files are changed)
python src/file_renamer.py /path/to/your/folder

# Actually rename files
python src/file_renamer.py /path/to/your/folder --apply

# Skip log and tmp files
python src/file_renamer.py /path/to/your/folder --skip .log .tmp
```

### Example output

```
DRY RUN — no changes will be made
Scanning 3 file(s) in: /home/user/downloads

  WOULD RENAME          report_v2_final.docx  →  quarterly_sales_report_2024.docx
  WOULD RENAME          IMG_20240101.jpg       →  new_year_fireworks_photo.jpg
  SKIP                  error.log              (extension excluded)

Total tokens used this session: 312
```

---

## Project Structure

```
Day_001_AI_File_Renamer/
├── src/
│   └── file_renamer.py   # Core logic + CLI
├── tests/
│   └── test_file_renamer.py
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## License

MIT — see [LICENSE](LICENSE).
