# Kernel Module Options

## Contents

| Source (this directory) | Destination                 | Description                                   |
|-------------------------|-----------------------------|-----------------------------------------------|
| `wifi.conf`             | `/etc/modprobe.d/wifi.conf` | Disables ASPM for the `mt7921e` Wi-Fi driver. |

## Usage

This is hardware specific, so only install it on machines that use the `mt7921e` driver. Copy it from the repository root, then reboot.

```bash
sudo install -m 644 configs/modprobe/wifi.conf /etc/modprobe.d/wifi.conf
```
