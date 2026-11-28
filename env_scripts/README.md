# env_scripts

Python package for checking and creating the symlinks to the files in this repository. It only needs the standard library.

## Contents

| File                 | Description                                                     |
|----------------------|-----------------------------------------------------------------|
| `check_links.py`     | Check symlinks, without changing anything.                      |
| `create_links.py`    | Check symlinks, then create the missing ones.                   |
| `utils/argparse.py`  | Base argument parser.                                           |
| `utils/constants.py` | Shared constants.                                               |
| `utils/links.py`     | Parsing link targets, checking symlinks and creating them.      |
| `utils/logger.py`    | Logger setup.                                                   |

## Usage

Run from the repository root:

```bash
python3 -m env_scripts.check_links [--dirs SRC:DST ...] [--files SRC:DST ...] [--trees SRC:DST ...]
python3 -m env_scripts.create_links [--dirs SRC:DST ...] [--files SRC:DST ...] [--trees SRC:DST ...] [--no-dry-run]
```

At least one of `--dirs`, `--files` and `--trees` is required. `SRC` is the path in this repository, and `DST` is where the symlink goes. A directory in `--dirs` is linked as a whole. Relative paths are resolved from the current directory.

| Destination                         | `check_links`    | `create_links`                      |
|-------------------------------------|------------------|-------------------------------------|
| Missing                             | Reported         | Linked, creating parent directories |
| Symlink to the source               | Reported as `ok` | Left as is                          |
| Symlink elsewhere, or not a symlink | `ALERT`          | `ALERT`, left as is                 |

`--trees` links every file under `SRC`, at any depth, to the same relative path under `DST`. The directories themselves are not linked. `DST`, and every directory below it on the way to a file, must be a directory or missing. If one is a symlink or a file, that is an `ALERT`. A `SRC` that is not a directory is skipped with a warning.

A source in `--dirs` or `--files` that does not exist, or does not match its option, is also an `ALERT`. After any `ALERT` the exit status is 1. The other targets are still processed.

`create_links` runs as a dry run unless `--no-dry-run` is given. Both commands accept `--logger-level-debug`. `check_links` also accepts the dry run flags, which have no effect on it.
