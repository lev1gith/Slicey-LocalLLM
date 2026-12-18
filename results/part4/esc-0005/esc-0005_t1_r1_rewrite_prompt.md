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
    "name": "linear_transform_apply",
    "category": "transform",
    "sources": [
      "esc-0005"
    ],
    "description": "Use when the user wants a linear transform (translation, rotation, scaling) created, applied to a volume, model, markup or segmentation, or hardened",
    "body": "Create the transform with `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', name)`. Build a `vtk.vtkMatrix4x4()`, which starts as identity, and set it with `t.SetMatrixTransformToParent(m)`. Apply it to any node with `node.SetAndObserveTransformNodeID(t.GetID())`. The data stays unchanged and the node only moves in the views. Call `node.HardenTransform()` only if the user asks to harden or bake in the transform.\n\nSlicer uses RAS millimeters. The translation goes in column 3. `m.SetElement(0, 3, d)` moves the node Right by `d`, row 1 moves it Anterior and row 2 moves it Superior. Use a negative `d` for Left, Posterior or Inferior. For a rotation or scaling, build a `vtk.vtkTransform()` with `RotateX/RotateY/RotateZ(deg)`, `Scale(...)` or `Translate(...)`, then pass `tr.GetMatrix()` to `SetMatrixTransformToParent`.\n\nThese do NOT exist: `transformNode.SetMatrix`, `SetTranslation`, `SetTransformComponent`, `slicer.transforms`, `slicer.util.setTransformMatrix`. Don't use the base class `vtkMRMLTransformNode`; it has no simple matrix setter. Load and transform in one script. If a script fails after loading, fetch the nodes with `slicer.util.getNode(name)` instead of loading or creating them again.\n\n```python\nimport vtk\nvol = slicer.util.loadVolume(path)\nvol.SetName('MyVolume')\nt = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyTransform')\nm = vtk.vtkMatrix4x4()\nm.SetElement(0, 3, 5.0)   # 5 mm to the right\n# rotation: tr = vtk.vtkTransform(); tr.RotateZ(30); m = tr.GetMatrix()\nt.SetMatrixTransformToParent(m)\nvol.SetAndObserveTransformNodeID(t.GetID())\nchk = vtk.vtkMatrix4x4()\nt.GetMatrixTransformToParent(chk)\nprint(vol.GetName(), vol.GetTransformNodeID(), t.GetID(), t.GetName(), [chk.GetElement(i, 3) for i in range(3)])\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLLinearTransformNode')])\n```\n\nBefore replying, confirm that the node's transform ID equals the transform's ID, the printed translation has the requested sign and axis, and exactly one transform has the requested name."
  }
]
