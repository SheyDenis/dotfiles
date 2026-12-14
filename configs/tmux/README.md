# tmux Config

[tmux](https://github.com/tmux/tmux) settings that let the terminal's escape sequences and extended keys reach the applications running inside tmux.

## Requirements

tmux 3.3a or newer, on both Linux and Darwin (install with the package manager or `brew install tmux`). Older versions reject `allow-passthrough`.

The outer terminal must also support the features below, or the options have no effect.

## Settings

| Option                                         | Effect                                                                  |
|------------------------------------------------|-------------------------------------------------------------------------|
| `allow-passthrough on`                         | Lets applications send escape sequences (images, OSC 52 clipboard) through tmux to the outer terminal. |
| `focus-events on`                              | Forwards terminal focus in/out events to applications (e.g. Vim's autoread). |
| `extended-keys on`                             | Lets tmux receive modified keys such as `Ctrl+Enter` and `Shift+Enter`. |
| `terminal-features 'xterm*:extkeys'`           | Tells tmux that terminals named `xterm*` support extended keys.         |

## Contents

| Source (this directory) | Destination                |
|-------------------------|----------------------------|
| `tmux.conf`             | `~/.config/tmux/tmux.conf` |

The destination is the same on Linux and Darwin. tmux reads `~/.config/tmux/tmux.conf` since version 3.1, and `~/.tmux.conf` takes precedence if it exists.

## Usage

Run from the repository root. See [`env_scripts`](../../env_scripts) for how the commands behave.

```bash
targets=(--files "configs/tmux/tmux.conf:$HOME/.config/tmux/tmux.conf")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

Apply the config to a running server with `tmux source-file ~/.config/tmux/tmux.conf`. Some options only take effect for new sessions, so restart tmux if needed.
