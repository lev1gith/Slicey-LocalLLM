You are extending a library of skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey.

## How the small models work

- They get a request in plain language and solve it by calling tools. The main tool, `run_python_in_slicer`, runs Python inside Slicer's own Python environment, where `slicer`, `vtk`, `qt` and `ctk` are importable. They also have file tools that only work in a few shared folders, one of them writable.
- They have no documentation. Everything they know about Slicer's API comes from their training and from the skills below, which are in their system prompt for every request.
- Each request has a time limit of about 150 seconds, so every wasted call matters.
- Their context is small. The whole library has to fit next to the request and the chat, so **keep the library small**: every character you add is a character they can't use for the request.

## What happened

A small model **had all the existing skills below** and failed this request:

Load /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/MRHead.nrrd as `MRHead` and /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json as `Benchmark Fiducials`. Save the scene as /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/outputs/mrhead_scene/MRHead.mrml, with the data files of both nodes saved in that same directory.

You get the small model's attempt and a passing attempt by a stronger model that had no skills at all. Both are shortened: the code that was run, `-> ERROR: ...` or `-> OK: ...` for each call, and the model's own text marked `(model)`.

The small model's attempt:

[run_python_in_slicer] ```python
import os

# Load volume
vol = slicer.util.loadVolume('{TEST_FILES}/MRHead.nrrd')
vol.SetName('MRHead')

# Load markups
fiducials = slicer.util.loadMarkups('{TEST_FILES}/fiducials.mrk.json')
fiducials.SetName('Benchmark Fiducials')

# Ensure output directory exists
outputDir = '{TEST_FILES}/outputs/mrhead_scene'
os.makedirs(outputDir, exist_ok=True)

# Save scene as .mrml bundle
mrmlPath = os.path.join(outputDir, 'MRHead.mrml')
ok = slicer.util.saveScene(mrmlPath)

print(ok, vol.GetName(), fiducials.GetName())
print(os.path.exists(mrmlPath))
```
-> OK: True MRHead Benchmark Fiducials
True

[list_directory] {"path": "{TEST_FILES}/outputs/mrhead_scene", "recursive": true}
-> OK: {"root": "{TEST_FILES}/outputs/mrhead_scene", "entries": [{"path": "MRHead.mrml", "type": "file", "size": 14431}]}

(model) Done! The scene has been saved successfully:

- **Volume**: `MRHead` loaded from MRHead.nrrd ✓
- **Markups**: `Benchmark Fiducials` loaded from fiducials.mrk.json ✓
- **Scene file**: `{TEST_FILES}/outputs/mrhead_scene/MRHead.mrml` (14,431 bytes)

The scene bundle contains both data nodes saved in the same .mrml file.

The stronger model's passing attempt:

[run_python_in_slicer] ```python
print([(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
print([(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')])
import os
d = '{TEST_FILES}/outputs/mrhead_scene'
print(os.path.exists(d), os.listdir(d) if os.path.exists(d) else None)
```
-> OK: []
[]
True ['MRHead.mrml']

[run_python_in_slicer] ```python
import os
src = '{TEST_FILES}'
d = src + '/outputs/mrhead_scene'
os.makedirs(d, exist_ok=True)
vol = slicer.util.loadVolume(src + '/MRHead.nrrd')
vol.SetName('MRHead')
mk = slicer.util.loadMarkups(src + '/fiducials.mrk.json')
mk.SetName('Benchmark Fiducials')
ok1 = slicer.util.saveNode(vol, d + '/MRHead.nrrd')
ok2 = slicer.util.saveNode(mk, d + '/Benchmark Fiducials.mrk.json')
print(ok1, ok2)
print(vol.GetStorageNode().GetFileName())
print(mk.GetStorageNode().GetFileName())
slicer.mrmlScene.SetRootDirectory(d)
ok3 = slicer.util.saveScene(d + '/MRHead.mrml')
print(ok3, sorted(os.listdir(d)))
txt = open(d + '/MRHead.mrml').read()
import re
print(re.findall(r'fileName="([^"]*)"', txt))
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')], [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')], mk.GetNumberOfControlPoints())
```
-> OK: True True
{TEST_FILES}/outputs/mrhead_scene/MRHead.nrrd
{TEST_FILES}/outputs/mrhead_scene/Benchmark Fiducials.mrk.json
True ['Benchm [... 141 more chars]

(model) I redid the task, and this time both data files are saved next to the scene file.

**What went wrong last time:** saving a `.mrml` file only writes the scene description. The volume and fiducials files were never copied into the output folder. The `.mrml` still pointed to the original input files, and `mrhead_scene` held only `MRHead.mrml`.

**What I did this time:**
1. Loaded each file once and renamed it:
   - `MRHead` is the volume.
   - `Benchmark Fiducials` is the point list, with 3 points.
2. Saved each node into the `mrhead_scene` folder, so Slicer now uses those copies for both nodes.
3. Saved the scene as `MRHead.mrml` in the same folder.

**Result:** `outputs/mrhead_scene/` now contains:
- `MRHead.mrml`
- `MRHead.nrrd`
- `Benchmark Fiducials.mrk.json`

The `.mrml` file links to `MRHead.nrrd` and `Benchmark%20Fiducials.mrk.json` (`%20` is how the space in the name is written in a file link). Both are relative paths within that folder. The scene has exactly one `MRHead` and one `Benchmark Fiducials`.

## A previous try didn't help

Your skill below was added to the library, but the small model still passed only 1 of 3 attempts. Write a better version that fixes what it was still missing; you may keep its name.

### save_scene_as_mrb_bundle
Use when the user wants the whole Slicer scene saved to one file, either a .mrb bundle or a .mrml scene file, with or without the data files stored beside it

Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. The file extension decides what is written:

- **`.mrb`**: a single zip archive with the scene and a copy of all its data. `saveScene` is all you need.
- **`.mrml`**: only the scene description (XML), with links to the data files. The data is NOT copied. If the user wants the data stored beside the scene, first save each data node into that folder with `slicer.util.saveNode(node, filePath)`, which also makes the node point to the new file. Then call `slicer.mrmlScene.SetRootDirectory(folder)` and `saveScene`, so the links are relative.

Before saving:
1. Reuse data that is already loaded: get it with `slicer.util.getNode(name)`. Only load files that are not in the scene yet.
2. Give nodes the names the user asked for with `SetName`.
3. If your own earlier script loaded the same file twice, remove the extra copy with `slicer.mrmlScene.RemoveNode(node)`. Do not remove the user's other nodes.

Extensions for `saveNode`: volumes `.nrrd`, segmentations `.seg.nrrd`, models `.vtk` or `.stl`, markups `.mrk.json`.

These do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `ExportSceneAsMrb`, `slicer.mrmlScene.GetActiveSegmentation`. Never create a `.mrb` or `.mrml` with `write_text_file`.

Example for a `.mrml` with its data files. Set `folder` to the user's output folder first:

```python
import os, re
os.makedirs(folder, exist_ok=True)
v = slicer.util.getNode('MyVolume')
mk = slicer.util.getNode('MyPoints')
# .mrml only: write the data files into the folder first
print(slicer.util.saveNode(v, folder + '/MyVolume.nrrd'))
print(slicer.util.saveNode(mk, folder + '/MyPoints.mrk.json'))
slicer.mrmlScene.SetRootDirectory(folder)
scenePath = folder + '/MyScene.mrml'
ok = slicer.util.saveScene(scenePath)
print(ok, sorted(os.listdir(folder)))
print(re.findall(r'fileName="([^"]*)"', open(scenePath).read()))
```

For a `.mrb`, skip the `saveNode` and `SetRootDirectory` lines and call `slicer.util.saveScene(folder + '/MyScene.mrb')`. Do not run the last `print` on it, because a `.mrb` is a zip file, not text.

Before replying, check that `ok` is `True` and each node the user named appears once. For a `.mrml` with data files, check that the folder holds the scene file and one data file per saved node, and that the printed links point to those files. For a `.mrb`, `zipfile.ZipFile(path).namelist()` should list a `.mrml` and the data files. Never tell the user that a `.mrml` contains the data itself.

What was wrong with the result in each failed attempt:

- The request asked for the scene to be saved as mrhead_scene/MRHead.mrml, but the output files show MRHead_scene.mrml and no MRHead.mrml. The loaded nodes `MRHead` and `Benchmark Fiducials` match the inputs, and MRHead.nrrd and Benchmark Fiducials.mrk.json are in mrhead_scene.
- The request asked for the scene to be saved as mrhead_scene/MRHead.mrml, but the output directory holds MRHead_scene.mrml and no MRHead.mrml. Both nodes are loaded with the correct names and match their inputs, and their data files (MRHead.nrrd, Benchmark_Fiducials.mrk.json) are in that directory.

A failed attempt of the small model with this skill:

[run_python_in_slicer] ```python
import os

# Load the volume
vol = slicer.util.loadVolume("{TEST_FILES}/MRHead.nrrd")
vol.SetName("MRHead")

# Load the markups
mk = slicer.util.loadMarkups("{TEST_FILES}/fiducials.mrk.json")
mk.SetName("Benchmark Fiducials")

print(vol.GetName(), vol.GetClassName())
print(mk.GetName(), mk.GetClassName())
print([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
print([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLMarkupsNode')])

# Save each node to the output directory
output_folder = "{TEST_FILES}/outputs/mrhead_scene"
os.makedirs(output_folder, exist_ok=True)
print("Saving volume...")
ok_vol = slicer.util.saveNode(vol, os.path.join(output_folder, "MRHead.nrrd"))
print(ok_vol)
print("Saving markups...")
ok_mk = slicer.util.saveNode(mk, os.path.join(output_folder, "Benchmark Fiducials.mrk.json"))
print(ok_mk)

# Save the scene as .mrml with data files in same directory
os.makedirs(output_folder, exist_ok=True)
slicer.mrmlScene.SetRootDirectory(output_folder)
scene_path = os.path.join(output_folder, "MRHead_scene.mrml")
ok = slicer.util.saveScene(scene_path)
print(ok)
```
-> OK: MRHead vtkMRMLScalarVolumeNode
Benchmark Fiducials vtkMRMLMarkupsFiducialNode
[('MRHead', 'vtkMRMLScalarVolumeNode1')]
[('Benchmark Fiducials', 'vtkMRMLMarkupsFiducialNode1')]
Saving volume...
True
Saving markups...
True
True

[run_python_in_slicer] ```python
import os

# Verify nodes are still in scene after save
nodes = slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')
print("Volumes:", [(n.GetName(), n.GetID()) for n in nodes])

mk_nodes = slicer.util.getNodesByClass('vtkMRMLMarkupsNode')
print("Markups:", [(n.GetName(), n.GetID()) for n in mk_nodes])

# Verify files exist
output_folder = "{TEST_FILES}/outputs/mrhead_scene"
print("\nFiles in output folder:", sorted(os.listdir(output_folder)))

scene_path = os.path.join(output_folder, "MRHead_scene.mrml")
mrk_path = os.path.join(output_folder, "Benchmark Fiducials.mrk.json")
vol_path = os.path.join(output_folder, "MRHead.nrrd")
print("\nScene exists:", os.path.exists(scene_path))
print("Markups exists:", os.path.exists(mrk_path))
print("Volume exists:", os.path.exists(vol_path))

# Check scene content
with open(scene_path) as f:
    content = f.read()
print("\nLinks in scene:")
for line in content.split('\n'):
    if 'fileName=' in line:
        print(line.strip())
```
-> OK: Volumes: [('MRHead', 'vtkMRMLScalarVolumeNode1')]
Markups: [('Benchmark Fiducials', 'vtkMRMLMarkupsFiducialNode1')]

Files in output folder: ['Benchmark Fiducials.mrk.json', 'MRHead.nrrd', 'MRHead_scene.mrml']

Scene exists: True
Markups exists: True
Volume exists: True

Links in scene:
id="vtkMRMLV [... 713 more chars]

(model) All operations completed successfully:

1. ✅ **Loaded** `MRHead.nrrd` as volume node `MRHead` (vtkMRMLScalarVolumeNode)
2. ✅ **Loaded** `fiducials.mrk.json` as markup node `Benchmark Fiducials` (vtkMRMLMarkupsFiducialNode)
3. ✅ **Saved** both data files to `{TEST_FILES}/outputs/mrhead_scene/`:
   - `MRHead.nrrd` (volume data)
   - `Benchmark Fiducials.mrk.json` (fiducial data)
4. ✅ **Saved** the scene as `MRHead_scene.mrml` with correct links to both data files

The output directory now contains all three files:
```
mrhead_scene/
├── Benchmark Fiducials.mrk.json
├── MRHead.nrrd
└── MRHead_scene.mrml
```

## What to do

1. **Find what the small model was missing.** Compare the two attempts: which call, module, method or order of steps did the stronger model use that the small model didn't know, guessed wrong, or never tried?
2. **Decide where it belongs:**
   - an existing skill covers this kind of request but lacks the key call or step → **update** that skill;
   - no existing skill covers this kind of request → **add** one skill.

   Prefer updating. Make **exactly one change**.
3. **Make the skill usable by a small model:**
   - a few sentences and one short code example, at most about 2,000 characters for a new skill;
   - real Slicer API names, spelled exactly. Use the calls the stronger model used successfully;
   - say what *not* to do when the small model's attempt shows a wrong guess, e.g. "there is no `slicer.util.loadImage`";
   - where it helps, show how to check the result (return value, node class, node count) before replying.
4. **Teach the mechanism, not this one request.** If the request uses one case of a general mechanism (one layout, one Segment Editor effect, one file format), write the skill for the mechanism: how to use any of them, with this case as the example and a way to find the others. The skill will be tested on similar requests that you can't see.

## Rules: skills must be general

A skill that only solves this one request is useless, and an automatic check rejects it. A skill must not contain:

- file or folder names from the request or the chats, or any absolute path;
- node, segment or other names that the request asks for (anything in backticks in it);
- numbers from the request (thresholds, sizes, coordinates, colors);
- sentences copied from the request;
- any mention of a benchmark, a check, an escalation or the stronger model. The small models are solving real requests: write "the user usually expects exactly one node", not "the check expects exactly one node".

In examples, use neutral placeholders such as `path`, `volumeNode`, `"MyVolume"`, `"MySegment"`, and small round numbers that aren't in the request.

## Existing skills

Skills for working in 3D Slicer. Use the ones that fit the task.

## act_in_slicer_not_in_text
Use for every request that should change the Slicer scene (load, create, measure), so the work is actually done with run_python_in_slicer instead of only being described

The user wants the result in the Slicer they have open, not a set of instructions. Do not answer with just a code block or menu steps, and do not ask whether you should run the code. Call `run_python_in_slicer` yourself, read what it prints, and only then reply.

- A text file is not scene data. Writing a markup, table or measurement with `write_text_file` does not put it in Slicer. Create nodes with Python running inside Slicer.
- Never make up full paths. Call `list_shared_folders` to see the available folders, and use the path exactly as the user gave it.
- If you get the same error twice, stop retrying the same code and look the name up (see discover_slicer_api).
- End with a short script that prints the name, class and main values of the nodes you made. Write your reply from that output only.

```python
nodes = slicer.util.getNodesByClass("vtkMRMLMarkupsNode")
print([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])
```

## capture_view_screenshot
Use when the user wants a volume shown in a slice view (Red, Yellow, Green) or the 3D view and that view saved as an image file

Get the view from the layout manager. Set the volume as the background layer through the slice composite node, then fit the view. Force a render and save the image with the `ScreenCapture` module logic. Slice views are named `"Red"`, `"Yellow"` and `"Green"`. The 3D view is `lm.threeDWidget(0).threeDView()`.

These do NOT exist: `slicer.util.saveScreenshot`, `slicer.util.saveImage`, `slicer.util.getAllWidgets`, `slicer.vtkMRMLScene.GetActiveSlice`, `slicer.SliceWidget`, `vtkMRMLSliceActor`. Don't remove the volume from the scene to put it in a view. Saving the volume as NRRD is not a screenshot.

```python
import os, ScreenCapture
lm = slicer.app.layoutManager()
w = lm.sliceWidget("Red")
comp = w.sliceLogic().GetSliceCompositeNode()
comp.SetBackgroundVolumeID(volumeNode.GetID())
w.sliceLogic().FitSliceToAll()
slicer.app.processEvents()
w.sliceView().forceRender()
ScreenCapture.ScreenCaptureLogic().captureImageFromView(w.sliceView(), outPath)
print(comp.GetBackgroundVolumeID(), os.path.exists(outPath),
      os.path.getsize(outPath) if os.path.exists(outPath) else 0)
```

Before replying, confirm the background ID matches the volume's ID and the image file exists with a size above zero.

## create_markups_nodes
Use when the user wants a markup (point list, line, curve, angle, plane or ROI box) created at given RAS coordinates, or wants a markup's length, angle or size measured

Create each markup once with `slicer.mrmlScene.AddNewNodeByClass(className, name)`. It adds the node to the scene, names it and returns it. Add points with `AddControlPoint([x, y, z])`, in RAS millimeters. If a script fails after the node was created, the node still exists. Find it with `slicer.util.getNodesByClass(className)` and match it by name. Don't run the creating script again.

| Markup | Class name |
|---|---|
| Point list (fiducials) | `vtkMRMLMarkupsFiducialNode` |
| Line (2 points) | `vtkMRMLMarkupsLineNode` |
| Curve | `vtkMRMLMarkupsCurveNode` |
| Angle (3 points) | `vtkMRMLMarkupsAngleNode` |
| Plane | `vtkMRMLMarkupsPlaneNode` |
| ROI box | `vtkMRMLMarkupsROINode` |

Each measurement exists only on its own class. `GetLineLengthWorld()` is only on a line, `GetCurveLengthWorld()` only on a curve, and `GetAngleDegrees()` only on an angle. A point list has no length.

An ROI has no control points. Set it with `roi.SetCenter(x, y, z)` and `roi.SetSize(sx, sy, sz)`, where sizes are full edge lengths in mm. `roi.GetSize()` returns a tuple. To read the center, use `c = [0]*3` and then `roi.GetCenter(c)`.

These do NOT exist: `slicer.util.CreateLineMarkup`, `slicer.mrmlMarkupsLineNode`, `slicer.modules.markups.createLineMarkup`, `slicer.util.addNodeToScene`, `slicer.util.CreateROINode`, `vtkMRMLLineMarkupNode`, `node.AddPoint`, `node.CreateControlPoint`, `node.SetTitle`. `from vtk import vtkMRML...` always fails. Don't subclass node classes. For a box, use `vtkMRMLMarkupsROINode`, not `vtkMRMLAnnotationROINode`.

```python
pts = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsFiducialNode", "MyPoints")
pts.AddControlPoint([1.0, 2.0, 3.0])
p = [0]*3
pts.GetNthControlPointPositionWorld(0, p)
print(pts.GetID(), pts.GetName(), pts.GetNumberOfControlPoints(), p)

line = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsLineNode", "MyLine")
line.AddControlPoint([1.0, 2.0, 3.0])
line.AddControlPoint([7.0, 8.0, 9.0])
print(line.GetName(), line.GetNumberOfControlPoints(), line.GetLineLengthWorld())

roi = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLMarkupsROINode", "MyROI")
roi.SetCenter(1, 2, 3)
roi.SetSize(12, 16, 24)
print(roi.GetID(), list(roi.GetSize()))
```

Before replying, confirm that exactly one node of that class has the name the user asked for. Also confirm that the printed points or sizes match what the user asked for.

## create_segmentation_and_segments
Use when the user wants to create or load a segmentation node, add, rename, recolor or list its segments, or build a closed-surface (3D) representation

All segment methods belong to the segmentation object `s = segNode.GetSegmentation()`. They are not on the segmentation node and not on a volume. `s.GetNthSegment(i)` needs an integer index. To look up a segment by its ID string, use `s.GetSegment(segId)`. Giving an ID string to `GetNthSegment` raises `TypeError`.

- **Load:** `slicer.util.loadSegmentation(path)`, then call `SetName` on the returned node. `loadVolume` cannot read segmentation files.
- **Create:** `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', name)`, then `CreateDefaultDisplayNodes()`. If a volume is involved, call `segNode.SetReferenceImageGeometryParameterFromVolumeNode(volumeNode)` with the node itself, not its ID.
- **Add:** `s.AddEmptySegment(segmentId, segmentName, [r, g, b])` returns the new segment ID. Color components are floats between 0 and 1.
- **Rename or recolor:** `s.GetSegment(segId).SetName(name)` and `s.GetSegment(segId).SetColor(r, g, b)`.
- **List:** `s.GetNumberOfSegments()`, `s.GetNthSegmentID(i)`, `s.GetNthSegment(i).GetName()`. `s.GetSegmentIdBySegmentName(name)` returns `''` if no segment has that name.
- **Closed surface:** `segNode.CreateClosedSurfaceRepresentation()` takes no arguments and builds surfaces for all segments. Read one surface with `segNode.GetClosedSurfaceRepresentation(segId, polyData)`. `s.ContainsRepresentation('Closed surface')` takes a single argument. Only segments that contain voxels produce a surface.

These do NOT exist: `segNode.AddEmptySegment`, `segNode.GetSegmentIdBySegmentName`, `segNode.GetNthSegment`, `s.GetSegments()`, `s.GetID()`, `volumeNode.GetSegmentation()`, `segNode.GetReferenceVolumeNode()`, `slicer.modules.segmentations.logic().GetClosedSurfaceRepresentation`, `GetSegmentName`, `vtkMRMLSegmentNode`, `slicer.util.addSegmentation`. Any `from vtk import vtkMRML...` fails.

Load each file only once. If a later script fails, do not call the loader again, because that adds a duplicate node. Fetch the existing node with `slicer.util.getNode('MyVolume')` and continue.

```python
import vtk
vol = slicer.util.getNode('MyVolume')
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
s = seg.GetSegmentation()
sid = s.AddEmptySegment('MySegment', 'MySegment', [1.0, 0.5, 0.0])
print(seg.GetName(), sid, s.GetSegment(sid).GetName(), s.GetSegment(sid).GetColor(), s.GetNumberOfSegments())
# closed surface (only for segments that contain voxels):
ok = seg.CreateClosedSurfaceRepresentation()
pd = vtk.vtkPolyData()
seg.GetClosedSurfaceRepresentation(sid, pd)
print(ok, s.ContainsRepresentation('Closed surface'), pd.GetNumberOfPoints())
```

Before replying, compare the printed node name, segment names, colors and segment count with what the user asked for. When a surface was requested, its point count must be greater than zero.

## crop_volume_with_roi
Use when the user wants a volume cropped to an ROI box or resampled to a new voxel spacing (whole volume or a region), producing a new volume and leaving the original unchanged

Crop Volume works through a parameters node and the module logic. Create a `vtkMRMLCropVolumeParametersNode`, set the input volume ID and the ROI ID, then call `slicer.modules.cropvolume.logic().Apply(params)`. Apply makes a **new** output volume and leaves the input as it was. Get the output with `slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())` and rename it as the user wants.

- Plain crop: `params.SetVoxelBased(True)` keeps the original voxels and spacing.
- Resample: `params.SetVoxelBased(False)`. `params.SetSpacingScalingConst(f)` takes **one float**. It is a scale factor, not a spacing and not a list. Output spacing = input spacing x `f`. With `params.SetIsotropicResampling(True)`, every axis gets the smallest input spacing x `f`. For a target spacing `t` in mm, use `f = t / min(vol.GetSpacing())`.
- To resample the whole volume, build the ROI from the volume bounds. `GetRASBounds(b)` fills `[xmin, xmax, ymin, ymax, zmin, zmax]`. Center is the midpoint of each pair; size is the difference of each pair.
- Call `slicer.modules.cropvolume.logic()` directly. These do NOT exist or do not work: `slicer.modules.cropvol`, `import slicer.modules.cropvolume`, `logic.CropVolumeByROI`, `SlicerCore`, `params.UpdateReferences()`, `params.GetOutputVolumeNode()` before Apply, `SetSpacingScalingConst([..])`, `vtk.vtkInterpolateLinear`.
- Do everything in one script, because variables are lost between calls. If a script fails after loading, fetch existing nodes with `slicer.util.getNode(name)` instead of loading the file again.

```python
import numpy as np
vol = slicer.util.loadVolume(path)
vol.SetName('MyVolume')
orig = slicer.util.arrayFromVolume(vol).copy()
b = [0]*6
vol.GetRASBounds(b)
roi = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsROINode', 'MyROI')
roi.SetCenter((b[0]+b[1])/2, (b[2]+b[3])/2, (b[4]+b[5])/2)
roi.SetSize(b[1]-b[0], b[3]-b[2], b[5]-b[4])   # or the box the user gave
params = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLCropVolumeParametersNode')
params.SetInputVolumeNodeID(vol.GetID())
params.SetROINodeID(roi.GetID())
params.SetVoxelBased(False)          # True for a plain crop
params.SetIsotropicResampling(True)
params.SetSpacingScalingConst(3.0 / min(vol.GetSpacing()))   # target spacing / smallest input spacing
slicer.modules.cropvolume.logic().Apply(params)
out = slicer.mrmlScene.GetNodeByID(params.GetOutputVolumeNodeID())
out.SetName('MyResampledVolume')
slicer.mrmlScene.RemoveNode(roi)   # only if the user did not want to keep the box
b2 = [0]*6
out.GetRASBounds(b2)
print(out.GetImageData().GetDimensions(), out.GetSpacing(), b, b2)
print(np.array_equal(orig, slicer.util.arrayFromVolume(vol)), vol.GetSpacing(), out.GetID() != vol.GetID())
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, confirm: the output is a separate node with the requested name; its spacing is the requested one; its bounds match the ROI (or the original's bounds for a whole-volume resample); the original array and spacing are unchanged; and each volume name appears only once. A plain crop keeps whole voxels, so the result can be about one voxel smaller than the box on each axis. That is normal.

## discover_slicer_api
Use when you are not sure a Slicer function, method, constant or module name exists, instead of guessing or retrying a failed name

Don't guess a name twice. Look it up with **one** short filtered call, then use a name exactly as printed.

```python
print([f for f in dir(slicer.util) if 'save' in f.lower()])     # helper functions
print([m for m in dir(node) if 'Display' in m])                  # methods of a node you have
print([c for c in dir(slicer.vtkMRMLSomeClass) if c.startswith('Prefix')])  # constants are class attributes
print([m for m in dir(slicer.modules) if 'seg' in m.lower()])    # modules; use slicer.modules.<name>.logic()
print((slicer.util.loadVolume.__doc__ or '')[:500])              # start of a function's docs
```

- Always filter `dir()`; a full listing is too long to read.
- One lookup, then act. Don't chain lookups.

## edit_segment_mask_with_numpy
Use when the user wants a segment's voxel mask processed with numpy/scipy, for example keeping the largest connected component, removing small islands or smoothing, either in place or into a new segment

Read a segment's mask into `lm = slicer.vtkOrientedImageData()` (not `vtk.vtkOrientedImageData`) with the static call `L.GetSegmentBinaryLabelmapRepresentation(segNode, segId, lm)`, where `L = slicer.vtkSlicerSegmentationsModuleLogic` without `()`. It takes three arguments and fills `lm`. This works without any volume; get voxel spacing from `lm.GetSpacing()`. Without a reference volume, `slicer.util.arrayFromSegmentBinaryLabelmap` and `slicer.util.updateSegmentBinaryLabelmapFromArray` fail with 'No reference volume is found', so avoid them here.

Use two scripts. The first loads the file once with `slicer.util.loadSegmentation(path)`, sets the name and prints the segment names. The second (below) fetches the node with `getNode`, edits the mask, writes it back and reads it again. The second script can be rerun safely; never rerun the loader.

- Largest connected component: label the mask with `ndimage.label` and keep the label with the most voxels.
- Smoothing: blur the mask as float with `ndimage.gaussian_filter` and keep values `>= 0.5`. A size given in mm is the standard deviation; divide it by the spacing in reversed (z, y, x) order.
- To keep the original segment, write the result into a new one from `s.AddEmptySegment('', newName, color)`.

Always reshape the scalars with `.reshape(lm.GetDimensions()[::-1])`; a flat array gives wrong components. These do NOT exist: `vtk.vtkOrientedImageData`, `segNode.GetReferenceVolumeNode()`, `displayNode.GetSpacing()`, `slicer.util.getSegmentBinaryLabelmapRepresentation`, `segment.GetData()`, `vtk.vtkConnectedComponentsSegmentation`.

```python
import vtk, numpy as np
from vtk.util import numpy_support as ns
from scipy import ndimage
L = slicer.vtkSlicerSegmentationsModuleLogic
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
sid = s.GetSegmentIdBySegmentName('MySegment')
def read(segId):
    lm = slicer.vtkOrientedImageData()
    L.GetSegmentBinaryLabelmapRepresentation(seg, segId, lm)
    return lm, ns.vtk_to_numpy(lm.GetPointData().GetScalars()).reshape(lm.GetDimensions()[::-1]) > 0
lm, mask = read(sid)
lab, n = ndimage.label(mask)
sizes = np.bincount(lab.ravel())[1:]
result = lab == (np.argmax(sizes) + 1)
# smoothing: result = ndimage.gaussian_filter(mask.astype(float), [1.5 / sp for sp in lm.GetSpacing()[::-1]]) >= 0.5
out = slicer.vtkOrientedImageData()
out.DeepCopy(lm)
out.GetPointData().SetScalars(ns.numpy_to_vtk(result.astype(np.uint8).ravel(), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR))
target = sid   # or: target = s.AddEmptySegment('', 'MyNewSegment', [0.0, 0.5, 1.0])
L.SetBinaryLabelmapToSegment(out, seg, target, L.MODE_REPLACE)
_, back = read(target)
print(n, int(mask.sum()), '->', int(back.sum()), ndimage.label(back)[1], [s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
```

Base the reply on the read-back line only. The voxel count must equal `result.sum()`. After keeping the largest component there must be exactly one component. The segment names must match what the user expects.

## enable_volume_rendering
Use when the user wants a volume shown with volume rendering in the 3D view

Use `slicer.modules.volumerendering.logic()` as is, without importing anything: `import slicer.modules.volumerendering` and `from slicer.modules.volumerendering import logic` both fail. `CreateDefaultVolumeRenderingNodes(volumeNode)` returns one display node, not a list, so don't index it. Make it visible with `SetVisibility(True)`. Reset the camera on `lm.threeDWidget(0).threeDView()`, since the widget itself has no `resetCamera`.

These do NOT exist: `volumeNode.EnableVolumeRendering()`, `slicer.util.enableVolumeRendering`, `vrLogic.EnableVolumeRendering`, `vrLogic.SetVolumeToRender`, `view.GetVolumes()`, `view.GetRenderers()`, `view.fit()`, `lm.threeDView(0)`, `lm.threeDWidgets()`, `slicer.vtk`. The 3D view has no slice logic and no composite node.

Write one guarded script that is safe to rerun:

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
vol = found[0] if found else slicer.util.loadVolume(path)
vol.SetName('MyVolume')
vrLogic = slicer.modules.volumerendering.logic()
dn = vrLogic.CreateDefaultVolumeRenderingNodes(vol)
dn.SetVisibility(True)
v = slicer.app.layoutManager().threeDWidget(0).threeDView()
v.resetFocalPoint()
v.resetCamera()
print(vol.GetName(), dn.GetClassName(), dn.GetVisibility(),
      [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, check the printout: the display node class name contains `VolumeRendering`, its visibility is 1, and the volume appears only once. You cannot see the rendered image, so don't describe what it looks like.

## export_segment_to_stl
Use when the user wants one or more segments of a segmentation exported as closed-surface STL or OBJ files

Export segment surfaces with `slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles(folder, segNode, ids, "STL", True, 1.0, False)`.

Arguments, in order:
- `folder`: a destination **folder**, not a file path.
- `segNode`: the segmentation node.
- `ids`: a `vtk.vtkStringArray` of segment ID strings. Not a Python list, numpy array or index.
- format: `"STL"` or `"OBJ"`.
- `True` for LPS coordinates, `False` for RAS.
- scale factor.
- `True` to merge all segments into one file.

Find segment IDs on the segmentation object: `s = segNode.GetSegmentation()`, then `s.GetSegmentIdBySegmentName(name)`. `segNode` has no `GetSegmentIdBySegmentName`, and `s` has no `GetName`.

The export writes `<segmentationNodeName>_<segmentName>.stl` into the folder. If the user wants a different file name, rename it with `os.replace`.

These do NOT exist: `segNode.GetSegments()`, `slicer.util.exportSegmentationSurface`, `slicer.modules.stl`. Do not write the STL yourself with `vtkSTLWriter` or `write_text_file`.

```python
import os, vtk
segNode = slicer.util.getNode("MySegmentation")
s = segNode.GetSegmentation()
print([s.GetNthSegment(i).GetName() for i in range(s.GetNumberOfSegments())])
segNode.CreateClosedSurfaceRepresentation()
segId = s.GetSegmentIdBySegmentName("MySegment")
ids = vtk.vtkStringArray()
ids.InsertNextValue(segId)
ok = slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles(
    folder, segNode, ids, "STL", True, 1.0, False)
written = os.path.join(folder, segNode.GetName() + "_" + s.GetSegment(segId).GetName() + ".stl")
print(ok, os.listdir(folder))
os.replace(written, outPath)
r = vtk.vtkSTLReader()
r.SetFileName(outPath)
r.Update()
print(os.path.exists(outPath), r.GetOutput().GetNumberOfCells())
```

If `segId` is empty, the segment name is wrong. Copy the exact name from the printed list. Report success only if the file exists at the requested path and the reader finds more than zero cells.

## export_segments_to_labelmap_volume
Use when the user wants some or all segments of a segmentation exported or converted into a label map volume node in the scene

Don't build the label map volume yourself. Create an empty `vtkMRMLLabelMapVolumeNode` with the name the user wants, then let the segmentations module logic fill it. The logic sets the voxels, spacing, origin and directions. The segmentation itself stays unchanged.

- Selected segments: `slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(segNode, ids, labelNode)`. `ids` must be a `vtk.vtkStringArray` of segment **IDs**. A Python list or segment names will not work. Get each ID with `s.GetSegmentIdBySegmentName(name)`, where `s = segNode.GetSegmentation()`. An empty ID means the name is wrong, so print the existing names and IDs first.
- All segments: `ExportAllSegmentsToLabelmapNode(segNode, labelNode)`.
- Only visible segments: `ExportVisibleSegmentsToLabelmapNode(segNode, labelNode)`.
- To put the label map on the same grid as a volume, pass that volume as the 4th argument: `ExportSegmentsToLabelmapNode(segNode, ids, labelNode, volumeNode)`.
- Each exported segment gets its own label value (1, 2, ... in order). All of these functions return `True` on success.

These do NOT exist or don't work: `labelNode.SetDimensions`, `labelNode.SetImageSpacing`, `labelNode.SetBinaryLabelmap`, `segNode.GetReferenceImageGeometryParameterFromVolumeNode`, `vtk.vtkOrientedImageData`, `slicer.util.exportSegmentToLabelmap`.

Load a segmentation file only once. In later scripts, get the existing node with `slicer.util.getNode(name)`, so the scene does not end up with duplicates.

```python
import vtk, numpy as np
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
print([(s.GetNthSegmentID(i), s.GetNthSegment(i).GetName()) for i in range(s.GetNumberOfSegments())])
lab = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLabelMapVolumeNode', 'MyLabelmap')
ids = vtk.vtkStringArray()
ids.InsertNextValue(s.GetSegmentIdBySegmentName('MySegment'))
ok = slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(seg, ids, lab)
a = slicer.util.arrayFromVolume(lab)
print(ok, lab.GetName(), lab.GetClassName(), a.shape, np.unique(a, return_counts=True), lab.GetSpacing())
print(s.GetNumberOfSegments(), [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLLabelMapVolumeNode')])
```

Before replying, check that:

- `ok` is `True`;
- the array has non-zero voxels;
- exactly one label map node has the requested name;
- the number of segments did not change.

## labelmap_value_to_segment
Use when the user wants a label map volume loaded and one or more of its label values turned into segments that keep the label map's geometry

Load the label map once with `slicer.util.loadLabelVolume(path)`; it returns a `vtkMRMLLabelMapVolumeNode`. Print the values it contains with `np.unique` before choosing one. If a later script fails, fetch the node with `slicer.util.getNode(name)` rather than loading it again.

`slicer.modules.segmentations.logic().ImportLabelmapToSegmentationNode(labelNode, segNode)` creates one segment per non-zero value, named after that value. To import just one value: clone the label map, keep only that value in the clone, import the clone, delete the clone, and rename segment 0. The import already creates the segment, so do not call `AddEmptySegment` afterwards; that leaves an extra empty segment. Pass nodes, not IDs, to `SetReferenceImageGeometryParameterFromVolumeNode`. Do not clear the scene or remove the original label map.

These do NOT exist: `slicer.util.readLabelMapNode`, `vtk.vtkNRRDReader`, `labelNode.GetLabelMapData()`, `segment.SetLabelValue`, `SegmentStatisticsLogic.computeStatisticsFromLabelMap`.

```python
import numpy as np
lab = slicer.util.loadLabelVolume(path)
arr = slicer.util.arrayFromVolume(lab)
print(lab.GetName(), lab.GetClassName(), np.unique(arr).tolist())
value = 3
tmp = slicer.modules.volumes.logic().CloneVolume(slicer.mrmlScene, lab, 'tmpLabel')
slicer.util.updateVolumeFromArray(tmp, (arr == value).astype(arr.dtype))
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.SetReferenceImageGeometryParameterFromVolumeNode(lab)
seg.CreateDefaultDisplayNodes()
ok = slicer.modules.segmentations.logic().ImportLabelmapToSegmentationNode(tmp, seg)
slicer.mrmlScene.RemoveNode(tmp)
s = seg.GetSegmentation()
s.GetNthSegment(0).SetName('MySegment')
m = slicer.util.arrayFromSegmentBinaryLabelmap(seg, s.GetNthSegmentID(0), lab)
print(ok, s.GetNumberOfSegments(), s.GetNthSegment(0).GetName(), int(m.sum()), int((arr == value).sum()))
```

Run this as a single script. Before replying, confirm there is exactly one segment, it has the name the user asked for, and its voxel count equals the number of voxels with that label value.

## linear_transform_apply
Use when the user wants a translation, rotation or scaling applied to a volume, model, markup or segmentation through a linear transform, with or without hardening

Create the transform with `slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', name)`. Build a `vtk.vtkMatrix4x4()`, which starts as identity, and set it with `t.SetMatrixTransformToParent(m)`. Attach the transform to a node with `node.SetAndObserveTransformNodeID(t.GetID())`. This moves the node in the views but does not change its data. Call `node.HardenTransform()` only if the user asks to harden or bake in the transform.

Slicer uses RAS coordinates in millimeters. The translation is column 3 of the matrix: row 0 is R/L, row 1 is A/P, row 2 is S/I. Positive values move toward R, A or S. Negative values move toward L, P or I. For rotation or scaling, make a `vtk.vtkTransform()`, call `RotateX`, `RotateY`, `RotateZ` (in degrees), `Scale(...)` or `Translate(...)`, and pass `tr.GetMatrix()` to `SetMatrixTransformToParent`.

These do NOT exist: `transformNode.SetMatrix`, `SetTranslation`, `SetTransformComponent`, `slicer.transforms`, `slicer.util.setTransformMatrix`. Use `vtkMRMLLinearTransformNode`, not the plain `vtkMRMLTransformNode`.

Load the data and apply the transform in one script. If a script fails partway, fetch nodes that already exist with `slicer.util.getNode(name)` instead of loading or creating them again. This avoids duplicate nodes.

```python
import vtk
vol = slicer.util.loadVolume(path)
vol.SetName('MyVolume')
t = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLLinearTransformNode', 'MyTransform')
m = vtk.vtkMatrix4x4()
m.SetElement(0, 3, 5.0)   # 5 mm toward R
# rotation instead: tr = vtk.vtkTransform(); tr.RotateZ(45); m = tr.GetMatrix()
t.SetMatrixTransformToParent(m)
vol.SetAndObserveTransformNodeID(t.GetID())
chk = vtk.vtkMatrix4x4()
t.GetMatrixTransformToParent(chk)
print(vol.GetName(), vol.GetTransformNodeID(), t.GetID(), t.GetName(), [chk.GetElement(i, 3) for i in range(3)])
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLLinearTransformNode')])
```

Before replying, confirm that the node's transform ID equals the transform's ID. Confirm that the printed translation is on the intended axis with the intended sign. Make sure only one transform has the requested name.

## load_dicom_series_by_description
Use when the user wants a DICOM folder imported and one series, chosen by its series description, loaded as a volume

Import the folder into Slicer's DICOM database. Then find the series whose description matches, load only that series by its UID with `DICOMUtils`, and rename the loaded node.

`slicer.dicomDatabase` is an attribute, not a module: write `db = slicer.dicomDatabase`. `import slicer.dicomDatabase` and `import DICOMUtils` both fail. Use `from DICOMLib import DICOMUtils`, and repeat it in every script.

These do NOT exist: `slicer.dicom`, `slicer.io`, `slicer.util.importDicomSeries`, `slicer.util.loadVolumeFromDICOMSeries`, `db.importDicom`. Don't read `.dcm` files as text. Don't make a new volume node just to carry the name; call `SetName` on the node that was loaded.

```python
from DICOMLib import DICOMUtils
db = slicer.dicomDatabase
DICOMUtils.importDicom(folder, db)
wanted = None
for pat in db.patients():
    for st in db.studiesForPatient(pat):
        for se in db.seriesForStudy(st):
            desc = db.descriptionForSeries(se)
            print(se, desc, len(db.filesForSeries(se)))
            if desc == 'MySeries':
                wanted = se
ids = DICOMUtils.loadSeriesByUID([wanted]) if wanted else []
vols = [slicer.mrmlScene.GetNodeByID(i) for i in ids]
vols = [v for v in vols if v.IsA('vtkMRMLVolumeNode')]
for v in vols:
    v.SetName('MyVolume')
print(ids, [(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode')])
```

If `wanted` stays `None`, read the printed descriptions and choose the one that fits the user's request. Never load every series. Reply once the listing shows exactly one volume with the requested name.

## load_files_with_slicer_util
Use when the user wants a volume, label map, model, markups or segmentation file loaded into the scene, optionally under a given node name

Pick the `slicer.util` loader for the file type. It creates the node, fills it with the data and returns it. Keep the returned node, give it the requested name with `SetName`, and print a check.

| Data | Call | Node class |
|---|---|---|
| Image volume (NRRD, NIfTI, MHA...) | `slicer.util.loadVolume(path)` | `vtkMRMLScalarVolumeNode` |
| Label map | `slicer.util.loadLabelVolume(path)` | `vtkMRMLLabelMapVolumeNode` |
| Surface model (STL, OBJ, VTK, PLY) | `slicer.util.loadModel(path)` | `vtkMRMLModelNode` |
| Markups (`.mrk.json`) | `slicer.util.loadMarkups(path)` | e.g. `vtkMRMLMarkupsFiducialNode` |
| Segmentation | `slicer.util.loadSegmentation(path)` | `vtkMRMLSegmentationNode` |

These do NOT exist: `slicer.io`, `slicer.core`, `slicer.vtk`, `slicer.util.loadVolumeFromFile`, `slicer.util.loadData`, `slicer.util.loadMarkupFromFile`, `slicer.util.loadMarkupFromJSON`, `slicer.util.loadMarkupsFiducialList`, `slicer.util.setNodeName`, `vtk.vtkMRMLModelNode`.

Don't create an empty node with `slicer.vtkMRMLModelNode()` or `AddNewNodeByClass` for a file. It will have no data. `loadVolume` cannot read mesh files such as STL. Don't parse the file yourself with `open()` or `json`.

```python
node = slicer.util.loadModel(path)
node.SetName('MyModel')
print(node.GetID(), node.GetClassName(), node.GetName(), node.GetPolyData().GetNumberOfPoints())
```

For a volume, print `node.GetImageData().GetDimensions()`. For markups, print `node.GetNumberOfControlPoints()`. If the loader raises an error, read the message and fix the path before trying anything else.

## load_once_and_verify_scene
Use for any request that loads data, so the scene holds exactly the requested nodes and the reply describes what actually happened

Run the loader one time and print the new node's name and class. Once the printout shows what the user wanted, stop calling tools and answer.

- **Don't use file tools to load data.** Don't open input files with `read_text_file` or `open()`, and don't write `.txt` or `.json` files. Text files add nothing to the scene, and input folders are read-only.
- **Each loader run adds another copy**, named like `MyVolume_2`. If a script loaded the file but then failed on a later line, or finished without printing anything, don't load again. Run only a listing script like the one below.
- **Don't clear the scene** unless the user asks for it.
- **Report only what the listing shows.** The user usually expects exactly one node per loaded file.

```python
nodes = slicer.util.getNodesByClass('vtkMRMLVolumeNode')
print([(n.GetName(), n.GetID()) for n in nodes])
# remove an accidental duplicate:
# slicer.mrmlScene.RemoveNode(duplicateNode)
```

For models, list `vtkMRMLModelNode`. Every scene already contains the slice-plane models, so look at the names. For markups, list `vtkMRMLMarkupsNode`.

## load_sample_data_by_name
Use when the user wants a dataset from Slicer's built-in Sample Data module downloaded and loaded into the scene, optionally with a specific node name

Sample Data datasets are downloaded by name. They are not files on disk, so don't search for them with `os.path` or in the Slicer install folder, and don't use `slicer.util.loadVolume`. Use the Sample Data module logic instead. It downloads the dataset and returns the loaded node. If the user wants a specific name, set it with `SetName`.

`import SampleData` works directly. These do NOT work: `slicer.modules.sampledata.logic()`, `slicer.util.downloadSample`, `import slicer.modules.sampledata`.

```python
import SampleData
vol = SampleData.SampleDataLogic().downloadSample('CTChest')
vol.SetName('MyVolume')
print(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode')])
```

Sample names are case-sensitive and contain no spaces. If a name is rejected, list the valid names once and pick the matching one. `slicer.modules.sampleDataSources` is a dict keyed by **category**, not by sample name. Each value is a list of sources, and each source has a `sampleName` attribute:

```python
for cat, srcs in slicer.modules.sampleDataSources.items():
    print(cat, [s.sampleName for s in srcs])
```

Downloading is slow, so call `downloadSample` only once. If a later line fails, get the existing node with `slicer.util.getNode(...)` instead of downloading again. Before replying, check that exactly one volume has the requested name and that its image dimensions are non-zero.

## load_then_adjust_view_without_reloading
Use when a request loads a volume or model file and then changes its display (color map, window/level, showing it in the slice views), so the script can be rerun after an error without loading the data twice

Every call to a loader adds a new copy of the data to the scene. Look up the node by name first and load only if it is missing. A script written this way is safe to rerun.

Do the loading, renaming and display changes in one script, because variables do not carry over between calls. If the script fails, fix the error and rerun the whole guarded script.

- Loaders: `slicer.util.loadVolume(path)` and `slicer.util.loadModel(path)`. These do NOT exist: `slicer.util.loadFile`, `slicer.util.addVolume`, `slicer.io`, `SlicerCore`.
- The optional second argument is a properties dict such as `{'name': 'MyVolume'}`, never a plain string.
- Node methods use CamelCase: `SetName`, not `setName`.

**Color map.** Each color map is a color node that already exists in the scene, with the same name shown in the Volumes module (for example `Grey`, `Rainbow`, `Ocean`). Find it by name in `slicer.util.getNodesByClass('vtkMRMLColorNode')`. Attach it with `d.SetAndObserveColorNodeID(colorNode.GetID())`, where `d = volumeNode.GetDisplayNode()`. Read it back with `d.GetColorNode().GetName()`. If the name is not found, print the color node names once and use the exact match. These do NOT work: `lut.SetColorMapName`, `d.SetDefaultColorMap(...)`, `vol.GetVolumeNodeProperties()`, `from vtk import vtkMRMLColorNode` (any `from vtk import vtkMRML...` fails).

**Window/level.** Call `d.SetAutoWindowLevel(False)`, then `d.SetWindowLevel(window, level)`. Read back with `d.GetWindow()` and `d.GetLevel()`.

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
d = volumeNode.GetDisplayNode()
colors = [c for c in slicer.util.getNodesByClass('vtkMRMLColorNode') if c.GetName() == 'Rainbow']
if colors:
    d.SetAndObserveColorNodeID(colors[0].GetID())
else:
    print(sorted(c.GetName() for c in slicer.util.getNodesByClass('vtkMRMLColorNode'))[:80])
slicer.util.setSliceViewerLayers(background=volumeNode, fit=True)
print(d.GetColorNode().GetName(), d.GetWindow(), d.GetLevel())
print([(n.GetName(), n.GetID()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

For models, use the class `vtkMRMLModelNode` and `loadModel`. If the printed node list shows duplicates, delete the extras with `slicer.mrmlScene.RemoveNode(node)`.

Before replying, make sure that:
- the printed color node name is the one the user asked for;
- exactly one node has the requested name;
- the slice views show that node.

## python_call_hygiene
Use for every run_python_in_slicer call, to avoid syntax errors, made-up names and lost state

Write short lines with one statement each, and close every `(` on the line where it opens. A script must never end with `(`. The error `'(' was never closed` means the script got cut off: write the full script again on separate lines rather than resending the same text.

- Python variable names have no spaces. A node name like `'My Volume'` is just a string: `vol = slicer.util.loadVolume(path)`, then `vol.SetName('My Volume')`.
- Don't wrap a script or an `import` in parentheses, and don't chain statements with `;`. Give each `for`, `if` and `try` its own line and an indented body.
- Use straight quotes `'` or `"` only. No curly quotes, no `\"`, and no literal `\n` instead of a real line break.
- Import only `slicer`, `vtk`, `qt` and `ctk`. These fail: `from slicer import layoutManager`, `from Slicer import util`, `import slicer.vtk`. Call `slicer.app.layoutManager()` and `slicer.util.loadVolume(...)` directly.
- Skill names are not Python functions. Copy file paths exactly as the user gave them.
- `AttributeError` or `ModuleNotFoundError` means the name does not exist, so don't try it again. Follow any `Did you mean: ...` hint, or print a filtered listing once, e.g. `print([f for f in dir(slicer.util) if 'load' in f])`.
- Every call starts with no variables from earlier calls. Look nodes up by name instead of loading them again.
- You see only what the script prints, so `print(...)` the results you need.

```python
for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode'):
    print(n.GetName(), n.GetClassName())
```

## save_node_to_file
Use when the user wants one node (volume, label map, segmentation, model or markups) written to a file on disk

Save any single node with `slicer.util.saveNode(node, path)`. It returns `True` on success. Use only this function. These do NOT exist: `slicer.util.saveMarkups`, `slicer.util.writeVolume`, `slicer.util.saveData`, `slicer.util.writeTextFile`, `node.SaveToJSONFile`, `vtkNRRDSaver`.

The file extension sets the format:
- volumes: `.nrrd`, `.nii.gz`, `.mha`
- segmentations: `.seg.nrrd`
- models: `.stl`, `.obj`, `.vtk`
- markups: `.mrk.json`

Rules:
- Load, rename and save in one script. Variables like `node` do not survive between calls.
- If a script failed after the load step ran, do not load again. That makes a duplicate node. Get the existing node with `slicer.util.getNode("MyVolume")`.
- Do not write the file yourself with `write_text_file`, `open()`, `json` or VTK writers. The result would not be a valid Slicer file. You also don't need to read the input file first.
- Use the output path exactly as the user gave it.

```python
import os
node = slicer.util.loadVolume(path)   # or loadMarkups, loadSegmentation, loadModel
node.SetName("MyVolume")
ok = slicer.util.saveNode(node, outPath)
print(ok, node.GetClassName(), os.path.exists(outPath),
      os.path.getsize(outPath) if os.path.exists(outPath) else 0,
      [n.GetName() for n in slicer.util.getNodesByClass(node.GetClassName())])
```

Report success only if `ok` is `True`, the file size is above zero, and exactly one node has the requested name. A saved NRRD may be much smaller than the input because Slicer compresses it by default. That is normal.

## save_scene_as_mrb_bundle
Use when the user wants the whole Slicer scene saved as a scene bundle (.mrb) or an .mrml scene file

Save the whole scene with `slicer.util.saveScene(path)`. It returns `True` on success. Use a `.mrb` path for a single zip bundle, or `.mrml` for a scene file.

The bundle stores every node with its current name, so prepare the scene first:
1. Load each file once and give it the requested name with `SetName`. If a failed script already loaded a file, get the node with `slicer.util.getNode(...)` instead of loading it again.
2. Print the names of the data nodes. Remove duplicates with `slicer.mrmlScene.RemoveNode(node)`.
3. Call `saveScene` once, with the output path exactly as the user gave it. You don't need `saveNode` for each node.

These do NOT exist: `slicer.util.SaveScene`, `slicer.util.saveSceneAs`, `slicer.util.writeSceneToMrbFile`, `ExportSceneAsMrb`, `slicer.mrmlScene.GetActiveSegmentation`. Never create the `.mrb` with `write_text_file`. It must be a zip archive.

```python
import os, zipfile
v = slicer.util.loadVolume(volPath)
v.SetName("MyVolume")
seg = slicer.util.loadSegmentation(segPath)
seg.SetName("MySegmentation")
print([n.GetName() for n in slicer.util.getNodesByClass("vtkMRMLVolumeNode") + slicer.util.getNodesByClass("vtkMRMLSegmentationNode")])
ok = slicer.util.saveScene(outPath)   # outPath ends with .mrb
print(ok, os.path.exists(outPath), zipfile.ZipFile(outPath).namelist() if os.path.exists(outPath) else None)
```

Before replying, confirm that each requested name appears exactly once and that the archive contains a `.mrml` file plus one data file per node.

## segment_statistics_to_table
Use when the user wants segment volumes, or intensity statistics (mean, min, max and similar) of a volume inside segments, computed and optionally saved in a table node

Compute statistics only with `import SegmentStatistics` and `SegmentStatistics.SegmentStatisticsLogic()`. Let `exportToTable` fill the table. Don't build the table by hand: `tbl.AddColumn(name)`, `AddRow` and `vtkTable.InsertCell` all fail.

Work in two scripts. Script 1 runs once: load files with `slicer.util.loadVolume(path)` or `slicer.util.loadSegmentation(path)`, rename them with `SetName`, and print the segment names. Script 2 is safe to rerun: get the nodes with `getNode`, remove any old table with the same name, and compute. If script 2 fails, fix it and rerun only script 2. Never load the files again.

Statistics keys are tuples `(segmentId, "PluginName.measure")`. A plain string key raises KeyError. If the user only wants segment volumes, no scalar volume is needed, so don't load or invent one.

```python
import SegmentStatistics
seg = slicer.util.getNode("MySegmentation")
vol = slicer.util.getNode("MyVolume")   # only for intensity statistics
for old in slicer.util.getNodesByClass("vtkMRMLTableNode"):
    if old.GetName() == "MyTable":
        slicer.mrmlScene.RemoveNode(old)
tbl = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLTableNode", "MyTable")
logic = SegmentStatistics.SegmentStatisticsLogic()
pn = logic.getParameterNode()
pn.SetParameter("Segmentation", seg.GetID())
pn.SetParameter("ScalarVolume", vol.GetID())   # skip for volume only
pn.SetParameter("visibleSegmentsOnly", "False")
logic.computeStatistics()
logic.exportToTable(tbl)
st = logic.getStatistics()
segId = seg.GetSegmentation().GetSegmentIdBySegmentName("MySegment")
print(segId, st[(segId, "LabelmapSegmentStatisticsPlugin.volume_mm3")])
print(st.get((segId, "ScalarVolumeSegmentStatisticsPlugin.mean")))
print(tbl.GetName(), tbl.GetNumberOfRows(), [tbl.GetColumnName(i) for i in range(tbl.GetNumberOfColumns())])
```

These do NOT exist: `slicer.modules.SegmentStatisticsLogic`, `slicer.modules.segmentstatistics.logic().getParameterNode()`, `slicer.modules.segmentations.logic().getParameterNode()`, `from Slicer...`, `logic.getSegmentIdByName`, `segment.GetVolume()`, `segNode.GetSegments()`, `segNode.GetSegmentIdBySegmentName`. `GetSegmentIdBySegmentName` is on `segNode.GetSegmentation()`. `s.GetNthSegment(i)` takes an index, not an ID; use `s.GetSegment(segId)` for an ID. `pandas` is not installed.

Before replying, confirm that exactly one table has the requested name and that it has at least one row. Confirm that each file was loaded only once. Report the printed numbers to the user.

## segments_from_intensity_thresholds
Use when the user wants segments made from a per-voxel condition on a volume, such as an intensity range (threshold) or a geometric rule in RAS like distance from a point or lying inside a box

Use two scripts. The first script runs only once. It loads the volume with `slicer.util.loadVolume(path)`, calls `SetName`, and prints the node ID. The second script does all the other work, and running it again must be safe. It gets the volume with `slicer.util.getNode('MyVolume')`, deletes any older segmentation with the same name, and then creates the segments. If the second script fails, fix it and run only that script again. Do not load the file a second time.

Each script needs its own `import numpy as np` and must read the array itself. Convert every mask to `uint8`. A boolean mask fails with `Could not find a suitable VTK type for bool`. Write each mask with `slicer.util.updateSegmentBinaryLabelmapFromArray(mask, segNode, segId, volumeNode)`. Limits include their end values (`<=`, `>=`) unless the user says otherwise. Keep all segments in a single segmentation node.

**Geometric conditions (distance to a RAS point, box, half-space).** The array from `arrayFromVolume` has axes in **(k, j, i)** order. Compute each voxel's RAS center from the volume's matrix, `vol.GetIJKToRASMatrix(m)`. Axes may be flipped (negative direction entries), and the origin can be anywhere. Do NOT use `index * spacing` for positions. Do NOT use differences of `GetRASBounds` as spacing.

These do NOT exist: `slicer.modules.volumes.logic().SetReferenceImageGeometryParameterFromVolumeNode`, `slicer.util.setReferenceImageGeometryFromVolumeNode`, `logic.updateSegmentBinaryLabelmapFromArray`, `slicer.util.addSegmentation`. `SetBinaryLabelmapToSegment` does not take a numpy array.

```python
import numpy as np, vtk
vol = slicer.util.getNode('MyVolume')
for old in slicer.util.getNodesByClass('vtkMRMLSegmentationNode'):
    if old.GetName() == 'MySegmentation':
        slicer.mrmlScene.RemoveNode(old)
arr = slicer.util.arrayFromVolume(vol)
print(arr.shape, float(arr.min()), float(arr.max()))
m = vtk.vtkMatrix4x4()
vol.GetIJKToRASMatrix(m)
M = slicer.util.arrayFromVTKMatrix(m)
k, j, i = np.meshgrid(*[np.arange(n) for n in arr.shape], indexing='ij')
ijk = np.stack([i.ravel(), j.ravel(), k.ravel()]).astype(float)
ras = ((M[:3, :3] @ ijk).T + M[:3, 3]).reshape(arr.shape + (3,))
seg = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLSegmentationNode', 'MySegmentation')
seg.CreateDefaultDisplayNodes()
seg.SetReferenceImageGeometryParameterFromVolumeNode(vol)
s = seg.GetSegmentation()
masks = {
    'MySegmentA': (arr >= 10) & (arr <= 90),
    'MySphere': np.linalg.norm(ras - np.array([10.0, 5.0, -3.0]), axis=-1) <= 6.0,
    # box: (ras[..., 0] >= x0) & (ras[..., 0] <= x1) & ...
}
for name, mk in masks.items():
    sid = s.AddEmptySegment(name, name)
    mask = mk.astype(np.uint8)
    slicer.util.updateSegmentBinaryLabelmapFromArray(mask, seg, sid, vol)
    back = slicer.util.arrayFromSegmentBinaryLabelmap(seg, sid, vol)
    print(name, int(mask.sum()), int(back.sum()))
print(M)
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, check the printed output. Each read-back count must match its mask sum and be greater than zero. The segment names must be the ones the user asked for. The volume list should contain the volume only once. If a threshold segment is empty, the range is probably outside the printed min and max. If a point-based segment is empty, check that the point lies inside `vol.GetRASBounds(b)`.

## set_model_display_color_opacity
Use when the user wants the color, opacity or visibility of a model (or another displayable node) changed

Color, opacity and visibility live on the **display node**, which you get with `node.GetDisplayNode()`. The model node itself has no `SetColor` or `SetOpacity`. On the display node, call `SetColor(r, g, b)` with floats from 0 to 1 (never 0–255), `SetOpacity(value)` with a value from 0 to 1, and `SetVisibility(True)`.

These do NOT exist: `slicer.util.setNodeDisplayColor`, `slicer.util.setNodeOpacity`, `slicer.util.displayColor`, `slicer.util.setNodeName`, `slicer.util.getNodeByLabel`, `slicer.util.loadFile`, `node.SetNodeColor`, `node.GetActor()`, `scene.GetModelItems()`. Don't open a model file as text with `read_text_file`; load it with `slicer.util.loadModel(path)`.

If the model was loaded in an earlier call, fetch it with `slicer.util.getNode('MyModel')` instead of loading again, which would make a duplicate.

```python
modelNode = slicer.util.loadModel(path)   # or slicer.util.getNode('MyModel') if already loaded
modelNode.SetName('MyModel')
d = modelNode.GetDisplayNode()
d.SetColor(1.0, 0.5, 0.0)
d.SetOpacity(0.5)
d.SetVisibility(True)
print(modelNode.GetID(), modelNode.GetName(), d.GetColor(), d.GetOpacity(),
      modelNode.GetPolyData().GetNumberOfPoints(),
      len([n for n in slicer.util.getNodesByClass('vtkMRMLModelNode') if n.GetName() == 'MyModel']))
```

Before replying, confirm the printed color and opacity are what the user asked for and that exactly one model has that name.

## set_slice_view_volume_and_orientation
Use when the user wants a volume shown in one or more slice views (Red, Yellow, Green) or wants a slice view's orientation changed

Use one script. Get the volume with a guarded load once, then loop over the views. Get each view with `lm = slicer.app.layoutManager()` and `w = lm.sliceWidget(name)`, where `name` is `'Red'`, `'Yellow'` or `'Green'`.

- The volume shown is set on the slice composite node: `w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())`.
- The orientation is set on the slice node: `w.mrmlSliceNode().SetOrientation('Axial')`, `'Sagittal'` or `'Coronal'`, using the word the user chose.
- Finish each view with `w.sliceLogic().FitSliceToAll()`.

These do NOT exist: `volumeNode.sliceLogic()`, `lm.sliceLogic()`, `from slicer import layoutManager`, `slicer.util.getSliceWidget`, `slicer.util.setBackgroundVolume`, `lm.sliceWidgets()`, `widget.setBackgroundVolume`, `setSliceOrientation`. The three slice views always exist, so never create slice view nodes.

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
lm = slicer.app.layoutManager()
res = {}
for name in ['Red', 'Yellow', 'Green']:   # only the views the user named
    w = lm.sliceWidget(name)
    comp = w.sliceLogic().GetSliceCompositeNode()
    comp.SetBackgroundVolumeID(volumeNode.GetID())
    # w.mrmlSliceNode().SetOrientation('Coronal')   # only if requested
    w.sliceLogic().FitSliceToAll()
    res[name] = (comp.GetBackgroundVolumeID(), w.mrmlSliceNode().GetOrientation())
print(volumeNode.GetID(), res, [n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Touch only the views the user mentioned. Before replying, read the printout: each changed view should have the volume's ID as background and the requested orientation, and there should be exactly one volume with the requested name.

## show_color_legend_in_views
Use when the user wants a color legend (color bar, scalar bar) shown, hidden or limited to certain views for a volume or model, or wants any node displayed only in chosen slice or 3D views

A color legend is a separate display node (`vtkMRMLColorLegendDisplayNode`) attached to a volume or model. Changing the color map with `SetAndObserveColorNodeID` does NOT create a legend, so leave the color map alone unless the user asks to change it.

- **Create:** `slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(node)` returns the legend. Pass the volume or model node itself, not its ID.
- **Show or hide:** `legend.SetVisibility(True)` or `legend.SetVisibility(False)`.
- **Limit to views:** `legend.SetViewNodeIDs([id1, id2])` takes a list of view node IDs. An empty list means all views. The same call works on other display nodes, such as `modelNode.GetDisplayNode()`.
- **Get view IDs:** for a slice view, `lm.sliceWidget(name).mrmlSliceNode().GetID()`. For the 3D view, `lm.threeDWidget(0).mrmlViewNode().GetID()`.

To limit a legend, set the views on the legend, not on the volume's display node. For a legend in a slice view, the volume must also be shown there, so set it as the background of that view.

Variables are lost between calls, so do everything in one script that is safe to rerun. This example shows a volume's legend in chosen slice views only:

```python
found = [n for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') if n.GetName() == 'MyVolume']
volumeNode = found[0] if found else slicer.util.loadVolume(path)
volumeNode.SetName('MyVolume')
lm = slicer.app.layoutManager()
viewIds = []
for name in ['Yellow']:   # replace with the slice views the user named
    w = lm.sliceWidget(name)
    w.sliceLogic().GetSliceCompositeNode().SetBackgroundVolumeID(volumeNode.GetID())
    w.sliceLogic().FitSliceToAll()
    viewIds.append(w.mrmlSliceNode().GetID())
legend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(volumeNode)
legend.SetViewNodeIDs(viewIds)   # skip this line to show it in all views
legend.SetVisibility(True)       # False to hide it
print(legend.GetClassName(), legend.GetVisibility())
print([legend.GetNthViewNodeID(i) for i in range(legend.GetNumberOfViewNodeIDs())])
print(len(slicer.util.getNodesByClass('vtkMRMLColorLegendDisplayNode')))
print([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode')])
```

Before replying, read the printed output and confirm that:
- the class is `vtkMRMLColorLegendDisplayNode` and at least one such node exists; if there is none, the legend was not made
- visibility is 1 if the user wanted it shown, or 0 if they wanted it hidden
- the view IDs are exactly the views the user asked for (an empty list means all views)
- the volume is listed only once

## switch_view_layout
Use when the user wants to change the Slicer view layout (four-up, conventional, one slice view, one 3D view, tabbed, etc.) or asks which layout is active

Get the layout manager with `lm = slicer.app.layoutManager()`. Each built-in layout is an integer constant on `slicer.vtkMRMLLayoutNode`, named `SlicerLayout...View`. Switch layouts with `lm.setLayout(constant)`. Read the active layout from `lm.layout`. It is an int attribute, not a method, so never write `lm.layout()` and never loop over it.

Always pass the constant, never a string. Map the layout the user names to `slicer.vtkMRMLLayoutNode.<Name>`. Single views are `SlicerLayoutOneUp<Red|Yellow|Green>SliceView` and `SlicerLayoutOneUp3DView`. Other common ones are `SlicerLayoutFourUpView`, `SlicerLayoutConventionalView` and `SlicerLayoutTabbed3DView`. If you are not sure of a name, list the constants once with a single filtered `dir()` call.

These do NOT exist: `lm.currentLayout()`, `lm.setActiveLayout`, `lm.layout().GetName()`, `layout.setWidgetOrder`, and `lm.setLayout('SomeName')` with a string. Don't write a custom layout XML if a built-in constant already fits. Never write `try:` without an `except` block.

```python
lm = slicer.app.layoutManager()
wanted = slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView
lm.setLayout(wanted)
slicer.app.processEvents()
print(lm.layout, wanted, lm.layout == wanted)
# list names: print([c for c in dir(slicer.vtkMRMLLayoutNode) if c.startswith('SlicerLayout')])
```

Before replying, check that the printed `lm.layout` matches the constant you set. Then tell the user which layout is now active.

## Output format

Reply with **only** a JSON list with one change, with no text before or after it and no code fences. The element has an `action`:

- `"update"`: replaces an existing skill. `name` must be the existing skill's name, exactly as it appears under "Existing skills". Give the complete new `description` and `body`, not only the changed part.
- `"add"`: a new skill. `name` must not be the name of an existing skill.

Fields:

- `name`: snake_case, also used as the file name;
- `description`: one line, saying when the skill applies;
- `category`: the kind of task the skill is for. Use one of the existing categories (export, load, measure, segment, transform, view, volume_processing) if the skill fits one; otherwise a new short snake_case word for the new kind of task. For an update, the skill keeps its category, so this is ignored;
- `sources`: `["esc-0020"]`;
- `reason`: one sentence on what the small model was missing and how this change gives it;
- `body`: the skill itself, in Markdown.

Example of the format (the content is only an illustration):

[
  {
    "action": "add",
    "name": "find_nodes_by_class",
    "description": "How to find existing nodes of one type in the scene",
    "category": "scene",
    "sources": ["esc-0020"],
    "reason": "The small model didn't know how to list nodes of a class and guessed a function that doesn't exist.",
    "body": "Use `slicer.util.getNodesByClass('vtkMRMLModelNode')` to get a list of all nodes of a class. Check the length of the list before using an element: an empty list means no such node exists yet.\n\n```python\nnodes = slicer.util.getNodesByClass('vtkMRMLModelNode')\nprint(len(nodes), [n.GetName() for n in nodes])\n```"
  }
]


