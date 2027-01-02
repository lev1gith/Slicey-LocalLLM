from pathlib import Path

SKILLS_PATH = Path(__file__).resolve().parent.parent / "skills" / "library"

# load and save skill files
# render library into small text that goes into system prompt
# report token count and version


# read all skill files and return them in a fixed order
def load_library(folder=SKILLS_PATH):
    skills = {}
    folder = Path(folder)
    if (not folder.is_dir()):
        raise ValueError(f"Error skills not found: {folder}")
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        skills[path.stem] = parse_skill(path, text)  # path.stem = skill name
    return skills

# helper function for load library, turns one file into a dict
def parse_skill(path, text):
    parsed_skill = {}
    split_text = text.split("---", maxsplit=2)

    # reject the file if there are fewer than 2 --- lines -> no header is closed
    # or something comes before the first ---
    if split_text[0].strip() != "" or len(split_text) < 3:
        raise ValueError(f"Error, {path} missing or misplaced --- header")

    # split_text[0] = empty text before first ---
    # split_text[1] = header
    # split_text[2] = body
    before, header, body = split_text
    for line in header.splitlines():
        if line.strip() == "":
            continue
        if ":" not in line:
            raise ValueError(f"Error with line: {line} in file:{path}")
        key, val = line.split(":", 1)
        parsed_skill[key.strip()] = val.strip()

    raw = parsed_skill.get("sources", "")
    parsed_skill["sources"] = [s.strip() for s in raw.split(",") if s.strip()]

    parsed_skill["name"] = path.stem
    parsed_skill["body"] = body.strip()
    return parsed_skill


# index for the model to open skills itself: an intro saying where the files are, then one line
# per skill (name: description) under a heading per category. Sorted, so the text is the same every task
def render_index(skills, folder, fallback=False):
    if not skills:
        return ""
    category_groups = {}
    for skill in skills.values():
        category_groups.setdefault(skill["category"], []).append(skill)

    # worded as a first step with a reason: with a plain "open the ones that fit", qwen opened none
    lines = [f"More skills for working in 3D Slicer are files in {folder}. Before your first run_python_in_slicer "
             f"call, use read_text_file to open each skill below that matches a step of the task "
             f"({folder}/<name>.md). They are text files to read, not Python modules to import. "
             f"They contain tested code; Slicer function names written from memory are often wrong."]
    if fallback:
        # hybrid: the best matches are already in the prompt in whole; qwen otherwise opens a listed
        # skill and follows it instead of the better one it was given
        lines = [f"The skills above were chosen for this task: follow them first. Only if a step of the task is "
                 f"not covered by them, use read_text_file to open one of these other skills ({folder}/<name>.md) "
                 f"before writing code for that step. They are text files to read, not Python modules to import."]
    for category in sorted(category_groups):
        lines.append(f"\n## {category}")
        for skill in sorted(category_groups[category], key=lambda s: s["name"]):
            lines.append(f"- {skill['name']}: {skill['description']}")
    return "\n".join(lines)


# turn dict into one string for slicey's custom instruction
def render(skills):
    skill_as_prompt = []
    prompt_intro = "Skills for working in 3D Slicer. Use the ones that fit the task."
    if not skills:
        return ""
    for skill in skills.values():
        prompt = f"## {skill['name']}\n{skill['description']}\n\n{skill['body']}"
        skill_as_prompt.append(prompt)

    skill_as_prompt.insert(0, prompt_intro)
    instruction = "\n\n".join(skill_as_prompt)
    return instruction


# writes one skill as <folder>/<name>.md (header: description, category, sources, and "always: true"
# for a skill that goes into every prompt; then the body) and
# returns the path. folder: skills/library by default, or e.g. a candidate library in Step 4
def save_skill(skill, folder=SKILLS_PATH):
    folder = Path(folder)
    path = folder / f"{skill['name']}.md"
    folder.mkdir(parents=True, exist_ok=True)
    sources = ", ".join(skill['sources'])
    always = "always: true\n" if str(skill.get("always", "")).lower() == "true" else ""
    skill_text = f"---\ndescription: {skill['description']}\ncategory: {skill['category']}\n{always}sources: {sources}\n---\n{skill['body']}\n"
    path.write_text(skill_text, encoding="utf-8")
    return path


if __name__ == "__main__":
    print(render(load_library()))
