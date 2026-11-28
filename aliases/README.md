# Aliases

Optional, tool specific shell aliases. General aliases are in [`dotfiles/aliases`](../dotfiles/aliases).

## Contents

| File     | Description                                                                   |
|----------|-------------------------------------------------------------------------------|
| `brew`   | Homebrew shortcuts for listing, updating, upgrading and cleaning up.          |
| `git`    | List and delete local branches whose upstream is gone. Supports bash and zsh. |
| `pipenv` | Clean or refresh the current pipenv virtual environment.                      |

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
