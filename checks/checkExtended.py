import os
import re

import numpy as np
import slicer
import vtk
from vtk.util import numpy_support

# Checks for tasks 67-96: transforms and volume processing (67-74), segmentation editing (75-81),
# markups and measurements (82-88), display and 3D views (89-96).
# Half of these prompts are written the way a user would type them, without exact node names for
# the loaded data, so loaded inputs are always found by their source file. Expected results are
# computed from the fixture files, read into a throwaway scene so the scene being checked isn't touched.


# --- helpers -----------------------------------------------------------------

def close(a, b, tol=0.01):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


def fmt(p):
    return tuple(round(float(x), 3) for x in p)


def matrix_array(m):
    return np.array([[m.GetElement(i, j) for j in range(4)] for i in range(4)])


def read_volume(path, cls="vtkMRMLScalarVolumeNode"):
    # (voxel array, IJK -> RAS matrix) of a volume file, or None if it can't be read
    scene = slicer.vtkMRMLScene()
    node = scene.AddNewNodeByClass(cls)
    storage = scene.AddNewNodeByClass("vtkMRMLVolumeArchetypeStorageNode")
    storage.SetFileName(path)
    if not storage.ReadData(node) or node.GetImageData() is None:
        return None
    m = vtk.vtkMatrix4x4()
    node.GetIJKToRASMatrix(m)
    return slicer.util.arrayFromVolume(node).copy(), matrix_array(m)


def node_volume(node):
    m = vtk.vtkMatrix4x4()
    node.GetIJKToRASMatrix(m)
    return slicer.util.arrayFromVolume(node), matrix_array(m)


def to_set(ijk, M):
    # voxel centers in RAS, rounded so the same voxel compares equal
    if M is None or len(ijk) == 0:
        return set()
    return set(map(tuple, np.round(np.asarray(ijk) @ M[:3, :3].T + M[:3, 3], 2)))


def mask_set(mask, M):
    return to_set(np.argwhere(mask)[:, ::-1], M)


def segment_set(segment):
    # voxel centers of a segment's binary labelmap; labelmaps can share one image, so match the label value
    name = slicer.vtkSegmentationConverter.GetBinaryLabelmapRepresentationName()
    image = segment.GetRepresentation(name)
    if image is None:
        return set()
    m = vtk.vtkMatrix4x4()
    image.GetImageToWorldMatrix(m)
    e = image.GetExtent()
    scalars = image.GetPointData().GetScalars()
    if scalars is None or e[1] < e[0] or e[3] < e[2] or e[5] < e[4]:
        return set()
    dims = image.GetDimensions()
    array = numpy_support.vtk_to_numpy(scalars).reshape(dims[2], dims[1], dims[0])
    ijk = np.argwhere(array == segment.GetLabelValue())[:, ::-1] + [e[0], e[2], e[4]]
    return to_set(ijk, matrix_array(m))


def segments_of(seg):
    segmentation = seg.GetSegmentation()
    return [segmentation.GetNthSegment(i) for i in range(segmentation.GetNumberOfSegments())]


def segment_named(ctx, seg, name):
    found = [s for s in segments_of(seg) if s.GetName() == name]
    if not ctx.expect(len(found) == 1, f"expected 1 segment named '{name}', found {len(found)} "
                                       f"(segments: {[s.GetName() for s in segments_of(seg)]})"):
        return None
    return found[0]


def same_mask(ctx, found, expected, label):
    # exact voxel set, with the differences counted in the message
    return ctx.expect(found == expected,
                      f"{label}: {len(found)} voxels, expected {len(expected)} "
                      f"({len(found - expected)} extra, {len(expected - found)} missing)")


def output_file(ctx, name):
    # the worker empties outputs/ before every task, so an existing file was written during this task
    path = ctx.path(f"outputs/{name}")
    if not ctx.expect(os.path.isfile(path), f"no file at outputs/{name}"):
        return None
    return path


def numbers_in(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", text)]


def loaded_from(ctx, cls, fixture, export=None):
    # the node loaded from a fixture; saving a node points its storage at the new file, so that counts too
    files = {os.path.realpath(ctx.path(f)) for f in (fixture, f"outputs/{export}" if export else None) if f}
    nodes = []
    for n in slicer.util.getNodesByClass(cls):
        storage = n.GetStorageNode()
        name = storage.GetFileName() if storage else None
        if name and os.path.realpath(name) in files:
            nodes.append(n)
    if not ctx.expect(len(nodes) == 1, f"expected 1 {cls} loaded from {fixture}, found {len(nodes)}"):
        return None
    return nodes[0]


def segmentation_from(ctx, fixture):
    return loaded_from(ctx, "vtkMRMLSegmentationNode", fixture)


def to_parent_matrix(transform):
    m = vtk.vtkMatrix4x4()
    transform.GetMatrixTransformToParent(m)
    return matrix_array(m)


def control_points(markups):
    return [(markups.GetNthControlPointLabel(i), markups.GetNthControlPointPosition(i))
            for i in range(markups.GetNumberOfControlPoints())]


def by_layout_name(cls, name):
    for n in slicer.util.getNodesByClass(cls):
        if n.GetLayoutName() == name:
            return n
    return None


def view_node(ctx):
    views = slicer.util.getNodesByClass("vtkMRMLViewNode")
    if not ctx.expect(len(views) >= 1, "no 3D view"):
        return None
    return views[0]


# --- 67-74: transforms and volume processing ---------------------------------

# 67 — Apply one transform to two nodes
def check_67(ctx):
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    model = loaded_from(ctx, "vtkMRMLModelNode", "sphere_model.stl")
    transform = ctx.one_node("vtkMRMLLinearTransformNode", "Common Shift")
    if ct is None or model is None or transform is None:
        return
    expected = np.eye(4)
    expected[1, 3] = 20
    M = to_parent_matrix(transform)
    ctx.expect(np.allclose(M, expected, atol=0.01),
               f"transform moves by {fmt(M[:3, 3])} (and rotates: {not np.allclose(M[:3, :3], np.eye(3), atol=0.01)}), "
               f"expected a pure shift of (0, 20, 0)")
    for node in (ct, model):
        ctx.expect(node.GetParentTransformNode() is not None and node.GetParentTransformNode().GetID() == transform.GetID(),
                   f"'{node.GetName()}' is not under the transform")


# 68 — Rotate a model with a transform
def check_68(ctx):
    model = loaded_from(ctx, "vtkMRMLModelNode", "sphere_model.stl")
    transforms = [n for n in slicer.util.getNodesByClass("vtkMRMLTransformNode") if n.GetName() == "Spin"]
    if not ctx.expect(len(transforms) == 1, f"expected 1 transform named 'Spin', found {len(transforms)}") or model is None:
        return
    transform = transforms[0]
    if not ctx.expect(transform.IsLinear(), "'Spin' is not a linear transform"):
        return
    R = to_parent_matrix(transform)[:3, :3]
    # 90 degrees around S, either direction; the center of rotation is up to the user
    quarter = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    ctx.expect(np.allclose(R, quarter, atol=0.01) or np.allclose(R, quarter.T, atol=0.01),
               f"rotation part is {np.round(R, 3).tolist()}, expected 90 degrees around the S axis")
    parent = model.GetParentTransformNode()
    ctx.expect(parent is not None and parent.GetID() == transform.GetID(),
               "the model is not under the transform (not applied, or hardened)")


# 69 — Smooth a volume with a Gaussian filter
def check_69(ctx):
    import SimpleITK as sitk
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    out = ctx.one_node("vtkMRMLScalarVolumeNode", "Benchmark CT Smoothed")
    if ct is None or out is None:
        return
    original, M = read_volume(ctx.path("benchmark_ct.nrrd"))
    ctx.expect(np.array_equal(slicer.util.arrayFromVolume(ct), original), "the original volume was changed")
    if not ctx.expect(out.GetImageData() is not None, "'Benchmark CT Smoothed' has no image"):
        return
    found, found_M = node_volume(out)
    if not ctx.expect(found.shape == original.shape and np.allclose(found_M, M, atol=0.01),
                      f"result has shape {found.shape[::-1]}, expected the geometry of the original {original.shape[::-1]}"):
        return
    # the result must be closer to a 2 mm Gaussian than to the original or to a 1 or 4 mm one
    image = sitk.GetImageFromArray(original.astype(np.float32))
    found = found.astype(np.float64)
    errors = {0: float(np.abs(found - original).mean())}
    for sigma in (1, 2, 4):
        errors[sigma] = float(np.abs(found - sitk.GetArrayFromImage(sitk.DiscreteGaussian(image, float(sigma * sigma)))).mean())
    best = min(errors, key=errors.get)
    ctx.expect(best == 2, f"result is closest to sigma {best} mm (0 = not smoothed); mean differences: "
                          f"{ {k: round(v, 1) for k, v in errors.items()} }")


# 70 — Copy a volume
def check_70(ctx):
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    copy = ctx.one_node("vtkMRMLScalarVolumeNode", "CT Copy")
    if ct is None or copy is None:
        return
    if not ctx.expect(copy.GetID() != ct.GetID(), "'CT Copy' is the loaded volume renamed, not a copy"):
        return
    if not ctx.expect(copy.GetImageData() is not None, "'CT Copy' has no image"):
        return
    a, Ma = node_volume(ct)
    b, Mb = node_volume(copy)
    ctx.expect(a.shape == b.shape and np.array_equal(a, b), "the copy's voxels differ from the original")
    ctx.expect(np.allclose(Ma, Mb, atol=0.01), "the copy's geometry differs from the original")
    ctx.expect(copy.GetImageData().GetAddressAsString("") != ct.GetImageData().GetAddressAsString(""),
               "the copy shares its voxels with the original, so editing one changes both")


# 71 — Clip negative intensities
def check_71(ctx):
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    out = ctx.one_node("vtkMRMLScalarVolumeNode", "Benchmark CT Clipped")
    if ct is None or out is None:
        return
    original, M = read_volume(ctx.path("benchmark_ct.nrrd"))
    ctx.expect(np.array_equal(slicer.util.arrayFromVolume(ct), original), "the original volume was changed")
    if not ctx.expect(out.GetImageData() is not None, "'Benchmark CT Clipped' has no image"):
        return
    found, found_M = node_volume(out)
    if not ctx.expect(found.shape == original.shape and np.allclose(found_M, M, atol=0.01),
                      "the result doesn't have the geometry of the original"):
        return
    expected = np.clip(original, 0, None)
    wrong = int((found != expected).sum())
    ctx.expect(wrong == 0, f"{wrong} voxels differ from the original with negative values set to 0 "
                           f"(result range {found.min()} to {found.max()})")


# 72 — Report image size and spacing
def check_72(ctx):
    loaded_from(ctx, "vtkMRMLScalarVolumeNode", "MRHead.nrrd")
    path = output_file(ctx, "mrhead_info.txt")
    if path is None:
        return
    numbers = numbers_in(path)
    ctx.expect(sum(1 for n in numbers if n == 256) >= 2 and 130 in numbers,
               f"file doesn't give the dimensions 256 x 256 x 130 (numbers found: {numbers[:12]})")
    ctx.expect(any(abs(n - 1.3) <= 0.01 for n in numbers) and any(abs(n - 1.0) <= 0.001 for n in numbers),
               f"file doesn't give the spacing 1 x 1 x 1.3 mm (numbers found: {numbers[:12]})")


# 73 — Move a volume and save it
def check_73(ctx):
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd", "ct_moved.nrrd")
    ctx.one_node("vtkMRMLLinearTransformNode", "Offset Transform")
    if ct is not None:
        ctx.expect(ct.GetParentTransformNode() is None, "the transform is still on the volume, not hardened")
    path = output_file(ctx, "ct_moved.nrrd")
    if path is None:
        return
    saved = read_volume(path)
    if not ctx.expect(saved is not None, "ct_moved.nrrd can't be read as a volume"):
        return
    original, M = read_volume(ctx.path("benchmark_ct.nrrd"))
    expected = M.copy()
    expected[:3, 3] += (10, -5, 20)
    ctx.expect(saved[0].shape == original.shape and np.array_equal(saved[0], original),
               "the saved volume's voxels differ from the original")
    ctx.expect(np.allclose(saved[1], expected, atol=0.01),
               f"saved volume's origin is {fmt(saved[1][:3, 3])}, expected {fmt(expected[:3, 3])} with unchanged axes")


# 74 — Crop the middle of an image
def check_74(ctx):
    head = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "MRHead.nrrd")
    original, M = read_volume(ctx.path("MRHead.nrrd"))
    if head is not None:
        ctx.expect(slicer.util.arrayFromVolume(head).shape == original.shape, "the original image was changed")
    path = output_file(ctx, "mrhead_cropped.nrrd")
    if path is None:
        return
    saved = read_volume(path)
    if not ctx.expect(saved is not None, "mrhead_cropped.nrrd can't be read as a volume"):
        return

    def box(array, matrix):
        # RAS bounds of a volume, from the corners of its outer voxels
        dims = np.array(array.shape[::-1])
        corners = np.array([[i, j, k] for i in (-0.5, dims[0] - 0.5) for j in (-0.5, dims[1] - 0.5)
                            for k in (-0.5, dims[2] - 0.5)])
        ras = corners @ matrix[:3, :3].T + matrix[:3, 3]
        return ras.min(0), ras.max(0)

    lo, hi = box(*saved)
    full_lo, full_hi = box(original, M)
    size, center, full_center = hi - lo, (lo + hi) / 2, (full_lo + full_hi) / 2
    # 3 mm: the crop box snaps to whole voxels (1 and 1.3 mm)
    ctx.expect(all(abs(s - 60) <= 3 for s in size), f"cropped image is {fmt(size)} mm, expected 60 x 60 x 60")
    ctx.expect(all(abs(c - f) <= 3 for c, f in zip(center, full_center)),
               f"cropped image is centered at {fmt(center)}, expected the image center {fmt(full_center)}")
    ctx.expect(saved[0].max() > saved[0].min(), "the cropped image is blank")


# --- 75-81: segmentation editing ---------------------------------------------

def label_sets(ctx):
    array, M = read_volume(ctx.path("labelmap.nrrd"), "vtkMRMLLabelMapVolumeNode")
    return mask_set(array == 1, M), mask_set(array == 2, M)


# 75 — Combine two segments
def check_75(ctx):
    seg = ctx.one_node("vtkMRMLSegmentationNode", "Label Segmentation")
    if seg is None:
        return
    one, two = label_sets(ctx)
    segments = segments_of(seg)
    ctx.expect(len(segments) == 3, f"expected 3 segments, found {len(segments)} ({[s.GetName() for s in segments]})")
    combined = segment_named(ctx, seg, "Combined")
    if combined is None:
        return
    same_mask(ctx, segment_set(combined), one | two, "'Combined'")
    others = [segment_set(s) for s in segments if s is not combined]
    ctx.expect(one in others, "no segment matches label value 1 any more")
    ctx.expect(two in others, "no segment matches label value 2 any more")


# 76 — Hide a segment
def check_76(ctx):
    seg = segmentation_from(ctx, "islands_sizes.seg.nrrd")
    if seg is None:
        return
    segment = segment_named(ctx, seg, "TumorMask")
    if segment is None:
        return
    ctx.expect(len(segment_set(segment)) == 187, f"TumorMask has {len(segment_set(segment))} voxels, expected 187 (unchanged)")
    display = seg.GetDisplayNode()
    if not ctx.expect(display is not None, "segmentation has no display node"):
        return
    segment_id = seg.GetSegmentation().GetSegmentIdBySegmentName("TumorMask")
    # hiding the only segment's segmentation hides the segment too
    ctx.expect(not display.GetSegmentVisibility(segment_id) or not display.GetVisibility(), "TumorMask is still visible")


# 77 — Duplicate a segment
def check_77(ctx):
    seg = segmentation_from(ctx, "islands.seg.nrrd")
    if seg is None:
        return
    segments = segments_of(seg)
    ctx.expect(len(segments) == 2, f"expected 2 segments, found {len(segments)} ({[s.GetName() for s in segments]})")
    original = segment_named(ctx, seg, "TumorMask")
    backup = segment_named(ctx, seg, "TumorMask Backup")
    if original is None or backup is None:
        return
    expected = segment_set(original)
    ctx.expect(len(expected) == 1566, f"TumorMask has {len(expected)} voxels, expected 1566 (unchanged)")
    same_mask(ctx, segment_set(backup), expected, "'TumorMask Backup'")


def table_numbers(table_node):
    table = table_node.GetTable()
    numbers = []
    for r in range(table.GetNumberOfRows()):
        for c in range(table.GetNumberOfColumns()):
            try:
                numbers.append(float(table.GetValue(r, c).ToString()))
            except ValueError:
                pass
    return numbers


# 78 — Import a model into a segmentation and measure it
def check_78(ctx):
    model = loaded_from(ctx, "vtkMRMLModelNode", "sphere_model.stl")
    seg = ctx.one_node("vtkMRMLSegmentationNode", "Sphere Segmentation")
    table = ctx.one_node("vtkMRMLTableNode", "Sphere Volume")
    if seg is not None:
        segments = segments_of(seg)
        ctx.expect(len(segments) == 1, f"expected 1 segment, found {len(segments)} ({[s.GetName() for s in segments]})")
        segment = segment_named(ctx, seg, "Sphere")
        if segment is not None and model is not None:
            segment_id = seg.GetSegmentation().GetSegmentIdBySegmentName("Sphere")
            bounds = [0.0] * 6
            seg.GetSegmentation().GetSegment(segment_id).GetBounds(bounds)
            expected = [0.0] * 6
            model.GetBounds(expected)
            # 1 mm: the bounds come from the labelmap or from the surface
            ctx.expect(close(bounds, expected, 1.0), f"segment bounds {fmt(bounds)}, expected the model's {fmt(expected)}")
    if table is None or model is None:
        return
    properties = vtk.vtkMassProperties()
    properties.SetInputData(model.GetPolyData())
    properties.Update()
    volume = properties.GetVolume()
    numbers = table_numbers(table)
    # 8%: the volume of the labelmap differs from the surface's for such a small sphere
    ctx.expect(any(abs(n - volume) <= 0.08 * volume or abs(n - volume / 1000) <= 0.08 * volume / 1000 for n in numbers),
               f"table has no Sphere volume near {volume:.0f} mm3 / {volume / 1000:.3f} cm3 (numbers: {numbers[:8]})")


# 79 — Segment bright voxels and report the volume
def check_79(ctx):
    loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    array, M = read_volume(ctx.path("benchmark_ct.nrrd"))
    expected = mask_set(array > 1000, M)
    found = [(seg, s) for seg in slicer.util.getNodesByClass("vtkMRMLSegmentationNode")
             for s in segments_of(seg) if s.GetName() == "Metal"]
    if ctx.expect(len(found) == 1, f"expected 1 segment named 'Metal', found {len(found)}"):
        same_mask(ctx, segment_set(found[0][1]), expected, "'Metal'")
    path = output_file(ctx, "metal_volume.txt")
    if path is None:
        return
    numbers = numbers_in(path)
    cm3 = len(expected) * abs(np.linalg.det(M[:3, :3])) / 1000
    if ctx.expect(len(numbers) >= 1, "metal_volume.txt has no number"):
        ctx.expect(abs(numbers[0] - cm3) <= 0.03 * cm3, f"metal_volume.txt says {numbers[0]}, expected {cm3:.3f} cm3")


# 80 — Threshold two tissues and save a label map
def check_80(ctx):
    array, M = read_volume(ctx.path("benchmark_ct.nrrd"))
    soft = mask_set((array >= 0) & (array <= 200), M)
    bone = mask_set((array >= 300) & (array <= 800), M)
    seg = ctx.one_node("vtkMRMLSegmentationNode", "Tissue Segmentation")
    if seg is not None:
        for name, expected in (("Soft Tissue", soft), ("Bone", bone)):
            segment = segment_named(ctx, seg, name)
            if segment is not None:
                same_mask(ctx, segment_set(segment), expected, f"'{name}'")
    ctx.one_node("vtkMRMLLabelMapVolumeNode", "Tissue Labels")
    path = output_file(ctx, "tissue_labels.nrrd")
    if path is None:
        return
    saved = read_volume(path, "vtkMRMLLabelMapVolumeNode")
    if not ctx.expect(saved is not None, "tissue_labels.nrrd can't be read as a volume"):
        return
    labels = [int(v) for v in np.unique(saved[0]) if v != 0]
    if not ctx.expect(len(labels) == 2, f"saved label map has label values {labels}, expected two"):
        return
    masks = [mask_set(saved[0] == v, saved[1]) for v in labels]
    ctx.expect(soft in masks, "no label of the saved label map matches Soft Tissue (0 through 200)")
    ctx.expect(bone in masks, "no label of the saved label map matches Bone (300 through 800)")


# 81 — Export the biggest island as STL
def check_81(ctx):
    seg = segmentation_from(ctx, "islands_sizes.seg.nrrd")
    island = None
    if seg is not None:
        segment = segment_named(ctx, seg, "TumorMask")
        if segment is not None:
            island = segment_set(segment)
            ctx.expect(len(island) == 125, f"TumorMask has {len(island)} voxels, expected 125 (the biggest island)")
    path = output_file(ctx, "biggest_island.stl")
    if path is None:
        return
    reader = vtk.vtkSTLReader()
    reader.SetFileName(path)
    reader.Update()
    surface = reader.GetOutput()
    if not ctx.expect(surface.GetNumberOfCells() > 0, "biggest_island.stl has no triangles"):
        return
    if not island:
        return
    points = np.array(sorted(island))
    lo, hi = points.min(0) - 0.5, points.max(0) + 0.5
    b = surface.GetBounds()
    # STL files are saved in LPS by default, so compare in both conventions; 1 mm for surface smoothing
    ras = [b[0], b[1], b[2], b[3], b[4], b[5]]
    lps = [-b[1], -b[0], -b[3], -b[2], b[4], b[5]]
    expected = [lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]]
    ctx.expect(close(ras, expected, 1.0) or close(lps, expected, 1.0),
               f"surface bounds {fmt(b)}, expected the island's {fmt(expected)} (RAS, or LPS in the file)")


# --- 82-88: markups and measurements -----------------------------------------

# 82 — Create a plane markup
def check_82(ctx):
    plane = ctx.one_node("vtkMRMLMarkupsPlaneNode", "Benchmark Plane")
    if plane is None:
        return
    origin, normal = [0.0] * 3, [0.0] * 3
    plane.GetOriginWorld(origin)
    plane.GetNormalWorld(normal)
    ctx.expect(close(origin, (0, 0, 10)), f"origin at {fmt(origin)}, expected (0, 0, 10)")
    ctx.expect(close(normal, (0, 0, 1)), f"normal {fmt(normal)}, expected (0, 0, 1)")


# 83 — Create a closed curve
def check_83(ctx):
    curve = ctx.one_node("vtkMRMLMarkupsClosedCurveNode", "Loop")
    if curve is None:
        return
    points = [p for _, p in control_points(curve)]
    expected = [(0, 0, 0), (20, 0, 0), (20, 20, 0), (0, 20, 0)]
    if ctx.expect(len(points) == 4, f"expected 4 points, found {len(points)}"):
        for i, (p, e) in enumerate(zip(points, expected)):
            ctx.expect(close(p, e), f"point {i} at {fmt(p)}, expected {e}")


FIDUCIALS = {"Anterior": (0, 20, 0), "Center": (0, 0, 0), "Posterior": (0, -20, 0)}


def fiducials_node(ctx):
    return loaded_from(ctx, "vtkMRMLMarkupsFiducialNode", "fiducials.mrk.json")


# 84 — Add a labeled control point
def check_84(ctx):
    node = fiducials_node(ctx)
    if node is None:
        return
    points = control_points(node)
    ctx.expect(len(points) == 4, f"expected 4 control points, found {len(points)} ({[l for l, _ in points]})")
    expected = dict(FIDUCIALS, Right=(15, 0, 0))
    for label, position in expected.items():
        found = [p for l, p in points if l == label]
        if ctx.expect(len(found) == 1, f"expected 1 point labeled '{label}', found {len(found)}"):
            ctx.expect(close(found[0], position), f"'{label}' at {fmt(found[0])}, expected {position}")


# 85 — Rename a point and lock the list
def check_85(ctx):
    node = fiducials_node(ctx)
    if node is None:
        return
    points = control_points(node)
    ctx.expect(len(points) == 3, f"expected 3 control points, found {len(points)}")
    expected = {"Front": FIDUCIALS["Anterior"], "Center": FIDUCIALS["Center"], "Posterior": FIDUCIALS["Posterior"]}
    for label, position in expected.items():
        found = [p for l, p in points if l == label]
        if ctx.expect(len(found) == 1, f"expected 1 point labeled '{label}', found {len(found)} "
                                       f"(labels: {[l for l, _ in points]})"):
            ctx.expect(close(found[0], position), f"'{label}' at {fmt(found[0])}, expected {position}")
    every_point = points and all(node.GetNthControlPointLocked(i) for i in range(len(points)))
    ctx.expect(node.GetLocked() or every_point, "the point list is not locked")


# 86 — Write the length of a curve
def check_86(ctx):
    curve = ctx.one_node("vtkMRMLMarkupsCurveNode", "Path")
    if curve is not None:
        ctx.expect(curve.GetClassName() == "vtkMRMLMarkupsCurveNode", f"'Path' is a {curve.GetClassName()}, expected an open curve")
        points = [p for _, p in control_points(curve)]
        expected = [(0, 0, 0), (30, 0, 0), (30, 40, 0)]
        if ctx.expect(len(points) == 3, f"expected 3 points, found {len(points)}"):
            for i, (p, e) in enumerate(zip(points, expected)):
                ctx.expect(close(p, e), f"point {i} at {fmt(p)}, expected {e}")
        ctx.expect(curve.GetCurveType() == slicer.vtkCurveGenerator.CURVE_TYPE_LINEAR_SPLINE,
                   f"curve type is {curve.GetCurveTypeAsString(curve.GetCurveType())}, expected linear")
    path = output_file(ctx, "path_length.txt")
    if path is None:
        return
    numbers = numbers_in(path)
    if ctx.expect(len(numbers) >= 1, "path_length.txt has no number"):
        ctx.expect(abs(numbers[0] - 70) <= 0.1, f"path_length.txt says {numbers[0]}, expected 70")


# 87 — Create an angle from fiducials
def check_87(ctx):
    fiducials_node(ctx)
    angle = ctx.one_node("vtkMRMLMarkupsAngleNode", "Fiducial Angle")
    if angle is None:
        return
    points = [p for _, p in control_points(angle)]
    expected = [FIDUCIALS["Anterior"], FIDUCIALS["Center"], (20, 0, 0)]
    if ctx.expect(len(points) == 3, f"expected 3 points, found {len(points)}"):
        for i, (p, e) in enumerate(zip(points, expected)):
            ctx.expect(close(p, e), f"point {i} at {fmt(p)}, expected {e}")


# 88 — Mark the center of a segment
def check_88(ctx):
    segmentation_from(ctx, "labelmap.nrrd")
    node = ctx.one_node("vtkMRMLMarkupsFiducialNode", "Small Label Center")
    if node is None:
        return
    _, two = label_sets(ctx)
    center = np.array(sorted(two)).mean(0)
    points = [p for _, p in control_points(node)]
    if ctx.expect(len(points) == 1, f"expected 1 point, found {len(points)}"):
        distance = float(np.linalg.norm(np.array(points[0]) - center))
        ctx.expect(distance <= 1.5, f"point at {fmt(points[0])}, {distance:.1f} mm from the smaller segment's center {fmt(center)}")


# --- 89-96: display and 3D views ---------------------------------------------

# 89 — Set a black 3D view background
def check_89(ctx):
    view = view_node(ctx)
    if view is None:
        return
    ctx.expect(close(view.GetBackgroundColor(), (0, 0, 0)), f"background color is {fmt(view.GetBackgroundColor())}, expected (0, 0, 0)")
    ctx.expect(close(view.GetBackgroundColor2(), (0, 0, 0)), f"second background color is {fmt(view.GetBackgroundColor2())}, expected (0, 0, 0)")


# 90 — Hide the 3D view box and axis labels
def check_90(ctx):
    view = view_node(ctx)
    if view is None:
        return
    ctx.expect(not view.GetBoxVisible(), "the bounding box is still visible")
    ctx.expect(not view.GetAxisLabelsVisible(), "the axis labels are still visible")


# 91 — Show a segmentation as outline in slice views
def check_91(ctx):
    seg = segmentation_from(ctx, "islands_sizes.seg.nrrd")
    if seg is None:
        return
    display = seg.GetDisplayNode()
    if not ctx.expect(display is not None, "segmentation has no display node"):
        return
    segment_id = seg.GetSegmentation().GetSegmentIdBySegmentName("TumorMask")
    if not ctx.expect(bool(segment_id), "no segment named 'TumorMask'"):
        return
    ctx.expect(display.GetVisibility() and display.GetVisibility2D() and display.GetSegmentVisibility(segment_id),
               "the segmentation is hidden in the slice views")
    # for all segments, or for the one segment
    fill = display.GetVisibility2DFill() and display.GetSegmentVisibility2DFill(segment_id)
    outline = display.GetVisibility2DOutline() and display.GetSegmentVisibility2DOutline(segment_id)
    ctx.expect(not fill, "2D fill is still on")
    ctx.expect(outline, "2D outline is off")


# 92 — Show slice planes in the 3D view
def check_92(ctx):
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    for name in ("Red", "Yellow", "Green"):
        slice_node = by_layout_name("vtkMRMLSliceNode", name)
        composite = by_layout_name("vtkMRMLSliceCompositeNode", name)
        if not ctx.expect(slice_node is not None and composite is not None, f"no {name} slice view"):
            continue
        ctx.expect(slice_node.GetSliceVisible(), f"the {name} slice is not shown in the 3D view")
        if ct is not None:
            ctx.expect(composite.GetBackgroundVolumeID() == ct.GetID(), f"the {name} view doesn't show the loaded volume")


# 93 — Blend a foreground volume
def check_93(ctx):
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    head = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "MRHead.nrrd")
    composite = by_layout_name("vtkMRMLSliceCompositeNode", "Red")
    if ct is None or head is None or not ctx.expect(composite is not None, "no Red slice view"):
        return
    ctx.expect(composite.GetBackgroundVolumeID() == ct.GetID(),
               f"Red view background is {composite.GetBackgroundVolumeID()}, expected '{ct.GetName()}' ({ct.GetID()})")
    ctx.expect(composite.GetForegroundVolumeID() == head.GetID(),
               f"Red view foreground is {composite.GetForegroundVolumeID()}, expected '{head.GetName()}' ({head.GetID()})")
    ctx.expect(abs(composite.GetForegroundOpacity() - 0.5) <= 0.01,
               f"Red view foreground opacity {composite.GetForegroundOpacity():.2f}, expected 0.5")


# 94 — Show a model as a red wireframe
def check_94(ctx):
    model = loaded_from(ctx, "vtkMRMLModelNode", "sphere_model.stl")
    if model is None:
        return
    display = model.GetDisplayNode()
    if not ctx.expect(display is not None, "model has no display node"):
        return
    ctx.expect(display.GetVisibility(), "the model is hidden")
    ctx.expect(display.GetRepresentation() == slicer.vtkMRMLDisplayNode.WireframeRepresentation,
               f"representation is {display.GetRepresentation()}, expected wireframe "
               f"({slicer.vtkMRMLDisplayNode.WireframeRepresentation})")
    color = display.GetColor()
    # "red": clearly red, not one exact shade
    ctx.expect(color[0] >= 0.8 and color[1] <= 0.2 and color[2] <= 0.2, f"color is {fmt(color)}, expected red")


# 95 — Screenshot of a volume rendering
def check_95(ctx):
    layout = slicer.app.layoutManager().layout
    ctx.expect(layout == slicer.vtkMRMLLayoutNode.SlicerLayoutOneUp3DView,
               f"layout is {layout}, expected SlicerLayoutOneUp3DView ({slicer.vtkMRMLLayoutNode.SlicerLayoutOneUp3DView})")
    ct = loaded_from(ctx, "vtkMRMLScalarVolumeNode", "benchmark_ct.nrrd")
    if ct is not None:
        display = slicer.modules.volumerendering.logic().GetFirstVolumeRenderingDisplayNode(ct)
        if ctx.expect(display is not None, "no volume rendering for the volume"):
            ctx.expect(display.GetVisibility(), "volume rendering is hidden")
    path = output_file(ctx, "volume_rendering.png")
    if path is None:
        return
    reader = vtk.vtkPNGReader()
    if not ctx.expect(reader.CanReadFile(path), "volume_rendering.png is not a PNG"):
        return
    reader.SetFileName(path)
    reader.Update()
    pixels = numpy_support.vtk_to_numpy(reader.GetOutput().GetPointData().GetScalars())
    ctx.expect(pixels.max() > pixels.min(), "volume_rendering.png is a blank image")


# 96 — Center the slice views on a point
def check_96(ctx):
    loaded_from(ctx, "vtkMRMLScalarVolumeNode", "MRHead.nrrd")
    layout = slicer.app.layoutManager().layout
    ctx.expect(layout == slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView,
               f"layout is {layout}, expected SlicerLayoutFourUpView ({slicer.vtkMRMLLayoutNode.SlicerLayoutFourUpView})")
    # each slice plane must go through the point, whatever the view's orientation; 1 mm: slices snap to voxel centers
    point = (10, 20, 30)
    for name in ("Red", "Yellow", "Green"):
        slice_node = by_layout_name("vtkMRMLSliceNode", name)
        if not ctx.expect(slice_node is not None, f"no {name} slice view"):
            continue
        m = slice_node.GetSliceToRAS()
        distance = abs(sum(m.GetElement(i, 2) * (point[i] - m.GetElement(i, 3)) for i in range(3)))
        ctx.expect(distance <= 1.0, f"{name} slice is {distance:.1f} mm away from the point {point}")


CHECKS = {
    "67": check_67,
    "68": check_68,
    "69": check_69,
    "70": check_70,
    "71": check_71,
    "72": check_72,
    "73": check_73,
    "74": check_74,
    "75": check_75,
    "76": check_76,
    "77": check_77,
    "78": check_78,
    "79": check_79,
    "80": check_80,
    "81": check_81,
    "82": check_82,
    "83": check_83,
    "84": check_84,
    "85": check_85,
    "86": check_86,
    "87": check_87,
    "88": check_88,
    "89": check_89,
    "90": check_90,
    "91": check_91,
    "92": check_92,
    "93": check_93,
    "94": check_94,
    "95": check_95,
    "96": check_96,
}
