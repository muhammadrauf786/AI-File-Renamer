"""
Day 001 - AI File Renamer
src/ai_renamer.py

Scans a directory, reads each file's content snippet (text files),
and uses an LLM to suggest a semantically meaningful, standardized filename.

Strictly follows PRD specs:
- Dry-run by default (--apply to rename)
- Interactive y/n confirmation before any rename
- Skips hidden files, system files, and specific directories
- Preserves file extensions
- Handles collisions with numeric suffix
- Path traversal protection
- Catches PermissionError
"""

import os
import sys
import argparse
import mimetypes
import re
from pathlib import Path

from dotenv import load_dotenv
import openai

load_dotenv()  # Load .env file if present

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

SKIP_DIRS = {"__pycache__", ".git", "node_modules", ".venv", "venv"}


def _get_client() -> openai.OpenAI:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        sys.exit(
            "❌ Error: OPENAI_API_KEY not set.\n"
            "  Option 1: export OPENAI_API_KEY='sk-...'\n"
            "  Option 2: Create a .env file with OPENAI_API_KEY=sk-..."
        )
    return openai.OpenAI(api_key=key)


# ---------------------------------------------------------------------------
# Content helpers
# ---------------------------------------------------------------------------

def read_snippet(path: Path, max_chars: int = 400) -> str:
    """Return a short text preview for text files, or a metadata stub for binaries."""
    mime, _ = mimetypes.guess_type(str(path))
    if mime and mime.startswith("text"):
        try:
            return path.read_text(encoding="utf-8", errors="ignore")[:max_chars]
        except (OSError, PermissionError):
            return "[unreadable text file]"
    size_kb = path.stat().st_size / 1024
    return f"[Binary | {mime or 'unknown'} | {size_kb:.1f} KB]"


def should_skip(path: Path) -> bool:
    """Return True for hidden files and files in system directories."""
    # Skip hidden files (start with dot)
    if path.name.startswith("."):
        return True
    # Skip any file inside a skip directory
    for part in path.parts:
        if part in SKIP_DIRS:
            return True
    return False


# ---------------------------------------------------------------------------
# AI suggestion
# ---------------------------------------------------------------------------

def suggest_name(client: openai.OpenAI, original_name: str, snippet: str) -> str:
    """Ask the LLM to propose one clean, snake_case filename."""
    prompt = (
        f"Current filename: {original_name}\n"
        f"Content preview:\n{snippet}\n\n"
        "Propose ONE concise, snake_case filename (no path, no extra text) "
        "that clearly describes this file's content. "
        "Preserve the original file extension exactly. "
        "Respond with ONLY the filename."
    )
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise file-naming assistant. "
                    "Return only a single snake_case filename with the original extension."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=64,
    )
    raw = response.choices[0].message.content.strip().strip('"').strip("'")
    return raw


# ---------------------------------------------------------------------------
# Suggested-name validation
# ---------------------------------------------------------------------------

def clean_suggested_name(proposed: str, original_ext: str):
    """Return a bare snake_case filename, or None if nothing usable remains.

    Model output is untrusted: a parent-directory or absolute suggestion
    must never move a file outside the chosen folder, and an empty
    suggestion must never hide a file behind an extension-only name.
    Only the final path component is kept, then the stem is normalised
    to lowercase snake_case and the original extension is forced back on.
    """
    if not proposed or not proposed.strip():
        return None
    first_line = proposed.strip().splitlines()[0].strip().strip('"').strip("'").strip("`")
    # Treat both separators the same, then keep only the last component.
    name = first_line.replace("\\", "/").rstrip("/").split("/")[-1].strip()
    if name in ("", ".", ".."):
        return None
    if not Path(name).suffix and name.startswith("."):
        # Extension-only name such as ".txt" has no stem to keep.
        return None
    stem = Path(name).stem if Path(name).suffix else name
    stem = re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_")
    if not stem:
        return None
    return f"{stem}{original_ext}"


# ---------------------------------------------------------------------------
# Collision-safe naming
# ---------------------------------------------------------------------------

def safe_target(parent: Path, name: str) -> Path:
    """If `parent/name` already exists, append _1, _2, … until free."""
    stem = Path(name).stem
    ext = Path(name).suffix
    candidate = parent / name
    counter = 1
    while candidate.exists():
        candidate = parent / f"{stem}_{counter}{ext}"
        counter += 1
    return candidate


# ---------------------------------------------------------------------------
# Path traversal guard
# ---------------------------------------------------------------------------

def guard_path(target_dir: Path, file_path: Path):
    """Raise ValueError if file_path is outside target_dir."""
    try:
        file_path.resolve().relative_to(target_dir.resolve())
    except ValueError:
        raise ValueError(f"Path traversal detected: {file_path} is outside {target_dir}")


# ---------------------------------------------------------------------------
# Core renaming logic
# ---------------------------------------------------------------------------

def rename_files(target_dir: Path, dry_run: bool = True, skip_extensions: set = None) -> list[dict]:
    """
    Scan target_dir for files, ask AI to suggest new names, then rename (or preview).

    Args:
        target_dir:       Directory to scan (non-recursive, top-level files only).
        dry_run:          If True, preview only — no files are changed.
        skip_extensions:  Set of lowercase extensions to skip (e.g. {'.log', '.tmp'}).

    Returns:
        List of result dicts: {original, suggested, status}
    """
    skip_extensions = skip_extensions or set()
    client = _get_client()
    results = []

    # Collect files (non-recursive, top-level only)
    candidates = [
        f for f in sorted(target_dir.iterdir())
        if f.is_file() and not should_skip(f)
        and f.suffix.lower() not in skip_extensions
    ]

    if not candidates:
        print("No eligible files found.")
        return results

    mode_label = "DRY RUN — no changes will be made" if dry_run else "LIVE MODE"
    print(f"\n{'─'*55}")
    print(f"  {mode_label}")
    print(f"  Scanning {len(candidates)} file(s) in: {target_dir}")
    print(f"{'─'*55}\n")

    # Build suggestion table
    suggestions = []
    for file_path in candidates:
        guard_path(target_dir, file_path)
        snippet = read_snippet(file_path)
        proposed = suggest_name(client, file_path.name, snippet)

        # Validate untrusted model output and force the original extension.
        # An unusable suggestion keeps the original name, reported as
        # unchanged below instead of renaming to a hidden or escaped path.
        cleaned = clean_suggested_name(proposed, file_path.suffix)
        proposed = cleaned if cleaned is not None else file_path.name

        suggestions.append((file_path, proposed))
        print(f"  {file_path.name}  →  {proposed}")

    if dry_run:
        print(f"\n  ℹ️  Dry-run complete. Use --apply to rename files.")
        for orig_path, proposed in suggestions:
            status = "unchanged" if proposed == orig_path.name else "would rename"
            results.append({"original": orig_path.name, "suggested": proposed, "status": status})
        return results

    # ── Interactive confirmation ────────────────────────────────────────────
    print()
    answer = input("Apply all renames? [y/N]: ").strip().lower()
    if answer != "y":
        print("  ✋ Cancelled — no files were renamed.")
        for orig_path, proposed in suggestions:
            results.append({"original": orig_path.name, "suggested": proposed, "status": "cancelled"})
        return results

    print()
    for orig_path, proposed in suggestions:
        if proposed == orig_path.name:
            print(f"  =  UNCHANGED  {orig_path.name}")
            results.append({"original": orig_path.name, "suggested": proposed, "status": "unchanged"})
            continue
        try:
            guard_path(target_dir, target_dir / proposed)
            target = safe_target(target_dir, proposed)
            orig_path.rename(target)
            print(f"  ✅ RENAMED  {orig_path.name}  →  {target.name}")
            results.append({"original": orig_path.name, "suggested": target.name, "status": "renamed"})
        except PermissionError:
            print(f"  🔒 LOCKED   {orig_path.name}  (file in use — skipped)")
            results.append({"original": orig_path.name, "suggested": proposed, "status": "permission_error"})
        except OSError as e:
            print(f"  ⚠️  ERROR    {orig_path.name}  ({e})")
            results.append({"original": orig_path.name, "suggested": proposed, "status": f"error: {e}"})

    return results


# ---------------------------------------------------------------------------
# CLI entry-point
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI File Renamer — semantically rename files using an LLM.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Preview suggested renames (no files changed)
  python src/ai_renamer.py --path /path/to/folder

  # Preview + explicit dry-run flag
  python src/ai_renamer.py --path /path/to/folder --dry-run

  # Actually rename (asks for confirmation)
  python src/ai_renamer.py --path /path/to/folder --apply

  # Skip specific extensions
  python src/ai_renamer.py --path . --apply --skip .log .tmp
        """,
    )
    parser.add_argument(
        "--path",
        type=Path,
        required=True,
        help="Directory to scan for files.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        default=False,
        help="Apply renames (requires interactive y/N confirmation).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Explicitly show preview without changing anything (default behavior).",
    )
    parser.add_argument(
        "--skip",
        nargs="*",
        default=[],
        metavar="EXT",
        help="File extensions to skip (e.g. --skip .log .tmp).",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    target = args.path.expanduser().resolve()

    if not target.exists():
        parser.error(f"Directory not found: {target}")
    if not target.is_dir():
        parser.error(f"Not a directory: {target}")

    # dry_run is True when --dry-run is passed OR when --apply is NOT passed
    dry_run = args.dry_run or not args.apply
    skip_exts = {e if e.startswith(".") else f".{e}" for e in args.skip}

    rename_files(target, dry_run=dry_run, skip_extensions=skip_exts)


if __name__ == "__main__":
    main()
