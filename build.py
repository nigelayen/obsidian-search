#!/usr/bin/python3
"""Generate info.plist and package ObsidianSearch.alfredworkflow."""
import os
import plistlib
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CMD, ALT, CTRL = 1048576, 524288, 262144


def obj(uid, kind, config, version=1):
    return {"uid": uid, "type": "alfred.workflow." + kind, "config": config, "version": version}


def link(dest, modifiers=0):
    return {"destinationuid": dest, "modifiers": modifiers, "modifiersubtext": "", "vitoclose": False}


objects = [
    obj("FILTER", "input.scriptfilter", {
        "keyword": "{var:keyword}", "title": "Search Obsidian", "subtext": "Type words to search notes",
        "runningsubtext": "Searching…", "withspace": True, "argumenttype": 1,
        "argumenttrimmode": 0, "argumenttreatemptyqueryasnil": False, "alfredfiltersresults": False,
        "queuemode": 2, "queuedelaymode": 0, "queuedelaycustom": 3, "queuedelayimmediatelyinitially": True,
        "type": 11, "scriptfile": "", "script": '/usr/bin/python3 ob.py filter "$1"',
        "scriptargtype": 1, "escaping": 0,
    }, 3),
    # arg is a complete obsidian:// URL
    obj("OPEN", "action.script", {
        "type": 11, "scriptfile": "", "scriptargtype": 1, "escaping": 0, "concurrently": False,
        "script": '/usr/bin/open "$1"',
    }, 2),
    obj("REVEAL", "action.revealfile", {"path": ""}),
    obj("COPY", "output.clipboard", {
        "clipboardtext": "{query}", "autopaste": False, "transient": False, "ignoredynamicplaceholders": True,
    }, 3),
    # Script source: Alfred runs `inputfile` with the path as argv[1]
    obj("VIEW", "userinterface.text", {
        "inputtype": 1, "inputfile": "preview", "scriptinput": 0, "outputmode": 0, "behaviour": 0,
        "fontmode": 0, "fontsizing": 0, "footertext": "↩ Open in Obsidian · ⎋ Back",
        "loadingtext": "", "spellchecking": 0, "stackview": True,
    }),
    # The view passes on its contents, so the note path travels in a variable
    obj("OPENPATH", "action.script", {
        "type": 11, "scriptfile": "", "scriptargtype": 1, "escaping": 0, "concurrently": False,
        "script": '/usr/bin/open "obsidian://open?path=$(/usr/bin/python3 -c '
                  "'import os,urllib.parse as u;print(u.quote(os.environ[\"note_path\"],safe=\"\"))')\"",
    }, 2),
    obj("SETPATH", "utility.argument", {
        "argument": "{query}", "passthroughargument": False, "variables": {"note_path": "{query}"},
    }),
]

plist = {
    "bundleid": "local.obsidian-search",
    "name": "Obsidian Search",
    "description": "Full-text search of an Obsidian vault",
    "createdby": "Nigel Ayen",
    "version": "1.0.2",
    "readme": "`ob words` searches note names, folders and text.\n\n"
              "* ↩ Open in Obsidian\n* ⌘↩ Reveal in Finder\n* ⌥↩ Copy wikilink\n"
              "* ⌃↩ Preview in Alfred\n* ⇧ Quick Look",
    "objects": objects,
    "connections": {
        "FILTER": [link("OPEN"), link("REVEAL", CMD), link("COPY", ALT), link("SETPATH", CTRL)],
        "SETPATH": [link("VIEW")],
        "VIEW": [link("OPENPATH")],
    },
    "uidata": {uid: {"xpos": x, "ypos": y} for uid, x, y in [
        ("FILTER", 50, 200), ("OPEN", 600, 50), ("REVEAL", 600, 180), ("COPY", 600, 310),
        ("SETPATH", 350, 440), ("VIEW", 600, 440), ("OPENPATH", 850, 440)]},
    "userconfigurationconfig": [
        {"type": "textfield", "variable": "keyword", "label": "Keyword", "description": "",
         "config": {"default": "ob", "placeholder": "ob", "required": True, "trim": True}},
        {"type": "filepicker", "variable": "vault_path", "label": "Vault Folder", "description": "",
         "config": {"default": "", "placeholder": "Your Obsidian vault folder", "required": True, "filtermode": 1}},
    ],
}

PREVIEW = '#!/bin/sh\nexec /usr/bin/python3 ob.py preview "${note_path:-$1}"\n'

if __name__ == "__main__":
    out = os.path.join(HERE, "ObsidianSearch.alfredworkflow")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("info.plist", plistlib.dumps(plist))
        z.write(os.path.join(HERE, "src", "ob.py"), "ob.py")
        z.write(os.path.join(HERE, "LICENSE"), "LICENSE")
        info = zipfile.ZipInfo("preview")
        info.external_attr = 0o100755 << 16
        z.writestr(info, PREVIEW)
        icon = os.path.join(HERE, "src", "icon.png")
        if os.path.exists(icon):
            z.write(icon, "icon.png")
    print(out)
