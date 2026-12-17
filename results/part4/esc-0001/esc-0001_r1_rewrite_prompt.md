You are reviewing skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey. The models run Python inside Slicer with `run_python_in_slicer`, and they read these skills in their system prompt before every request.

The skills below were drafted from a few specific example requests. Your job is to rewrite each one so it teaches the **general technique** and works for any similar request, including ones nobody has seen yet. You don't get the example requests, on purpose: a skill must make sense without them.

## Rewrite each skill so that

- **It describes the technique, not a request.** "Load a volume file and give the node a specific name", not "load the head scan and call it …".
- **It has no specifics from the examples:**
  - no file or folder names and no paths (use `path`, `folder`);
  - no node, segment or series names from a request (use `"MyVolume"`, `"MySegment"`, `"MySeries"`);
  - no specific numbers such as thresholds, sizes, coordinates or colors. **Keep the example values in the draft's code as they are:** the drafts already use placeholder values. Never replace them with typical real-world values (e.g. common CT thresholds), and only change a value that is listed as a problem below;
  - no task numbers.
- **It doesn't mention tests, the benchmark, checks or "the task".** The models are helping a user with a real request. Write "the user usually expects exactly one node", not "the check expects exactly one node".
- **Its wording is your own,** in short plain sentences. Don't keep phrases that read like they were copied from a request.
- **The useful content stays:** the exact Slicer API names, the code example, the "these functions do NOT exist" lists and the checks to run before replying. Don't invent new API calls. If a call in the draft looks wrong to you, remove it rather than guessing a replacement.
- **It stays short:** a few sentences and one code example. Cut repetition.

If a skill can't be made general, because it only makes sense for one specific request, leave it out of your reply.

## Output format

Reply with **only** a JSON list, with no text before or after it and no code fences. Keep each skill's `name`, `category` and `sources` exactly as they are, and rewrite `description` (one line, saying when the skill applies) and `body` (Markdown).



## Skills to rewrite

[
  {
    "name": "switch_view_layout",
    "category": "view",
    "sources": [
      "esc-0001"
    ],
    "description": "Use when the user wants the Slicer view layout changed (four-up, conventional, a single slice or 3D view, tabbed, etc.) or wants to know the current layout",
    "body": "Every layout is an integer constant on the class `slicer.vtkMRMLLayoutNode`, named `SlicerLayout...View`. Switch with `lm.setLayout(constant)`, where `lm = slicer.app.layoutManager()`. Read the active layout from `lm.layout`. It is an int attribute, not a method, so don't call `lm.layout()`. Don't iterate over it.\n\nPass the constant itself, never a string. Copy the name the user gave into `slicer.vtkMRMLLayoutNode.<Name>`. Single-view layouts follow the pattern `SlicerLayoutOneUp<Red|Yellow|Green>SliceView` and `SlicerLayoutOneUp3DView`. Other common ones are `SlicerLayoutFourUpView`, `SlicerLayoutConventionalView` and `SlicerLayoutTabbed3DView`. If you are unsure of a name, list the constants once with one filtered `dir()` call.\n\nThese do NOT exist: `lm.currentLayout()`, `lm.setActiveLayout`, `lm.layout().GetName()`, `layout.setWidgetOrder`, `lm.setLayout('SomeName')` with a string. Don't build a custom layout XML when a built-in constant exists. Never write `try:` without an `except` block.\n\n```python\nlm = slicer.app.layoutManager()\nwanted = slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView\nlm.setLayout(wanted)\nslicer.app.processEvents()\nprint(lm.layout, wanted, lm.layout == wanted)\n# find names: print([c for c in dir(slicer.vtkMRMLLayoutNode) if c.startswith('SlicerLayout')])\n```\n\nBefore replying, confirm that the printed `lm.layout` equals the constant you set. Then tell the user which layout is now active."
  }
]
