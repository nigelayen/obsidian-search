"""Run: /usr/bin/python3 test_ob.py"""
import os
import sys
import tempfile
from urllib.parse import unquote

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import ob

with tempfile.TemporaryDirectory() as v:
    for rel, body in {
        "a/mole-utility.md": "---\ntags: [x]\n---\nbody",
        "a/other.md": "intro\nThe Mole is a utility & tool",
        "a/unrelated.md": "mole only",
        ".trash/mole-utility.md": "x",
    }.items():
        p = os.path.join(v, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(body)

    items = ob.filter_json(v, "MOLE utility")["items"]
    assert [i["title"] for i in items] == ["mole-utility", "other"], items
    assert unquote(items[0]["arg"].split("path=")[1]) == os.path.join(v, "a/mole-utility.md")
    assert "utility" in items[1]["subtitle"]
    # a file-type item makes Alfred collapse "obsidian://" to "obsidian:/"
    assert "type" not in items[0]
    assert len(ob.filter_json(v, "")["items"]) == 3
    assert ob.filter_json(v, "zzz")["items"][0]["valid"] is False
    assert ob.filter_json(v + "/nope", "")["items"][0]["valid"] is False
    assert "Not set" in ob.filter_json("", "")["items"][0]["subtitle"]
    assert ob.preview(os.path.join(v, "a/mole-utility.md"))["response"] == "body"
print("ok")
