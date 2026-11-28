import json
from pathlib import Path

import pytest


# Resolve the project root directory.
# conftest.py is inside tests/, so parent.parent takes us to the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Define the locations of skills and golden datasets.
GOLDEN_DATASETS_DIR = PROJECT_ROOT / "tests" / "golden_datasets"
SKILLS_DIR = PROJECT_ROOT / "skills"


@pytest.fixture
def golden_dataset():
    """
    Provides a loader function for golden datasets.

    Usage:
        dataset = golden_dataset("dev-documentation")

    Returns:
        The parsed JSON dataset as a Python dictionary.
    """

    def load(skill_name: str) -> dict:
        # Construct the expected JSON file path.
        dataset_path = GOLDEN_DATASETS_DIR / f"{skill_name}.json"

        # Fail clearly if the requested dataset doesn't exist.
        if not dataset_path.exists():
            raise FileNotFoundError(
                f"Golden dataset not found: {dataset_path}"
            )

        # Open and parse the JSON file.
        with dataset_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    return load


@pytest.fixture
def skill_path():
    """
    Provides a locator function for skill definitions.

    Usage:
        path = skill_path("dev-documentation")

    Returns:
        Path to the skill's SKILL.md file.
    """

    def locate(skill_name: str) -> Path:
        # Every skill is expected to have this directory structure:
        # skills/<skill_name>/SKILL.md
        path = SKILLS_DIR / skill_name / "SKILL.md"

        # Ensure the skill definition actually exists.
        if not path.is_file():
            raise FileNotFoundError(
                f"Skill definition not found: {path}"
            )

        return path

    return locate


@pytest.fixture
def test_cases(golden_dataset):
    """
    Provides the individual test cases from a golden dataset.

    Depends on the golden_dataset fixture.

    Usage:
        cases = test_cases("dev-documentation")

    Returns:
        A list of test case dictionaries.
    """

    def load(skill_name: str) -> list[dict]:
        # Reuse the existing dataset loader.
        dataset = golden_dataset(skill_name)

        # Extract the test_cases collection.
        cases = dataset.get("test_cases")

        # Validate that test_cases is actually a list.
        if not isinstance(cases, list):
            raise ValueError(
                f"Invalid test_cases in dataset: {skill_name}"
            )

        return cases

    return load

@pytest.fixture
def repository_path():
    """
    Resolves a repository fixture path from the golden dataset.

    Usage:
        path = repository_path("fixtures/sample-python-api/")
    """

    def resolve(fixture: str | None) -> Path | None:

        # Some test cases deliberately have no repository.
        if fixture is None:
            return None

        # Resolve the path relative to the evaluator project root.
        path = (PROJECT_ROOT / fixture).resolve()

        # Prevent paths from escaping the project directory.
        if not path.is_relative_to(PROJECT_ROOT):
            raise ValueError(
                f"Repository fixture path is outside project root: {fixture}"
            )

        # Make sure the repository actually exists.
        if not path.is_dir():
            raise FileNotFoundError(
                f"Repository fixture not found: {path}"
            )

        return path

    return resolve