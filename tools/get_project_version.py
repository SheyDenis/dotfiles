"""Print the project version from `pyproject.toml`."""

import tomllib
from pathlib import Path


def get_project_root() -> Path:
    """Return the root directory of the repository."""
    return Path(__file__).resolve().parent.parent


def print_project_version() -> None:
    """Print the project version to stdout."""
    with (get_project_root() / 'pyproject.toml').open('rb') as fh:
        data = tomllib.load(fh)
    print(data['project']['version'])


if __name__ == '__main__':
    print_project_version()
