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
    "name": "create_segmentation_and_segments",
    "category": "segment",
    "sources": [
      "10",
      "12",
      "13",
      "15",
      "17",
      "18",
      "esc-0023"
    ],
    "description": "Use when the user wants to create or load a segmentation node, add, rename, recolor or list its segments, build a closed-surface (3D) representation, or show/hide segments or set their opacity in the 3D or slice views",
    "body": "All segment methods belong to the segmentation object `s = segNode.GetSegmentation()`. They are not on the segmentation node and not on a volume. `s.GetNthSegment(i)` needs an integer index. To look up a segment by its ID string, use `s.GetSegment(segId)`. Giving an ID string to `GetNthSegment` raises `TypeError`.\n\n- **Load:** `slicer.util.loadSegmentation(path)`, then call `SetName` on the returned node. `loadVolume` cannot read segmentation files.\n- **Create:** `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', name)`, then `CreateDefaultDisplayNodes()`. If a volume is involved, call `segNode.SetReferenceImageGeometryParameterFromVolumeNode(volumeNode)` with the node itself, not its ID.\n- **Add:** `s.AddEmptySegment(segmentId, segmentName, [r, g, b])` returns the new segment ID. Color components are floats between 0 and 1.\n- **Rename or recolor:** `s.GetSegment(segId).SetName(name)` and `s.GetSegment(segId).SetColor(r, g, b)`.\n- **List:** `s.GetNumberOfSegments()`, `s.GetNthSegmentID(i)`, `s.GetNthSegment(i).GetName()`. `s.GetSegmentIdBySegmentName(name)` returns `''` if no segment has that name.\n- **Closed surface:** `segNode.CreateClosedSurfaceRepresentation()` takes no arguments and builds surfaces for all segments. Read one surface with `segNode.GetClosedSurfaceRepresentation(segId, polyData)`. `s.ContainsRepresentation('Closed surface')` takes a single argument. Only segments that contain voxels produce a surface.\n- **Display (show/hide, opacity):** there is ONE display node for the whole segmentation: `d = segNode.GetDisplayNode()` (call `CreateDefaultDisplayNodes()` first). Per-segment settings take a segment ID: `d.SetSegmentVisibility(segId, True/False)`, `d.SetSegmentOpacity3D(segId, v)`, `d.SetSegmentOpacity2DFill(segId, v)`, `d.SetSegmentOpacity(segId, v)` (all views). For 3D, also `d.SetVisibility3D(True)` and `d.SetPreferredDisplayRepresentationName3D('Closed surface')`. To show only one segment, loop over all IDs and set visibility to `segId == wantedId`.\n\nThese do NOT exist: `segment.GetDisplayNode()`, `segNode.GetDefaultSegmentationDisplayNode()`, `logic.GetSegmentDisplayNode`, `view.GetScene()`, `segNode.AddEmptySegment`, `segNode.GetSegmentIdBySegmentName`, `segNode.GetNthSegment`, `s.GetSegments()`, `s.GetID()`, `volumeNode.GetSegmentation()`, `segNode.GetReferenceVolumeNode()`, `GetSegmentName`, `vtkMRMLSegmentNode`, `slicer.util.addSegmentation`. Don't create color nodes to color a segment. Any `from vtk import vtkMRML...` fails.\n\nLoad each file only once: look the node up by name first, as below, so the script is safe to rerun.\n\n```python\nimport vtk\nfound = [n for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode') if n.GetName() == 'MySegmentation']\nseg = found[0] if found else slicer.util.loadSegmentation(path)\nseg.SetName('MySegmentation')\nseg.CreateDefaultDisplayNodes()\ns = seg.GetSegmentation()\n# new segment instead: sid = s.AddEmptySegment('MySegment', 'MySegment', [1.0, 0.5, 0.0])\nsid = s.GetSegmentIdBySegmentName('MySegment')\nok = seg.CreateClosedSurfaceRepresentation()\nd = seg.GetDisplayNode()\nd.SetVisibility(True)\nd.SetVisibility3D(True)\nd.SetPreferredDisplayRepresentationName3D('Closed surface')\nfor i in range(s.GetNumberOfSegments()):\n    x = s.GetNthSegmentID(i)\n    d.SetSegmentVisibility(x, x == sid)   # only if the user wants just this one shown\nd.SetSegmentOpacity3D(sid, 0.5)\npd = vtk.vtkPolyData()\nseg.GetClosedSurfaceRepresentation(sid, pd)\nprint(ok, sid, s.ContainsRepresentation('Closed surface'), pd.GetNumberOfPoints())\nprint([(s.GetNthSegment(i).GetName(), d.GetSegmentVisibility(s.GetNthSegmentID(i)), d.GetSegmentOpacity3D(s.GetNthSegmentID(i))) for i in range(s.GetNumberOfSegments())])\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLSegmentationNode')])\n```\n\nBefore replying, compare the printed node name, segment names, colors, visibility and opacity with what the user asked for. When a surface was requested, its point count must be greater than zero. The user usually expects exactly one segmentation with the requested name."
  }
]
