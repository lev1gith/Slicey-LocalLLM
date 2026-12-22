# turns the open scene in Slicer into text for the judge
# it runs inside Slicer and does the same in benchmark and live mode


import re
import slicer
import vtk
import numpy as np
from pathlib import Path
from vtk.util import numpy_support as ns

MAX_CHARS = 2000
MAX_ROWS = 20  # table rows shown to the judge
MAX_COMPONENTS = 10  # component sizes shown per segment
# file types a request can name, for "Input files": suffix -> (node class, storage node class)
INPUT_READERS = {
    ".seg.nrrd": ("vtkMRMLSegmentationNode", "vtkMRMLSegmentationStorageNode"),
    ".nrrd": ("vtkMRMLScalarVolumeNode", "vtkMRMLVolumeArchetypeStorageNode"),
    ".nii.gz": ("vtkMRMLScalarVolumeNode", "vtkMRMLVolumeArchetypeStorageNode"),
    ".nii": ("vtkMRMLScalarVolumeNode", "vtkMRMLVolumeArchetypeStorageNode"),
    ".stl": ("vtkMRMLModelNode", "vtkMRMLModelStorageNode"),
    ".obj": ("vtkMRMLModelNode", "vtkMRMLModelStorageNode"),
    ".vtk": ("vtkMRMLModelNode", "vtkMRMLModelStorageNode"),
    ".mrk.json": ("vtkMRMLMarkupsFiducialNode", "vtkMRMLMarkupsJsonStorageNode"),
}
PATH = re.compile(r"/[^\s`'\"]+")  # an absolute path in the request
IMAGE_READERS = {".png": "vtkPNGReader", ".jpg": "vtkJPEGReader", ".jpeg": "vtkJPEGReader"}
DATA_CLASSES = ("vtkMRMLVolumeNode", "vtkMRMLSegmentationNode", "vtkMRMLModelNode",
                "vtkMRMLMarkupsNode", "vtkMRMLTableNode")


# save the whole scene as a string without saving a file
def scene_xml():
    scene = slicer.mrmlScene
    unsaved = scene.GetModifiedSinceRead()
    scene.SetSaveToXMLString(1)
    try:
        scene.Commit()
        return scene.GetSceneXMLString()
    finally:
        scene.SetSaveToXMLString(0)
        if unsaved:  # Commit() marks the scene as saved, which would hide Slicer's unsaved changes warning
            slicer.app.applicationLogic().GetSelectionNode().Modified()


# sizes of a mask's connected components in voxels, largest first; shows island removal or
# smoothing results that the total voxel count hides. vtkImageConnectivityFilter joins face neighbours only
def component_sizes(mask):
    image = vtk.vtkImageData()
    image.SetDimensions(mask.shape[::-1])   # numpy is (k, j, i), VTK wants (i, j, k)
    image.GetPointData().SetScalars(ns.numpy_to_vtk(mask.ravel().astype(np.uint8)))
    connectivity = vtk.vtkImageConnectivityFilter()
    connectivity.SetInputData(image)
    connectivity.SetScalarRange(1, 1)
    connectivity.SetExtractionModeToAllRegions()
    connectivity.Update()
    return sorted(ns.vtk_to_numpy(connectivity.GetExtractedRegionSizes()).tolist(), reverse=True)


# one line for one segment: name, color, size, center and component sizes, from its voxels
def segment_facts(node, segment_id):
    segment = node.GetSegmentation().GetSegment(segment_id)
    color = [round(c, 3) for c in segment.GetColor()]
    text = f"segment {segment.GetName()!r}: color {color}"

    labelmap = slicer.vtkOrientedImageData()
    if not slicer.vtkSlicerSegmentationsModuleLogic.GetSegmentBinaryLabelmapRepresentation(node, segment_id, labelmap):
        return f"{text}, no voxel data"
    scalars = labelmap.GetPointData().GetScalars()
    if scalars is None:
        return f"{text}, empty"
    # segments can share one labelmap, each with its own label value, so "> 0" would count all of them
    labels = ns.vtk_to_numpy(scalars).reshape(labelmap.GetDimensions()[::-1])
    mask = labels == segment.GetLabelValue()
    voxels = int(mask.sum())
    if voxels == 0:
        return f"{text}, empty"

    # mean voxel index (i, j, k) -> RAS; numpy's order is k, j, i and the labelmap can start at any index
    extent = labelmap.GetExtent()
    k, j, i = (axis.mean() for axis in np.nonzero(mask))
    to_ras = vtk.vtkMatrix4x4()
    labelmap.GetImageToWorldMatrix(to_ras)
    center = to_ras.MultiplyPoint((i + extent[0], j + extent[2], k + extent[4], 1.0))[:3]
    volume = voxels * float(np.prod(labelmap.GetSpacing()))

    sizes = component_sizes(mask)
    shown = ", ".join(str(s) for s in sizes[:MAX_COMPONENTS])
    more = f" and {len(sizes) - MAX_COMPONENTS} more" if len(sizes) > MAX_COMPONENTS else ""
    return (f"{text}, {voxels} voxels, {volume:.3f} mm3, center RAS {[round(c, 3) for c in center]}, "
            f"{len(sizes)} face-connected components (voxels, largest first): {shown}{more}")


# returns the text for one node, with only what the xml doesn't contain
def node_facts(node):
    lines = []
    if node.IsA("vtkMRMLVolumeNode"):  # normal volumes and label maps
        voxels = slicer.util.arrayFromVolume(node)
        spacing = [round(s, 3) for s in node.GetSpacing()]
        lines.append(f"size {node.GetImageData().GetDimensions()}, spacing {spacing} mm, "
                     f"min {voxels.min():.3f}, max {voxels.max():.3f}, mean {voxels.mean():.3f}")

    elif node.IsA("vtkMRMLSegmentationNode"):
        segment_ids = node.GetSegmentation().GetSegmentIDs()
        # the XML doesn't say which representations exist (e.g. a requested closed surface)
        names = [n for n in ("Binary labelmap", "Closed surface", "Fractional labelmap", "Planar contour")
                 if node.GetSegmentation().ContainsRepresentation(n)]
        lines.append(f"{len(segment_ids)} segments, representations: {', '.join(names) or 'none'}")
        lines += [segment_facts(node, segment_id) for segment_id in segment_ids]

    elif node.IsA("vtkMRMLModelNode"):
        mesh = node.GetMesh()
        lines.append(f"{mesh.GetNumberOfPoints()} points, {mesh.GetNumberOfCells()} cells, "
                     f"bounds {[round(b, 3) for b in mesh.GetBounds()]}")

    elif node.IsA("vtkMRMLMarkupsNode"):  # points, lines, angles, curves, ROIs
        points = slicer.util.arrayFromMarkupsControlPoints(node, world=True)
        lines.append(f"{len(points)} control points")
        for i, point in enumerate(points):
            lines.append(f"point {node.GetNthControlPointLabel(i)!r}: RAS {[round(float(x), 3) for x in point]}")
        if node.IsA("vtkMRMLMarkupsLineNode"):
            lines.append(f"length {node.GetLineLengthWorld():.3f} mm")
        elif node.IsA("vtkMRMLMarkupsAngleNode"):
            lines.append(f"angle {node.GetAngleDegrees():.3f} degrees")
        elif node.IsA("vtkMRMLMarkupsROINode"):
            center = [0.0, 0.0, 0.0]
            node.GetCenterWorld(center)
            lines.append(f"ROI center RAS {[round(c, 3) for c in center]}, size {[round(s, 3) for s in node.GetSize()]} mm")

    elif node.IsA("vtkMRMLTableNode"):
        columns = range(node.GetNumberOfColumns())
        rows = node.GetNumberOfRows()
        lines.append(f"{rows} rows, columns: {[node.GetColumnName(c) for c in columns]}")
        for r in range(min(rows, MAX_ROWS)):
            lines.append(" | ".join(node.GetCellText(r, c) for c in columns))
    return "\n".join(lines)


# one entry per data node, (no data nodes) if there are none
def data_facts():
    data_entries = []
    for d_class in DATA_CLASSES:
        for node in slicer.util.getNodesByClass(d_class):
            if node.GetHideFromEditors():
                continue
            try:
                node_data = node_facts(node)
            except Exception as e:
                node_data = f"could not read: {e!r}"

            data_entries.append(f"{node.GetName()!r} ({node.GetClassName()}, {node.GetID()})\n{node_data}")
    if not data_entries:
        return "(no data nodes)"
    return "\n\n".join(data_entries)


# facts about one file on disk, read into a separate scene so Slicer's own scene doesn't change
def file_facts(path):
    suffix = next((s for s in INPUT_READERS if path.name.lower().endswith(s)), None)
    if suffix is None:
        return "(not read: unsupported file type)"
    node_class, storage_class = INPUT_READERS[suffix]
    scene = slicer.vtkMRMLScene()
    # a new scene doesn't know the classes modules register (markups), so make the nodes directly
    node, storage = getattr(slicer, node_class)(), getattr(slicer, storage_class)()
    scene.AddNode(node)
    scene.AddNode(storage)
    storage.SetFileName(str(path))
    if not storage.ReadData(node):
        return "(could not read)"
    return node_facts(node)


# the files the request names, as they are on disk: the "before" state of the data it loads,
# e.g. to see what an edit removed. Files in the outputs folder may be left from an earlier attempt, so skipped
def input_facts(request, outputs_folder=None):
    entries = []
    for match in dict.fromkeys(PATH.findall(request)):
        path = Path(match.rstrip(".,;:)"))
        if not path.is_file() or (outputs_folder and Path(outputs_folder) in path.parents):
            continue
        try:
            facts = file_facts(path)
        except Exception as e:
            facts = f"could not read: {e!r}"
        entries.append(f"{path.name}\n{facts}")
    return "\n\n".join(entries) or "(none)"


# an image's size and whether it's blank: a capture of a view that isn't shown in the layout is one flat
# color, which its file size alone doesn't tell the judge (esc-0030)
def image_facts(path):
    reader = getattr(vtk, IMAGE_READERS[path.suffix.lower()])()
    reader.SetFileName(str(path))
    reader.Update()
    image = reader.GetOutput()
    width, height, _ = image.GetDimensions()
    pixels = ns.vtk_to_numpy(image.GetPointData().GetScalars())
    blank = bool((pixels == pixels[0]).all())
    return f"image {width}x{height} pixels, " + ("blank: every pixel the same color" if blank else "not blank")


# list the files the model created during the task so we can pass it to the judge
def output_files(folder):
    file_types = [".txt", ".csv", ".json"]
    if folder is None or not Path(folder).is_dir(): return "(none)"
    lines = []
    for file in sorted(Path(folder).rglob("*")):
        if not file.is_file() or file.name.startswith("."):
            continue
        line = f"{file.relative_to(folder)}, {file.stat().st_size} bytes"
        if file.suffix.lower() in IMAGE_READERS:
            try:
                line += ", " + image_facts(file)
            except Exception as e:
                line += f", image not read: {e!r}"
        lines.append(line)
        if file.suffix in file_types:
            lines.append(file.read_text(encoding="utf-8", errors="replace")[:MAX_CHARS])

    if not lines:
        return "(none)"
    return "\n".join(lines)


# everything the judge sees about the result: the scene, the data in it, the exported files and,
# given the request, the input files it names
def scene_text(outputs_folder=None, request=None):
    text = (f"## Scene (XML)\n{scene_xml()}\n\n"
            f"## Data\n{data_facts()}\n\n"
            f"## Output files\n{output_files(outputs_folder)}")
    if request is not None:
        text += f"\n\n## Input files\n{input_facts(request, outputs_folder)}"
    return text
