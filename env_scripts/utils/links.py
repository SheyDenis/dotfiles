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
    # Destination root of the tree the target belongs to. The root, and the directories below it, must not be symlinks.
    tree_root: str | None = None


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


def __parse_tree(value: str) -> LinkTarget:
    return __parse_target(value, TargetType.DIRECTORY)


def __expand_tree(tree: LinkTarget) -> list[LinkTarget]:
    """Get a file target for every file in a tree, keeping the relative paths."""
    src_root = Path(tree.src)
    if not src_root.is_dir():
        # Not an error, as git does not keep empty directories.
        logger.warning('skipping tree: [%s] is not an existing directory', tree.src)
        return []

    return [
        LinkTarget(src=str(src), dst=str(Path(tree.dst) / src.relative_to(src_root)), type_=TargetType.FILE, tree_root=tree.dst)
        for src in sorted(src_root.rglob('*'))
        if src.is_file()
    ]


def __find_invalid_parent(target: LinkTarget) -> Path | None:
    """Find the topmost directory, from the tree root down, that is a symlink or not a directory."""
    if target.tree_root is None:
        return None

    for parent in reversed(Path(target.dst).parents):
        if parent.is_relative_to(target.tree_root) and (parent.is_symlink() or (parent.exists() and not parent.is_dir())):
            return parent
    return None


def add_target_arguments(parser: ArgumentParser) -> None:
    """Add the --dirs, --files and --trees arguments."""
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
    parser.add_argument(
        '--trees',
        nargs='+',
        action='extend',
        default=[],
        type=__parse_tree,
        metavar='SRC:DST',
        help='Directory trees, linking each file in SRC to the same relative path in DST',
    )


def get_targets(parser: ArgumentParser, args: Namespace) -> list[LinkTarget]:
    """Get the parsed targets, exiting with a parser error if no arguments for them were given."""
    if not (args.dirs or args.files or args.trees):
        parser.error('At least one of --dirs, --files or --trees is required')
    return [*args.dirs, *args.files, *(target for tree in args.trees for target in __expand_tree(tree))]


def check_link(target: LinkTarget) -> LinkStatus:
    """Check the destination of a single target and log the result. Nothing is changed."""
    src_exists = Path(target.src).is_dir() if target.type_ == TargetType.DIRECTORY else Path(target.src).is_file()
    if not src_exists:
        logger.error('ALERT: source [%s] is not an existing %s', target.src, target.type_.value)
        return LinkStatus.CONFLICT

    # Checked before the destination, which would otherwise be resolved through the invalid parent.
    invalid_parent = __find_invalid_parent(target)
    if invalid_parent is not None:
        logger.error('ALERT: cannot link [%s], [%s] is a symlink or not a directory', target.dst, invalid_parent)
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
