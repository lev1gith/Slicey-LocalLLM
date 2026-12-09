You are improving a library of skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey.

## How the small models work

- They get a task in plain language and solve it by calling tools. The main tool, `run_python_in_slicer`, runs Python inside Slicer's own Python environment, where `slicer`, `vtk`, `qt` and `ctk` are importable. They also have file tools that only work in a few shared folders, one of them writable.
- They have no documentation. Everything they know about Slicer's API comes from their training and from the skills below, which are in their system prompt for every task.
- Each task has a time limit of about 150 seconds, so every wasted call matters.
- Their context is small. The whole library has to fit next to the task and the chat, so **the library must not grow**: every character you add is a character they can't use for the task.

## What you get

Below is evidence from one task category, **{CATEGORY}**. The small models **had all the existing skills below** while they worked on these tasks and still failed. For each task you see:

- the task prompt;
- the small models' attempts, shortened: the code they ran, `-> ERROR: ...` or `-> OK: ...` for each call, and their own text marked `(model)`. The first line says how the attempt ended and what the automatic check found wrong first. Some attempts of the same task passed; compare them with the ones that failed;
- where available, a chat from a stronger reference model that passed the task.

## What to do

1. **Find the mistakes that keep coming back** in the evidence, e.g. invented functions or modules, wrong method names, scripts re-run after a partial success (creating duplicate nodes), reading binary files as text, or claiming success without checking. Compare them with what the reference model did.
2. **For each mistake, find out why the skills didn't prevent it:**
   - no skill covers it → **add** a skill;
   - a skill covers it but is wrong (e.g. a call that fails in the evidence) → **update** it;
   - a skill covers it but is unclear, too long, or contradicts another skill → **update** it to be shorter and more direct;
   - the models ignored a skill that is correct → **update** it so the key rule comes first, in one sentence;
   - a skill misleads the models or is never useful → **remove** it.
3. **Prefer updating an existing skill over adding a new one.** Make only the changes the evidence supports, usually 1–4 per category. Skills that the evidence doesn't touch stay as they are, so leave them out of your reply. You may update or remove a skill from any category if the evidence here shows it is wrong.
4. **Make each skill usable by a small model:**
   - a few sentences and one short code example;
   - real Slicer API names, spelled exactly. Only use calls you're sure exist in current 3D Slicer, or that the reference chats used successfully;
   - say what *not* to do when the evidence shows a common wrong guess, e.g. "there is no `slicer.util.loadImage`";
   - where it helps, show how to check the result (return value, node class, node count) before replying.
5. **Choose what the skill teaches:**
   - **The mechanism, not the one case.** If the evidence shows one use of a general mechanism (one Segment Editor effect, one view layout, one file format), write the skill for the mechanism: how to use any of them, with this case as the example and a way to find the others.
   - **Built-in first.** If Slicer has a module, logic class or Segment Editor effect for the job, teach that rather than a hand-written numpy or VTK version. Use numpy only when the reference model did, or when nothing built-in exists.
   - **Follow the reference.** When the reference model passed using a different tool than the one the small models tried, the skill teaches the reference's tool.
   - **Name the variants.** If the same step behaves differently by file extension, option or node type (e.g. a bundle file vs. a scene file whose data is saved separately), say which variant the code is for and what the others need. Don't claim the code covers cases the evidence doesn't show.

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

Reply with **only** a JSON list of changes, with no text before or after it and no code fences. If the evidence doesn't justify any change, reply with `[]`. Each element has an `action`:

- `"update"`: replaces an existing skill. `name` must be the existing skill's name, exactly as it appears under "Existing skills". Give the complete new `description` and `body`, not only the changed part.
- `"add"`: a new skill. `name` must not be the name of an existing skill.
- `"remove"`: deletes an existing skill. Give only `action`, `name` and `reason`.

Fields for `update` and `add`:

- `name`: snake_case, also used as the file name;
- `description`: one line, saying when the skill applies;
- `sources`: the task numbers from the evidence this change is based on, as strings, e.g. `["01", "05"]`;
- `reason`: one sentence on what went wrong in the evidence and how this change addresses it;
- `body`: the skill itself, in Markdown.

Example of the format (the content is only an illustration):

[
  {
    "action": "update",
    "name": "find_nodes_by_class",
    "description": "How to find existing nodes of one type in the scene",
    "sources": ["01"],
    "reason": "The models indexed the result without checking it was empty and crashed.",
    "body": "Use `slicer.util.getNodesByClass('vtkMRMLModelNode')` to get a list of all nodes of a class. Check the length of the list before using an element: an empty list means no such node exists yet.\n\n```python\nnodes = slicer.util.getNodesByClass('vtkMRMLModelNode')\nprint(len(nodes), [n.GetName() for n in nodes])\n```"
  },
  {
    "action": "remove",
    "name": "some_unhelpful_skill",
    "reason": "It suggests a call that fails in every attempt that used it."
  }
]

{LINT_FEEDBACK}

## Evidence

{EVIDENCE}
