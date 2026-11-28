# Obsidian Search for Alfred

Full-text search of an [Obsidian](https://obsidian.md) vault from [Alfred](https://www.alfredapp.com). Type `ob` followed by some words.

- Searches note names, folders and text
- Shows the matching line under each result
- Previews notes inside Alfred
- Needs no Obsidian plugins, index or third-party Python packages

## Requirements

- macOS
- Alfred with the Powerpack (developed against Alfred 6)
- Obsidian, with the vault already added to it
- `/usr/bin/python3`, provided by Xcode or the Command Line Tools (`xcode-select --install`)

## Install

[Download the latest release](https://github.com/nigelayen/obsidian-search/releases/latest/download/ObsidianSearch.alfredworkflow) and open the file.

Or build it from the repository folder:

```sh
/usr/bin/python3 build.py
open ObsidianSearch.alfredworkflow
```

Then set the **Vault Folder** in the workflow's configuration.

| Setting | Default | Purpose |
|---|---|---|
| Keyword | `ob` | Starts a search. Change it if another workflow already uses it. |
| Vault Folder | None (required) | The vault to search, passed to the script as `vault_path`. |

## Usage

```
ob mole utility
```

| Key | Action |
|---|---|
| <kbd>↩</kbd> | Open in Obsidian |
| <kbd>⌘</kbd><kbd>↩</kbd> | Reveal in Finder |
| <kbd>⌥</kbd><kbd>↩</kbd> | Copy `[[wikilink]]` |
| <kbd>⌃</kbd><kbd>↩</kbd> | Preview in Alfred (<kbd>↩</kbd> opens the note, <kbd>⎋</kbd> goes back) |
| <kbd>⇧</kbd> | Quick Look |

With no search words, recently modified notes are listed.

## How search works

- Every word must appear in the note's path or contents.
- Matching ignores case and also matches parts of words (`util` finds `utility`).
- Filename matches rank highest, followed by path matches and the number of times a word occurs. Newer notes win ties.
- Up to 40 results are shown.
- Only `.md` files are searched. Hidden files and folders, such as `.obsidian` and `.trash`, are skipped.
- Every note is read on each search. This is quick for a few hundred notes; a vault of several thousand may need an index.

Everything runs locally. The workflow makes no network requests.

## Development

| File | Purpose |
|---|---|
| `src/ob.py` | Search results and note preview |
| `build.py` | Generates `info.plist` and packages the workflow |
| `test_ob.py` | Self-check for search and preview |

```sh
/usr/bin/python3 test_ob.py
/usr/bin/python3 build.py
```

Alfred copies a workflow when importing it, so rebuild and re-import after making changes. Edit the workflow in `build.py`, because changes made in Alfred's editor are not written back to the repository.

## License

[MIT](LICENSE)

The licence does not cover the icon (`src/icon.png`, packaged as `icon.png`). It is the Obsidian app icon and belongs to its owner. This project is not affiliated with or endorsed by Obsidian.
