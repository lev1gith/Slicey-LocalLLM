import os
import runpy
from pathlib import Path

import numpy as np
import slicer
import vtk

# Checks for tasks 197-246: more visualization (layouts and slice views, volume display, volume rendering,
# model / segmentation / markups display, 3D camera, crosshair, color legends, screenshots, plots,
# subject hierarchy folders).
# Inputs are found by the file they were loaded from. Fixtures with the prefix mviz_ are made by
# gen_viz.py (see the constants below).

_h = runpy.run_path(str(Path(__file__).with_name("checkExtended.py")))
close, fmt, read_volume = (_h[k] for k in ("close", "fmt", "read_volume"))
segments_of, segment_named, output_file = (_h[k] for k in ("segments_of", "segment_named", "output_file"))
loaded_from, by_layout_name, view_node = (_h[k] for k in ("loaded_from", "by_layout_name", "view_node"))

VOL = "vtkMRMLScalarVolumeNode"
LABEL = "vtkMRMLLabelMapVolumeNode"
SEG = "vtkMRMLSegmentationNode"
MODEL = "vtkMRMLModelNode"
POINTS = "vtkMRMLMarkupsFiducialNode"
TABLE = "vtkMRMLTableNode"
LAYOUT = slicer.vtkMRMLLayoutNode
SLICES = ("Red", "Yellow", "Green")
CLOSED_SURFACE = "Closed surface"

# mviz_scalar_sphere.vtp: sphere with the point arrays Height (0 to 24) and Side (-2 to 22)
# mviz_profile.csv: columns Position and Intensity, 11 rows
PROFILE = ([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50], [12, 15, 40, 180, 420, 610, 590, 300, 90, 20, 14])


# --- helpers -----------------------------------------------------------------

def slice_node(name):
    return slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceNode{name}")


def composite(name):
    return slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceCompositeNode{name}")


def display(ctx, node):
    d = node.GetDisplayNode() if node is not None else None
    if node is not None:
        ctx.expect(d is not None, f"'{node.GetName()}' has no display node")
    return d


def plane_of(name):
    # (normal, origin) of a slice view's plane
    m = slice_node(name).GetSliceToRAS()
    return (np.array([m.GetElement(i, 2) for i in range(3)]), np.array([m.GetElement(i, 3) for i in range(3)]))


def expect_plane(ctx, name, normal, point, tol=0.5):
    # the slice view shows the plane with this normal (either direction) through this point
    n, o = plane_of(name)
    normal = np.array(normal, float) / np.linalg.norm(normal)
    ok = ctx.expect(abs(float(n @ normal)) > 0.999, f"{name} slice normal is {fmt(n)}, expected {fmt(normal)} (or the opposite)")
    d = float(n @ (o - np.array(point, float)))
    return ctx.expect(abs(d) <= tol, f"{name} slice plane is {abs(d):.2f} mm away from {tuple(point)}") and ok


def expect_layout(ctx, layout, label):
    found = slicer.app.layoutManager().layout
    return ctx.expect(found == layout, f"layout is {found}, expected {label} ({layout})")


def view3d(ctx, name):
    # 3D view node by its layout name: "1" is the first 3D view, "2" the second one of the dual 3D layout
    node = by_layout_name("vtkMRMLViewNode", name)
    ctx.expect(node is not None, f"there is no 3D view '{name}'")
    return node


def camera_of(ctx, view):
    camera = slicer.modules.cameras.logic().GetViewActiveCameraNode(view)
    ctx.expect(camera is not None, "no camera for the 3D view")
    return camera


def view_up_on_screen(camera):
    # the camera's view-up, made perpendicular to the viewing direction (what is "up" in the picture)
    direction = np.array(camera.GetPosition()) - np.array(camera.GetFocalPoint())
    direction = direction / max(np.linalg.norm(direction), 1e-9)
    up = np.array(camera.GetViewUp(), float)
    up = up - (up @ direction) * direction
    return direction, up / max(np.linalg.norm(up), 1e-9)


def rendering_displays(volume):
    return [volume.GetNthDisplayNode(i) for i in range(volume.GetNumberOfDisplayNodes())
            if volume.GetNthDisplayNode(i) is not None and volume.GetNthDisplayNode(i).IsA("vtkMRMLVolumeRenderingDisplayNode")]


def rendering_display(ctx, volume):
    shown = [d for d in rendering_displays(volume) if d.GetVisibility()]
    if not ctx.expect(len(shown) >= 1, f"no visible volume rendering of '{volume.GetName()}'"):
        return None
    return shown[0]


def function_points(f):
    # control points of a piecewise or a color transfer function, one row each
    n = 4 if f.IsA("vtkPiecewiseFunction") else 6
    rows = []
    for i in range(f.GetSize()):
        v = [0.0] * n
        f.GetNodeValue(i, v)
        rows.append(v[:n - 2])
    return np.array(rows, float).reshape(-1, n - 2)


def has_closed_surface(ctx, seg):
    return ctx.expect(seg.GetSegmentation().ContainsRepresentation(CLOSED_SURFACE),
                      "the segmentation has no closed surface representation, so nothing shows in 3D")


def segment_id(ctx, seg, name):
    segment = segment_named(ctx, seg, name)
    if segment is None:
        return None
    return seg.GetSegmentation().GetSegmentIdBySegmentName(name)


def legend_of(ctx, node):
    legend = slicer.modules.colors.logic().GetColorLegendDisplayNode(node)
    if not ctx.expect(legend is not None, f"'{node.GetName()}' has no color legend"):
        return None
    ctx.expect(bool(legend.GetVisibility()), "the color legend is hidden")
    return legend


def picture(ctx, name, min_side=50):
    # a readable image with more than one color; returns the QImage
    import qt
    path = output_file(ctx, name)
    if path is None:
        return None
    image = qt.QImage(path)
    if not ctx.expect(not image.isNull(), f"outputs/{name} is not a readable image"):
        return None
    w, h = image.width(), image.height()
    if not ctx.expect(w >= min_side and h >= min_side, f"outputs/{name} is only {w} x {h} pixels"):
        return None
    colors = {image.pixel(int(x), int(y)) for x in np.linspace(0, w - 1, 40) for y in np.linspace(0, h - 1, 40)}
    ctx.expect(len(colors) >= 2, f"outputs/{name} is a single flat color")
    return image


def column(table, name):
    # values of a table column as floats, None if there is no such column
    c = table.GetTable().GetColumnByName(name) if table.GetTable() is not None else None
    if c is None:
        return None
    return [c.GetVariantValue(i).ToDouble() for i in range(c.GetNumberOfTuples())]


def column_names(table):
    t = table.GetTable()
    return [t.GetColumnName(i) for i in range(t.GetNumberOfColumns())] if t is not None else []


def expect_column(ctx, table, name, expected, tol):
    found = column(table, name)
    if not ctx.expect(found is not None, f"table '{table.GetName()}' has no column '{name}' (columns: {column_names(table)})"):
        return False
    return ctx.expect(len(found) == len(expected) and np.allclose(found, expected, atol=tol),
                      f"column '{name}' is {[round(x, 3) for x in found[:12]]}, expected {list(expected)[:12]}")


def series_of(ctx, table, x, y):
    # the one plot series that plots column y of the table (against column x, if x is given)
    series = [s for s in slicer.util.getNodesByClass("vtkMRMLPlotSeriesNode") if s.GetTableNodeID() == table.GetID()]
    if not ctx.expect(len(series) == 1, f"expected 1 plot series of table '{table.GetName()}', found {len(series)}"):
        return None
    s = series[0]
    ctx.expect(s.GetYColumnName() == y, f"the series plots column '{s.GetYColumnName()}' on Y, expected '{y}'")
    if x is not None:
        ctx.expect(s.GetXColumnName() == x, f"the series uses column '{s.GetXColumnName()}' for X, expected '{x}'")
    return s


def chart_with(ctx, series, name=None):
    # the chart that contains the series (with the given name, if any), and that a visible plot view shows
    charts = [c for c in slicer.util.getNodesByClass("vtkMRMLPlotChartNode")
              if c.HasPlotSeriesNodeID(series.GetID()) and (name is None or c.GetName() == name)]
    label = f"chart named '{name}'" if name else "chart"
    if not ctx.expect(len(charts) == 1, f"expected 1 {label} that contains the series '{series.GetName()}', found {len(charts)}"):
        return None
    chart = charts[0]
    shown = [v for v in slicer.util.getNodesByClass("vtkMRMLPlotViewNode")
             if v.GetPlotChartNodeID() == chart.GetID() and v.IsMappedInLayout()]
    ctx.expect(len(shown) >= 1, f"the chart '{chart.GetName()}' is not shown in a plot view of the current layout")
    return chart


def folder_named(ctx, name):
    # subject hierarchy folder item with this name
    sh = slicer.mrmlScene.GetSubjectHierarchyNode()
    ids = vtk.vtkIdList()
    sh.GetItemChildren(sh.GetSceneItemID(), ids, True)
    found = []
    for i in range(ids.GetNumberOfIds()):
        item = ids.GetId(i)
        data = sh.GetItemDataNode(item)
        if sh.GetItemName(item) == name and (data is None or data.IsA("vtkMRMLFolderDisplayNode")):
            found.append(item)
    if not ctx.expect(len(found) == 1, f"expected 1 subject hierarchy folder named '{name}', found {len(found)}"):
        return None
    return found[0]


def in_folder(ctx, node, folder):
    sh = slicer.mrmlScene.GetSubjectHierarchyNode()
    parent = sh.GetItemParent(sh.GetItemByDataNode(node))
    return ctx.expect(parent == folder, f"'{node.GetName()}' is not in the folder (its parent is '{sh.GetItemName(parent)}')")


# --- 197-209: layouts, slice views, volume display ------------------------------

# 197 — Only the Yellow slice view
def check_197(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    expect_layout(ctx, LAYOUT.SlicerLayoutOneUpYellowSliceView, "SlicerLayoutOneUpYellowSliceView")
    if head is not None:
        ctx.expect(composite("Yellow").GetBackgroundVolumeID() == head.GetID(), "the Yellow slice view does not show the loaded volume")


# 198 — Dual 3D layout with a white second view
def check_198(ctx):
    if not expect_layout(ctx, LAYOUT.SlicerLayoutDual3DView, "SlicerLayoutDual3DView"):
        return
    first, second = view3d(ctx, "1"), view3d(ctx, "2")
    if first is None or second is None:
        return
    white = (1, 1, 1)
    ctx.expect(close(second.GetBackgroundColor(), white, 0.02) and close(second.GetBackgroundColor2(), white, 0.02),
               f"background of the second 3D view is {fmt(second.GetBackgroundColor())} / {fmt(second.GetBackgroundColor2())}, expected white")
    ctx.expect(not (close(first.GetBackgroundColor(), white, 0.02) and close(first.GetBackgroundColor2(), white, 0.02)),
               "the background of the first 3D view was made white too")


# 199 — Three axial levels
def check_199(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    for name, s in zip(SLICES, (8, 16, 24)):
        expect_plane(ctx, name, (0, 0, 1), (0, 0, s))
        ctx.expect(composite(name).GetBackgroundVolumeID() == ct.GetID(), f"the {name} slice view does not show the CT")


# 200 — Oblique slice
def check_200(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    expect_plane(ctx, "Red", (1, 1, 0), (-24, -24, 16))
    ctx.expect(composite("Red").GetBackgroundVolumeID() == ct.GetID(), "the Red slice view does not show the CT")


# 201 — Blend two volumes in all slice views
def check_201(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    ref = loaded_from(ctx, VOL, "reg_fixed.nrrd")
    if ct is None or ref is None:
        return
    for name in SLICES:
        c = composite(name)
        ctx.expect(c.GetBackgroundVolumeID() == ref.GetID(), f"{name}: the background is not the volume from reg_fixed.nrrd")
        ctx.expect(c.GetForegroundVolumeID() == ct.GetID(), f"{name}: the foreground is not the CT")
        ctx.expect(abs(c.GetForegroundOpacity() - 0.25) <= 0.01, f"{name}: foreground opacity is {c.GetForegroundOpacity()}, expected 0.25")


# 202 — Slice step
def check_202(ctx):
    if loaded_from(ctx, VOL, "benchmark_ct.nrrd") is None:
        return
    red = slice_node("Red")
    ctx.expect(red.GetSliceSpacingMode() == slicer.vtkMRMLSliceNode.PrescribedSliceSpacingMode,
               "the slice spacing of the Red slice view is still automatic, not prescribed")
    ctx.expect(abs(red.GetPrescribedSliceSpacing()[2] - 5) <= 0.01,
               f"the prescribed slice spacing of the Red slice view is {red.GetPrescribedSliceSpacing()[2]} mm, expected 5")
    for name in ("Yellow", "Green"):
        ctx.expect(slice_node(name).GetSliceSpacingMode() != slicer.vtkMRMLSliceNode.PrescribedSliceSpacingMode,
                   f"the slice spacing of the {name} slice view was changed too")


# 203 — Only the Green slice in 3D
def check_203(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    if head is None:
        return
    ctx.expect(bool(slice_node("Green").GetSliceVisible()), "the Green slice is not shown in the 3D view")
    for name in ("Red", "Yellow"):
        ctx.expect(not slice_node(name).GetSliceVisible(), f"the {name} slice is shown in the 3D view")
    ctx.expect(composite("Green").GetBackgroundVolumeID() == head.GetID(), "the Green slice view does not show the loaded volume")


# 204 — Interactive slice intersections
def check_204(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    nodes = slicer.util.getNodesByClass("vtkMRMLSliceDisplayNode")
    ctx.expect(len(nodes) >= 3, f"found {len(nodes)} slice display nodes")
    for d in nodes:
        ctx.expect(bool(d.GetIntersectingSlicesVisibility()), f"slice intersections are not visible ({d.GetID()})")
        ctx.expect(bool(d.GetIntersectingSlicesInteractive()), f"slice intersections are not interactive ({d.GetID()})")


# 205 — Minimum intensity slab in the Green view
def check_205(ctx):
    if loaded_from(ctx, VOL, "benchmark_ct.nrrd") is None:
        return
    green = slice_node("Green")
    ctx.expect(bool(green.GetSlabReconstructionEnabled()), "thick slab reconstruction is not enabled in the Green slice view")
    ctx.expect(green.GetSlabReconstructionType() == vtk.VTK_IMAGE_SLAB_MIN,
               f"slab reconstruction type is {green.GetSlabReconstructionTypeAsString(green.GetSlabReconstructionType())}, expected minimum")
    ctx.expect(abs(green.GetSlabReconstructionThickness() - 8) <= 0.01, f"slab thickness is {green.GetSlabReconstructionThickness()}, expected 8 mm")
    for name in ("Red", "Yellow"):
        ctx.expect(not slice_node(name).GetSlabReconstructionEnabled(), f"thick slab reconstruction is on in the {name} slice view too")


# 206 — Display range
def check_206(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    d = display(ctx, ct)
    if d is not None:
        ctx.expect(not d.GetAutoWindowLevel(), "automatic window/level is still on")
        lo, hi = d.GetLevel() - d.GetWindow() / 2, d.GetLevel() + d.GetWindow() / 2
        ctx.expect(abs(lo + 200) <= 1 and abs(hi - 400) <= 1, f"the display range is {lo:.1f} to {hi:.1f}, expected -200 to 400")


# 207 — Window/level preset
def check_207(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    d = display(ctx, ct)
    if d is not None:
        ctx.expect(abs(d.GetWindow() - 1400) <= 1 and abs(d.GetLevel() + 500) <= 1,
                   f"window/level is {d.GetWindow()} / {d.GetLevel()}, expected the CT lung preset 1400 / -500")


# 208 — Custom color table
def check_208(ctx):
    labels = loaded_from(ctx, LABEL, "labelmap.nrrd")
    table = ctx.one_node("vtkMRMLColorTableNode", "Tissue Colors")
    if labels is None or table is None:
        return
    if ctx.expect(table.GetNumberOfColors() >= 3, f"'Tissue Colors' has {table.GetNumberOfColors()} entries, expected 3"):
        for i, (name, rgba) in enumerate((("Background", (0, 0, 0, 0)), ("Soft", (1, 0, 0, 1)), ("Dense", (1, 1, 1, 1)))):
            c = [0.0] * 4
            table.GetColor(i, c)
            ctx.expect(table.GetColorName(i) == name, f"entry {i} is named '{table.GetColorName(i)}', expected '{name}'")
            ctx.expect(close(c, rgba, 0.02), f"entry {i} has color and opacity {fmt(c)}, expected {rgba}")
    d = display(ctx, labels)
    if d is not None:
        ctx.expect(d.GetColorNodeID() == table.GetID(), "the label map is not displayed with 'Tissue Colors'")


# 209 — Label outlines
def check_209(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    labels = loaded_from(ctx, LABEL, "labelmap.nrrd")
    if ct is None or labels is None:
        return
    c = composite("Red")
    ctx.expect(c.GetBackgroundVolumeID() == ct.GetID(), "the Red slice view does not show the CT as background")
    ctx.expect(c.GetLabelVolumeID() == labels.GetID(), "the Red slice view does not show the label map in its label layer")
    ctx.expect(c.GetLabelOpacity() > 0, "the label layer is fully transparent")
    ctx.expect(bool(slice_node("Red").GetUseLabelOutline()), "the labels are drawn filled, not as outlines, in the Red slice view")


# --- 210-215: volume rendering ---------------------------------------------------

# 210 — Shift a volume rendering preset
def check_210(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    d = rendering_display(ctx, ct)
    preset = slicer.modules.volumerendering.logic().GetPresetByName("CT-AAA")
    if d is None or not ctx.expect(d.GetVolumePropertyNode() is not None and preset is not None, "no volume property to compare with the preset"):
        return
    found, expected = d.GetVolumePropertyNode().GetVolumeProperty(), preset.GetVolumeProperty()
    for label, get in (("scalar opacity", lambda p: p.GetScalarOpacity()), ("color", lambda p: p.GetRGBTransferFunction())):
        a, b = function_points(get(found)), function_points(get(expected))
        if not ctx.expect(a.shape == b.shape, f"the {label} function has {len(a)} points, the CT-AAA preset has {len(b)}"):
            continue
        ctx.expect(np.allclose(a[:, 1:], b[:, 1:], atol=0.01), f"the values of the {label} function are not those of the CT-AAA preset")
        moved = a[:, 0] - b[:, 0]
        ctx.expect(np.allclose(moved, 150, atol=1),
                   f"the {label} function is shifted by {round(float(moved.min()), 1)} to {round(float(moved.max()), 1)} from the preset, expected 150")


# 211 — Volume rendering in the second 3D view only
def check_211(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if not expect_layout(ctx, LAYOUT.SlicerLayoutDual3DView, "SlicerLayoutDual3DView") or ct is None:
        return
    first, second = view3d(ctx, "1"), view3d(ctx, "2")
    if first is None or second is None:
        return
    shown = [d for d in rendering_displays(ct) if d.GetVisibility()]
    if not ctx.expect(len(shown) >= 1, "no visible volume rendering of the CT"):
        return
    ctx.expect(any(d.IsDisplayableInView(second.GetID()) for d in shown), "the volume rendering is not shown in the second 3D view")
    ctx.expect(not any(d.IsDisplayableInView(first.GetID()) for d in shown), "the volume rendering is shown in the first 3D view")


# 212 — Crop a volume rendering to a box
def check_212(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    d = rendering_display(ctx, ct)
    if d is None:
        return
    ctx.expect(bool(d.GetCroppingEnabled()), "cropping is not enabled for the volume rendering")
    roi = d.GetROINode()
    if not ctx.expect(roi is not None, "the volume rendering has no ROI"):
        return
    center, size = [0.0] * 3, [0.0] * 3
    if roi.IsA("vtkMRMLMarkupsROINode"):
        roi.GetCenterWorld(center)
        size = list(roi.GetSize())
    else:
        roi.GetXYZ(center)
        roi.GetRadiusXYZ(size)
        size = [2 * s for s in size]
    ctx.expect(close(center, (-24, -24, 24), 0.5), f"the crop box is centered at {fmt(center)}, expected (-24, -24, 24)")
    ctx.expect(close(size, (30, 30, 14), 0.5), f"the crop box has size {fmt(size)}, expected (30, 30, 14)")


# 213 — Maximum intensity projection rendering
def check_213(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    view = view_node(ctx)
    if head is None or view is None:
        return
    rendering_display(ctx, head)
    ctx.expect(view.GetRaycastTechnique() == slicer.vtkMRMLViewNode.MaximumIntensityProjection,
               f"the raycast technique of the 3D view is {view.GetRaycastTechnique()}, expected maximum intensity projection "
               f"({slicer.vtkMRMLViewNode.MaximumIntensityProjection})")


# 214 — CPU ray casting
def check_214(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    if ct is None:
        return
    shown = [d for d in rendering_displays(ct) if d.GetVisibility()]
    if ctx.expect(len(shown) >= 1, "no visible volume rendering of the CT"):
        for d in shown:
            ctx.expect(d.IsA("vtkMRMLCPURayCastVolumeRenderingDisplayNode"),
                       f"a visible volume rendering uses {d.GetClassName()}, expected vtkMRMLCPURayCastVolumeRenderingDisplayNode")


# 215 — Volume rendering quality
def check_215(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    view = view_node(ctx)
    if ct is None or view is None:
        return
    rendering_display(ctx, ct)
    ctx.expect(view.GetVolumeRenderingQuality() == slicer.vtkMRMLViewNode.Maximum,
               f"the volume rendering quality of the 3D view is {view.GetVolumeRenderingQuality()}, expected Maximum ({slicer.vtkMRMLViewNode.Maximum})")
    ctx.expect(bool(view.GetVolumeRenderingSurfaceSmoothing()), "surface smoothing is not turned on in the 3D view")


# --- 216-219: models ---------------------------------------------------------------

def colored_by(ctx, d, array):
    ctx.expect(bool(d.GetScalarVisibility()), "the model is not colored by a scalar (scalar visibility is off)")
    ctx.expect(d.GetActiveScalarName() == array, f"the active scalar is '{d.GetActiveScalarName()}', expected '{array}'")


# 216 — Color a model by a scalar
def check_216(ctx):
    model = loaded_from(ctx, MODEL, "mviz_scalar_sphere.vtp")
    d = display(ctx, model)
    if d is None:
        return
    colored_by(ctx, d, "Height")
    color = d.GetColorNode()
    ctx.expect(color is not None and color.GetName() == "Viridis",
               f"the color table of the model is '{color.GetName() if color else None}', expected 'Viridis'")
    ctx.expect(d.GetScalarRangeFlag() == slicer.vtkMRMLDisplayNode.UseManualScalarRange,
               f"the scalar range mode is {d.GetScalarRangeFlagAsString()}, expected a manual range")
    ctx.expect(close(d.GetScalarRange(), (0, 30), 0.01), f"the scalar range is {fmt(d.GetScalarRange())}, expected (0, 30)")


# 217 — Color legend of a model
def check_217(ctx):
    model = loaded_from(ctx, MODEL, "mviz_scalar_sphere.vtp")
    d = display(ctx, model)
    if d is None:
        return
    colored_by(ctx, d, "Side")
    legend = legend_of(ctx, model)
    if legend is not None:
        ctx.expect(legend.GetTitleText() == "Side (mm)", f"the legend title is '{legend.GetTitleText()}', expected 'Side (mm)'")


# 218 — Look inside a model
def check_218(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    d = display(ctx, model)
    if d is not None:
        ctx.expect(bool(d.GetFrontfaceCulling()), "frontface culling is off")
        ctx.expect(not d.GetBackfaceCulling(), "backface culling is still on")
        ctx.expect(bool(d.GetVisibility()), "the model is hidden")


# 219 — Project a model onto the slices
def check_219(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    d = display(ctx, model)
    if d is not None:
        ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility2D()), "the model is not visible in the slice views")
        ctx.expect(d.GetSliceDisplayMode() == slicer.vtkMRMLModelDisplayNode.SliceDisplayProjection,
                   f"the slice display mode is {d.GetSliceDisplayModeAsString(d.GetSliceDisplayMode())}, expected projection")


# --- 220-224: segmentations ----------------------------------------------------------

# 220 — Fill and outline per segment
def check_220(ctx):
    seg = loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    d = display(ctx, seg)
    if d is None:
        return
    ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility2D()) and bool(d.GetVisibility2DFill()) and bool(d.GetVisibility2DOutline()),
               "the segmentation, or its 2D fill or outline as a whole, is hidden")
    for name, fill, outline in (("Blob A", False, True), ("Blob B", True, False), ("Blob C", True, True)):
        sid = segment_id(ctx, seg, name)
        if sid is None:
            continue
        ctx.expect(bool(d.GetSegmentVisibility(sid)), f"{name} is hidden")
        ctx.expect(bool(d.GetSegmentVisibility2DFill(sid)) == fill, f"{name}: 2D fill is {'on' if not fill else 'off'}")
        ctx.expect(bool(d.GetSegmentVisibility2DOutline(sid)) == outline, f"{name}: 2D outline is {'on' if not outline else 'off'}")


# 221 — Segmentation in 3D but not in the slice views
def check_221(ctx):
    seg = loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    d = display(ctx, seg)
    if d is None:
        return
    has_closed_surface(ctx, seg)
    ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility3D()), "the segmentation is not visible in 3D")
    for segment in segments_of(seg):
        sid = seg.GetSegmentation().GetSegmentIdBySegmentName(segment.GetName())
        ctx.expect(bool(d.GetSegmentVisibility(sid)) and bool(d.GetSegmentVisibility3D(sid)), f"{segment.GetName()} is not visible in 3D")
    slice_ids = [f"vtkMRMLSliceNode{name}" for name in SLICES]
    in_slices = d.GetVisibility2D() and any(d.IsDisplayableInView(i) for i in slice_ids) and any(
        d.GetSegmentVisibility2DFill(sid) or d.GetSegmentVisibility2DOutline(sid) for sid in seg.GetSegmentation().GetSegmentIDs())
    ctx.expect(not in_slices, "the segmentation is still visible in the slice views")


# 222 — Opacity of a segmentation in 3D
def check_222(ctx):
    seg = loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    d = display(ctx, seg)
    if d is None:
        return
    has_closed_surface(ctx, seg)
    ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility3D()), "the segmentation is not visible in 3D")
    for sid in seg.GetSegmentation().GetSegmentIDs():
        opacity = d.GetOpacity() * d.GetOpacity3D() * d.GetSegmentOpacity3D(sid)
        name = seg.GetSegmentation().GetSegment(sid).GetName()
        ctx.expect(bool(d.GetSegmentVisibility(sid)) and bool(d.GetSegmentVisibility3D(sid)), f"{name} is not visible in 3D")
        ctx.expect(abs(opacity - 0.4) <= 0.01, f"{name} has a 3D opacity of {opacity:.2f}, expected 0.4")


# 223 — Closed surface in the slice views
def check_223(ctx):
    seg = loaded_from(ctx, SEG, "islands.seg.nrrd")
    d = display(ctx, seg)
    if d is None:
        return
    has_closed_surface(ctx, seg)
    ctx.expect(d.GetPreferredDisplayRepresentationName2D() == CLOSED_SURFACE,
               f"the representation shown in the slice views is '{d.GetPreferredDisplayRepresentationName2D()}', expected '{CLOSED_SURFACE}'")
    ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility2D()), "the segmentation is not visible in the slice views")


# 224 — Segmentation and model in different 3D views
def check_224(ctx):
    seg = loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    if not expect_layout(ctx, LAYOUT.SlicerLayoutDual3DView, "SlicerLayoutDual3DView") or seg is None or model is None:
        return
    first, second = view3d(ctx, "1"), view3d(ctx, "2")
    ds, dm = display(ctx, seg), display(ctx, model)
    if None in (first, second, ds, dm):
        return
    has_closed_surface(ctx, seg)
    ctx.expect(bool(ds.GetVisibility()) and bool(ds.GetVisibility3D()), "the segmentation is not visible in 3D")
    ctx.expect(bool(dm.GetVisibility()) and bool(dm.GetVisibility3D()), "the model is not visible in 3D")
    ctx.expect(ds.IsDisplayableInView(first.GetID()) and not ds.IsDisplayableInView(second.GetID()),
               f"the segmentation is limited to the views {list(ds.GetViewNodeIDs())}, expected the first 3D view ({first.GetID()}) and not the second")
    ctx.expect(dm.IsDisplayableInView(second.GetID()) and not dm.IsDisplayableInView(first.GetID()),
               f"the model is limited to the views {list(dm.GetViewNodeIDs())}, expected the second 3D view ({second.GetID()}) and not the first")


# --- 225-231: markups ----------------------------------------------------------------

# 225 — Star glyphs
def check_225(ctx):
    d = display(ctx, loaded_from(ctx, POINTS, "fiducials.mrk.json"))
    if d is not None:
        ctx.expect(d.GetGlyphType() == slicer.vtkMRMLMarkupsDisplayNode.StarBurst2D,
                   f"the glyph type is {d.GetGlyphTypeAsString()}, expected StarBurst2D")
        ctx.expect(bool(d.GetUseGlyphScale()), "the glyph size is absolute, not relative to the view")
        ctx.expect(abs(d.GetGlyphScale() - 4) <= 0.01, f"the glyph scale is {d.GetGlyphScale()}, expected 4")


# 226 — Spheres of a fixed size
def check_226(ctx):
    d = display(ctx, loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json"))
    if d is not None:
        ctx.expect(d.GetGlyphType() == slicer.vtkMRMLMarkupsDisplayNode.Sphere3D,
                   f"the glyph type is {d.GetGlyphTypeAsString()}, expected Sphere3D")
        ctx.expect(not d.GetUseGlyphScale(), "the glyph size is still relative to the view, not absolute")
        ctx.expect(abs(d.GetGlyphSize() - 3) <= 0.01, f"the absolute glyph size is {d.GetGlyphSize()} mm, expected 3")


# 227 — Colors of selected and unselected points
def check_227(ctx):
    pts = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    d = display(ctx, pts)
    if d is None:
        return
    if ctx.expect(pts.GetNumberOfControlPoints() == 3, f"the list has {pts.GetNumberOfControlPoints()} points, expected 3"):
        selected = [bool(pts.GetNthControlPointSelected(i)) for i in range(3)]
        ctx.expect(selected == [True, False, True], f"selected states of the points are {selected}, expected only the second one deselected")
    ctx.expect(close(d.GetSelectedColor(), (1, 0, 0), 0.02), f"the color of selected points is {fmt(d.GetSelectedColor())}, expected red (1, 0, 0)")
    ctx.expect(close(d.GetColor(), (0, 0, 1), 0.02), f"the color of unselected points is {fmt(d.GetColor())}, expected blue (0, 0, 1)")


# 228 — Label format
def check_228(ctx):
    pts = loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    if pts is None:
        return
    labels = [pts.GetNthControlPointLabel(i) for i in range(pts.GetNumberOfControlPoints())]
    ctx.expect(labels == [f"LM-{i}" for i in range(1, 7)], f"the point labels are {labels}, expected LM-1 to LM-6")
    ctx.expect(pts.GetControlPointLabelFormat() == "LM-%d", f"the label format is '{pts.GetControlPointLabelFormat()}', expected 'LM-%d'")


# 229 — Lock one point and hide another
def check_229(ctx):
    pts = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    if pts is None or not ctx.expect(pts.GetNumberOfControlPoints() == 3, "the list does not have 3 points"):
        return
    ctx.expect(not pts.GetLocked(), "the whole list is locked")
    locked = [bool(pts.GetNthControlPointLocked(i)) for i in range(3)]
    visible = [bool(pts.GetNthControlPointVisibility(i)) for i in range(3)]
    labels = [pts.GetNthControlPointLabel(i) for i in range(3)]
    ctx.expect(labels == ["Anterior", "Center", "Posterior"], f"the points are {labels}")
    ctx.expect(locked == [False, True, False], f"locked states of {labels} are {locked}, expected only Center locked")
    ctx.expect(visible == [True, True, False], f"visibility of {labels} is {visible}, expected only Posterior hidden")
    d = display(ctx, pts)
    if d is not None:
        ctx.expect(bool(d.GetVisibility()), "the whole list is hidden")


# 230 — ROI display
def check_230(ctx):
    roi = ctx.one_node("vtkMRMLMarkupsROINode", "Target Box")
    if roi is None:
        return
    center, size = [0.0] * 3, [0.0] * 3
    roi.GetCenterWorld(center)
    size = list(roi.GetSize())
    ctx.expect(close(center, (0, 0, 0), 0.1), f"the ROI is centered at {fmt(center)}, expected (0, 0, 0)")
    ctx.expect(close(size, (40, 30, 20), 0.1), f"the ROI has size {fmt(size)}, expected (40, 30, 20)")
    d = display(ctx, roi)
    if d is None:
        return
    color = d.GetSelectedColor() if roi.GetSelected() else d.GetColor()
    ctx.expect(close(color, (0, 1, 0), 0.02), f"the ROI is drawn in color {fmt(color)}, expected green (0, 1, 0)")
    ctx.expect(abs(d.GetFillOpacity() - 0.1) <= 0.01, f"fill opacity is {d.GetFillOpacity()}, expected 0.1")
    ctx.expect(abs(d.GetOutlineOpacity() - 1.0) <= 0.01, f"outline opacity is {d.GetOutlineOpacity()}, expected 1.0")
    ctx.expect(not d.GetHandlesInteractive(), "the interaction handles are still shown")
    ctx.expect(bool(d.GetVisibility()), "the ROI is hidden")


# 231 — Project points onto the slices
def check_231(ctx):
    d = display(ctx, loaded_from(ctx, POINTS, "fiducials.mrk.json"))
    if d is not None:
        ctx.expect(bool(d.GetSliceProjection()), "the 2D projection of the points is off")
        ctx.expect(abs(d.GetSliceProjectionOpacity() - 0.4) <= 0.01, f"projection opacity is {d.GetSliceProjectionOpacity()}, expected 0.4")
        ctx.expect(bool(d.GetVisibility()) and bool(d.GetVisibility2D()), "the points are not visible in the slice views")


# --- 232-236: 3D view and camera -------------------------------------------------------

# 232 — Camera position
def check_232(ctx):
    view = view_node(ctx)
    camera = camera_of(ctx, view) if view is not None else None
    if camera is None:
        return
    ctx.expect(close(camera.GetPosition(), (0, -400, 100), 1), f"the camera is at {fmt(camera.GetPosition())}, expected (0, -400, 100)")
    ctx.expect(close(camera.GetFocalPoint(), (0, 0, 0), 1), f"the camera looks at {fmt(camera.GetFocalPoint())}, expected (0, 0, 0)")
    direction, up = view_up_on_screen(camera)
    s = np.array([0, 0, 1.0])
    s = s - (s @ direction) * direction
    ctx.expect(float(up @ s) / max(np.linalg.norm(s), 1e-9) > 0.99, f"view-up is {fmt(camera.GetViewUp())}, expected S (0, 0, 1) to be up in the picture")


# 233 — Look at a model from above
def check_233(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    view = view_node(ctx)
    camera = camera_of(ctx, view) if view is not None and model is not None else None
    if camera is None:
        return
    b = [0.0] * 6
    model.GetRASBounds(b)
    center = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
    direction, up = view_up_on_screen(camera)
    ctx.expect(direction[2] > 0.98, f"the camera looks from direction {fmt(direction)}, expected from superior (0, 0, 1)")
    ctx.expect(up[1] > 0.98, f"up in the picture is {fmt(up)}, expected anterior (0, 1, 0)")
    ctx.expect(close(camera.GetFocalPoint(), center, 2), f"the focal point is {fmt(camera.GetFocalPoint())}, expected the model center {fmt(center)}")


# 234 — Orthographic view with a given scale
def check_234(ctx):
    view = view_node(ctx)
    camera = camera_of(ctx, view) if view is not None else None
    if camera is None:
        return
    ctx.expect(view.GetRenderMode() == slicer.vtkMRMLViewNode.Orthographic, "the 3D view is not in orthographic projection")
    ctx.expect(abs(camera.GetParallelScale() - 60) <= 0.5, f"the parallel scale of the camera is {camera.GetParallelScale():.2f}, expected 60")


# 235 — Cube orientation marker in the 3D view
def check_235(ctx):
    view = view_node(ctx)
    if view is None:
        return
    A = slicer.vtkMRMLAbstractViewNode
    ctx.expect(view.GetOrientationMarkerType() == A.OrientationMarkerTypeCube,
               f"the orientation marker of the 3D view is {view.GetOrientationMarkerTypeAsString(view.GetOrientationMarkerType())}, expected the cube")
    ctx.expect(view.GetOrientationMarkerSize() == A.OrientationMarkerSizeLarge,
               f"the orientation marker size is {view.GetOrientationMarkerSizeAsString(view.GetOrientationMarkerSize())}, expected large")


# 236 — Clip a model with a slice plane
def check_236(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    d = display(ctx, model)
    if d is None:
        return
    ctx.expect(bool(d.GetClipping()), "clipping is not turned on for the model")
    clip = d.GetClipNode()
    if not ctx.expect(clip is not None, "the model has no clip node"):
        return
    red = slice_node("Red")
    states = {clip.GetNthClippingNodeID(i): clip.GetNthClippingNodeState(i) for i in range(clip.GetNumberOfClippingNodes())}
    ctx.expect(states.get(red.GetID(), clip.ClipOff) != clip.ClipOff,
               f"the Red slice is not an active clipping plane (clipping nodes and states: {states})")
    for name in ("Yellow", "Green"):
        ctx.expect(states.get(slice_node(name).GetID(), clip.ClipOff) == clip.ClipOff, f"the {name} slice clips the model too")
    expect_plane(ctx, "Red", (0, 0, 1), (0, 0, 16))


# --- 237-239: crosshair and color legends ------------------------------------------------

# 237 — Crosshair with intersection lines
def check_237(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    crosshair = slicer.util.getNode("Crosshair")
    C = slicer.vtkMRMLCrosshairNode
    ctx.expect(crosshair.GetCrosshairMode() == C.ShowIntersection,
               f"crosshair mode is {crosshair.GetCrosshairMode()}, expected ShowIntersection ({C.ShowIntersection})")
    ctx.expect(crosshair.GetCrosshairThickness() == C.Medium, f"crosshair thickness is {crosshair.GetCrosshairThickness()}, expected medium ({C.Medium})")
    p = (-20, -30, 10)
    ctx.expect(close(crosshair.GetCrosshairRAS(), p, 0.1), f"crosshair is at {fmt(crosshair.GetCrosshairRAS())}, expected {p}")
    for name in SLICES:
        n, o = plane_of(name)
        d = abs(float(n @ (o - np.array(p, float))))
        ctx.expect(d <= 1.0, f"the {name} slice is {d:.1f} mm away from the crosshair position")


# 238 — Color legend with a title
def check_238(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    legend = legend_of(ctx, ct) if ct is not None else None
    if legend is not None:
        ctx.expect(legend.GetTitleText() == "HU", f"the legend title is '{legend.GetTitleText()}', expected 'HU'")
        ctx.expect(legend.GetOrientation() == slicer.vtkMRMLColorLegendDisplayNode.Horizontal, "the legend is not horizontal")
        ctx.expect(legend.GetNumberOfLabels() == 5, f"the legend has {legend.GetNumberOfLabels()} labels, expected 5")


# 239 — Color legend in one view
def check_239(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    legend = legend_of(ctx, head) if head is not None else None
    if legend is not None:
        ids = list(legend.GetViewNodeIDs())
        ctx.expect(ids == ["vtkMRMLSliceNodeRed"], f"the legend is limited to the views {ids}, expected only vtkMRMLSliceNodeRed")


# --- 240-241: screenshots ------------------------------------------------------------------

def image_bytes(ctx, name):
    with open(ctx.path(f"outputs/{name}"), "rb") as f:
        return f.read()


# 240 — A picture of each slice view
def check_240(ctx):
    if loaded_from(ctx, VOL, "benchmark_ct.nrrd") is None:
        return
    names = ["view_red.png", "view_yellow.png", "view_green.png"]
    images = [picture(ctx, name) for name in names]
    if None in images:
        return
    data = [image_bytes(ctx, name) for name in names]
    ctx.expect(len(set(data)) == 3, "the three pictures are not three different views (some files are identical)")


# 241 — A picture of the whole four-up layout
def check_241(ctx):
    if loaded_from(ctx, VOL, "MRHead.nrrd") is None:
        return
    expect_layout(ctx, LAYOUT.SlicerLayoutFourUpView, "SlicerLayoutFourUpView")
    image = picture(ctx, "four_up.png")
    if image is None:
        return
    viewport = slicer.app.layoutManager().viewport()
    ctx.expect(image.width() >= 0.8 * viewport.width and image.height() >= 0.8 * viewport.height,
               f"the picture is {image.width()} x {image.height()} pixels, but the view layout is {viewport.width} x {viewport.height}: "
               f"it does not show all four views")


# --- 242-244: plots ---------------------------------------------------------------------------

# 242 — Line plot from a new table
def check_242(ctx):
    table = ctx.one_node(TABLE, "Growth")
    if table is None:
        return
    ok = expect_column(ctx, table, "Day", [1, 2, 3, 4, 5], 1e-6)
    ok = expect_column(ctx, table, "Size", [2.0, 2.5, 3.1, 4.0, 5.2], 1e-4) and ok
    if not ok:
        return
    series = series_of(ctx, table, "Day", "Size")
    if series is None:
        return
    P = slicer.vtkMRMLPlotSeriesNode
    ctx.expect(series.GetName() == "Growth Series", f"the plot series is named '{series.GetName()}', expected 'Growth Series'")
    ctx.expect(series.GetPlotType() == P.PlotTypeScatter,
               f"the plot type is {series.GetPlotTypeAsString(series.GetPlotType())}, expected scatter (the only type that uses the X column)")
    ctx.expect(series.GetLineStyle() != P.LineStyleNone, "the series has no line")
    chart = chart_with(ctx, series, "Growth Chart")
    if chart is not None:
        ctx.expect(chart.GetTitle() == "Tumor growth", f"the chart title is '{chart.GetTitle()}', expected 'Tumor growth'")


# 243 — Marker plot from a CSV file
def check_243(ctx):
    table = loaded_from(ctx, TABLE, "mviz_profile.csv")
    if table is None:
        return
    ctx.expect(table.GetName() == "Profile", f"the table is named '{table.GetName()}', expected 'Profile'")
    series = series_of(ctx, table, "Position", "Intensity")
    if series is None:
        return
    P = slicer.vtkMRMLPlotSeriesNode
    ctx.expect(series.GetPlotType() == P.PlotTypeScatter, f"the plot type is {series.GetPlotTypeAsString(series.GetPlotType())}, expected scatter")
    ctx.expect(series.GetLineStyle() == P.LineStyleNone, f"the series has a line ({series.GetLineStyleAsString(series.GetLineStyle())})")
    ctx.expect(series.GetMarkerStyle() == P.MarkerStyleCircle,
               f"the marker style is {series.GetMarkerStyleAsString(series.GetMarkerStyle())}, expected circle")
    ctx.expect(close(series.GetColor(), (1, 0, 0), 0.02), f"the series color is {fmt(series.GetColor())}, expected red (1, 0, 0)")
    for name, expected in zip(("Position", "Intensity"), PROFILE):
        expect_column(ctx, table, name, expected, 1e-6)
    chart = chart_with(ctx, series, "Profile Chart")
    if chart is not None:
        ctx.expect(chart.GetXAxisTitle() == "Position (mm)", f"the X axis title is '{chart.GetXAxisTitle()}', expected 'Position (mm)'")
        ctx.expect(chart.GetYAxisTitle() == "Intensity", f"the Y axis title is '{chart.GetYAxisTitle()}', expected 'Intensity'")


# 244 — Histogram as a bar plot
def check_244(ctx):
    if loaded_from(ctx, VOL, "benchmark_ct.nrrd") is None:
        return
    table = ctx.one_node(TABLE, "CT Histogram")
    if table is None:
        return
    voxels = read_volume(ctx.path("benchmark_ct.nrrd"))[0]
    counts, edges = np.histogram(voxels, bins=40, range=(float(voxels.min()), float(voxels.max())))
    width = edges[1] - edges[0]
    found = column(table, "Count")
    centers = column(table, "Intensity")
    if not ctx.expect(found is not None and centers is not None,
                      f"table 'CT Histogram' needs the columns 'Intensity' and 'Count', it has {column_names(table)}"):
        return
    if not ctx.expect(len(found) == 40, f"the table has {len(found)} rows, expected 40 bins"):
        return
    wrong = float(np.abs(np.array(found) - counts).sum())
    ctx.expect(wrong <= 0.01 * voxels.size,
               f"the counts differ from a 40-bin histogram between {voxels.min()} and {voxels.max()} by {wrong:.0f} voxels in total "
               f"(sum of counts {sum(found):.0f}, voxels {voxels.size})")
    expected_centers = (edges[:-1] + edges[1:]) / 2
    off = float(np.abs(np.array(centers) - expected_centers).max())
    ctx.expect(off <= 0.05 * width, f"the Intensity column is up to {off:.1f} away from the bin centers "
                                    f"({expected_centers[0]:.1f}, {expected_centers[1]:.1f}, ... {expected_centers[-1]:.1f})")
    series = series_of(ctx, table, None, "Count")
    if series is None:
        return
    P = slicer.vtkMRMLPlotSeriesNode
    ctx.expect(series.GetPlotType() in (P.PlotTypeBar, P.PlotTypeScatterBar),
               f"the plot type is {series.GetPlotTypeAsString(series.GetPlotType())}, expected a bar plot")
    chart_with(ctx, series)


# --- 245-246: subject hierarchy folders --------------------------------------------------------

# 245 — Hide a folder
def check_245(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    pts = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    folder = folder_named(ctx, "Hidden Group")
    if None in (model, pts, folder):
        return
    for node in (model, pts):
        if in_folder(ctx, node, folder) and display(ctx, node) is not None:
            ctx.expect(not slicer.vtkMRMLFolderDisplayNode.GetHierarchyVisibility(node),
                       f"the folder does not hide '{node.GetName()}' (the folder itself is not hidden)")


# 246 — One color for a folder
def check_246(ctx):
    a = loaded_from(ctx, MODEL, "sphere_model.stl")
    b = loaded_from(ctx, MODEL, "sphere_model_moved.stl")
    folder = folder_named(ctx, "Spheres")
    if None in (a, b, folder):
        return
    for node in (a, b):
        in_folder(ctx, node, folder)
    d = slicer.mrmlScene.GetSubjectHierarchyNode().GetItemDataNode(folder)
    if not ctx.expect(d is not None and d.IsA("vtkMRMLFolderDisplayNode"), "the folder has no display properties of its own"):
        return
    ctx.expect(bool(d.GetApplyDisplayPropertiesOnBranch()), "the display properties of the folder are not applied to its content")
    ctx.expect(close(d.GetColor(), (0, 1, 0), 0.02), f"the folder color is {fmt(d.GetColor())}, expected green (0, 1, 0)")
    ctx.expect(abs(d.GetOpacity() - 0.5) <= 0.01, f"the folder opacity is {d.GetOpacity()}, expected 0.5")
    ctx.expect(bool(d.GetVisibility()), "the folder is hidden")


CHECKS = {str(i): globals()[f"check_{i}"] for i in range(197, 247)}
