You are extending a library of skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey.

## How the small models work

- They get a request in plain language and solve it by calling tools. The main tool, `run_python_in_slicer`, runs Python inside Slicer's own Python environment, where `slicer`, `vtk`, `qt` and `ctk` are importable. They also have file tools that only work in a few shared folders, one of them writable.
- They have no documentation. Everything they know about Slicer's API comes from their training and from the skills below, which are in their system prompt for every request.
- Each request has a time limit of about 150 seconds, so every wasted call matters.
- Their context is small. The whole library has to fit next to the request and the chat, so **keep the library small**: every character you add is a character they can't use for the request.

## What happened

A small model **had all the existing skills below** and failed this request:

{REQUEST}

If the request starts with an earlier part of the conversation, that part is only context: the request is the last message, and the skill is for it.

You get the small model's attempt and a passing attempt by a stronger model that had no skills at all. Both are shortened: the code that was run, `-> ERROR: ...` or `-> OK: ...` for each call, and the model's own text marked `(model)`.

The small model's attempt:

{LOCAL_CHAT}

The stronger model's passing attempt:

{FRONTIER_CHAT}

{REVISION_FEEDBACK}

## What to do

1. **Find what the small model was missing.** Compare the two attempts: which call, module, method or order of steps did the stronger model use that the small model didn't know, guessed wrong, or never tried?
2. **Decide where it belongs:**
   - an existing skill covers this kind of request but lacks the key call or step → **update** that skill;
   - no existing skill covers this kind of request → **add** one skill.

   Prefer updating. Make **exactly one change**.
3. **Make the skill usable by a small model:**
   - a few sentences and one short code example, at most about 2,000 characters for a new skill;
   - real Slicer API names, spelled exactly. Use the calls the stronger model used successfully;
   - say what *not* to do when the small model's attempt shows a wrong guess, e.g. "there is no `slicer.util.loadImage`";
   - where it helps, show how to check the result (return value, node class, node count) before replying.
4. **Teach the mechanism, not this one request.** If the request uses one case of a general mechanism (one layout, one Segment Editor effect, one file format), write the skill for the mechanism: how to use any of them, with this case as the example and a way to find the others. The skill will be tested on similar requests that you can't see.

## Rules: skills must be general

A skill that only solves this one request is useless, and an automatic check rejects it. A skill must not contain:

- file or folder names from the request or the chats, or any absolute path;
- node, segment or other names that the request asks for (anything in backticks in it);
- numbers from the request (thresholds, sizes, coordinates, colors);
- sentences copied from the request;
- any mention of a benchmark, a check, an escalation or the stronger model. The small models are solving real requests: write "the user usually expects exactly one node", not "the check expects exactly one node".

In examples, use neutral placeholders such as `path`, `volumeNode`, `"MyVolume"`, `"MySegment"`, and small round numbers that aren't in the request.

## Existing skills

{EXISTING_SKILLS}

## Output format

Reply with **only** a JSON list with one change, with no text before or after it and no code fences. The element has an `action`:

- `"update"`: replaces an existing skill. `name` must be the existing skill's name, exactly as it appears under "Existing skills". Give the complete new `description` and `body`, not only the changed part.
- `"add"`: a new skill. `name` must not be the name of an existing skill.

Fields:

- `name`: snake_case, also used as the file name;
- `description`: one line, saying when the skill applies;
- `category`: the kind of task the skill is for. Use one of the existing categories ({CATEGORIES}) if the skill fits one; otherwise a new short snake_case word for the new kind of task. For an update, the skill keeps its category, so this is ignored;
- `sources`: `["{ESCALATION_ID}"]`;
- `reason`: one sentence on what the small model was missing and how this change gives it;
- `body`: the skill itself, in Markdown.

Example of the format (the content is only an illustration):

[
  {
    "action": "add",
    "name": "find_nodes_by_class",
    "description": "How to find existing nodes of one type in the scene",
    "category": "scene",
    "sources": ["{ESCALATION_ID}"],
    "reason": "The small model didn't know how to list nodes of a class and guessed a function that doesn't exist.",
    "body": "Use `slicer.util.getNodesByClass('vtkMRMLModelNode')` to get a list of all nodes of a class. Check the length of the list before using an element: an empty list means no such node exists yet.\n\n```python\nnodes = slicer.util.getNodesByClass('vtkMRMLModelNode')\nprint(len(nodes), [n.GetName() for n in nodes])\n```"
  }
]

{LINT_FEEDBACK}
