# Redshift Config

[Redshift](https://github.com/jonls/redshift) screen color temperature settings.

## Contents

| Source (this directory) | Destination               |
|-------------------------|---------------------------|
| `redshift.conf`         | `~/.config/redshift.conf` |

## Usage

This file is not linked, so that your location stays out of the repository. Copy it from the repository root, then replace the `<latitude>` and `<longitude>` placeholders in the copy.

```bash
# -n keeps an existing file.
cp -n configs/redshift/redshift.conf "$HOME/.config/redshift.conf"
```
