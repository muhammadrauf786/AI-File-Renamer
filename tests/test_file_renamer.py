"""tests/test_file_renamer.py — pytest unit tests for Day 001."""

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Make src importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from file_renamer import read_file_snippet, suggest_name, rename_files


# ---------------------------------------------------------------------------
# read_file_snippet
# ---------------------------------------------------------------------------

def test_read_file_snippet_text(tmp_path):
    f = tmp_path / "hello.txt"
    f.write_text("Hello, world! " * 50)
    snippet = read_file_snippet(f, max_chars=20)
    assert snippet.startswith("Hello")
    assert len(snippet) <= 20


def test_read_file_snippet_binary(tmp_path):
    f = tmp_path / "data.bin"
    f.write_bytes(bytes(range(256)))
    snippet = read_file_snippet(f)
    assert "Binary file" in snippet


# ---------------------------------------------------------------------------
# suggest_name
# ---------------------------------------------------------------------------

@patch("file_renamer.ask_ai", return_value="meeting_notes_2024.txt")
def test_suggest_name_returns_value(mock_ask):
    result = suggest_name("random_file.txt", "Minutes of the Q3 2024 board meeting…")
    assert result == "meeting_notes_2024.txt"
    mock_ask.assert_called_once()


@patch("file_renamer.ask_ai", return_value='"  invoice_april.pdf  "')
def test_suggest_name_strips_quotes(mock_ask):
    result = suggest_name("file.pdf", "Invoice #4321")
    assert result == "invoice_april.pdf"


# ---------------------------------------------------------------------------
# rename_files (dry-run)
# ---------------------------------------------------------------------------

@patch("file_renamer.ask_ai", return_value="test_document.txt")
def test_rename_files_dry_run_does_not_rename(mock_ask, tmp_path):
    original = tmp_path / "messy file name.txt"
    original.write_text("Some document content")

    results = rename_files(tmp_path, dry_run=True)

    # File should still have original name
    assert original.exists()
    assert len(results) == 1
    assert results[0]["status"] == "would rename"


@patch("file_renamer.ask_ai", return_value="clean_name.txt")
def test_rename_files_live_renames_file(mock_ask, tmp_path):
    original = tmp_path / "old_name.txt"
    original.write_text("Some content here")

    rename_files(tmp_path, dry_run=False)

    # Original should be gone, new name should exist
    assert not original.exists()
    assert (tmp_path / "clean_name.txt").exists()


def test_rename_files_empty_dir(tmp_path):
    results = rename_files(tmp_path, dry_run=True)
    assert results == []


@patch("file_renamer.ask_ai", return_value="should_not_rename.log")
def test_rename_files_skip_extension(mock_ask, tmp_path):
    log_file = tmp_path / "server.log"
    log_file.write_text("Error log contents")

    results = rename_files(tmp_path, dry_run=True, skip_exts={".log"})
    assert results == []
    mock_ask.assert_not_called()
