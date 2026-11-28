# vifm Config

[vifm](https://vifm.info) file manager settings, close to the default `vifmrc`.

## Contents

| Source (this directory) | Destination |
|-------------------------|-------------|
| `vifmrc` | `~/.config/vifm/vifmrc` |

## Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
targets=(--files "configs/vifm/vifmrc:$HOME/.config/vifm/vifmrc")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```
