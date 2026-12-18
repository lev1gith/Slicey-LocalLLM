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
    "name": "load_then_adjust_view_without_reloading",
    "category": "view",
    "sources": [
      "27",
      "28",
      "32",
      "33",
      "esc-0007"
    ],
    "description": "Use when a request loads a file and then changes how it is displayed (color map / lookup table, window/level, shown in slice views), so that rerunning the script after an error never loads the data twice",
    "body": "A loader runs every time its script runs, and each run adds another copy of the data. So look up the node by name first, and load only when it is missing. A script written this way is safe to rerun.\n\nLoad, rename and change the display in one script, because variables do not survive between calls. If the script fails, fix the error and rerun the whole guarded script.\n\n- Loaders: `slicer.util.loadVolume(path)` and `slicer.util.loadModel(path)`. These do NOT exist: `slicer.util.loadFile`, `slicer.util.addVolume`, `slicer.io`, `SlicerCore`.\n- An optional second argument is a properties dict such as `{'name': 'MyVolume'}`, never a plain string.\n- Node methods are CamelCase: `SetName`, not `setName`.\n\n**Color map of a volume.** Every color map is a color node already in the scene, named as in the Volumes module (e.g. `Grey`, `Rainbow`, `Ocean`). Find it by name among `slicer.util.getNodesByClass('vtkMRMLColorNode')` and attach it with `d.SetAndObserveColorNodeID(colorNode.GetID())` on `d = volumeNode.GetDisplayNode()`. Check with `d.GetColorNode().GetName()`. If the name is not found, print the color node names once and pick the exact match. These do NOT work: `lut.SetColorMapName`, `d.SetDefaultColorMap(...)`, `vol.GetVolumeNodeProperties()`, `from vtk import vtkMRMLColorNode` (any `from vtk import vtkMRML...` fails).\n\n**Window/level:** `d.SetAutoWindowLevel(False)` then `d.SetWindowLevel(window, level)`; read back with `d.GetWindow()`, `d.GetLevel()`.\n\n```python\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']\nvolumeNode = found[0] if found else slicer.util.loadVolume(path)\nvolumeNode.SetName('MyVolume')\nd = volumeNode.GetDisplayNode()\ncolors = [c for c in slicer.util.getNodesByClass('vtkMRMLColorNode') if c.GetName() == 'Rainbow']\nif colors:\n    d.SetAndObserveColorNodeID(colors[0].GetID())\nelse:\n    print(sorted(c.GetName() for c in slicer.util.getNodesByClass('vtkMRMLColorNode'))[:80])\nslicer.util.setSliceViewerLayers(background=volumeNode, fit=True)\nprint(d.GetColorNode().GetName(), d.GetWindow(), d.GetLevel())\nprint([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])\n```\n\nFor models, use class `vtkMRMLModelNode` and `loadModel`. If the printed list shows duplicates, remove the extras with `slicer.mrmlScene.RemoveNode(node)`. Before replying, confirm the printed color node name is the one the user asked for, exactly one node has the requested name, and the views show that node."
  }
]
