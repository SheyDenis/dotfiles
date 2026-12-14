# VS Code Configs

## Files location

| Platform                      | Directory                                      |
|-------------------------------|------------------------------------------------|
| Linux (VSCodium, the default) | `~/.config/VSCodium/User/`                     |
| Linux (Code - OSS)            | `~/.config/Code - OSS/User/`                   |
| Linux (Code)                  | `~/.config/Code/User/`                         |
| Darwin (Code)                 | `~/Library/Application Support/Code/User/`     |
| Darwin (VSCodium)             | `~/Library/Application Support/VSCodium/User/` |

The usage commands link into the Linux VSCodium directory, or the Darwin one on a Mac. For another one, change `dst_dir`.

The `.darwin.json` files are the macOS variants (`cmd` key bindings and Homebrew paths). Keep both variants in sync when changing a setting or key binding.

## Contents

| Source (this directory)   | Destination (in the directory above)   |
|---------------------------|----------------------------------------|
| `settings.json`           | `settings.json` (Linux)                |
| `settings.darwin.json`    | `settings.json` (Darwin)               |
| `keybindings.json`        | `keybindings.json` (Linux)             |
| `keybindings.darwin.json` | `keybindings.json` (Darwin)            |
| `tasks.json`              | `tasks.json`                           |
| `snippets/<name>`         | `snippets/dotfiles_<name>`             |

`tasks.json` defines format and lint tasks for the current file. The Python tools run from the workspace's `.venv`, and some of them read their config from `~/git/`.

## Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
dst_dir="$HOME/.config/VSCodium/User"
suffix=""
if [[ "$(uname)" == Darwin ]]; then
  dst_dir="$HOME/Library/Application Support/VSCodium/User"
  suffix=".darwin"
fi
files=(
  "configs/vscode/settings$suffix.json:$dst_dir/settings.json"
  "configs/vscode/keybindings$suffix.json:$dst_dir/keybindings.json"
)
for f in configs/vscode/tasks.json configs/vscode/snippets/*; do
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
