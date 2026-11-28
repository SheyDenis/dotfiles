"""Check the symlinks of directories and files, without changing anything.

Exits with status 1 if any destination conflicts. A missing destination is not a conflict.
"""

import os
import sys

from .utils.argparse import get_base_parser
from .utils.links import LinkStatus, add_target_arguments, check_links, get_targets


def main() -> int:
    """Check the symlinks, returning the exit status."""
    parser = get_base_parser(prog='python3 -m env_scripts.check_links', description=__doc__)
    add_target_arguments(parser)
    targets = get_targets(parser, parser.parse_args())

    if LinkStatus.CONFLICT in check_links(targets):
        return 1
    return os.EX_OK


if __name__ == '__main__':
    sys.exit(main())
