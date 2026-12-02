
from pathlib import Path

import pytest

import file_manager


def test_write_valid_project(tmp_path, monkeypatch):
    monkeypatch.setattr(file_manager, "OUTPUT_DIR", tmp_path)

    files = {
        "README.md": "# Test Project",
        "backend/main.py": "print('Hello')",
    }

    project_path = file_manager.write_project_files(
        "test_project",
        files,
    )

    assert (project_path / "README.md").exists()
    assert (project_path / "backend/main.py").exists()


def test_reject_missing_readme(tmp_path, monkeypatch):
    monkeypatch.setattr(file_manager, "OUTPUT_DIR", tmp_path)

    files = {
        "backend/main.py": "print('Hello')",
    }

    with pytest.raises(ValueError, match="README.md"):
        file_manager.write_project_files("test_project", files)

    assert not (tmp_path / "test_project").exists()


def test_reject_unsafe_path(tmp_path, monkeypatch):
    monkeypatch.setattr(file_manager, "OUTPUT_DIR", tmp_path)

    files = {
        "README.md": "# Test Project",
        "../outside.py": "unsafe content",
    }

    with pytest.raises(ValueError, match="Unsafe file path"):
        file_manager.write_project_files("test_project", files)

    assert not (tmp_path / "test_project").exists()
