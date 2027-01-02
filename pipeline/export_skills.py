"""Writes a skill library in the Agent Skills layout (one folder per skill with a SKILL.md
file), which Slicey installs and which Claude Code and other agents read as skills, and
packs it into a zip file.

    uv run python pipeline/export_skills.py skills/library_version/skills-adv build/slicey-skills

Skill names get hyphens instead of underscores (the layout allows only lowercase letters,
digits and hyphens); names of other skills in the text are changed in the same way. The
"sources" header line, which is only used by this repository, is left out.
"""

import argparse
import json
import re
import shutil
import zipfile
from pathlib import Path

from library import load_library


def export_name(name):
    return name.lower().replace("_", "-")


def skill_md(skill, names):
    body = skill["body"]
    for other in names:  # longest first, so a name that is part of a longer one is not changed alone
        body = re.sub(rf"\b{re.escape(other)}\b", export_name(other), body)
    lines = ["---", f"name: {export_name(skill['name'])}",
             f"description: {json.dumps(skill['description'], ensure_ascii=False)}",  # a JSON string is a YAML string
             "metadata:", f"  category: {skill.get('category', 'other')}"]
    if str(skill.get("always", "")).lower() == "true":
        lines.append('  always: "true"')
    lines += ["---", "", body, ""]
    return "\n".join(lines)


def export(library_folder, out_folder):
    skills = load_library(library_folder)
    names = sorted(skills, key=len, reverse=True)
    out_folder = Path(out_folder)
    if out_folder.exists():
        shutil.rmtree(out_folder)
    for skill in skills.values():
        name = export_name(skill["name"])
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            raise ValueError(f"Error: {name} is not a valid skill name (lowercase letters, digits, hyphens; at most 64)")
        if not skill["description"] or len(skill["description"]) > 1024:
            raise ValueError(f"Error: the description of {name} must have 1 to 1024 characters")
        folder = out_folder / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(skill_md(skill, names), encoding="utf-8", newline="\n")
    zip_path = out_folder.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(out_folder.rglob("SKILL.md")):
            archive.write(path, f"{out_folder.name}/{path.parent.name}/SKILL.md")
    return len(skills), zip_path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Export a skill library in the Agent Skills layout and zip it")
    p.add_argument("library", help="folder of skill files (<name>.md)")
    p.add_argument("out", help="folder to write; the zip file is written next to it")
    args = p.parse_args()
    count, zip_path = export(args.library, args.out)
    print(f"{count} skills written to {args.out} and {zip_path}")
