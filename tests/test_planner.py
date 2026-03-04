import os
import shutil
from pathlib import Path
import pytest
from planner import get_plan_metadata # Import the function to be tested

# Define a temporary directory for test files
@pytest.fixture
def temp_test_dir(tmp_path):
    """Fixture to provide a temporary directory for test files."""
    return tmp_path

def test_get_plan_metadata_success(temp_test_dir):
    """
    Test that get_plan_metadata correctly extracts metadata from a well-formed plan file.
    """
    plan_content = """# Plan for my_task.md
**Task:** /path/to/my_task.md
**Domain:** Business
**Status:** In Progress
**Stuck-Cycles:** 1
**Last-Step-Attempted:** Step 1
**New-Key:** New Value

## Steps
- [ ] Step 1
- [ ] Step 2
"""
    plan_path = temp_test_dir / "Plan_my_task.md"
    plan_path.write_text(plan_content)

    metadata = get_plan_metadata(str(plan_path))

    assert metadata == {
        "task": "/path/to/my_task.md",
        "domain": "Business",
        "status": "In Progress",
        "stuck-cycles": "1",
        "last-step-attempted": "Step 1",
        "new-key": "New Value"
    }

def test_get_plan_metadata_no_file(temp_test_dir):
    """
    Test that get_plan_metadata returns an empty dictionary if the file does not exist.
    """
    non_existent_path = temp_test_dir / "non_existent_plan.md"
    metadata = get_plan_metadata(str(non_existent_path))
    assert metadata == {}

def test_get_plan_metadata_empty_file(temp_test_dir):
    """
    Test that get_plan_metadata returns an empty dictionary for an empty file.
    """
    empty_plan_path = temp_test_dir / "empty_plan.md"
    empty_plan_path.write_text("")
    metadata = get_plan_metadata(str(empty_plan_path))
    assert metadata == {}

def test_get_plan_metadata_no_metadata_lines(temp_test_dir):
    """
    Test that get_plan_metadata handles files with no metadata lines.
    """
    no_metadata_content = """# Just a title
This is some content.

- [ ] Step 1
"""
    no_metadata_path = temp_test_dir / "no_metadata.md"
    no_metadata_path.write_text(no_metadata_content)
    metadata = get_plan_metadata(str(no_metadata_path))
    assert metadata == {}

def test_get_plan_metadata_malformed_metadata(temp_test_dir):
    """
    Test that get_plan_metadata ignores malformed metadata lines.
    """
    malformed_content = """**Task** /path/to/my_task.md
Domain: Business
**Status** In Progress:
**Correct:** Value

## Steps
- [ ] Step 1
"""
    malformed_path = temp_test_dir / "malformed.md"
    malformed_path.write_text(malformed_content)
    metadata = get_plan_metadata(str(malformed_path))
    # It should only pick up "Correct" as it's the only one matching the pattern "**Key:** Value"
    assert metadata == {
        "correct": "Value"
    }
