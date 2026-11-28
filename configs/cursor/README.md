# Cursor Configs

## Darwin

### Files location

```
~/Library/Application\ Support/Cursor/User/
```

### Contents

| Source (this directory) | Destination (in the directory above) |
|-------------------------|--------------------------------------|
| `keybindings.json`      | `keybindings.json`                   |
| `settings.json`         | `settings.json`                      |
| `snippets/<name>`       | `snippets/dotfiles_<name>`           |

### Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
dst_dir="$HOME/Library/Application Support/Cursor/User"
files=()
for f in configs/cursor/{keybindings.json,settings.json} configs/cursor/snippets/*; do
  name="${f##*/}"
  case "$f" in
    */snippets/*) name="snippets/dotfiles_$name" ;;
  esac
  files+=("$f:$dst_dir/$name")
done
targets=(--files "${files[@]}")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

New snippet files are picked up by rerunning the commands.
