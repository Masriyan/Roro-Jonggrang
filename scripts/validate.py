#!/usr/bin/env python3
"""Validate the collection: frontmatter, names, links, catalogue, versions. Standard library only."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"")
FENCE = re.compile(r"^```.*?^```", re.S | re.M)


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    return {k.strip(): v.strip() for k, v in (ln.split(":", 1) for ln in match[1].splitlines() if ":" in ln)}


def anchors(text):
    out = set()
    for title in re.findall(r"^#{1,6} (.+)$", FENCE.sub("", text), re.M):
        out.add(re.sub(r"[^\w\- ]", "", title.lower()).strip().replace(" ", "-"))
    return out


def validate(root):
    root, errors = Path(root), []
    skills = sorted(p.parent for p in root.glob("skills/*/SKILL.md"))
    if not skills:
        return ["no skills found"], 0
    names = {s.name for s in skills}
    for folder in (p for p in (root / "skills").iterdir() if p.is_dir() and p.name not in names):
        errors.append(f"skills/{folder.name}: no SKILL.md")
    for skill in skills:
        text, where = (skill / "SKILL.md").read_text(encoding="utf-8"), f"skills/{skill.name}"
        meta = frontmatter(text)
        if meta is None:
            errors.append(f"{where}: no frontmatter")
            continue
        name, desc = meta.get("name", ""), meta.get("description", "")
        if name != skill.name or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            errors.append(f"{where}: name must match the folder and use a-z, 0-9 and single hyphens")
        if not desc.startswith("Use when") or len(desc) > 1024:
            errors.append(f"{where}: description must start with 'Use when' and stay within 1024 characters")
        if ": " in desc or " #" in desc:
            errors.append(f"{where}: description needs quoting in YAML; reword it")
        if set(meta) - ALLOWED:
            errors.append(f"{where}: unknown frontmatter {sorted(set(meta) - ALLOWED)}")
        if len(text.splitlines()) > 500:
            errors.append(f"{where}: SKILL.md is over 500 lines")
        for ref in set(re.findall(r"\brj-[a-z-]+[a-z]", text)) - names:
            errors.append(f"{where}: refers to unknown skill {ref}")
        for script in set(re.findall(r"(?:python3|bash) (scripts/\S+)", text)):
            if not (skill / script).is_file():
                errors.append(f"{where}: missing {script}")
    for doc in sorted(root.rglob("*.md")):
        rel, text = doc.relative_to(root).as_posix(), doc.read_text(encoding="utf-8")
        for a, b in LINK.findall(FENCE.sub("", text)):
            target, _, frag = unquote(a or b).partition("#")
            if re.match(r"[a-z]+:", target):
                continue
            path = (doc.parent / target).resolve() if target else doc
            if not path.exists():
                errors.append(f"{rel}: broken link {target}")
            elif frag and path.suffix == ".md" and frag not in anchors(path.read_text(encoding="utf-8")):
                errors.append(f"{rel}: broken anchor {target}#{frag}")
    for index in ("README.md", "AGENTS.md"):
        text = (root / index).read_text(encoding="utf-8") if (root / index).exists() else ""
        for name in sorted(names):
            if name not in text:
                errors.append(f"{index}: does not list {name}")
        badge = re.search(r"badge/skills-(\d+)-", text)
        if badge and int(badge[1]) != len(names):
            errors.append(f"{index}: badge says {badge[1]} skills, found {len(names)}")
    version, plugin = None, None
    for path in ("plugin.json", ".claude-plugin/plugin.json", "gemini-extension.json"):
        data = json.loads((root / path).read_text(encoding="utf-8"))
        version, plugin = version or data.get("version"), plugin or data.get("name")
        if data.get("version") != version:
            errors.append(f"{path}: version {data.get('version')} differs from plugin.json: version {version}")
        if data.get("name") != plugin:
            errors.append(f"{path}: name differs from plugin.json")
    for path in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
        listed = [p["name"] for p in json.loads((root / path).read_text(encoding="utf-8"))["plugins"]]
        if listed != [plugin]:
            errors.append(f"{path}: must list {plugin}")
    if (root / "GEMINI.md").exists():
        errors.append("GEMINI.md: the Gemini extension would load it into every user's context")
    if f"## {version} " not in (root / "CHANGELOG.md").read_text(encoding="utf-8"):
        errors.append(f"CHANGELOG.md: no entry for {version}")
    if f"badge/version-{version}-" not in (root / "README.md").read_text(encoding="utf-8"):
        errors.append(f"README.md: version badge is not {version}")
    return errors, len(skills)


if __name__ == "__main__":
    problems, count = validate(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    for problem in problems:
        print("FAIL", problem)
    print(f"checked {count} skills, {len(problems)} problem(s)")
    sys.exit(1 if problems else 0)
