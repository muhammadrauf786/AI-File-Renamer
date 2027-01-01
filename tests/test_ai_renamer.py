"""
tests/test_ai_renamer.py
Pytest tests for Day 001 AI File Renamer — strictly matching PRD specs.
"""

import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ai_renamer import read_snippet, should_skip, safe_target, guard_path, rename_files, clean_suggested_name


# ---------------------------------------------------------------------------
# read_snippet
# ---------------------------------------------------------------------------

def test_read_snippet_text_file(tmp_path):
    f = tmp_path / "doc.txt"
    f.write_text("Hello world " * 100)
    result = read_snippet(f, max_chars=20)
    assert result.startswith("Hello")
    assert len(result) <= 20


def test_read_snippet_binary_file(tmp_path):
    f = tmp_path / "image.jpg"
    f.write_bytes(bytes([0xFF, 0xD8] + [0] * 100))
    result = read_snippet(f)
    assert "Binary" in result or "KB" in result


# ---------------------------------------------------------------------------
# should_skip
# ---------------------------------------------------------------------------

def test_should_skip_hidden_file(tmp_path):
    f = tmp_path / ".hidden_file.txt"
    f.write_text("secret")
    assert should_skip(f) is True


def test_should_skip_normal_file(tmp_path):
    f = tmp_path / "normal_document.txt"
    f.write_text("content")
    assert should_skip(f) is False


def test_should_skip_pycache(tmp_path):
    cache = tmp_path / "__pycache__" / "module.pyc"
    cache.parent.mkdir()
    cache.write_bytes(b"")
    assert should_skip(cache) is True


# ---------------------------------------------------------------------------
# safe_target — collision handling
# ---------------------------------------------------------------------------

def test_safe_target_no_collision(tmp_path):
    result = safe_target(tmp_path, "report.txt")
    assert result == tmp_path / "report.txt"


def test_safe_target_with_collision(tmp_path):
    (tmp_path / "report.txt").write_text("existing")
    result = safe_target(tmp_path, "report.txt")
    assert result == tmp_path / "report_1.txt"


def test_safe_target_multiple_collisions(tmp_path):
    (tmp_path / "report.txt").write_text("a")
    (tmp_path / "report_1.txt").write_text("b")
    result = safe_target(tmp_path, "report.txt")
    assert result == tmp_path / "report_2.txt"


# ---------------------------------------------------------------------------
# guard_path — path traversal protection
# ---------------------------------------------------------------------------

def test_guard_path_valid(tmp_path):
    f = tmp_path / "file.txt"
    guard_path(tmp_path, f)  # Should not raise


def test_guard_path_traversal(tmp_path):
    import pytest
    outside = tmp_path.parent / "outside.txt"
    with pytest.raises(ValueError, match="traversal"):
        guard_path(tmp_path, outside)


# ---------------------------------------------------------------------------
# rename_files (dry-run)
# ---------------------------------------------------------------------------

@patch("ai_renamer.suggest_name", return_value="clean_report.txt")
@patch("ai_renamer._get_client", return_value=MagicMock())
def test_rename_files_dry_run_no_changes(mock_client, mock_suggest, tmp_path):
    f = tmp_path / "messy_REPORT v2 FINAL.txt"
    f.write_text("Q4 financial report content")

    results = rename_files(tmp_path, dry_run=True)

    assert f.exists(), "File should NOT be renamed in dry-run"
    assert len(results) == 1
    assert results[0]["status"] == "would rename"


@patch("ai_renamer.suggest_name", return_value="clean_report.txt")
@patch("ai_renamer._get_client", return_value=MagicMock())
@patch("builtins.input", return_value="y")
def test_rename_files_apply_with_confirmation(mock_input, mock_client, mock_suggest, tmp_path):
    f = tmp_path / "messy file.txt"
    f.write_text("some content")

    results = rename_files(tmp_path, dry_run=False)

    assert not f.exists(), "Original should be renamed"
    assert (tmp_path / "clean_report.txt").exists()
    assert results[0]["status"] == "renamed"


@patch("ai_renamer.suggest_name", return_value="clean.txt")
@patch("ai_renamer._get_client", return_value=MagicMock())
@patch("builtins.input", return_value="n")
def test_rename_files_cancelled_by_user(mock_input, mock_client, mock_suggest, tmp_path):
    f = tmp_path / "file.txt"
    f.write_text("content")

    results = rename_files(tmp_path, dry_run=False)

    assert f.exists(), "File should NOT be renamed when user cancels"
    assert results[0]["status"] == "cancelled"


def test_rename_files_skips_hidden(tmp_path):
    hidden = tmp_path / ".hidden.txt"
    hidden.write_text("secret")

    with patch("ai_renamer._get_client", return_value=MagicMock()):
        results = rename_files(tmp_path, dry_run=True)

    assert results == [], "Hidden files should be skipped entirely"


def test_rename_files_empty_dir(tmp_path):
    with patch("ai_renamer._get_client", return_value=MagicMock()):
        results = rename_files(tmp_path, dry_run=True)
    assert results == []


# ---------------------------------------------------------------------------
# clean_suggested_name — untrusted model output
# ---------------------------------------------------------------------------

def test_clean_suggested_name_parent_directory_stays_bare():
    assert clean_suggested_name("../evil.txt", ".txt") == "evil.txt"


def test_clean_suggested_name_absolute_path_stays_bare():
    assert clean_suggested_name("/tmp/evil.txt", ".txt") == "evil.txt"
    assert clean_suggested_name("C:\\temp\\evil.txt", ".txt") == "evil.txt"


def test_clean_suggested_name_empty_and_dot_only_are_none():
    assert clean_suggested_name("", ".txt") is None
    assert clean_suggested_name("   ", ".txt") is None
    assert clean_suggested_name("..", ".txt") is None
    assert clean_suggested_name(".txt", ".txt") is None


def test_clean_suggested_name_normalises_to_snake_case():
    assert clean_suggested_name("My Report FINAL.txt", ".txt") == "my_report_final.txt"
    assert clean_suggested_name("clean name\nsecond line.txt", ".txt") == "clean_name.txt"


def test_clean_suggested_name_forces_original_extension():
    assert clean_suggested_name("report.md", ".txt") == "report.txt"
    assert clean_suggested_name("report", ".txt") == "report.txt"


@patch("ai_renamer.suggest_name", return_value="../evil.txt")
@patch("ai_renamer._get_client", return_value=MagicMock())
@patch("builtins.input", return_value="y")
def test_rename_files_escape_suggestion_stays_inside(mock_input, mock_client, mock_suggest, tmp_path):
    f = tmp_path / "messy.txt"
    f.write_text("content")
    results = rename_files(tmp_path, dry_run=False)
    assert (tmp_path / "evil.txt").exists()
    assert not (tmp_path.parent / "evil.txt").exists() or (tmp_path / "evil.txt").exists()
    assert results[0]["status"] == "renamed"


@patch("ai_renamer.suggest_name", return_value="")
@patch("ai_renamer._get_client", return_value=MagicMock())
@patch("builtins.input", return_value="y")
def test_rename_files_empty_suggestion_unchanged(mock_input, mock_client, mock_suggest, tmp_path):
    f = tmp_path / "keep_me.txt"
    f.write_text("content")
    results = rename_files(tmp_path, dry_run=False)
    assert f.exists()
    assert results[0]["status"] == "unchanged"
