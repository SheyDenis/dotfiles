# Scripts

Standalone helper scripts. Each script starts with a comment describing what it does and how to use it.

## Contents

| Script                              | Description                                                   |
|-------------------------------------|---------------------------------------------------------------|
| `headphonesbattery.sh`              | Print the headset battery level.                              |
| `i3lock_dpms.sh`                    | Lock with i3lock, mute audio and turn the display off sooner. |
| `is_connected.sh`                   | Print whether the network is reachable.                       |
| `lock_blank.sh`                     | Lock with mate-screensaver and turn the display off.          |
| `monthlybandwidth.sh`               | Print this month's bandwidth usage from vnstat.               |
| `mute.sh`                           | Mute playback on the default ALSA card.                       |
| `suspendlock.sh`                    | Mute, lock the session and suspend.                           |
| `volume.sh`                         | Raise, lower or mute the volume, with a feedback sound.       |
| `screenlayout/only_primary.sh`      | Keep only the active output, at a 32:9 or 21:9 resolution.    |
| `screenlayout/only_primary_21_9.sh` | Enable only `DisplayPort-1` at 3440x1440.                     |

## Usage

Run from the repository root. See [`env_scripts`](../env_scripts) for how the commands behave.

```bash
files=()
for f in scripts/*.sh scripts/screenlayout/*.sh; do
  files+=("$f:$HOME/.local/scripts/${f##*/}")
done
targets=(--files "${files[@]}")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

All scripts are linked directly into `~/.local/scripts/`, where the [i3 config](../configs/i3) expects them. `i3lock_dpms.sh` calls `mute.sh` from the same directory.
