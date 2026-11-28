# i3status Config

[i3status](https://i3wm.org/i3status/) settings. The tracked [i3 config](../i3) uses i3blocks for the bar instead.

## Contents

| Source (this directory) | Destination |
|-------------------------|-------------|
| `config` | `~/.config/i3status/config` |

## Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
targets=(--files "configs/i3status/config:$HOME/.config/i3status/config")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

## Notes

The VPN interface (`tun0`) and CPU temperature sensor path are hardcoded. Adjust them for each machine.
