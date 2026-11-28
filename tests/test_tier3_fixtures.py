def test_dev_documentation_dataset(golden_dataset):
    # Load the dev-documentation golden dataset.
    dataset = golden_dataset("dev-documentation")

    assert dataset is not None


def test_github_investigator_dataset(golden_dataset):
    # Load the GitHub investigator golden dataset.
    dataset = golden_dataset("github-repository-investigator")

    assert dataset is not None


def test_dev_documentation_skill_path(skill_path):
    # Locate the dev-documentation skill definition.
    path = skill_path("dev-documentation")

    assert path.is_file()
    assert path.name == "SKILL.md"


def test_github_investigator_skill_path(skill_path):
    # Locate the GitHub repository investigator skill definition.
    path = skill_path("github-repository-investigator")

    assert path.is_file()


def test_dev_documentation_test_cases(test_cases):
    # Load all test cases for dev-documentation.
    cases = test_cases("dev-documentation")

    assert len(cases) == 4
    assert cases[0]["id"] == "DD-001"


def test_github_investigator_test_cases(test_cases):
    # Load all test cases for the GitHub investigator.
    cases = test_cases("github-repository-investigator")

    assert len(cases) == 4
    assert cases[0]["id"] == "GRI-001"

def test_resolve_sample_repository(test_cases, repository_path):
    # Get the first dev-documentation test case.
    cases = test_cases("dev-documentation")
    case = cases[0]

    # Resolve the repository path specified in the JSON.
    path = repository_path(case["fixture"])

    assert path is not None
    assert path.is_dir()
    assert (path / "app" / "main.py").is_file()

def test_resolve_missing_repository(test_cases, repository_path):
    # DD-003 deliberately has no repository fixture.
    cases = test_cases("dev-documentation")
    case = cases[2]

    path = repository_path(case["fixture"])

    assert path is None