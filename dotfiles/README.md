# Dotfiles

Each file here is installed as `~/.<name>`.

## Contents

| File           | Description                                                                                          |
|----------------|------------------------------------------------------------------------------------------------------|
| `aliases`      | General aliases. Also loads the files under `~/.local/aliases`.                                      |
| `bash_profile` | Login shell setup: loads `.profile` and `.bashrc`, and adds the JetBrains Toolbox scripts to `PATH`. |
| `bashrc`       | Interactive bash setup: `PATH`, prompt, completion and history.                                      |
| `functions`    | General functions (`blink`, `notify`). Also loads the files under `~/.local/functions`.              |
| `gitconfig`    | Git config. Replace the `<name>`, `<email>` and `<signingkey>` placeholders.                         |
| `gitignore`    | Global git ignore rules.                                                                             |
| `inputrc`      | Readline settings, mostly for completion.                                                            |
| `profile`      | Default browser, desktop environment, editor and pager.                                              |
| `tmux.conf`    | tmux key bindings, status bar and clipboard integration.                                             |
| `vimrc`        | Vim UI, search and swap file settings.                                                               |
| `xbindkeysrc`  | Mouse button bindings for a Logitech G604.                                                           |

## Usage

Run from the repository root. See [`env_scripts`](../env_scripts) for how the commands behave.

```bash
files=()
for f in dotfiles/*; do
  case "$f" in
    *.md | */gitconfig) continue ;;
  esac
  files+=("$f:$HOME/.${f##*/}")
done
targets=(--files "${files[@]}")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

`gitconfig` is not linked, so that your name, email and signing key stay out of the repository. Copy it to `~/.gitconfig` and replace the placeholders. Commits and tags are signed by default, so `<signingkey>` must be the ID of your GPG key.
