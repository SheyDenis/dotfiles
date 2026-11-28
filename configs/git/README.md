# Git Configs

## Contents

| Source (this directory)         | Destination                        |
|---------------------------------|------------------------------------|
| `templates/hooks/pre-commit.sh` | `~/git/templates/hooks/pre-commit` |

## Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
targets=(--files "configs/git/templates/hooks/pre-commit.sh:$HOME/git/templates/hooks/pre-commit")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

[`dotfiles/gitconfig`](../../dotfiles/gitconfig) sets `~/git/templates/` as the template directory, so new and cloned repositories get the hook. Run `git init` in an existing repository to add it. This does not overwrite an existing hook.

## pre-commit hook

1. Sources the repository's `.env` file, if there is one.
2. Runs `pre-commit` with each of these configs that exists:
   - `<repo>/.pre-commit-config.yaml`
   - `<repo>/.personal-pre-commit-config.yml`
   - `~/git/pre-commit-config.yaml`
3. Rejects new files with non-ASCII names, unless `hooks.allownonascii` is `true`.
4. Rejects whitespace errors.
