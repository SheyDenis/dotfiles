# Conky Configs

[Conky](https://github.com/brndnmtthws/conky) system monitor, shown in the top right corner. It displays load, temperatures, networking, file systems and top processes.

## Linux

### Files location

```
~/
```

### Contents

| Source (this directory) | Destination  |
|-------------------------|--------------|
| `conkyrc`               | `~/.conkyrc` |

### Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
targets=(--files "configs/conky/conkyrc:$HOME/.conkyrc")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

### Notes

- Needs `sensors` (lm_sensors), `jq` and `hddtemp`.
- Sensor chip names, disk devices and mount points are hardcoded. Adjust them for each machine.
