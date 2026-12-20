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
    "name": "show_color_legend_in_views",
    "category": "view",
    "sources": [
      "esc-0018"
    ],
    "description": "Use when the user wants a color legend (color bar, scalar bar) shown, hidden or limited to certain views for a volume or model, or wants any node displayed only in chosen slice or 3D views",
    "body": "A color legend is its own display node (`vtkMRMLColorLegendDisplayNode`). Changing the color map with `SetAndObserveColorNodeID` does NOT create a legend, so leave the color map alone unless the user asks to change it.\n\n- **Create:** `slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(node)` returns the legend. `node` is the volume or model itself, not its ID.\n- **Show or hide:** `legend.SetVisibility(True)` or `legend.SetVisibility(False)`.\n- **Limit to views:** `legend.SetViewNodeIDs([id1, id2])` takes a list of view node IDs. An empty list means all views. This works on any display node, such as `modelNode.GetDisplayNode()`.\n- **View IDs:** for a slice view, `lm.sliceWidget(name).mrmlSliceNode().GetID()`. For the 3D view, `lm.threeDWidget(0).mrmlViewNode().GetID()`.\n\nLimit the legend's display node, not the volume's. The volume must also be shown in the chosen slice view, so set it as the background there.\n\nVariables are lost between calls, so use one script that is safe to rerun:\n\n```python\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']\nvolumeNode = found[0] if found else slicer.util.loadVolume(path)\nvolumeNode.SetName('MyVolume')\nlm = slicer.app.layoutManager()\nviewIds = []\nfor name in ['Yellow']:   # only the views the user named\n    w = lm.sliceWidget(name)\n    w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())\n    w.sliceLogic().FitSliceToAll()\n    viewIds.append(w.mrmlSliceNode().GetID())\nlegend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(volumeNode)\nlegend.SetViewNodeIDs(viewIds)   # skip to show it in all views\nlegend.SetVisibility(True)\nprint(legend.GetClassName(), legend.GetVisibility())\nprint([legend.GetNthViewNodeID(i) for i in range(legend.GetNumberOfViewNodeIDs())])\nprint(len(slicer.util.getNodesByClass('vtkMRMLColorLegendDisplayNode')))\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])\n```\n\nBefore replying, confirm that the class is `vtkMRMLColorLegendDisplayNode`, visibility is 1, the view IDs are exactly the requested views, and the volume is listed once. If no legend node exists, the legend was not made."
  }
]
