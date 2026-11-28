"""Check the symlinks of directories and files, then create the missing ones.

Conflicting destinations are never changed, and make the script exit with status 1.
Runs as a dry run unless --no-dry-run is given.
"""

import os
import sys

from .utils.argparse import get_base_parser
from .utils.links import LinkStatus, add_target_arguments, check_links, create_link, get_targets


def main() -> int:
    """Check the symlinks and create the missing ones, returning the exit status."""
    parser = get_base_parser(prog='python3 -m env_scripts.create_links', description=__doc__)
    add_target_arguments(parser)
    args = parser.parse_args()
    targets = get_targets(parser, args)

    success: bool = True
    for target, status in zip(targets, check_links(targets), strict=True):
        if status == LinkStatus.CONFLICT:
            success = False
        elif status == LinkStatus.MISSING:
            success &= create_link(target, dry_run=args.dry_run)

    return os.EX_OK if success else 1


if __name__ == '__main__':
    sys.exit(main())
