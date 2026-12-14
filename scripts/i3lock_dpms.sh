#!/bin/bash

# Locks the screen with i3lock: mutes audio, turns the display off after 20s while locked,
# and restores the previous DPMS timeouts and state on unlock or on HUP/INT/TERM.
# Usage: ./i3lock_dpms.sh   (needs i3lock, xset; calls mute.sh from the same directory)

# Save the current settings before they get modified.
dpms_query=$(xset q)
read -r standby suspend off < <(awk '/Standby:/ {print $2, $4, $6}' <<<"$dpms_query")
dpms_enabled=true
grep -q 'DPMS is Disabled' <<<"$dpms_query" && dpms_enabled=false

# Restore the DPMS timeouts and state saved above.
revert() {
  xset dpms "$standby" "$suspend" "$off"
  # Setting the timeouts may enable DPMS, so disable it afterwards.
  "$dpms_enabled" || xset -dpms
}
"$(dirname "$0")/mute.sh" &
trap revert HUP INT TERM
xset +dpms dpms 0 0 20
i3lock -n
revert
