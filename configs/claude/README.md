# Claude Code Configs

## Linux

### Files location

```
~/.claude/
```

### Contents

| Source (this directory) | Destination                  |
|-------------------------|------------------------------|
| `CLAUDE.md`             | `~/.claude/CLAUDE.md`        |
| `settings.json`         | `~/.claude/settings.json`    |
| `statusline.sh`         | `~/.claude/statusline.sh`    |
| `hooks/<path>`          | `~/.claude/hooks/<path>`     |
| `skills/<name>`         | `~/.claude/skills/<name>`    |
| `rules/<path>`          | `~/.claude/rules/<path>`     |

### Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
src_dir="configs/claude"
dst_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

# Top level files.
files=()
for name in CLAUDE.md settings.json statusline.sh; do
  files+=("$src_dir/$name:$dst_dir/$name")
done

# Skills have no hierarchy, so each one is linked as a directory.
dirs=()
for f in "$src_dir"/skills/*; do
  dirs+=("$f:$dst_dir/skills/${f##*/}")
done

# Hooks and rules can be nested, so only their files are linked.
trees=(
  "$src_dir/hooks:$dst_dir/hooks"
  "$src_dir/rules:$dst_dir/rules"
)

targets=(--files "${files[@]}" --dirs "${dirs[@]}" --trees "${trees[@]}")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

There is one link for each top level file and each skill. In `hooks/` and `rules/` there is one link per file, at any depth. Their directories are created in the destination, and must not be symlinks or files there. Set `CLAUDE_CONFIG_DIR` to use a destination other than `~/.claude`.

New hooks, rules or skills added to this directory are picked up by rerunning the commands.
