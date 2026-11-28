"""Common utilities for checking and creating symlinks."""

import os
from argparse import ArgumentParser, ArgumentTypeError, Namespace
from enum import Enum, StrEnum
from pathlib import Path
from typing import NamedTuple

from .logger import get_logger

logger = get_logger()


class TargetType(StrEnum):
    """The kind of path being linked."""

    DIRECTORY = 'directory'
    FILE = 'file'


class LinkStatus(Enum):
    """The state of a link destination."""

    LINKED = 'linked'  # The destination is a symlink to the source.
    MISSING = 'missing'  # Nothing exists at the destination.
    CONFLICT = 'conflict'  # The destination, or the source, needs to be fixed by hand.


class LinkTarget(NamedTuple):
    """A symlink to create at `dst`, pointing to `src`."""

    src: str
    dst: str
    type_: TargetType


def __normalize_path(path: str) -> str:
    # Not `Path.resolve()`, which would follow symlinks.
    return os.path.abspath(Path(path).expanduser())  # noqa: PTH100


def __parse_target(value: str, type_: TargetType) -> LinkTarget:
    src, separator, dst = value.partition(':')
    if not separator or not src or not dst:
        raise ArgumentTypeError(f'Expected SRC:DST, got [{value}]')
    return LinkTarget(src=__normalize_path(src), dst=__normalize_path(dst), type_=type_)


def __parse_dir_target(value: str) -> LinkTarget:
    return __parse_target(value, TargetType.DIRECTORY)


def __parse_file_target(value: str) -> LinkTarget:
    return __parse_target(value, TargetType.FILE)


def add_target_arguments(parser: ArgumentParser) -> None:
    """Add the --dirs and --files arguments."""
    parser.add_argument(
        '--dirs',
        nargs='+',
        action='extend',
        default=[],
        type=__parse_dir_target,
        metavar='SRC:DST',
        help='Directories, each linked as a whole from DST to SRC',
    )
    parser.add_argument(
        '--files',
        nargs='+',
        action='extend',
        default=[],
        type=__parse_file_target,
        metavar='SRC:DST',
        help='Files, each linked from DST to SRC',
    )


def get_targets(parser: ArgumentParser, args: Namespace) -> list[LinkTarget]:
    """Get the parsed targets, exiting with a parser error if there are none."""
    targets: list[LinkTarget] = [*args.dirs, *args.files]
    if not targets:
        parser.error('At least one of --dirs or --files is required')
    return targets


def check_link(target: LinkTarget) -> LinkStatus:
    """Check the destination of a single target and log the result. Nothing is changed."""
    src_exists = Path(target.src).is_dir() if target.type_ == TargetType.DIRECTORY else Path(target.src).is_file()
    if not src_exists:
        logger.error('ALERT: source [%s] is not an existing %s', target.src, target.type_.value)
        return LinkStatus.CONFLICT

    if Path(target.dst).is_symlink():
        if os.path.realpath(target.dst) == os.path.realpath(target.src):
            logger.info('ok: [%s] already links to [%s]', target.dst, target.src)
            return LinkStatus.LINKED
        logger.error(
            'ALERT: [%s] is a symlink to a different location: [%s] (expected [%s])', target.dst, Path(target.dst).readlink(), target.src
        )
        return LinkStatus.CONFLICT

    if Path(target.dst).exists():
        logger.error('ALERT: [%s] exists and is not a symlink', target.dst)
        return LinkStatus.CONFLICT

    logger.info('missing: [%s] is not linked to [%s]', target.dst, target.src)
    return LinkStatus.MISSING


def check_links(targets: list[LinkTarget]) -> list[LinkStatus]:
    """Check each target, returning the statuses in the same order."""
    return [check_link(target) for target in targets]


def create_link(target: LinkTarget, *, dry_run: bool) -> bool:
    """Create a symlink, and its parent directories, at a missing destination."""
    if dry_run:
        logger.info('dry run, would link: [%s] -> [%s]', target.dst, target.src)
        return True

    try:
        Path(target.dst).parent.mkdir(parents=True, exist_ok=True)
        Path(target.dst).symlink_to(target.src, target_is_directory=target.type_ == TargetType.DIRECTORY)
    except OSError as e:
        logger.error('ALERT: failed to link [%s] -> [%s]: %s', target.dst, target.src, e)
        return False

    logger.info('linked: [%s] -> [%s]', target.dst, target.src)
    return True
