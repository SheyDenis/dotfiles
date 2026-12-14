## dotfiles repo

Personal repo for dotfiles and general rc files.

## File Structure

### .claude

Claude Code files for working on this repo. The global ignore file, [`dotfiles/gitignore`](dotfiles/gitignore), keeps `plans/` and `settings.local.json` out of git.

- `skills/check-links/` - skill for reporting the state of the symlinks and of the files that are copied instead of linked.
- `skills/open-pr/` - skill for opening PRs: bumps the version and starts the PR title with it.

### aliases

Files containing shell aliases.

### configs

General config files.

### dotfiles

General dotfiles, linked into the home directory.

### env_scripts

Python package for checking and creating the symlinks. The directory READMEs list the commands to run.

### functions

Files containing shell functions.

### scripts

Standalone helper scripts (volume, screen locking, battery/disk monitors, status bar helpers, etc.).
Each script starts with a comment describing what it does and how to use it.

- `screenlayout/` - xrandr scripts for switching to a single-monitor layout.

### tools

Repo tooling.

- `get_project_version.py` - prints the version from `pyproject.toml`. The GitHub workflows use it for tagging releases.

## Development

The project uses [uv](https://docs.astral.sh/uv/). Install the dev dependencies with `uv sync`, then run the tasks with `uv run poe <task>`:

| Task            | Action                                                  |
|-----------------|---------------------------------------------------------|
| `check`         | Run the lint, format, type and complexity checks        |
| `pre-commit`    | Run all the pre-commit hooks on all files               |
| `lint`          | Lint with ruff, without changing anything               |
| `lint-shell`    | Lint the shell files with shellcheck                    |
| `fix-imports`   | Sort and fix the imports                                |
| `format`        | Format the code                                         |
| `format-shell`  | Format the shell files with shfmt                       |
| `fix`           | Apply the lint fixes (including imports), then format   |
| `typecheck`     | Type check with mypy                                    |
| `complexity`    | Check the code complexity with xenon                    |

`check`, `lint`, `lint-shell`, `typecheck` and `complexity` don't modify files. `fix-imports`, `format`, `format-shell` and `fix` do, and so can `pre-commit`, as some hooks fix what they find.

[`.pre-commit-config.yaml`](.pre-commit-config.yaml) defines the hooks. Their settings live in:

- [`ruff.toml`](ruff.toml) - linting, import sorting and formatting.
- [`mypy.ini`](mypy.ini) - type checking.
- [`.shellcheckrc`](.shellcheckrc) - shell linting. It isn't a pre-commit hook; the GitHub workflow runs `lint-shell`.
- `.pre-commit-config.yaml` and `pyproject.toml` - the xenon thresholds, as xenon has no config file. Keep both in sync.

### TODO
