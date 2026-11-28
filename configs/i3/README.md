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
- The [i3blocks scripts](#i3blocks-scripts) in `~/.config/i3blocks/scripts/`. They are not part of this repository.
- Programs started or bound by `config`, such as `ulauncher`, `playerctl`, `xss-lock`, `xautolock`, `numlockx`, `conky`, `variety` and some MATE utilities.

### i3blocks scripts

Download these from [i3blocks-contrib](https://github.com/vivien/i3blocks-contrib) into `~/.config/i3blocks/scripts/`, then make them executable with `chmod +x`. The links point to a fixed commit.

| Script         | Download                                                                                                                                     | Needs                    |
|----------------|----------------------------------------------------------------------------------------------------------------------------------------------|--------------------------|
| `bandwidth`    | [bandwidth](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/bandwidth/bandwidth)          |                          |
| `calendar`     | [calendar](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/calendar/calendar)             | `yad` (popup)            |
| `cpu_usage`    | [cpu_usage](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/cpu_usage/cpu_usage)          | `mpstat` (sysstat)       |
| `disk`         | [disk](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/disk/disk)                         |                          |
| `disk-io`      | [disk-io](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/disk-io/disk-io)                | `iostat` (sysstat)       |
| `load_average` | [load_average](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/load_average/load_average) |                          |
| `memory`       | [memory](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/memory/memory)                   |                          |
| `nm-vpn`       | [nm-vpn](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/nm-vpn/nm-vpn)                   | `nmcli` (NetworkManager) |
| `temperature`  | [temperature](https://raw.githubusercontent.com/vivien/i3blocks-contrib/9d66d81da8d521941a349da26457f4965fd6fcbd/temperature/temperature)    | `sensors` (lm_sensors)   |

- `load_average`: to turn red at 75% of the CPU count instead of 100%, change the `cpus=` line to `cpus="$[ $(nproc) - $[ $(nproc) / 4 ] ]"`.
- `keyboard_layout`: used by `i3blocks_config`, but not in i3blocks-contrib and has no download source. It needs to print the current keyboard layout (`US` or `IL`).

### Notes

Output names (`DisplayPort-0`), the network interface (`eno1`) and the temperature sensor chip are hardcoded. Adjust them for each machine.
