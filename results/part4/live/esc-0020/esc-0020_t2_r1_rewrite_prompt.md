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
    "name": "save_scene_as_mrb_bundle",
    "category": "export",
    "sources": [
      "34",
      "esc-0020"
    ],
    "description": "Use when the user wants the whole Slicer scene saved to one file, either a .mrb bundle or a .mrml scene file, with or without the data files stored beside it",
    "body": "Save the whole scene with `slicer.util.saveScene(scenePath)`. It returns `True` on success.\n\n**Use the user's exact file name.** Copy the full scene path from the request, character by character, into `scenePath` on the first line. Get the folder from it with `os.path.dirname(scenePath)`; never build the scene name yourself. Don't add `_scene` or any other suffix, and don't rename the file after the folder. The scene file may have the same base name as a node or data file: `Abc.mrml` and `Abc.nrrd` can sit side by side because the extensions differ.\n\nThe extension decides what is written:\n- **`.mrb`**: one zip archive with the scene and all its data. `saveScene` is enough.\n- **`.mrml`**: only the scene description, with links to data files. The data is NOT copied. If the user wants the data in the same folder, first call `slicer.util.saveNode(node, filePath)` for each data node, then `slicer.mrmlScene.SetRootDirectory(folder)`, then `saveScene`.\n\nData file extensions: volumes `.nrrd`, segmentations `.seg.nrrd`, models `.vtk`, markups `.mrk.json`.\n\nLoad each file once and name it with `SetName`. If the data is already in the scene, use `slicer.util.getNode(name)` instead of loading it again.\n\nThese do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`. Never create a scene file with `write_text_file`.\n\n```python\nimport os\nscenePath = '...'   # the full path exactly as the user wrote it\nfolder = os.path.dirname(scenePath)\nos.makedirs(folder, exist_ok=True)\nvol = slicer.util.loadVolume(volPath)\nvol.SetName('MyVolume')\nmk = slicer.util.loadMarkups(markupsPath)\nmk.SetName('MyPoints')\n# only for .mrml with its data files; skip this block for .mrb\nfor node, ext in [(vol, '.nrrd'), (mk, '.mrk.json')]:\n    print(slicer.util.saveNode(node, os.path.join(folder, node.GetName() + ext)))\nslicer.mrmlScene.SetRootDirectory(folder)\n# always\nok = slicer.util.saveScene(scenePath)\nprint(ok, os.path.basename(scenePath), sorted(os.listdir(folder)))\n```\n\nBefore replying, compare the printed scene file name with the one in the user's request, letter by letter. If it differs, call `saveScene` again with the correct path and delete only the wrongly named scene file you just made. For a `.mrml` with data, the folder must also hold one data file per node. Never tell the user that a `.mrml` contains the data itself."
  }
]
