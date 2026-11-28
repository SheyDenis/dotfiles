#!/bin/bash
# block-private.sh: Claude Code PreToolUse hook.
# Blocks access to markdown notes whose YAML frontmatter contains any of
# (case-insensitive, optional quotes around the value):
#   claude: private
#   private: true | 1 | yes
# Exit code 2 = deny the tool call; the stderr message is shown to Claude.

# Fail closed: without jq the file path can't be checked, so deny every call.
if ! command -v jq >/dev/null 2>&1; then
  echo "Blocked: jq is not installed, cannot check for private notes" >&2
  exit 2
fi

f=$(jq -r '.tool_input.file_path // empty')
[[ "$f" == *.[mM][dD] && -f "$f" ]] || exit 0

if awk '
  { sub(/\r$/, "") }                                   # tolerate CRLF line endings
  NR == 1 { if ($0 !~ /^---[[:space:]]*$/) exit; next } # no frontmatter -> allow
  /^---[[:space:]]*$/ { exit }                          # end of frontmatter
  {
    l = tolower($0)
    if (l ~ /^claude:[[:space:]]*["\047]?private["\047]?[[:space:]]*(#.*)?$/ ||
        l ~ /^private:[[:space:]]*["\047]?(true|1|yes)["\047]?[[:space:]]*(#.*)?$/) {
      found = 1; exit
    }
  }
  END { exit !found }
' "$f"; then
  echo "Blocked: $f is marked private" >&2
  exit 2
fi
exit 0
