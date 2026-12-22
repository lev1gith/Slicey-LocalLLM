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
    "name": "set_slice_view_volume_and_orientation",
    "category": "view",
    "sources": [
      "27",
      "28",
      "esc-0021"
    ],
    "description": "Use when the user wants a volume shown in one or more slice views (Red, Yellow, Green), a slice view's orientation changed, or a slice view moved to a given slice offset (position in mm)",
    "body": "Use one script. Get the volume with a guarded load once, then loop over the views. Get each view with `lm = slicer.app.layoutManager()` and `w = lm.sliceWidget(name)`, where `name` is `'Red'`, `'Yellow'` or `'Green'`.\n\n- The volume shown is set on the slice composite node: `w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())`.\n- The orientation is set on the slice node: `w.mrmlSliceNode().SetOrientation('Axial')`, `'Sagittal'` or `'Coronal'`, using the word the user chose.\n- Call `w.sliceLogic().FitSliceToAll()` after setting the volume and orientation.\n- **Slice position (offset in mm):** `w.mrmlSliceNode().SetSliceOffset(value)`; read it with `GetSliceOffset()`. The offset is along the view's normal (Axial = S/I, Sagittal = R/L, Coronal = A/P). Set it **after** `FitSliceToAll()`, because fitting resets the offset. Never call `FitSliceToAll()` after `SetSliceOffset`.\n\nThese do NOT exist: `sliceNode.SetAndObserveTransformNodeID` (don't use a transform node to move a view), `volumeNode.sliceLogic()`, `lm.sliceLogic()`, `from slicer import layoutManager`, `slicer.util.getSliceWidget`, `slicer.util.setBackgroundVolume`, `lm.sliceWidgets()`, `widget.setBackgroundVolume`, `setSliceOrientation`. The three slice views always exist, so never create slice view nodes.\n\n```python\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']\nvolumeNode = found[0] if found else slicer.util.loadVolume(path)\nvolumeNode.SetName('MyVolume')\nlm = slicer.app.layoutManager()\nres = {}\nfor name in ['Red']:   # only the views the user named\n    w = lm.sliceWidget(name)\n    comp = w.sliceLogic().GetSliceCompositeNode()\n    comp.SetBackgroundVolumeID(volumeNode.GetID())\n    sn = w.mrmlSliceNode()\n    # sn.SetOrientation('Axial')   # only if requested\n    w.sliceLogic().FitSliceToAll()\n    # sn.SetSliceOffset(5.0)       # only if requested; always after the fit\n    res[name] = (comp.GetBackgroundVolumeID(), sn.GetOrientation(), sn.GetSliceOffset())\nslicer.app.processEvents()\nprint(volumeNode.GetID(), res, [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])\n```\n\nTouch only the views the user mentioned. Before replying, read the printout: each changed view should have the volume's ID as background, the requested orientation and, if asked, the requested offset; there should be exactly one volume with the requested name."
  }
]
