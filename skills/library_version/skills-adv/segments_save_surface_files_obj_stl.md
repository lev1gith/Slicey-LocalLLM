---
description: Use when the user wants segment surfaces exported as OBJ or STL files into a folder: one OBJ file per segment, named after the segments only, or the surfaces of two or more segments together in a single merged STL file
category: export
sources: 339, 345
---
Load the segmentation in a first script of its own (`seg = slicer.util.loadSegmentation(path)`, `seg.SetName('MySegmentation')`, `print('LOADED', seg.GetName())`). Then send this script once. Change only the names and the four settings at the top; keep every other line.

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
import os, vtk
target_folder = r'C:\data\out\surfaces'    # the folder for the files; it is created if it does not exist
file_extension = '.obj'                    # '.obj' or '.stl'
segment_names = None                       # None: all segments. Or only some: ['MySegmentA', 'MySegmentB']
merged_file_name = None                    # None: one file per segment, named '<segment name>.obj'. A file name such as 'merged.stl': all chosen segments together in this single file
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
seg.CreateClosedSurfaceRepresentation()
if segment_names is None:
    segment_names = [s.GetSegment(i).GetName() for i in s.GetSegmentIDs()]
os.makedirs(target_folder, exist_ok=True)
surfaces = {}
for name in segment_names:
    surfaces[name] = vtk.vtkPolyData()
    seg.GetClosedSurfaceRepresentation(s.GetSegmentIdBySegmentName(name), surfaces[name])
if merged_file_name:
    append = vtk.vtkAppendPolyData()
    for surface in surfaces.values():
        append.AddInputData(surface)
    append.Update()
    surfaces = {os.path.splitext(merged_file_name)[0]: append.GetOutput()}
    file_extension = os.path.splitext(merged_file_name)[1]
for name, surface in surfaces.items():
    model = slicer.modules.models.logic().AddModel(surface)
    path = os.path.join(target_folder, name + file_extension)
    print('SAVED', slicer.util.saveNode(model, path), path, surface.GetNumberOfCells(), 'triangles')
    slicer.mrmlScene.RemoveNode(model)
print('DONE files in the folder:', sorted(os.listdir(target_folder)))
```

| Request | settings |
|---|---|
| every segment as an OBJ file named after the segment, in the folder `...\surfaces` | `target_folder = r'...\surfaces'`, `file_extension = '.obj'` |
| `A` and `B` together in the single file `...\out\merged.stl` | `target_folder = r'...\out'`, `segment_names = ['A', 'B']`, `merged_file_name = 'merged.stl'` |

When the `DONE` line lists the wanted files and every `SAVED` line shows `True` with more than zero triangles, the task is finished: reply with the file names and do not run the script again.

`slicer.vtkSlicerSegmentationsModuleLogic.ExportSegmentsClosedSurfaceRepresentationToFiles` puts the segmentation name in front of every file name and puts all segments into one OBJ file; that is why this script saves each surface itself. The surface of a segment is read with `seg.GetClosedSurfaceRepresentation(segmentId, polyData)`. These do NOT exist: `seg.SaveSegmentAsOBJ`, `segment.GetPolyData()`.
