You are writing skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey.

## How the small models work

- They get a task in plain language and solve it by calling tools. The main tool, `run_python_in_slicer`, runs Python inside Slicer's own Python environment, where `slicer`, `vtk`, `qt` and `ctk` are importable. They also have file tools that only work in a few shared folders, one of them writable.
- They have no documentation. Everything they know about Slicer's API comes from their training, and it's often wrong.
- Each task has a time limit of about 150 seconds, so every wasted call matters.

## What you get

Below is evidence from one task category, **{CATEGORY}**. For each task you see:

- the task prompt;
- one chat per small model that failed it, shortened: the code it ran, `-> ERROR: ...` or `-> OK: ...` for each call, and its own text marked `(model)`. The first line says how the attempt ended and what the automatic check found wrong first;
- where available, a chat from a stronger reference model that passed the task.

## What to write

Skills: short instructions that go into the small models' system prompt for every task, so they don't repeat these mistakes.

1. **Find the mistakes that keep coming back** in the evidence, e.g. invented functions or modules, wrong method names or capitalisation, scripts re-run after a partial success, reading binary files as text, or claiming success without checking. Compare them with what the reference model did.
2. **Write one skill per technique,** covering what the small models needed and didn't know. Prefer 2–5 strong skills over many weak ones. Skip a technique the existing skills below already cover, unless the evidence shows that skill is wrong or incomplete.
3. **Make each skill usable by a small model:**
   - a few sentences and one short code example;
   - real Slicer API names, spelled exactly. Only use calls you're sure exist in current 3D Slicer, or that the reference chats used successfully;
   - say what *not* to do when the evidence shows a common wrong guess, e.g. "there is no `slicer.util.loadImage`";
   - where it helps, show how to check the result (return value, node class, node count) before replying.

## Rules: skills must be general

These skills are tested on other tasks that you can't see. A skill that only solves the tasks below is useless, and an automatic check rejects it. A skill must not contain:

- file or folder names from the prompts or chats, or any absolute path;
- node, segment or other names that the prompts ask for (anything in backticks in a prompt);
- numbers from the prompts (thresholds, sizes, coordinates, colors);
- task numbers, e.g. "task 12";
- sentences copied from the prompts;
- any mention of the benchmark, the automatic checks or their messages (the "first failure" lines). The small models are solving real requests, not tests: write "the user usually expects exactly one node", not "the check expects exactly one node".

In examples, use neutral placeholders such as `path`, `volumeNode`, `"MyVolume"`, `"MySegment"`, and small round numbers that aren't in the prompts.

Describe the technique, not the task. For example, write "load a volume file and give the node a specific name", not "load the head scan and call it …".

## Existing skills

{EXISTING_SKILLS}

## Output format

Reply with **only** a JSON list, with no text before or after it and no code fences. Each element:

- `name`: snake_case, unique, also used as the file name;
- `description`: one line, saying when the skill applies;
- `category`: `{CATEGORY}`;
- `sources`: the task numbers from the evidence this skill is based on, as strings, e.g. `["01", "05"]`;
- `body`: the skill itself, in Markdown.

Example of the format (the content is only an illustration):

[
  {
    "name": "find_nodes_by_class",
    "description": "How to find existing nodes of one type in the scene",
    "category": "{CATEGORY}",
    "sources": ["01"],
    "body": "Use `slicer.util.getNodesByClass('vtkMRMLModelNode')` to get a list of all nodes of a class. Check the length of the list before using an element: an empty list means no such node exists yet.\n\n```python\nnodes = slicer.util.getNodesByClass('vtkMRMLModelNode')\nprint(len(nodes), [n.GetName() for n in nodes])\n```"
  }
]

{LINT_FEEDBACK}

## Evidence

{EVIDENCE}
