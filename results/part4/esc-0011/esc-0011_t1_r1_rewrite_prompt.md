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
    "name": "export_segments_to_labelmap_volume",
    "category": "export",
    "sources": [
      "esc-0011"
    ],
    "description": "Use when the user wants one, several or all segments of a segmentation exported (converted) into a label map volume node in the scene",
    "body": "Don't build a label map volume by hand. Create an empty `vtkMRMLLabelMapVolumeNode` with the requested name and let the segmentations module logic fill it. The logic sets the voxels, spacing, origin and directions. The segmentation is not changed.\n\n- Chosen segments: `slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(segNode, ids, labelNode)`. `ids` is a `vtk.vtkStringArray` of segment **ID** strings, not a Python list and not names. Get each ID with `s.GetSegmentIdBySegmentName(name)` on `s = segNode.GetSegmentation()`. An empty ID means the name is wrong.\n- All segments: `ExportAllSegmentsToLabelmapNode(segNode, labelNode)`. Visible ones: `ExportVisibleSegmentsToLabelmapNode(segNode, labelNode)`.\n- To match a volume's grid, add it as the 4th argument: `ExportSegmentsToLabelmapNode(segNode, ids, labelNode, volumeNode)`.\n- Each exported segment gets its own label value (1, 2, ... in order). All return `True` on success.\n\nThese do NOT exist or don't work: `labelNode.SetDimensions`, `labelNode.SetImageSpacing`, `labelNode.SetBinaryLabelmap`, `segNode.GetReferenceImageGeometryParameterFromVolumeNode`, `vtk.vtkOrientedImageData`, `slicer.util.exportSegmentToLabelmap`. Load the segmentation file only once; in later scripts use `slicer.util.getNode(name)`.\n\n```python\nimport vtk, numpy as np\nseg = slicer.util.getNode('MySegmentation')\ns = seg.GetSegmentation()\nprint([(s.GetNthSegmentID(i), s.GetNthSegment(i).GetName()) for i in range(s.GetNumberOfSegments())])\nlab = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'MyLabelmap')\nids = vtk.vtkStringArray()\nids.InsertNextValue(s.GetSegmentIdBySegmentName('MySegment'))\nok = slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(seg, ids, lab)\na = slicer.util.arrayFromVolume(lab)\nprint(ok, lab.GetName(), lab.GetClassName(), a.shape, np.unique(a, return_counts=True), lab.GetSpacing())\nprint(s.GetNumberOfSegments(), [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLLabelMapVolumeNode')])\n```\n\nBefore replying, confirm `ok` is `True`, the array has non-zero voxels, exactly one label map has the requested name, and the segment count is unchanged."
  }
]
