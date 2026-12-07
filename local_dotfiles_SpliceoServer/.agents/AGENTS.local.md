# Spliceo server (UMich MiServer VM) — Machine-Specific Notes

## Key Facts

- **This is the Spliceo server** (`spliceov1.miserver.it.umich.edu`). It hosts the production Spliceo web app, and new sites are trialed here too.
- **OS**: Ubuntu 22.04, 8 cores, ~15 GB RAM, `/home` is 20 GB.
- **sudo needs the user's password** (they have `sudo (ALL) ALL` via MCommunity group `OligoDesignGroup`; logged to `/var/log/sudo.log`). Agents can't sudo non-interactively, so ask the user to run sudo commands with `!`. `benfair` is not in the `docker` group.
- **Production SpliceO app runs here.** Docker: host :80 → nginx inside the container → gunicorn/Django + celery, all run by another lab member. Files are in root-owned `/opt/spliceo` and `/srv/spliceo`. Don't change it without agreement. Details and plans for a second site: `brain/memory/reference/spliceo-miserver-hosting.md`.
- **Login shell**: bash. zsh is not installed. tmux 3.2a, vim, python3 are system-installed.
- **Not a SLURM/HPC machine**: run things directly.
- **GitHub**: `gh` lives in `~/.local/bin` (user install, logged in as `bfairkun` over HTTPS). git uses it as the credential helper via `.gitconfig_local`. There's no SSH key.

## Agent Reference

| Key | Value |
|---|---|
| `MACHINE` | Spliceo server (UMich MiServer VM) |
| `HOSTNAME_VERIFY` | `hostname` matches `spliceov1*` |
| `BRAIN_PATH` | `~/brain` |
| `PROJECTS_DIR` | `~/` |
| `SLURM_ACCOUNT` | n/a |

## Local Clipboard

`pbcopy_to_local` is in PATH (`~/bin/`). It pipes stdin over the SSH reverse tunnel (port 2224) to the Mac's `pbcopy` listener. The tunnel exists only when the user connected with the Mac's `ssh spliceo` alias. If it isn't up, the command fails quietly, so fall back to the `qr` method from the global AGENTS.md.

```bash
echo "https://auth.example.com/device?code=XXXX" | pbcopy_to_local
```
