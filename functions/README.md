# Functions

Optional, tool specific shell functions. General functions are in [`dotfiles/functions`](../dotfiles/functions).

## Contents

| File      | Function                                            | Description                                                                                  |
|-----------|-----------------------------------------------------|----------------------------------------------------------------------------------------------|
| `brew`    | `brew-check-linked <formula>`                       | Check whether a Homebrew formula is linked.                                                  |
| `docker`  | `docker-copy-to-container <id> <file>...`           | Copy files to `/tmp` in a container.                                                         |
| `npm`     | `npm-get-version`                                   | Placeholder, only runs `ls`.                                                                 |
| `npm`     | `npm-update-package`                                | Placeholder, only runs `ls`.                                                                 |
| `openssl` | `openssl-download-server-certificate <host> [port]` | Append the server's certificates to `<host>.pem` (default port 443).                         |
| `openssl` | `openssl-show-certificate <path>`                   | Print a certificate as text.                                                                 |
| `openssl` | `openssl-show-certificate-chain <path> [option]...` | Print the certificates in a chain file. Options are passed to `openssl pkcs7`, e.g. `-text`. |

## Usage

Run from the repository root. See [`env_scripts`](../env_scripts) for how the commands behave.

```bash
targets=(--dirs "functions:$HOME/.local/functions/dotfiles_functions")

# Check the links, without changing anything.
python3 -m env_scripts.check_links "${targets[@]}"

# Create the missing links.
python3 -m env_scripts.create_links "${targets[@]}" --no-dry-run
```

This links the whole directory. `~/.functions` sources the files in it, except `*.md` files.
