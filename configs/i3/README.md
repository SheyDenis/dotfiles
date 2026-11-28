# i3 Configs

## Linux

### Contents

| Source (this directory) | Destination                 |
|-------------------------|-----------------------------|
| `config`                | `~/.config/i3/config`       |
| `i3blocks_config`       | `~/.config/i3blocks/config` |

### Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
targets=(--files
  "configs/i3/config:$HOME/.config/i3/config"
  "configs/i3/i3blocks_config:$HOME/.config/i3blocks/config"
)

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

### Dependencies

- Scripts from [`scripts/`](../../scripts) in `~/.local/scripts/`: `volume.sh`, `i3lock_dpms.sh` and `screenlayout/only_primary.sh` (placed directly in that directory).
- The i3blocks block scripts in `~/.config/i3blocks/scripts/`. They are not part of this repository.
- Programs started or bound by `config`, such as `ulauncher`, `playerctl`, `xss-lock`, `xautolock`, `numlockx`, `conky`, `variety` and some MATE utilities.

### Notes

Output names (`DisplayPort-0`), the network interface (`eno1`) and the temperature sensor chip are hardcoded. Adjust them for each machine.
