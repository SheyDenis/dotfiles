#!/usr/bin/env python3
"""Check the state of the symlinks and copied files described by the repo's READMEs. Nothing is changed.

`check` runs the `check_links` command of every README that has one.
`compare` compares a file that is copied instead of linked with its source in the repo, masking personal values.
"""

import argparse
import difflib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT))

CHECK_COMMAND = 'python3 -m env_scripts.check_links "${targets[@]}"'
BASH_BLOCK = re.compile(r'^```bash\n(.*?)^```', re.MULTILINE | re.DOTALL)
LOG_LINE = re.compile(r'^\[[^]]*\]\[(\w+)\s*\]\[[^]]*\] (.*)$')
PLACEHOLDER = re.compile(r'<[a-z][a-z0-9_-]*>')
KEY_VALUE = re.compile(r'^(\s*[;#]?\s*([\w.-]+)\s*[=:]\s*)(.+)$')
SENSITIVE_KEY = re.compile(r'token|secret|passw|api.?key|extraheader|authorization|cookie|signingkey|email', re.IGNORECASE)
EMAIL = re.compile(r'[\w.+-]+@[\w-]+(\.[\w-]+)+')
URL_CREDENTIALS = re.compile(r'(\w+://)[^/\s"\']+@')
# `git@host` is the user of an SSH remote, not an email address.
SSH_REMOTE = re.compile(r'\bgit@[\w.-]+')
REDACTED = '<redacted>'


def tilde(text: str) -> str:
    """Replace the home directory with `~`."""
    return text.replace(str(Path.home()), '~')


def list_files() -> list[Path]:
    """Get the tracked and untracked files, skipping ignored ones such as those in `.venv`."""
    output = subprocess.run(
        ['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return sorted(REPO_ROOT / name for name in output.split('\0') if name and (REPO_ROOT / name).is_file())


def other_platform(text: str) -> str | None:
    """Get the platform a README is limited to, if it's not the current one."""
    platforms = set(re.findall(r'^## (Linux|Darwin)\s*$', text, re.MULTILINE))
    current = 'Darwin' if sys.platform == 'darwin' else 'Linux'
    if platforms and current not in platforms:
        return ', '.join(sorted(platforms))
    return None


def check_blocks(text: str) -> list[str]:
    """Get the bash blocks of a README that run the check command."""
    return [block for block in BASH_BLOCK.findall(text) if CHECK_COMMAND in (line.strip() for line in block.splitlines())]


def build_script(block: str) -> str:
    """Build a script from the lines that set up the targets, followed by the check command.

    Everything after the check command is dropped, as that is where `create_links` is.
    """
    lines = block.splitlines()
    setup = lines[: next(i for i, line in enumerate(lines) if line.strip() == CHECK_COMMAND)]
    if any('create_links' in line for line in setup):
        raise ValueError('create_links appears before the check command')
    return '\n'.join(['set -e -o pipefail', *setup, 'printf "%s\\0" "${targets[@]}" >"$TARGETS_FILE"', CHECK_COMMAND])


def run_block(block: str) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    """Run the check command of a bash block, also returning the arguments it was given."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        targets_file = Path(tmp_dir) / 'targets'
        result = subprocess.run(
            ['bash', '-c', build_script(block)],
            cwd=REPO_ROOT,
            env={**os.environ, 'TARGETS_FILE': str(targets_file), 'PYTHONDONTWRITEBYTECODE': '1'},
            check=False,
            capture_output=True,
            text=True,
        )
        targets = targets_file.read_text().split('\0')[:-1] if targets_file.exists() else []
    return result, targets


def covered_sources(arguments: list[str]) -> set[Path]:
    """Get the files in the repo that the `check_links` arguments cover, using its own parser."""
    from env_scripts.utils.links import add_target_arguments, get_targets  # noqa: PLC0415 - needs the path set above

    parser = argparse.ArgumentParser()
    add_target_arguments(parser)
    previous_dir = Path.cwd()
    os.chdir(REPO_ROOT)
    try:
        targets = get_targets(parser, parser.parse_args(arguments))
    finally:
        os.chdir(previous_dir)

    covered: set[Path] = set()
    for target in targets:
        src = Path(target.src)
        covered.update(src.rglob('*') if src.is_dir() else [src])
    return covered


def report_readme(readme: Path, block: str) -> tuple[str, set[Path]]:
    """Run and report a single README, returning its summary row and the files it covers."""
    name = readme.relative_to(REPO_ROOT)
    print(f'\n== {name}')
    try:
        result, arguments = run_block(block)
    except ValueError as e:
        print(f'refused to run: {e}')
        return f'{name}: NOT RUN', set()

    counts = {'ok': 0, 'missing': 0, 'ALERT': 0}
    for line in (result.stdout + result.stderr).splitlines():
        match = LOG_LINE.match(line)
        message = match.group(2) if match else line
        status = message.partition(':')[0]
        if status in counts:
            counts[status] += 1
        print(f'  {tilde(message)}')
    print(f'  exit status: {result.returncode}')

    # check_links exits with 1 for conflicts. Anything else means that the check itself broke.
    broken = result.returncode not in {0, 1} or (result.returncode == 1 and not counts['ALERT'])
    row = f'{name}: ok={counts['ok']} missing={counts['missing']} alert={counts['ALERT']}{' CHECK FAILED' if broken else ''}'
    return row, covered_sources(arguments) if arguments else set()


def check_readme(readme: Path, text: str, blocks: list[str], *, all_platforms: bool) -> tuple[list[str], set[Path]]:
    """Check a README that has the command, returning its summary rows and the files it accounts for."""
    platform = other_platform(text)
    if platform and not all_platforms:
        # Its files are accounted for, even though they are not checked here.
        return [f'{readme.relative_to(REPO_ROOT)}: SKIPPED, only for {platform}'], set(readme.parent.rglob('*'))

    reports = [report_readme(readme, block) for block in blocks]
    return [row for row, _ in reports], set().union(*(sources for _, sources in reports))


def print_section(title: str, items: list[str] | list[Path], empty: str = 'none') -> None:
    """Print a titled list."""
    print(f'\n== {title}')
    print('\n'.join(map(str, items)) or empty)


def check(*, all_platforms: bool) -> int:
    """Run `check_links` for every README that has the command."""
    rows: list[str] = []
    without_command: list[Path] = []
    covered: set[Path] = set()
    linking_dirs: set[Path] = set()

    files = list_files()

    for readme in (path for path in files if path.name == 'README.md'):
        text = readme.read_text()
        blocks = check_blocks(text)
        if not blocks:
            without_command.append(readme.relative_to(REPO_ROOT))
            continue

        linking_dirs.add(readme.parent)
        readme_rows, sources = check_readme(readme, text, blocks, all_platforms=all_platforms)
        rows.extend(readme_rows)
        covered.update(sources)

    uncovered = [
        path.relative_to(REPO_ROOT)
        for path in files
        if path.name != 'README.md' and path not in covered and linking_dirs.intersection(path.parents)
    ]
    print_section('Summary', rows, 'No README has a check_links command')
    print_section('READMEs without a runnable check_links command (read these for files that are not linked)', without_command)
    print_section('Files in linking directories that no check_links command covers', uncovered)
    return os.EX_OK


def value_state(name: str, value: str) -> str:
    """Describe what a placeholder was replaced with, without showing it."""
    if value == name:
        return 'NOT REPLACED: still the placeholder'
    if not value.strip():
        return 'EMPTY: removed without a value'
    return 'replaced'


def find_replacement(line: str, names: list[str], installed: list[str], used: set[int]) -> tuple[int, re.Match[str]] | None:
    """Find the unused installed line that is a template line with its placeholders replaced."""
    # Indentation is ignored here, as tools such as `git config` change it. It still shows up in the diff.
    pieces = re.split(f'({'|'.join(map(re.escape, names))})', line.strip())
    pattern = re.compile(''.join('(.*?)' if piece in names else re.escape(piece) for piece in pieces))
    return next(((i, m) for i, text in enumerate(installed) if i not in used and (m := pattern.fullmatch(text.strip()))), None)


def match_placeholders(template: list[str], installed: list[str], placeholders: set[str]) -> tuple[list[str], dict[str, str], set[str]]:
    """Undo the documented placeholder replacements in the installed lines.

    Returns the restored lines, the state of each placeholder found in the template and the values that replaced them.
    """
    restored = list(installed)
    states: dict[str, str] = {}
    values: set[str] = set()
    used: set[int] = set()

    for line in template:
        names = [name for name in PLACEHOLDER.findall(line) if name in placeholders]
        if not names:
            continue
        found = find_replacement(line, names, installed, used)
        if found is None:
            states.update(dict.fromkeys(names, 'NOT FOUND: its line was removed or changed in some other way, see the diff'))
            continue

        index, match = found
        used.add(index)
        indent = installed[index][: len(installed[index]) - len(installed[index].lstrip())]
        restored[index] = indent + line.strip()
        for name, value in zip(names, match.groups(), strict=True):
            states[name] = value_state(name, value)
            if states[name] == 'replaced':
                values.add(value.strip())

    return restored, states, values


def redact(line: str, values: set[str], keys: set[str]) -> str:
    """Mask personal values and anything that looks like a credential."""
    for value in sorted(values, key=len, reverse=True):
        line = re.sub(rf'(?<!\w){re.escape(value)}(?!\w)', REDACTED, line)

    match = KEY_VALUE.match(line)
    if match and (match.group(2).lower() in keys or SENSITIVE_KEY.search(match.group(2))) and not PLACEHOLDER.fullmatch(match.group(3)):
        line = match.group(1) + REDACTED

    line = URL_CREDENTIALS.sub(rf'\1{REDACTED}@', line)
    line = EMAIL.sub(lambda m: m.group(0) if SSH_REMOTE.fullmatch(m.group(0)) else REDACTED, line)
    return tilde(line)


def placeholder_keys(template: list[str], placeholders: set[str]) -> set[str]:
    """Get the keys of the lines that take a personal value."""
    return {
        match.group(2).lower()
        for line in template
        if (match := KEY_VALUE.match(line)) and placeholders.intersection(PLACEHOLDER.findall(line))
    }


def report_diff(template: list[str], restored: list[str], values: set[str], keys: set[str]) -> None:
    """Print the differences that the documented replacements don't explain, masking the installed lines."""
    diff = list(difflib.unified_diff(template, restored, 'repo', 'installed', lineterm='', n=2))
    changed = [line[0] for line in diff[2:] if line.startswith(('+', '-'))]
    print(f'other differences: {changed.count('+')} line(s) only in the installed file, {changed.count('-')} only in the repo file')
    print('\n'.join(diff[:2]))
    for line in diff[2:]:
        # Lines only in the repo are already public. Context lines are in both files.
        print(line[0] + redact(line[1:], values, keys) if line.startswith(('+', ' ')) else line)


def compare(src: Path, dst: Path, readme: Path) -> int:
    """Compare a copied file with its source, treating the placeholders named in the README as expected changes."""
    print(f'source:      {tilde(str(src))}')
    print(f'destination: {tilde(str(dst))}')

    if dst.is_symlink():
        print(f'destination is a SYMLINK to {tilde(str(dst.readlink()))}')
        if dst.resolve() == src.resolve():
            print('result: ALERT, it links to the repo file, so edits to it change the repo')
            return os.EX_OK
    if not dst.exists():
        print('result: NOT INSTALLED, the destination does not exist')
        return os.EX_OK

    try:
        template_text = src.read_text()
        installed_text = dst.read_text()
    except (OSError, UnicodeDecodeError) as e:
        print(f'result: COULD NOT COMPARE, {type(e).__name__} while reading')
        return 1

    documented = set(PLACEHOLDER.findall(readme.read_text()))
    placeholders = documented.intersection(PLACEHOLDER.findall(template_text))
    for name in sorted(documented - placeholders):
        print(f'warning: the README mentions {name}, which is not in the source. Check that the repo file has no real value in its place')

    template = template_text.splitlines()
    restored, states, values = match_placeholders(template, installed_text.splitlines(), placeholders)
    print('placeholders:' if placeholders else 'placeholders: none documented')
    for name in sorted(placeholders):
        print(f'  {name}: {states[name]}')

    if template_text.splitlines() != restored:
        report_diff(template, restored, values, placeholder_keys(template, placeholders))
    elif template_text.endswith('\n') == installed_text.endswith('\n'):
        print('other differences: none')
    else:
        print('other differences: only the newline at the end of the file')
    return os.EX_OK


def main() -> int:
    """Run the selected command, returning the exit status."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    check_parser = commands.add_parser('check', help='run check_links for every README that has the command')
    check_parser.add_argument('--all-platforms', action='store_true', help='also check READMEs that are only for another platform')
    compare_parser = commands.add_parser('compare', help='compare a copied file with its source in the repo')
    compare_parser.add_argument('src', type=Path, help='file in the repo')
    compare_parser.add_argument('dst', type=Path, help='installed copy')
    compare_parser.add_argument('--readme', type=Path, help='README that documents the copy (default: the one next to src)')
    args = parser.parse_args()

    if args.command == 'check':
        return check(all_platforms=args.all_platforms)

    src = (REPO_ROOT / args.src).resolve()
    if not src.is_relative_to(REPO_ROOT):
        # Lines from the source are printed unmasked.
        parser.error('src must be a file in the repo')
    readme = REPO_ROOT / args.readme if args.readme else src.parent / 'README.md'
    return compare(src, args.dst.expanduser(), readme)


if __name__ == '__main__':
    sys.exit(main())
