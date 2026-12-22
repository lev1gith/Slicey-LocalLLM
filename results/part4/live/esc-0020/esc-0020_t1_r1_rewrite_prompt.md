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
    "description": "Use when the user wants the whole Slicer scene saved as a scene bundle (.mrb) or as an .mrml scene file, optionally with the nodes' data files written next to it",
    "body": "Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. The extension decides what gets written:\n\n- **`.mrb`**: one zip archive holding the scene plus a copy of every data file. `saveScene` alone is enough.\n- **`.mrml`**: ONLY the scene description (XML). Data files are NOT copied; the `.mrml` keeps pointing to the original input files. If the user wants the data files next to the scene (or in a given folder), first save each data node there with `slicer.util.saveNode(node, folder + '/' + name + ext)`. This also makes the node's storage node point to the new file. Then call `slicer.mrmlScene.SetRootDirectory(folder)` and `saveScene`, so the links are written as relative paths.\n\nPrepare the scene first:\n1. Load each file once and rename it with `SetName`. If a failed script already loaded a file, get it with `slicer.util.getNode(...)` instead of loading again.\n2. Print the data node names. Remove duplicates with `slicer.mrmlScene.RemoveNode(node)`.\n3. Create the output folder with `os.makedirs(folder, exist_ok=True)`.\n\nExtensions for `saveNode`: volumes `.nrrd`, segmentations `.seg.nrrd`, models `.vtk` or `.stl`, markups `.mrk.json`.\n\nThese do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `ExportSceneAsMrb`, `slicer.mrmlScene.GetActiveSegmentation`. Never write `.mrb` or `.mrml` with `write_text_file`.\n\n```python\nimport os, re\nos.makedirs(folder, exist_ok=True)\nv = slicer.util.loadVolume(volPath)\nv.SetName('MyVolume')\nmk = slicer.util.loadMarkups(mkPath)\nmk.SetName('MyPoints')\n# .mrml only: write data files into the folder first\nprint(slicer.util.saveNode(v, folder + '/MyVolume.nrrd'))\nprint(slicer.util.saveNode(mk, folder + '/MyPoints.mrk.json'))\nslicer.mrmlScene.SetRootDirectory(folder)\nok = slicer.util.saveScene(folder + '/MyScene.mrml')   # or a .mrb path\nprint(ok, sorted(os.listdir(folder)))\nprint(re.findall(r'fileName=\"([^\"]*)\"', open(folder + '/MyScene.mrml').read()))\n```\n\nBefore replying, confirm: `ok` is `True`; each requested name appears once; for `.mrml`, the folder lists the scene file plus one data file per node, and the printed `fileName` links point to those files, not the input folder. For `.mrb`, `zipfile.ZipFile(path).namelist()` should show a `.mrml` plus one data file per node. Don't claim a `.mrml` \"contains\" the data."
  }
]
