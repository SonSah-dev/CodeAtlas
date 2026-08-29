from pathlib import Path
from unittest.mock import patch

import pytest

from codeatlas.repository.git import GitRepository


def test_repository_name():
    repository = GitRepository()

    assert (
        repository.repository_name(
            "https://github.com/user/my-project.git"
        )
        == "my-project"
    )


def test_repository_name_without_git_suffix():
    repository = GitRepository()

    assert (
        repository.repository_name(
            "https://github.com/user/my-project"
        )
        == "my-project"
    )


def test_repository_name_with_trailing_slash():
    repository = GitRepository()

    assert (
        repository.repository_name(
            "https://github.com/user/my-project/"
        )
        == "my-project"
    )


def test_repository_name_invalid_url():
    repository = GitRepository()

    with pytest.raises(ValueError):
        repository.repository_name(
            "https://github.com/"
        )


@patch("codeatlas.repository.git.subprocess.run")
def test_clone(mock_run):
    repository = GitRepository()

    repository_url = "https://github.com/user/my-project.git"
    destination = Path("tmp/my-project")

    result = repository.clone(
        repository_url=repository_url,
        destination=destination,
    )

    mock_run.assert_called_once_with(
        [
            "git",
            "clone",
            "--depth",
            "1",
            repository_url,
            str(destination),
        ],
        check=True,
    )

    assert result == destination