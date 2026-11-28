---
name: check-links
description: Report whether this dotfiles repo is correctly installed on this machine. Runs the `check_links` command from every README that has one, and compares the files that are copied instead of linked (such as `gitconfig`) with the repo. Use whenever the user asks about the status of their links, symlinks or dotfiles, e.g. "check links", "is everything linked?", "what's missing on this machine?", "has my gitconfig drifted?" or "diff my installed configs against the repo", even if they don't mention READMEs or `check_links`. Only reports. It does not create or fix links.
---

# check-links

Report the state of everything the repo's READMEs say to install. This is read-only: don't create, fix, copy or delete anything. If something needs fixing, say what, and let the user decide.

The READMEs are the source of truth. Don't rely on a remembered list of directories, files or destinations.

## 1. Check the links

From the repo root:

```bash
python3 .claude/skills/check-links/scripts/links_status.py check
```

This finds the READMEs, including untracked ones, and runs each one's `check_links` command.

Don't run the READMEs' bash blocks yourself. They go on to run `create_links --no-dry-run`, which changes the home directory. The script drops everything after the check command.

The statuses mean:

- `ok`: linked correctly.
- `missing`: nothing at the destination. `check_links` exits with 0 for this, so don't go by the exit status.
- `ALERT`: something else is at the destination, or the source is wrong.
- `CHECK FAILED` or `NOT RUN`: the check itself didn't work, so the state is unknown. Show the error, and don't count the directory as fine.

READMEs for another platform are skipped. Pass `--all-platforms` only if the user asks for them.

## 2. Find the files that are not linked

Which files are copied instead of linked is only written in prose. The script's last two lists show where to look: READMEs without a `check_links` command, and files that no command covers. Read each of those READMEs, plus the README of each uncovered file. A file counts if its README says it isn't linked, or says to copy or install it. Get its destination from the README too.

Some READMEs in the first list, such as the root one, don't install anything. If an uncovered file has no explanation in its README, report it as undocumented, as the README or its command probably needs an update.

## 3. Compare each of those files

```bash
python3 .claude/skills/check-links/scripts/links_status.py compare <file in repo> <destination>
```

For example, `compare dotfiles/gitconfig ~/.gitconfig`. It uses the README next to the source. Pass `--readme <path>` if another one documents the file.

The script reports whether each placeholder named in the README was replaced, then shows a diff of all other changes.

The installed copies hold personal values (name, email, key ID, location), which is why they aren't linked. Use only the script's output, which masks them. Don't `cat`, `diff`, `grep` or read the installed files, also not to explain a difference. If the masked output isn't enough, say so and let the user look. If the script can't read a file, report that without using `sudo` or another way around it. The masking is pattern based, so if something personal or secret still shows up in a diff, don't repeat it.

Check the README's other claims about the copy where this can be done without reading its contents, such as the file mode in an `install -m 644` command (`stat -c %a <destination>`).

## 4. Summarize

Give the summary in your reply, not in a file. Lead with a one-line verdict, then use this layout:

**Linked files**

| README | ok | missing | alert |
|--------|----|---------|-------|

One row per checked README, with the totals in the last row. Mention skipped READMEs in one line below the table.

**Needs attention**: every `ALERT`, failed check and missing link, with the destination and what's wrong. If all of a README's links are missing, say that it looks like it isn't installed on this machine, in one line instead of listing every file. That's often on purpose (hardware or tools this machine doesn't have), unlike a directory that's only partly linked. Leave the section out if there's nothing to report.

**Copied files**

| File | Destination | Documented changes | Other differences |
|------|-------------|--------------------|-------------------|

For "Documented changes", say whether all the placeholders were replaced, and name any that weren't. "Not installed" is its own result. Below the table, describe the other differences of each file: what was added, removed or changed, with short masked excerpts where they help. Say which side has each line. Don't guess which side is right, since a difference can be a local tweak or a repo change that was never copied over.

End with anything undocumented or inconsistent that you found in the READMEs.
