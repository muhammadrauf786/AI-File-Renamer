"""
Day 001 - AI File Renamer
src/file_renamer.py

Scans a directory, reads each file's content (text/image metadata),
and uses an LLM to suggest a semantically meaningful filename.
Supports dry-run mode before applying any changes.
"""

import os
import sys
import argparse
import mimetypes
from pathlib import Path

# Allow running from the project root: python src/file_renamer.py
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from AI_Core_Utilities.ai_helper import ask_ai, get_total_tokens


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_file_snippet(path: Path, max_chars: int = 500) -> str:
    """Return the first max_chars of a text file, or a metadata stub for binaries."""
    mime, _ = mimetypes.guess_type(str(path))
    if mime and mime.startswith("text"):
        try:
            return path.read_text(encoding="utf-8", errors="ignore")[:max_chars]
        except OSError:
            return ""
    # Binary: just report size & extension
    size_kb = path.stat().st_size / 1024
    return f"[Binary file, type={mime or 'unknown'}, size={size_kb:.1f} KB]"


def suggest_name(original_name: str, snippet: str) -> str:
    """Ask the LLM to propose a clean, descriptive filename."""
    prompt = (
        f"Current filename: {original_name}\n"
        f"File content preview:\n{snippet}\n\n"
        "Propose ONE concise, snake_case filename (without directory path) "
        "that clearly describes the file's content. "
        "Keep the original file extension. "
        "Reply with ONLY the filename, no explanation."
    )
    system = (
        "You are a file-naming assistant. Given a filename and a short content "
        "preview, you return a single descriptive snake_case filename preserving "
        "the original extension. Never add extra text."
    )
    result = ask_ai(prompt, system=system, temperature=0.2, max_tokens=64)
    # Safety: strip quotes / extra whitespace
    return result.strip().strip('"').strip("'").strip()


def rename_files(directory: Path, dry_run: bool = True, skip_exts: set = None) -> list[dict]:
    """
    Iterate all files in `directory` (non-recursive) and suggest / apply renames.

    Returns a list of result dicts: {original, suggested, status}
    """
    skip_exts = skip_exts or set()
    results = []

    files = [f for f in directory.iterdir() if f.is_file()]
    if not files:
        print(f"No files found in {directory}")
        return results

    print(f"\n{'DRY RUN — no changes will be made' if dry_run else 'LIVE MODE — files will be renamed'}")
    print(f"Scanning {len(files)} file(s) in: {directory}\n")

    for file_path in sorted(files):
        if file_path.suffix.lower() in skip_exts:
            print(f"  SKIP  {file_path.name}  (extension excluded)")
            continue

        snippet = read_file_snippet(file_path)
        suggested = suggest_name(file_path.name, snippet)

        # Preserve original extension if the model forgot it
        if Path(suggested).suffix.lower() != file_path.suffix.lower():
            suggested = Path(suggested).stem + file_path.suffix

        status = "would rename" if dry_run else "renamed"

        if not dry_run and suggested != file_path.name:
            new_path = file_path.parent / suggested
            if not new_path.exists():
                file_path.rename(new_path)
            else:
                suggested = f"CONFLICT_{suggested}"
                status = "conflict — skipped"

        print(f"  {status.upper():20s}  {file_path.name}  →  {suggested}")
        results.append({"original": file_path.name, "suggested": suggested, "status": status})

    print(f"\nTotal tokens used this session: {get_total_tokens()}")
    return results


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI File Renamer — uses an LLM to suggest meaningful filenames.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/file_renamer.py /path/to/folder          # dry-run (safe)
  python src/file_renamer.py /path/to/folder --apply  # actually rename
  python src/file_renamer.py . --skip .log .tmp       # skip extensions
        """,
    )
    parser.add_argument("directory", type=Path, help="Directory to scan.")
    parser.add_argument(
        "--apply",
        action="store_true",
        default=False,
        help="Actually rename files. Without this flag, runs in dry-run mode.",
    )
    parser.add_argument(
        "--skip",
        nargs="*",
        default=[],
        metavar="EXT",
        help="File extensions to skip, e.g. --skip .log .tmp",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    directory = args.directory.expanduser().resolve()
    if not directory.exists():
        print(f"Error: Directory not found — {directory}", file=sys.stderr)
        sys.exit(1)
    if not directory.is_dir():
        print(f"Error: Path is not a directory — {directory}", file=sys.stderr)
        sys.exit(1)

    skip_exts = {ext if ext.startswith(".") else f".{ext}" for ext in args.skip}
    rename_files(directory, dry_run=not args.apply, skip_exts=skip_exts)


if __name__ == "__main__":
    main()
