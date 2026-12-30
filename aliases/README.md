# Aliases

Optional, tool specific shell aliases. General aliases are in [`dotfiles/aliases`](../dotfiles/aliases).

## Contents

| File     | Description                                                                   |
|----------|-------------------------------------------------------------------------------|
| `brew`   | Homebrew shortcuts for listing, updating, upgrading and cleaning up.          |
| `claude` | Print the Claude Code version, or update it. Needs an npm global install.     |
| `git`    | List and delete local branches whose upstream is gone. Supports bash and zsh. |
| `pipenv` | Clean or refresh the current pipenv virtual environment.                      |
| `poetry` | Create, install, activate and update a poetry environment, and update poetry. |
| `uv`     | Create, sync, activate and update a uv environment, and update uv.            |

`brew-upgrade` uses the `notify` function from [`dotfiles/functions`](../dotfiles/functions).

## Usage

Run from the repository root. See [`env_scripts`](../env_scripts) for how the commands behave.

```bash
targets=(--dirs "aliases:$HOME/.local/aliases/dotfiles_aliases")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

This links the whole directory. `~/.aliases` sources the files in it, except `*.md` files.
