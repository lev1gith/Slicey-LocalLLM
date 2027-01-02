import json
import re
from pathlib import Path
from split import SPLITS_FILE
from library import load_library
import sys
from functools import cache

TEST_FILES = Path(__file__).resolve().parent.parent / "checks"/ "test_files"


# decides if skill is general enough
# takes one skill dict and returns a list of problems
# empty list -> skill accepted

def main():
    failed = False
    lib = load_library()
    for skill in lib.values():
        problems = lint_skill(skill)
        if len(problems) == 0:
            print(f"{skill['name']} OK")
        else:
            print(f"{skill['name']} Error")
            for problem in problems:
                print(f"    {problem}")
            failed = True

    if failed is True:
        sys.exit(1)


ESCALATION_ID = re.compile(r"esc-\d{4}$")

# check if every id in sources are in the training split or is an escalation id
def check_sources(skill):
    text = SPLITS_FILE.read_text(encoding="utf-8")
    splits = json.loads(text)
    train = set(splits["train"])

    problems = []
    if not skill["sources"]:
        problems.append("skill has no sources")
    for task_id in skill["sources"]:
        if task_id not in train and not ESCALATION_ID.match(task_id):
            problems.append(f"source {task_id} is not a train task or an escalation ID")
    return problems

def lint_skill(skill):
    problems = []
    for check in (check_sources, check_task_ids, check_file_names, check_copied_phrases,
                  check_node_names, check_numbers):
        problems.extend(check(skill))
    return problems

# helper function: join name, description and body to 1 string
def skill_text(skill):
    skill_parts = [skill["name"], skill["description"], skill["body"]]
    text = "\n".join(skill_parts)
    return text

# "task 34", "Task_07", "task34", "check_05", "check 12", "esc-0003"; \b so "subtask" doesn't match
# checks from both training, and escalation tasks
TASK_ID = re.compile(r"\b(?:(?:task|check)[\s_]?\d{1,2}|esc-\d{4})\b", re.IGNORECASE)

# check that the skill doesn't name a specific benchmark task
def check_task_ids(skill):
    text = skill_text(skill)
    problems = []
    for m in TASK_ID.finditer(text):
        problems.append(f"mentions task id: {m.group()}")
    return problems

# absolute paths from this machine (or any user's home)
ABS_PATH = re.compile(r"/(?:Users|home)/\S*")

# names of the benchmark's test files and folders, lowercased
# (outputs/ is written by the runs, README.md and hidden files like .DS_Store aren't test data)
def test_file_names():
    names = set()
    for p in TEST_FILES.rglob("*"):
        rel = p.relative_to(TEST_FILES)
        if rel.parts[0] == "outputs" or p.name == "README.md" or p.name.startswith("."):
            continue
        names.add(p.name.lower())
    return names

# check that the skill doesn't name the test files or contain absolute paths
def check_file_names(skill):
    text = skill_text(skill).lower()
    problems = []
    for name in sorted(test_file_names()):
        if re.search(r"\b" + re.escape(name) + r"\b", text):
            problems.append(f"mentions test file: {name}")
    for m in ABS_PATH.finditer(skill_text(skill)):
        problems.append(f"contains absolute path: {m.group()}")
    return problems

# a skill sharing this many consecutive words with a task prompt copies its wording
PHRASE_LEN = 6
TASK_PROMPTS = Path(__file__).resolve().parent.parent / "tasks" / "task_prompts.md"

# "Load `{TEST_FILES}/MRHead.nrrd`" -> ["load", "test", "files", "mrhead", "nrrd"]
def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())

# a phrase needs at least this many words with a letter to count as wording;
# runs of numbers ("(1.0, 0.0, 0.0)" -> "1 0 0 0 0 0") are left to check_numbers
MIN_REAL_WORDS = 3

def is_wording(gram):
    return sum(any(c.isalpha() for c in w) for w in gram) >= MIN_REAL_WORDS

# every run of n consecutive words that counts as wording, as tuples
def ngrams(word_list, n=PHRASE_LEN):
    grams = {tuple(word_list[i:i + n]) for i in range(len(word_list) - n + 1)}
    return {g for g in grams if is_wording(g)}

# all task prompts (not just train), parsed once and reused
@cache
def load_prompts():
    runner_dir = str(Path(__file__).resolve().parent.parent / "runner")
    if runner_dir not in sys.path:
        sys.path.insert(0, runner_dir)
    from run_benchmark import parse_md
    return parse_md(TASK_PROMPTS)

# the extended task set: in no split and used to develop skills-adv, so there is nothing to keep out of a
# skill, and its prompts use names like `A` and `to`, which would reject every skill
EXTENDED_TASKS = range(67, 397)

# the prompts a skill must not copy from: all except the extended set
def protected_prompts():
    return [task for task in load_prompts() if int(task["id"]) not in EXTENDED_TASKS]

# {phrase: set of task ids whose prompt contains it}
def prompt_phrases():
    phrases = {}
    for task in protected_prompts():
        for gram in ngrams(words(task["prompt"])):
            phrases.setdefault(gram, set()).add(task["id"])
    return phrases

# check that the skill doesn't copy PHRASE_LEN+ words in a row from a protected prompt
def check_copied_phrases(skill):
    phrases = prompt_phrases()
    problems = []
    for gram in sorted(ngrams(words(skill_text(skill)))):
        if gram in phrases:
            ids = ", ".join(sorted(phrases[gram]))
            problems.append(f"copies wording from task {ids}: '{' '.join(gram)}'")
    return problems

# backticked names in prompts that are ordinary Slicer vocabulary, not task-specific
GENERIC_NAMES = {"sagittal", "bone", "air", "slicerlayoutfourupview"}

# {name: set of task ids} for the node/segment names prompts put in backticks, e.g. `MRHead NRRD`
# (paths and extensions are left to check_file_names)
def prompt_names():
    names = {}
    for task in protected_prompts():
        for name in re.findall(r"`([^`]+)`", task["prompt"]):
            if "{TEST_FILES}" in name or "/" in name or name.startswith("."):
                continue
            if name.lower() in GENERIC_NAMES:
                continue
            names.setdefault(name.lower(), set()).add(task["id"])
    return names

# check that the skill doesn't use the names a task asks for
def check_node_names(skill):
    text = skill_text(skill).lower()
    problems = []
    for name, ids in sorted(prompt_names().items()):
        if re.search(r"\b" + re.escape(name) + r"\b", text):
            problems.append(f"uses name from task {', '.join(sorted(ids))}: '{name}'")
    return problems

# a number on its own, not part of a word like "IM0001", "3D" or "vtk2"
NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?!\.?\w)")
# integers this small show up everywhere (indices, axes, counts), so they're never flagged
SMALL = 10

# {value: set of the ways it's written}, e.g. {20.0: {"20", "20.0"}};
# compared by value, so "20.0" in a skill matches "20" in a prompt
def numbers(text):
    found = {}
    for m in NUMBER.finditer(text):
        value = float(m.group())
        if value.is_integer() and abs(value) <= SMALL:
            continue
        found.setdefault(value, set()).add(m.group())
    return found

# {number: set of task ids} for the distinctive numbers in prompts (thresholds, sizes, coordinates)
def prompt_numbers():
    nums = {}
    for task in protected_prompts():
        for value in numbers(task["prompt"]):
            nums.setdefault(value, set()).add(task["id"])
    return nums

# check that the skill doesn't hard-code a task's numbers;
# the problem shows the number as the skill writes it, so it can be found and changed
def check_numbers(skill):
    prompt_nums = prompt_numbers()
    problems = []
    for value, written in sorted(numbers(skill_text(skill)).items()):
        if value in prompt_nums:
            problems.append(f"uses number from task {', '.join(sorted(prompt_nums[value]))}: "
                            f"{', '.join(sorted(written))}")
    return problems


if __name__ == "__main__": main()
