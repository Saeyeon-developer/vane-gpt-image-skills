🌐 [简体中文](../updating.md) | **English** · [← Collection home](../../README.en.md) · [Installation](installation.md)

# 🔄 Update the collection

The GitHub checkout and the copies installed in Codex are separate. Pulling the repository alone does **not** update installed skills. The updater connects these steps for the default Codex skill directory.

## Ask Codex

Copy and send this request:

> Please update my Vane GPT Image Skills collection from https://github.com/VaneAi888/vane-gpt-image-skills. Find my existing checkout or clone it if needed, then run the collection's update script with `--lang en`. Install new skills, back up recognized older copies before replacing them, and do not overwrite same-named skills whose source cannot be verified. Report the results.

Start a new Codex conversation after the update.

## Update in a terminal

If you cloned the collection before but are using the updater for the first time, open that checkout and run:

```bash
git pull --ff-only
python3 scripts/update_skills.py --lang en
```

The first command fetches the updater itself; the second syncs the installed copies. If you have never cloned the collection, follow the [installation guide](installation.md) to clone it first, then run the second command.

For later updates, run this from the same checkout:

```bash
python3 scripts/update_skills.py --lang en
```

It fetches the latest checkout, then runs the current updater and catalog. Git, Python 3 and network access are required. If the checkout contains uncommitted or untracked changes, the updater stops; back up and resolve them first.

## What happens to existing files?

- **Missing skills:** installed automatically. This includes skills you previously chose not to install individually.
- **Recognized older copies:** backed up before replacement when the collection version changes. The script prints each backup path; by default backups are under `~/.codex/vane-gpt-image-skills-backups/`.
- **Unchanged collection version:** the existing directory and local modifications are preserved.
- **Same name, unknown source:** preserved and skipped. The updater uses its state and Git history to recognize older copies, so modified files or incomplete history may prevent recognition.
- **Other skills:** not changed. Skills removed from this collection are not automatically removed from your computer.

To replace an unrecognized copy, first inspect it and confirm that it belongs to this collection and that you want a backed-up replacement. Then use its exact name:

```bash
python3 scripts/update_skills.py --lang en --adopt vane-cinematic-poster
```

To sync only the current checkout without fetching, run `python3 scripts/update_skills.py --local --lang en`. This does not check GitHub for updates. To restore a backup, preserve the current copy first, then use the backup path printed by the updater.
