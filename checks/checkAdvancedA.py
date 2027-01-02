import os
import runpy
from pathlib import Path

import numpy as np
import slicer
import vtk
from vtk.util import numpy_support

# Checks for tasks 97-146: visualization (97-121) and registration (122-146).
# Inputs are found by the file they were loaded from, so natural-language prompts that give no node
# names can be checked too. Expected values come from the fixture files or from the numbers that
# checks/test_files was generated with (see the constants below).

_h = runpy.run_path(str(Path(__file__).with_name("checkExtended.py")))
close, fmt, matrix_array, read_volume, node_volume = (_h[k] for k in ("close", "fmt", "matrix_array", "read_volume", "node_volume"))
segment_set, segments_of, segment_named, output_file, numbers_in = (_h[k] for k in ("segment_set", "segments_of", "segment_named", "output_file", "numbers_in"))
loaded_from, to_parent_matrix, control_points, by_layout_name, view_node = (_h[k] for k in ("loaded_from", "to_parent_matrix", "control_points", "by_layout_name", "view_node"))

VOL = "vtkMRMLScalarVolumeNode"
SEG = "vtkMRMLSegmentationNode"
MODEL = "vtkMRMLModelNode"
POINTS = "vtkMRMLMarkupsFiducialNode"


def rot_z(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])


def shift(v):
    M = np.eye(4)
    M[:3, 3] = v
    return M


# geometry of reg_fixed.nrrd and how the moving images and landmark lists were made from it
FIXED_M = np.array([[-1, 0, 0, 32], [0, -1, 0, 32], [0, 0, 1, -24], [0, 0, 0, 1]], float)
FIXED_DIMS = (64, 64, 48)
MOVED = {
    "reg_moving_shift.nrrd": shift((5, -3, 4)),
    "reg_moving_rot.nrrd": shift((4, -2, 3)) @ rot_z(10),
    "reg_moving_far.nrrd": shift((40, 30, -20)),
    "reg_moving_scaled.nrrd": shift((2, 2, 0)) @ np.diag([1.1, 0.92, 1.0, 1.0]),
}
WARP_MAD = 14.64   # mean absolute difference of reg_moving_warp.nrrd and reg_fixed.nrrd
SPHERE_CENTER = np.array([-24.0, -24.0, 16.0])   # sphere_model.stl


def slice_node(name):
    return slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceNode{name}")


def composite(name):
    return slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceCompositeNode{name}")


def display(ctx, node):
    d = node.GetDisplayNode() if node is not None else None
    if node is not None:
        ctx.expect(d is not None, f"'{node.GetName()}' has no display node")
    return d


def points_of(node, world=False):
    out = []
    for i in range(node.GetNumberOfControlPoints()):
        p = [0.0, 0.0, 0.0]
        if world:
            node.GetNthControlPointPositionWorld(i, p)
        else:
            node.GetNthControlPointPosition(i, p)
        out.append(p)
    return np.array(out, float).reshape(-1, 3)


def fixture_points(ctx, name):
    # control point positions stored in a markups fixture file
    import json
    with open(ctx.path(name), encoding="utf-8") as f:
        data = json.load(f)
    P = np.array([cp["position"] for cp in data["markups"][0]["controlPoints"]], float)
    if data["markups"][0].get("coordinateSystem", "LPS") in ("LPS", 0, "0"):
        P = P * [-1, -1, 1]
    return P


def apply(M, P):
    return np.asarray(P) @ M[:3, :3].T + M[:3, 3]


def world_matrix(node):
    # linear transform from the node's own coordinates to world, None if a nonlinear transform is involved
    parent = node.GetParentTransformNode()
    if parent is None:
        return np.eye(4)
    if not parent.IsTransformToWorldLinear():
        return None
    m = vtk.vtkMatrix4x4()
    parent.GetMatrixTransformToWorld(m)
    return matrix_array(m)


def is_rigid(M, tol=0.01):
    R = M[:3, :3]
    return np.allclose(R @ R.T, np.eye(3), atol=tol) and abs(np.linalg.det(R) - 1) < tol


def named_transform(ctx, name, linear=True):
    nodes = [n for n in slicer.util.getNodesByClass("vtkMRMLTransformNode") if n.GetName() == name]
    if not ctx.expect(len(nodes) == 1, f"expected 1 transform named '{name}', found {len(nodes)}"):
        return None
    if linear and not ctx.expect(nodes[0].IsLinear(), f"'{name}' is not a linear transform"):
        return None
    return nodes[0]


def volume_alignment_error(node, world):
    # largest distance (mm) between the corners of the moving image, as placed in the scene, and where
    # they have to be for the image to line up with reg_fixed.nrrd
    m = vtk.vtkMatrix4x4()
    node.GetIJKToRASMatrix(m)
    placed = world @ matrix_array(m)
    corners = np.array([[i, j, k] for i in (0, 63) for j in (0, 63) for k in (0, 47)], float)
    return float(np.linalg.norm(apply(placed, corners) - apply(FIXED_M, corners), axis=1).max())


def aligned_to_fixed(ctx, moving, tol=1.5):
    world = world_matrix(moving)
    if not ctx.expect(world is not None, "the moving image is under a nonlinear transform"):
        return
    err = volume_alignment_error(moving, world)
    ctx.expect(err <= tol, f"the moving image is up to {err:.2f} mm away from the fixed image after registration (allowed {tol} mm)")


def kabsch(P, Q):
    # rigid transform that best maps points P onto Q
    cp, cq = P.mean(0), Q.mean(0)
    U, _, Vt = np.linalg.svd((P - cp).T @ (Q - cq))
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, 1, d]) @ U.T
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = cq - R @ cp
    return M


def volume_rendering_display(ctx, volume):
    d = slicer.modules.volumerendering.logic().GetFirstVolumeRenderingDisplayNode(volume)
    if not ctx.expect(d is not None, f"no volume rendering display node for '{volume.GetName()}'"):
        return None
    ctx.expect(bool(d.GetVisibility()), "volume rendering is not visible")
    return d


def png_ok(ctx, name):
    path = output_file(ctx, name)
    if path:
        ctx.expect(os.path.getsize(path) > 1000, f"outputs/{name} is only {os.path.getsize(path)} bytes")


# --- 97-121: visualization ---------------------------------------------------

# 97 — Volume rendering with a preset
def check_97(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    d = volume_rendering_display(ctx, ct)
    if d is None:
        return
    preset = slicer.modules.volumerendering.logic().GetPresetByName("CT-Bone")
    prop = d.GetVolumePropertyNode()
    if not ctx.expect(prop is not None and preset is not None, "no volume property to compare with the preset"):
        return
    def table(node):
        f = node.GetVolumeProperty().GetScalarOpacity()
        rows = []
        for i in range(f.GetSize()):
            v = [0.0] * 4
            f.GetNodeValue(i, v)
            rows.append(v[:2])
        return np.array(rows)
    a, b = table(prop), table(preset)
    ctx.expect(a.shape == b.shape and np.allclose(a, b, atol=1e-3), "the scalar opacity of the volume rendering is not that of the CT-Bone preset")


# 98 — Look at the 3D view from the front
def check_98(ctx):
    if loaded_from(ctx, MODEL, "sphere_model.stl") is None:
        return
    view = view_node(ctx)
    if view is None:
        return
    camera = slicer.modules.cameras.logic().GetViewActiveCameraNode(view)
    if not ctx.expect(camera is not None, "no camera for the 3D view"):
        return
    direction = np.array(camera.GetPosition()) - np.array(camera.GetFocalPoint())
    direction = direction / max(np.linalg.norm(direction), 1e-9)
    ctx.expect(direction[1] > 0.9, f"the camera looks from direction {fmt(direction)}, expected from anterior (0, 1, 0)")


# 99 — Orthographic projection
def check_99(ctx):
    view = view_node(ctx)
    if view is not None:
        ctx.expect(view.GetRenderMode() == slicer.vtkMRMLViewNode.Orthographic, "the 3D view is not in orthographic projection")


# 100 — Human orientation marker in the slice views
def check_100(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    for name in ("Red", "Yellow", "Green"):
        ctx.expect(slice_node(name).GetOrientationMarkerType() == slicer.vtkMRMLAbstractViewNode.OrientationMarkerTypeHuman,
                   f"{name} slice view does not show the human orientation marker")


# 101 — Thin ruler in the Red slice view
def check_101(ctx):
    if loaded_from(ctx, VOL, "benchmark_ct.nrrd") is None:
        return
    ctx.expect(slice_node("Red").GetRulerType() == slicer.vtkMRMLAbstractViewNode.RulerTypeThin,
               f"Red slice view ruler type is {slice_node('Red').GetRulerType()}, expected thin ({slicer.vtkMRMLAbstractViewNode.RulerTypeThin})")


# 102 — Show slice intersections
def check_102(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    nodes = slicer.util.getNodesByClass("vtkMRMLSliceDisplayNode")
    ctx.expect(len(nodes) >= 3, f"found {len(nodes)} slice display nodes")
    for d in nodes:
        ctx.expect(bool(d.GetIntersectingSlicesVisibility()), f"slice intersections are not visible ({d.GetID()})")


# 103 — Link the slice views
def check_103(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    for name in ("Red", "Yellow", "Green"):
        ctx.expect(bool(composite(name).GetLinkedControl()), f"{name} slice view is not linked")


# 104 — Field of view of the Red slice view
def check_104(ctx):
    if loaded_from(ctx, VOL, "benchmark_ct.nrrd") is None:
        return
    fov = slice_node("Red").GetFieldOfView()
    ctx.expect(abs(fov[0] - 100) <= 0.5, f"Red slice field of view is {fov[0]:.1f} mm wide, expected 100")
    dims = slice_node("Red").GetDimensions()
    if dims[0] > 0 and dims[1] > 0:
        ctx.expect(abs(fov[1] / fov[0] - dims[1] / dims[0]) <= 0.05 * dims[1] / dims[0],
                   f"field of view {fmt(fov[:2])} does not keep the aspect ratio of the view ({dims[0]} x {dims[1]} pixels)")


# 105 — No interpolation
def check_105(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    d = display(ctx, ct)
    if d is not None:
        ctx.expect(not d.GetInterpolate(), "the volume is still displayed with interpolation")


# 106 — Segmentation 2D opacities
def check_106(ctx):
    seg = loaded_from(ctx, SEG, "islands.seg.nrrd")
    d = display(ctx, seg)
    if d is not None:
        ctx.expect(abs(d.GetOpacity2DFill() - 0.2) <= 0.01, f"2D fill opacity is {d.GetOpacity2DFill()}, expected 0.2")
        ctx.expect(abs(d.GetOpacity2DOutline() - 1.0) <= 0.01, f"2D outline opacity is {d.GetOpacity2DOutline()}, expected 1.0")


# 107 — Segmentation only in the Red slice view
def check_107(ctx):
    seg = loaded_from(ctx, SEG, "labelmap.nrrd")
    d = display(ctx, seg)
    if d is not None:
        ctx.expect(bool(d.GetVisibility()), "the segmentation is hidden")
        ids = list(d.GetViewNodeIDs())
        ctx.expect(ids == ["vtkMRMLSliceNodeRed"], f"the segmentation is restricted to views {ids}, expected only vtkMRMLSliceNodeRed")


# 108 — Model slice intersection
def check_108(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    d = display(ctx, model)
    if d is not None:
        ctx.expect(bool(d.GetVisibility2D()), "the model is not visible in the slice views")
        ctx.expect(d.GetSliceIntersectionThickness() == 3, f"slice intersection thickness is {d.GetSliceIntersectionThickness()}, expected 3")


# 109 — Model hidden in 3D only
def check_109(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    d = display(ctx, model)
    if d is not None:
        ctx.expect(bool(d.GetVisibility()), "the model is hidden everywhere")
        ctx.expect(not d.GetVisibility3D(), "the model is still visible in the 3D view")
        ctx.expect(bool(d.GetVisibility2D()), "the model is not visible in the slice views")


# 110 — Yellow points without labels
def check_110(ctx):
    pts = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    d = display(ctx, pts)
    if d is not None:
        ctx.expect(close(d.GetSelectedColor(), (1, 1, 0), 0.02), f"point color is {fmt(d.GetSelectedColor())}, expected yellow (1, 1, 0)")
        ctx.expect(not d.GetPointLabelsVisibility(), "the point labels are still visible")


# 111 — Display threshold
def check_111(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    d = display(ctx, ct)
    if d is not None:
        ctx.expect(bool(d.GetApplyThreshold()), "the display threshold is not turned on")
        ctx.expect(abs(d.GetLowerThreshold() - 100) <= 0.5 and abs(d.GetUpperThreshold() - 1300) <= 0.5,
                   f"display threshold is {d.GetLowerThreshold()} to {d.GetUpperThreshold()}, expected 100 to 1300")


# 112 — Side-by-side comparison
def check_112(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    layout = slicer.app.layoutManager().layout
    ctx.expect(layout == slicer.vtkMRMLLayoutNode.SlicerLayoutSideBySideView,
               f"layout is {layout}, expected SlicerLayoutSideBySideView ({slicer.vtkMRMLLayoutNode.SlicerLayoutSideBySideView})")
    if ct is not None and head is not None:
        ctx.expect(composite("Red").GetBackgroundVolumeID() == ct.GetID(), "the Red slice view does not show the CT as background")
        ctx.expect(composite("Yellow").GetBackgroundVolumeID() == head.GetID(), "the Yellow slice view does not show MRHead as background")


# 113 — Crosshair
def check_113(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    crosshair = slicer.util.getNode("Crosshair")
    ctx.expect(crosshair.GetCrosshairMode() != slicer.vtkMRMLCrosshairNode.NoCrosshair, "the crosshair is not shown")
    ctx.expect(close(crosshair.GetCrosshairRAS(), (10, 20, 30), 0.1), f"crosshair is at {fmt(crosshair.GetCrosshairRAS())}, expected (10, 20, 30)")


# 114 — Color legend
def check_114(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    legend = slicer.modules.colors.logic().GetColorLegendDisplayNode(ct)
    if ctx.expect(legend is not None, "the volume has no color legend"):
        ctx.expect(bool(legend.GetVisibility()), "the color legend is hidden")


# 115 — Segment colors and 3D display
def check_115(ctx):
    seg = loaded_from(ctx, SEG, "labelmap.nrrd")
    if seg is None:
        return
    for name, color in (("Segment_1", (0, 1, 0)), ("Segment_2", (0, 0, 1))):
        segment = segment_named(ctx, seg, name)
        if segment is not None:
            ctx.expect(close(segment.GetColor(), color, 0.02), f"{name} color is {fmt(segment.GetColor())}, expected {color}")
    ctx.expect(seg.GetSegmentation().ContainsRepresentation(slicer.vtkSegmentationConverter.GetSegmentationClosedSurfaceRepresentationName()),
               "the segmentation has no closed surface, so nothing shows in 3D")
    d = display(ctx, seg)
    if d is not None:
        ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility3D()), "the segmentation is not visible in 3D")


# 116 — Crop a volume rendering
def check_116(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    d = volume_rendering_display(ctx, ct)
    if d is None:
        return
    ctx.expect(bool(d.GetCroppingEnabled()), "cropping is not enabled for the volume rendering")
    roi = d.GetROINode()
    if ctx.expect(roi is not None, "the volume rendering has no ROI"):
        ctx.expect(roi.GetName() == "Render Crop", f"the ROI of the volume rendering is named '{roi.GetName()}', expected 'Render Crop'")


# 117 — Thick slab projection
def check_117(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    red = slice_node("Red")
    ctx.expect(bool(red.GetSlabReconstructionEnabled()), "thick slab reconstruction is not enabled in the Red slice view")
    ctx.expect(red.GetSlabReconstructionType() == vtk.VTK_IMAGE_SLAB_MAX,
               f"slab reconstruction type is {red.GetSlabReconstructionTypeAsString(red.GetSlabReconstructionType())}, expected maximum")
    ctx.expect(abs(red.GetSlabReconstructionThickness() - 10) <= 0.01, f"slab thickness is {red.GetSlabReconstructionThickness()}, expected 10 mm")


# 118 — Mesh edges
def check_118(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    d = display(ctx, model)
    if d is not None:
        ctx.expect(bool(d.GetEdgeVisibility()), "the mesh edges are not shown")
        ctx.expect(bool(d.GetVisibility()), "the model is hidden")


# 119 — Line thickness and label
def check_119(ctx):
    line = ctx.one_node("vtkMRMLMarkupsLineNode", "Thick Line")
    if line is None:
        return
    P = points_of(line)
    ctx.expect(len(P) == 2 and close(P[0], (0, 0, 0), 0.01) and close(P[1], (40, 0, 0), 0.01),
               f"line points are {[fmt(p) for p in P]}, expected (0, 0, 0) and (40, 0, 0)")
    d = display(ctx, line)
    if d is not None:
        ctx.expect(abs(d.GetLineThickness() - 0.5) <= 0.01, f"line thickness is {d.GetLineThickness()}, expected 0.5")
        ctx.expect(not d.GetPropertiesLabelVisibility(), "the measurement label of the line is still visible")


# 120 — Show a transform as a grid
def check_120(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    transform = named_transform(ctx, "Demo Shift")
    if ct is None or transform is None:
        return
    ctx.expect(np.allclose(to_parent_matrix(transform), shift((10, 0, 0)), atol=0.01), "'Demo Shift' is not a 10 mm shift along R")
    d = transform.GetDisplayNode()
    if not ctx.expect(d is not None, "'Demo Shift' has no display node"):
        return
    ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility2D()), "the transform is not visible in the slice views")
    ctx.expect(d.GetVisualizationMode() == slicer.vtkMRMLTransformDisplayNode.VIS_MODE_GRID, "the transform is not displayed as a grid")
    region = d.GetRegionNode()
    ctx.expect(region is not None and region.GetID() == ct.GetID(), "the region of the transform display is not the CT volume")


# 121 — Head rendering picture
def check_121(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    view = view_node(ctx)
    if head is None or view is None:
        return
    volume_rendering_display(ctx, head)
    ctx.expect(close(view.GetBackgroundColor(), (0, 0, 0), 0.02) and close(view.GetBackgroundColor2(), (0, 0, 0), 0.02),
               f"3D view background is {fmt(view.GetBackgroundColor())} / {fmt(view.GetBackgroundColor2())}, expected black")
    ctx.expect(not view.GetBoxVisible(), "the bounding box is still shown in the 3D view")
    png_ok(ctx, "head_render.png")


# --- 122-146: registration ---------------------------------------------------

def landmark_fit(ctx, transform, moving_file, rigid=True, tol=0.1):
    M = to_parent_matrix(transform)
    fixed = fixture_points(ctx, "landmarks_fixed.mrk.json")
    moving = fixture_points(ctx, moving_file)
    err = float(np.linalg.norm(apply(M, moving) - fixed, axis=1).max())
    ctx.expect(err <= tol, f"'{transform.GetName()}' leaves the moving landmarks up to {err:.2f} mm from the fixed ones (allowed {tol})")
    if rigid:
        ctx.expect(is_rigid(M), f"'{transform.GetName()}' is not a rigid transform")
    return M


# 122 — Rigid landmark registration
def check_122(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    loaded_from(ctx, POINTS, "landmarks_moving.mrk.json")
    transform = named_transform(ctx, "Landmark Rigid")
    if transform is not None:
        landmark_fit(ctx, transform, "landmarks_moving.mrk.json")


def moved_onto_fixed(ctx, moving_file, tol):
    fixed = loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    moving = loaded_from(ctx, POINTS, moving_file)
    if fixed is None or moving is None:
        return None
    F = fixture_points(ctx, "landmarks_fixed.mrk.json")
    ctx.expect(len(points_of(fixed, True)) == len(F) and np.allclose(points_of(fixed, True), F, atol=0.01), "the fixed landmarks were moved")
    P = points_of(moving, True)
    if ctx.expect(len(P) == len(F), f"the moving list has {len(P)} points, expected {len(F)}"):
        err = float(np.linalg.norm(P - F, axis=1).max())
        ctx.expect(err <= tol, f"the moving landmarks are up to {err:.2f} mm from the fixed ones (allowed {tol})")
    return moving


# 123 — Align landmarks and keep them under the transform
def check_123(ctx):
    moving = moved_onto_fixed(ctx, "landmarks_moving.mrk.json", 0.1)
    if moving is None:
        return
    parent = moving.GetParentTransformNode()
    if ctx.expect(parent is not None, "the moving landmarks are not under a transform"):
        if ctx.expect(parent.IsLinear(), "the transform of the moving landmarks is not linear"):
            ctx.expect(is_rigid(to_parent_matrix(parent)), "the transform of the moving landmarks is not rigid")


# 124 — Similarity landmark registration
def check_124(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    loaded_from(ctx, POINTS, "landmarks_scaled.mrk.json")
    transform = named_transform(ctx, "Landmark Similarity")
    if transform is None:
        return
    M = landmark_fit(ctx, transform, "landmarks_scaled.mrk.json", rigid=False)
    R = M[:3, :3]
    scale = np.linalg.det(R) ** (1 / 3) if np.linalg.det(R) > 0 else 0
    ctx.expect(scale > 0 and np.allclose(R @ R.T, scale * scale * np.eye(3), atol=0.01), "'Landmark Similarity' is not rotation with uniform scaling")


# 125 — Residual error of a rigid landmark registration
def check_125(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    loaded_from(ctx, POINTS, "landmarks_warped.mrk.json")
    path = output_file(ctx, "landmark_rms.txt")
    if not path:
        return
    F = fixture_points(ctx, "landmarks_fixed.mrk.json")
    P = fixture_points(ctx, "landmarks_warped.mrk.json")
    expected = float(np.sqrt((np.linalg.norm(apply(kabsch(P, F), P) - F, axis=1) ** 2).mean()))
    found = numbers_in(path)
    ctx.expect(any(abs(n - expected) <= 0.05 for n in found), f"outputs/landmark_rms.txt has {found[:6]}, expected the RMS distance {expected:.3f} mm")


# 126 — Thin-plate spline landmark warp
def check_126(ctx):
    transform = named_transform(ctx, "Landmark Warp", linear=False)
    if transform is not None:
        ctx.expect(not transform.IsLinear(), "'Landmark Warp' is a linear transform, expected a thin-plate spline")
    moved_onto_fixed(ctx, "landmarks_warped.mrk.json", 0.2)


def image_pair(ctx, moving_file):
    fixed = loaded_from(ctx, VOL, "reg_fixed.nrrd")
    moving = loaded_from(ctx, VOL, moving_file)
    if fixed is not None:
        ctx.expect(fixed.GetParentTransformNode() is None, "the fixed image was put under a transform")
    return fixed, moving


# 127 — Register images that are far apart
def check_127(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_far.nrrd")
    if moving is not None:
        ctx.expect(moving.GetParentTransformNode() is not None, "the moving image is not under a transform")
        aligned_to_fixed(ctx, moving)


def named_registration(ctx, moving_file, name, rigid):
    fixed, moving = image_pair(ctx, moving_file)
    transform = named_transform(ctx, name)
    if moving is None or transform is None:
        return
    parent = moving.GetParentTransformNode()
    ctx.expect(parent is not None and parent.GetID() == transform.GetID(), f"the moving image is not under '{name}'")
    if rigid:
        ctx.expect(is_rigid(to_parent_matrix(transform), 0.02), f"'{name}' is not a rigid transform")
    aligned_to_fixed(ctx, moving)


# 128 — Rigid image registration
def check_128(ctx):
    named_registration(ctx, "reg_moving_shift.nrrd", "Rigid Registration", True)


# 129 — Register a shifted and rotated scan
def check_129(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_rot.nrrd")
    if moving is not None:
        ctx.expect(moving.GetParentTransformNode() is not None, "the moving image is not under a transform")
        aligned_to_fixed(ctx, moving)


def same_grid_as_fixed(ctx, node):
    m = vtk.vtkMatrix4x4()
    node.GetIJKToRASMatrix(m)
    ok = ctx.expect(node.GetImageData() is not None and tuple(node.GetImageData().GetDimensions()) == FIXED_DIMS,
                    f"'{node.GetName()}' does not have the size of the fixed image {FIXED_DIMS}")
    ok = ctx.expect(np.allclose(matrix_array(m), FIXED_M, atol=0.01), f"'{node.GetName()}' is not on the grid of the fixed image") and ok
    return ok


# 130 — Rigid registration with a resampled output
def check_130(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_rot.nrrd")
    out = ctx.one_node(VOL, "Moving Registered")
    if fixed is None or out is None:
        return
    if same_grid_as_fixed(ctx, out) and out.GetParentTransformNode() is None:
        a = slicer.util.arrayFromVolume(out).astype(float)
        f = slicer.util.arrayFromVolume(fixed).astype(float)
        corr = float(np.corrcoef(a.ravel(), f.ravel())[0, 1]) if a.std() > 0 else 0.0
        ctx.expect(corr >= 0.97, f"'Moving Registered' correlates {corr:.3f} with the fixed image, expected at least 0.97")
    else:
        ctx.expect(out.GetParentTransformNode() is None, "'Moving Registered' is under a transform; it should be a resampled image")


# 131 — Affine image registration
def check_131(ctx):
    named_registration(ctx, "reg_moving_scaled.nrrd", "Affine Registration", False)


def warp_quality(ctx, fixed, out, limit=0.5):
    if not same_grid_as_fixed(ctx, out):
        return
    mad = float(np.abs(slicer.util.arrayFromVolume(out).astype(float) - slicer.util.arrayFromVolume(fixed)).mean())
    ctx.expect(mad <= limit * WARP_MAD, f"'{out.GetName()}' differs from the fixed image by {mad:.1f} on average; "
                                        f"before registration it was {WARP_MAD}, expected at most {limit * WARP_MAD:.1f}")


# 132 — BSpline deformable registration
def check_132(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_warp.nrrd")
    out = ctx.one_node(VOL, "Moving Warped Back")
    transform = named_transform(ctx, "BSpline Registration", linear=False)
    if transform is not None:
        ctx.expect(not transform.IsLinear(), "'BSpline Registration' is a linear transform")
    if fixed is not None and out is not None:
        warp_quality(ctx, fixed, out)


def read_transform(path):
    # a transform file read into a throwaway scene
    scene = slicer.vtkMRMLScene()
    node = scene.AddNewNodeByClass("vtkMRMLTransformNode")
    storage = scene.AddNewNodeByClass("vtkMRMLTransformStorageNode")
    storage.SetFileName(path)
    if not storage.ReadData(node):
        return None, None
    return node, scene


# 133 — Deformable registration saved to a file
def check_133(ctx):
    image_pair(ctx, "reg_moving_warp.nrrd")
    path = output_file(ctx, "deformable.h5")
    if not path:
        return
    node, scene = read_transform(path)
    if not ctx.expect(node is not None, "outputs/deformable.h5 can't be read as a transform"):
        return
    if not ctx.expect(not node.IsLinear(), "outputs/deformable.h5 holds a linear transform, expected a deformable one"):
        return
    # the saved transform has to undo the known distortion: a point x of the moving image belongs at x + d(x)
    g = np.array([[r, a, s] for r in (-12, 0, 12) for a in (-10, 0, 10) for s in (-8, 0, 8)], float)
    R, A, S = g[:, 0], g[:, 1], g[:, 2]
    d = np.stack([3.0 * np.sin(np.pi * A / 40.0) * np.cos(np.pi * S / 48.0), 2.5 * np.sin(np.pi * R / 44.0),
                  2.0 * np.cos(np.pi * R / 50.0) * np.sin(np.pi * A / 50.0)], axis=1)
    general = node.GetTransformToParent()
    moved = np.array([general.TransformPoint(p) for p in g])
    err = float(np.linalg.norm(moved - (g + d), axis=1).mean())
    before = float(np.linalg.norm(d, axis=1).mean())
    ctx.expect(err <= 0.6 * before, f"the saved transform leaves a mean error of {err:.2f} mm; the distortion itself is {before:.2f} mm")


def rotation_either_way(R, deg):
    return np.allclose(R, rot_z(deg)[:3, :3], atol=0.01) or np.allclose(R, rot_z(-deg)[:3, :3], atol=0.01)


# 134 — Invert a transform
def check_134(ctx):
    forward = named_transform(ctx, "Forward")
    backward = named_transform(ctx, "Backward")
    if forward is None or backward is None:
        return
    F = to_parent_matrix(forward)
    ctx.expect(rotation_either_way(F[:3, :3], 30) and close(F[:3, 3], (10, 20, 30), 0.01),
               f"'Forward' is {np.round(F, 3).tolist()}, expected a 30 degree rotation about S followed by a shift of (10, 20, 30)")
    ctx.expect(np.allclose(to_parent_matrix(backward) @ F, np.eye(4), atol=0.01), "'Backward' is not the inverse of 'Forward'")


# 135 — Combine two transforms
def check_135(ctx):
    nodes = {name: named_transform(ctx, name) for name in ("Shift", "Turn", "Combined")}
    if None in nodes.values():
        return
    S, T, C = (to_parent_matrix(nodes[k]) for k in ("Shift", "Turn", "Combined"))
    ctx.expect(np.allclose(S, shift((10, 0, 0)), atol=0.01), "'Shift' is not a 10 mm shift along R")
    ctx.expect(rotation_either_way(T[:3, :3], 90) and close(T[:3, 3], (0, 0, 0), 0.01), "'Turn' is not a 90 degree rotation about S")
    ctx.expect(np.allclose(C, S @ T, atol=0.01), f"'Combined' is {np.round(C, 3).tolist()}, expected the rotation first and then the shift")


# 136 — Save a transform to a file
def check_136(ctx):
    transform = named_transform(ctx, "Export Shift")
    if transform is not None:
        ctx.expect(np.allclose(to_parent_matrix(transform), shift((5, -10, 15)), atol=0.01), "'Export Shift' is not a shift of (5, -10, 15)")
    path = output_file(ctx, "export_shift.h5")
    if not path:
        return
    node, scene = read_transform(path)
    if ctx.expect(node is not None and node.IsLinear(), "outputs/export_shift.h5 can't be read as a linear transform"):
        ctx.expect(np.allclose(to_parent_matrix(node), shift((5, -10, 15)), atol=0.01), "the saved transform is not a shift of (5, -10, 15)")


def model_center(model):
    b = [0.0] * 6
    model.GetRASBounds(b)
    return np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])


# 137 — Move a model with a transform from a file
def check_137(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    if model is None:
        return
    ctx.expect(model.GetParentTransformNode() is None, "the model is still under a transform (the move is not permanent)")
    c = model_center(model)
    ctx.expect(close(c, SPHERE_CENTER + (10, 20, 30), 0.2), f"the sphere is centered at {fmt(c)}, expected {fmt(SPHERE_CENTER + (10, 20, 30))}")


# 138 — Resample onto another grid
def check_138(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_shift.nrrd")
    out = ctx.one_node(VOL, "Moving Resampled")
    if fixed is None or out is None or not same_grid_as_fixed(ctx, out):
        return
    f = slicer.util.arrayFromVolume(fixed).astype(float)
    expected = np.zeros_like(f)
    expected[4:, 3:, :-5] = f[:-4, :-3, 5:]   # the moving image is the fixed one shifted by (5, -3, 4) mm
    a = slicer.util.arrayFromVolume(out).astype(float)
    corr = float(np.corrcoef(a.ravel(), expected.ravel())[0, 1]) if a.std() > 0 else 0.0
    ctx.expect(corr >= 0.98, f"'Moving Resampled' correlates {corr:.3f} with the moving image resampled on the fixed grid, expected at least 0.98")


# 139 — Move a model with a landmark registration
def check_139(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    transform = named_transform(ctx, "Landmark Rigid")
    if transform is not None:
        landmark_fit(ctx, transform, "landmarks_moving.mrk.json")
    if model is None:
        return
    ctx.expect(model.GetParentTransformNode() is None, "the model is still under a transform (not hardened)")
    expected = apply(np.linalg.inv(MOVED["reg_moving_rot.nrrd"]), SPHERE_CENTER)
    c = model_center(model)
    ctx.expect(close(c, expected, 0.3), f"the sphere is centered at {fmt(c)}, expected {fmt(expected)}")


# 140 — Displacement field of a transform
def check_140(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    transform = named_transform(ctx, "Field Shift")
    if transform is not None:
        ctx.expect(np.allclose(to_parent_matrix(transform), shift((3, 4, 0)), atol=0.01), "'Field Shift' is not a shift of (3, 4, 0)")
    fields = [n for n in slicer.util.getNodesByClass("vtkMRMLVolumeNode") if n.GetName() == "Shift Field"]
    if not ctx.expect(len(fields) == 1, f"expected 1 volume named 'Shift Field', found {len(fields)}"):
        return
    image = fields[0].GetImageData()
    if not ctx.expect(image is not None and image.GetNumberOfScalarComponents() == 3, "'Shift Field' is not a 3-component vector volume"):
        return
    ctx.expect(tuple(image.GetDimensions()) == (48, 48, 32), f"'Shift Field' is {image.GetDimensions()}, expected the CT grid (48, 48, 32)")
    v = numpy_support.vtk_to_numpy(image.GetPointData().GetScalars())
    length = np.linalg.norm(v, axis=1)
    ctx.expect(abs(length.min() - 5) <= 0.05 and abs(length.max() - 5) <= 0.05,
               f"displacement lengths are {length.min():.2f} to {length.max():.2f} mm, expected 5 everywhere")


# 141 — Measure a shift by registration
def check_141(ctx):
    image_pair(ctx, "reg_moving_shift.nrrd")
    path = output_file(ctx, "shift_distance.txt")
    if path:
        found = numbers_in(path)
        expected = float(np.linalg.norm((5, -3, 4)))
        ctx.expect(any(abs(n - expected) <= 0.3 for n in found), f"outputs/shift_distance.txt has {found[:6]}, expected about {expected:.2f} mm")


# 142 — Center a volume
def check_142(ctx):
    v = loaded_from(ctx, VOL, "reg_moving_far.nrrd")
    if v is None:
        return
    b = [0.0] * 6
    v.GetRASBounds(b)
    c = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    ctx.expect(close(c, (0, 0, 0), 0.6), f"the image is centered at {fmt(c)}, expected the origin")


# 143 — Rotate a volume about its center
def check_143(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    transform = named_transform(ctx, "Center Rotation")
    if ct is None or transform is None:
        return
    M = to_parent_matrix(transform)
    ctx.expect(rotation_either_way(M[:3, :3], 30), f"rotation part is {np.round(M[:3, :3], 3).tolist()}, expected 30 degrees about S")
    center = np.array([-23.5, -23.5, 15.5])   # middle of the 48 x 48 x 32 voxel grid
    moved = apply(M, center)
    ctx.expect(np.linalg.norm(moved - center) <= 0.6, f"the volume center moves from {fmt(center)} to {fmt(moved)}; it should stay in place")
    parent = ct.GetParentTransformNode()
    ctx.expect(parent is not None and parent.GetID() == transform.GetID(), "the CT is not under 'Center Rotation'")


CUSTOM = np.array([[0, -1, 0, 5], [1, 0, 0, -8], [0, 0, 1, 12], [0, 0, 0, 1]], float)


# 144 — Set a transform matrix
def check_144(ctx):
    transform = named_transform(ctx, "Custom Matrix")
    if transform is not None:
        M = to_parent_matrix(transform)
        ctx.expect(np.allclose(M, CUSTOM, atol=0.001), f"'Custom Matrix' is {np.round(M, 3).tolist()}, expected {CUSTOM.tolist()}")


def numbers_in_order(found, expected, tol):
    # the expected numbers appear in the file in this order (other numbers may be in between)
    i = 0
    for n in found:
        if i < len(expected) and abs(n - expected[i]) <= tol:
            i += 1
    return i == len(expected)


# 145 — Read the translation of a transform
def check_145(ctx):
    path = output_file(ctx, "translation.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, (12, -7, 5), 0.01), f"outputs/translation.txt has {found[:8]}, expected 12, -7, 5 in this order")


# 146 — Align an image with a landmark registration and save it
def check_146(ctx):
    path = output_file(ctx, "moving_aligned.nrrd")
    if not path:
        return
    data = read_volume(path)
    if not ctx.expect(data is not None, "outputs/moving_aligned.nrrd can't be read as a volume"):
        return
    array, M = data
    ctx.expect(array.shape == (48, 64, 64), f"the saved image is {array.shape[::-1]}, expected {FIXED_DIMS}")
    corners = np.array([[i, j, k] for i in (0, 63) for j in (0, 63) for k in (0, 47)], float)
    err = float(np.linalg.norm(apply(M, corners) - apply(FIXED_M, corners), axis=1).max())
    ctx.expect(err <= 0.3, f"the saved image is up to {err:.2f} mm away from where the fixed landmarks put it")


CHECKS = {str(i): globals()[f"check_{i}"] for i in range(97, 147)}
