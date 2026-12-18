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
    "name": "segments_from_intensity_thresholds",
    "category": "segment",
    "sources": [
      "12",
      "esc-0013"
    ],
    "description": "Use when the user wants segments built from a voxel condition on a volume: intensity ranges (thresholds), or geometry in RAS such as voxels within a distance of a point or inside a box",
    "body": "Split the work into two scripts. The first runs once: load the volume with `slicer.util.loadVolume(path)`, call `SetName`, and print its ID. The second does everything else and is safe to rerun. It fetches the volume with `slicer.util.getNode('MyVolume')`, removes any earlier segmentation with the same name, then builds the segments. If the second script fails, fix it and rerun only that one. Never load the file again.\n\nEach script must `import numpy as np` and read the array itself. Masks must be `uint8`; a boolean mask raises `Could not find a suitable VTK type for bool`. Write each mask with `slicer.util.updateSegmentBinaryLabelmapFromArray(mask, segNode, segId, volumeNode)`. Treat limits as inclusive (`<=`, `>=`) unless the user says otherwise. Put all segments into one segmentation node.\n\n**Geometric conditions (distance to a RAS point, box, half-space).** `arrayFromVolume` gives axes in **(k, j, i)** order. Get each voxel center's RAS position from the volume's own matrix with `vol.GetIJKToRASMatrix(m)`. The axes can be flipped (negative direction entries) and the origin can be anywhere. Do NOT compute positions as `index * spacing`, and do NOT treat `GetRASBounds` differences as spacing.\n\nThese do NOT exist: `slicer.modules.volumes.logic().SetReferenceImageGeometryParameterFromVolumeNode`, `slicer.util.setReferenceImageGeometryFromVolumeNode`, `logic.updateSegmentBinaryLabelmapFromArray`, `slicer.util.addSegmentation`. `SetBinaryLabelmapToSegment` does not accept a numpy array.\n\n```python\nimport numpy as np, vtk\nvol = slicer.util.getNode('MyVolume')\nfor old in slicer.util.getNodesByClass('vtkMRMLSegmentationNode'):\n    if old.GetName() == 'MySegmentation':\n        slicer.mrmlScene.RemoveNode(old)\narr = slicer.util.arrayFromVolume(vol)\nprint(arr.shape, float(arr.min()), float(arr.max()))\nm = vtk.vtkMatrix4x4()\nvol.GetIJKToRASMatrix(m)\nM = slicer.util.arrayFromVTKMatrix(m)\nk, j, i = np.meshgrid(*[np.arange(n) for n in arr.shape], indexing='ij')\nijk = np.stack([i.ravel(), j.ravel(), k.ravel()]).astype(float)\nras = ((M[:3, :3] @ ijk).T + M[:3, 3]).reshape(arr.shape + (3,))\nseg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')\nseg.CreateDefaultDisplayNodes()\nseg.SetReferenceImageGeometryParameterFromVolumeNode(vol)\ns = seg.GetSegmentation()\nmasks = {\n    'MySegmentA': (arr >= 10) & (arr <= 90),\n    'MySphere': np.linalg.norm(ras - np.array([10.0, 5.0, -3.0]), axis=-1) <= 6.0,\n    # box: (ras[..., 0] >= x0) & (ras[..., 0] <= x1) & ...\n}\nfor name, mk in masks.items():\n    sid = s.AddEmptySegment(name, name)\n    mask = mk.astype(np.uint8)\n    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)\n    back = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol)\n    print(name, int(mask.sum()), int(back.sum()))\nprint(M)\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])\n```\n\nBefore replying, confirm that every read-back count equals its mask sum and is above zero, the segment names are the ones the user asked for, and the volume list holds only one copy of the volume. A zero count for a threshold usually means the range lies outside the printed min and max. For a point, check that it lies inside `vol.GetRASBounds(b)`."
  }
]
