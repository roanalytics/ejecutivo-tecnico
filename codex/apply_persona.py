#!/usr/bin/env python3
"""Apply the Ejecutivo-Técnico tone to a Codex AGENTS.md.

Usage: python3 -I apply_persona.py [path/to/AGENTS.md]   (default: ~/.codex/AGENTS.md)

Codex has no output styles, so its tone lives in AGENTS.md. This script edits
only the persona block between `<!-- gentle-ai:persona -->` markers:
- sections named in persona.md (Personality, Language, Tone, Behavior) are replaced;
- Philosophy, the previous persona's teaching stance, is removed;
- every other section (Rules, Persona Scope, Expertise, skill loading...) is kept as is.
A timestamped backup is written next to the file before any change.
"""
import re
import shutil
import sys
import time
from pathlib import Path

START, END = "<!-- gentle-ai:persona -->", "<!-- /gentle-ai:persona -->"
DROP = {"Philosophy"}


def sections(text):
    """Split markdown into (heading, body) pairs on level-2 headings."""
    parts = re.split(r"(?m)^## ", text)
    head, out = parts[0], []
    for p in parts[1:]:
        name, _, body = p.partition("\n")
        out.append((name.strip(), "## " + p))
    return head, out


def main():
    target = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / ".codex" / "AGENTS.md")
    text = target.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        sys.exit(f"{target}: expected exactly one persona block; nothing changed")
    before, rest = text.split(START, 1)
    block, after = rest.split(END, 1)

    _, new = sections((Path(__file__).parent / "persona.md").read_text(encoding="utf-8"))
    new = dict(new)
    head, old = sections(block)
    names = [n for n, _ in old]
    missing = [n for n in new if n not in names]
    if missing:
        sys.exit(f"{target}: persona block has no section {missing}; nothing changed")

    body = head + "".join(
        (new[n].rstrip() + "\n\n") if n in new else ("" if n in DROP else s)
        for n, s in old)
    result = before + START + body + END + after
    if result == text:
        print(f"{target}: already applied")
        return
    backup = target.with_name(f"{target.name}.bak.{time.strftime('%Y%m%d-%H%M%S')}")
    shutil.copy2(target, backup)
    target.write_text(result, encoding="utf-8")
    print(f"{target}: persona applied (backup {backup.name})")


if __name__ == "__main__":
    main()
