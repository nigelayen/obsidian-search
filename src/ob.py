#!/usr/bin/python3
"""Alfred Script Filter and Text View source for searching an Obsidian vault."""
import json
import os
import sys
import unicodedata
from urllib.parse import quote

LIMIT = 40


def norm(text):
    return unicodedata.normalize("NFC", text).casefold()


def notes(vault):
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if not d.startswith(".")]  # .obsidian, .trash
        for name in files:
            if name.endswith(".md") and not name.startswith("."):
                yield os.path.join(root, name)


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:  # e.g. deleted mid-search or not downloaded from sync
        return ""


def body(text):
    """Text without frontmatter."""
    if text.startswith("---\n"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:]
    return text


def snippet(text, terms):
    """First body line holding the most terms."""
    best, best_hits = "", 0
    for line in body(text).splitlines():
        hits = sum(t in norm(line) for t in terms)
        if hits > best_hits:
            best, best_hits = line.strip(), hits
    return best[:120]


def search(vault, query):
    """All words must appear in the path or body. Name beats folder beats body."""
    # shortcut: reads every note per keystroke; add an index if the vault reaches several thousand notes
    terms = norm(query).split()
    found = []
    for path in notes(vault):
        rel = os.path.relpath(path, vault)
        name = norm(os.path.basename(rel)[:-3])
        text = read(path) if terms else ""
        folded, relf = norm(text), norm(rel)
        if not all(t in relf or t in folded for t in terms):
            continue
        score = sum(100 * (t in name) + 10 * (t in relf) + min(folded.count(t), 9) for t in terms)
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            continue
        found.append((score, mtime, path, rel, text))
    found.sort(reverse=True)
    return [(path, rel, snippet(text, terms)) for _, _, path, rel, text in found[:LIMIT]]


def item(path, rel, snip):
    title = os.path.basename(rel)[:-3]
    folder = os.path.dirname(rel) or "/"
    url = "obsidian://open?path=" + quote(path, safe="")
    return {
        "title": title,
        "subtitle": f"{folder}  ·  {snip}" if snip else folder,
        "arg": url,
        "type": "file:skipcheck",
        "quicklookurl": path,
        "action": {"file": path},
        "icon": {"type": "fileicon", "path": "/Applications/Obsidian.app"},
        "text": {"copy": f"[[{title}]]", "largetype": title},
        "mods": {
            "cmd": {"arg": path, "subtitle": "Reveal in Finder"},
            "alt": {"arg": f"[[{title}]]", "subtitle": f"Copy [[{title}]]"},
            "ctrl": {"arg": path, "subtitle": "Preview in Alfred"},
        },
    }


def filter_json(vault, query):
    if not os.path.isdir(vault):
        items = [{"title": "Vault folder not found", "subtitle": f"{vault} (set it in Configure Workflow)", "valid": False}]
    else:
        items = [item(*r) for r in search(vault, query)] or [
            {"title": "No matching notes", "subtitle": query, "valid": False}
        ]
    # skipknowledge: keep our ranking
    return {"skipknowledge": True, "items": items}


def preview(path):
    text = body(read(path))
    return {"response": text.strip() or "*Empty or unreadable note*", "footer": os.path.basename(path)}


if __name__ == "__main__":
    mode, arg = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "preview":
        print(json.dumps(preview(arg)))
    else:
        vault = os.path.expanduser(os.environ.get("vault_path") or "~/nigel-obs")
        print(json.dumps(filter_json(vault, arg)))
