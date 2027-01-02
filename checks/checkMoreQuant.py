import json
import os
import re
import runpy
from pathlib import Path

import numpy as np
import slicer
import vtk

# Checks for tasks 347-396: quantification (Segment Statistics, markups measurements, intensity sampling,
# model measurements, volume geometry). Expected values are computed from the fixture files or from the shapes
# that the fixtures were generated with; a few values that depend on Slicer's own estimators (surface area,
# roundness, oriented bounding box, curvature) are constants measured in Slicer 5.13, with tolerances.

_h = runpy.run_path(str(Path(__file__).with_name("checkExtended.py")))
close, fmt, matrix_array, read_volume, mask_set = (_h[k] for k in ("close", "fmt", "matrix_array", "read_volume", "mask_set"))
segment_set, segments_of, segment_named, output_file, numbers_in = (
    _h[k] for k in ("segment_set", "segments_of", "segment_named", "output_file", "numbers_in"))
loaded_from = _h["loaded_from"]

VOL = "vtkMRMLScalarVolumeNode"
SEG = "vtkMRMLSegmentationNode"
MODEL = "vtkMRMLModelNode"
POINTS = "vtkMRMLMarkupsFiducialNode"
LINE = "vtkMRMLMarkupsLineNode"
TABLE = "vtkMRMLTableNode"

CT_M = np.array([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)   # benchmark_ct.nrrd, 48 x 48 x 32
FIXED_M = np.array([[-1, 0, 0, 32], [0, -1, 0, 32], [0, 0, 1, -24], [0, 0, 0, 1]], float)   # reg_fixed.nrrd, 64 x 64 x 48
BLOBS = {"Blob A": ((10, 6, 4), (7, 7, 7)), "Blob B": ((-9, -5, -3), (6, 9, 5)), "Blob C": ((-6, 10, 8), (4, 4, 4))}
ROD_AXIS = np.array([np.cos(np.radians(30)), np.sin(np.radians(30)), 0.0])   # mquant_rod.seg.nrrd, see t200/gen_quant.py
LANDMARKS = {"L1": (10, 6, 4), "L2": (-9, -5, -3), "L3": (-6, 10, 8), "L4": (1, 0, 15), "L5": (20, -8, -5), "L6": (-18, 4, -9)}   # landmarks_fixed.mrk.json, RAS

# measured in Slicer 5.13 (see t200/validate_quant.py, "cal")
BLOB_SURFACE = {"Blob A": (570.0, 640.0), "Blob B": (500.0, 565.0), "Blob C": (172.0, 210.0)}   # accepted range, mm2: closed surface 606, 533, 184; labelmap 603, 535, 193; ellipsoid 616, 549, 201
BLOB_A_ROUNDNESS = (1.012, 0.025)   # value, tolerance (Blob B has 0.966)
ROD_OBB = ((32.6, 11.3, 11.0), 2.0)
BLOB_FERET = ((18.0, 14.0, 8.0), 1.5)   # Blob B, Blob A, Blob C
VOLUME_RATIO = (5.45, 6.15)   # Blob A / Blob C: 5.52 from the voxels, 6.09 from the closed surfaces
ARC_CURVATURE = (0.038, 0.005)   # 1 / 25 mm; the curve measurement gives 0.0361


# --- helpers -----------------------------------------------------------------

def fixed_grid():
    k, j, i = np.meshgrid(np.arange(48), np.arange(64), np.arange(64), indexing="ij")
    return 32 - i, 32 - j, k - 24   # R, A, S


def blob_mask(name):
    c, r = BLOBS[name]
    R, A, S = fixed_grid()
    return ((R - c[0]) / r[0]) ** 2 + ((A - c[1]) / r[1]) ** 2 + ((S - c[2]) / r[2]) ** 2 <= 1


def rod_mask():
    R, A, S = fixed_grid()
    dr, da, ds = R - 2, A + 3, S - 1
    u, v = dr * ROD_AXIS[0] + da * ROD_AXIS[1], -dr * ROD_AXIS[1] + da * ROD_AXIS[0]
    return (u / 16.0) ** 2 + (v / 5.0) ** 2 + (ds / 5.0) ** 2 <= 1


def mask_points(mask):
    R, A, S = fixed_grid()
    return np.stack([R[mask], A[mask], S[mask]], 1).astype(float)


def ct_ball(c, r):
    k, j, i = np.meshgrid(np.arange(32), np.arange(48), np.arange(48), indexing="ij")
    return (k - c[0]) ** 2 + (j - c[1]) ** 2 + (i - c[2]) ** 2 <= r * r


def overlap_masks():
    return ct_ball((16, 24, 20), 8), ct_ball((16, 24, 27), 8)   # segments A and B of overlap.seg.nrrd


def ct_array(ctx):
    return read_volume(ctx.path("benchmark_ct.nrrd"))[0]


def fixed_array(ctx):
    return read_volume(ctx.path("reg_fixed.nrrd"))[0]


def head_array(ctx):
    return read_volume(ctx.path("MRHead.nrrd"))[0]


def blob_values(ctx, name):
    return fixed_array(ctx)[blob_mask(name)].astype(float)


def blob_inputs(ctx, image=True):
    if image:
        loaded_from(ctx, VOL, "reg_fixed.nrrd")
    return loaded_from(ctx, SEG, "blob_structures.seg.nrrd")


def text_of(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def has_number(ctx, name, expected, tol, what):
    path = output_file(ctx, name)
    if not path:
        return False
    found = numbers_in(path)
    return ctx.expect(any(abs(n - expected) <= tol for n in found), f"outputs/{name} has {found[:8]}, expected {what} {expected:.5g}")


def numbers_in_order(found, expected, tol):
    i = 0
    for n in found:
        if i < len(expected) and abs(n - expected[i]) <= tol:
            i += 1
    return i == len(expected)


def in_order(ctx, name, expected, tol, what):
    path = output_file(ctx, name)
    if not path:
        return False
    found = numbers_in(path)
    return ctx.expect(numbers_in_order(found, expected, tol),
                      f"outputs/{name} has {found[:12]}, expected {what} {[round(float(e), 4) for e in expected]} in this order")


def rounded_tokens(path, decimals):
    # numbers of a file that are written with at most `decimals` decimals
    tokens = re.findall(r"-?\d+(?:\.\d+)?", text_of(path))
    return [float(t) for t in tokens if len(t.partition(".")[2]) <= decimals]


def points_of(node):
    return [np.array(node.GetNthControlPointPosition(i)) for i in range(node.GetNumberOfControlPoints())]


def expect_points(ctx, node, expected, label, tol=0.01, any_order=False):
    P = points_of(node)
    ok = len(P) == len(expected) and all(close(p, e, tol) for p, e in zip(P, expected))
    if not ok and any_order and len(P) == len(expected):
        ok = all(close(p, e, tol) for p, e in zip(P[::-1], expected))
    return ctx.expect(ok, f"points of '{label}' are {[fmt(p) for p in P]}, expected {[tuple(e) for e in expected]}")


def column_names(table):
    return [table.GetColumnName(c) for c in range(table.GetNumberOfColumns())]


def rows_of(table):
    # cell texts; numeric columns are read from the array, because GetCellText keeps only 6 significant digits
    columns = [table.GetTable().GetColumn(c) for c in range(table.GetNumberOfColumns())]
    return [[repr(col.GetTuple1(r)) if isinstance(col, vtk.vtkDataArray) and col.GetNumberOfComponents() == 1 else table.GetCellText(r, c)
             for c, col in enumerate(columns)] for r in range(table.GetNumberOfRows())]


def as_float(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def table_with(ctx, name, columns, rows):
    # the table node `name`, if it has exactly these column names and this number of rows
    table = ctx.one_node(TABLE, name)
    if table is None:
        return None
    ok = ctx.expect(column_names(table) == list(columns), f"table '{name}' has columns {column_names(table)}, expected {list(columns)}")
    ok = ctx.expect(table.GetNumberOfRows() == rows, f"table '{name}' has {table.GetNumberOfRows()} rows, expected {rows}") and ok
    return table if ok else None


def read_model(ctx, name):
    # polydata of a model file in RAS, read in a throwaway scene
    scene = slicer.vtkMRMLScene()
    node = scene.AddNewNodeByClass(MODEL)
    storage = scene.AddNewNodeByClass("vtkMRMLModelStorageNode")
    storage.SetFileName(ctx.path(name))
    storage.ReadData(node)
    poly = vtk.vtkPolyData()
    poly.DeepCopy(node.GetPolyData())
    return poly


def mass(poly):
    triangles = vtk.vtkTriangleFilter()
    triangles.SetInputData(poly)
    m = vtk.vtkMassProperties()
    m.SetInputConnection(triangles.GetOutputPort())
    m.Update()
    return m.GetSurfaceArea(), m.GetVolume()


def bounds_center(poly):
    b = poly.GetBounds()
    return np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]), np.array([b[1] - b[0], b[3] - b[2], b[5] - b[4]])


def load_json(ctx, name):
    path = output_file(ctx, name)
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except ValueError as e:
        ctx.expect(False, f"outputs/{name} is not valid JSON ({e})")
        return None


def json_number(ctx, data, key, expected, tol, label):
    value = data.get(key) if isinstance(data, dict) else None
    ok = isinstance(value, (int, float)) and not isinstance(value, bool) and abs(value - expected) <= tol
    return ctx.expect(ok, f"{label}: \"{key}\" is {value!r}, expected {expected:.5g}")


def line_named(ctx, name, a, b):
    line = ctx.one_node(LINE, name)
    if line is not None:
        expect_points(ctx, line, [a, b], name, any_order=True)
    return line


# --- Segment Statistics --------------------------------------------------------

# 347 — Surface area of every segment
def check_347(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "blob_surface.csv")
    if not path:
        return
    lines = text_of(path).splitlines()
    for name, (low, high) in BLOB_SURFACE.items():
        rows = [l for l in lines if name in l]
        if ctx.expect(len(rows) == 1, f"outputs/blob_surface.csv has {len(rows)} lines for '{name}', expected 1"):
            numbers = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", rows[0].replace(name, ""))]
            ctx.expect(any(low <= n <= high for n in numbers), f"line of '{name}' has {numbers[:6]}, expected a surface area between {low:.0f} and {high:.0f} mm2")


# 348 — Volumes in cm3 in a two-column table
def check_348(ctx):
    blob_inputs(ctx, image=False)
    table = table_with(ctx, "Blob Volumes", ("Segment", "Volume cm3"), 3)
    if table is None:
        return
    rows = {r[0]: as_float(r[1]) for r in rows_of(table)}
    for name in BLOBS:
        expected = blob_mask(name).sum() / 1000.0
        ctx.expect(rows.get(name) is not None and abs(rows[name] - expected) <= 0.06 * expected,
                   f"'Blob Volumes' has {rows.get(name)} for '{name}', expected about {expected:.3f} cm3")


def moments(mask):
    return np.sort(np.linalg.eigvalsh(np.cov(mask_points(mask).T)))


# 349 — Elongation and flatness
def check_349(ctx):
    blob_inputs(ctx, image=False)
    w = moments(blob_mask("Blob B"))
    in_order(ctx, "blob_b_shape.txt", (np.sqrt(w[2] / w[1]), np.sqrt(w[1] / w[0])), 0.03, "the elongation and the flatness")


# 350 — Roundness
def check_350(ctx):
    blob_inputs(ctx, image=False)
    has_number(ctx, "blob_a_roundness.txt", BLOB_A_ROUNDNESS[0], BLOB_A_ROUNDNESS[1], "the roundness, about")


# 351 — Direction of the longest axis
def check_351(ctx):
    loaded_from(ctx, SEG, "mquant_rod.seg.nrrd")
    path = output_file(ctx, "rod_axis.txt")
    if path:
        found = numbers_in(path)
        triples = [np.array(found[i:i + 3]) for i in range(len(found) - 2)]
        ok = any(abs(np.linalg.norm(t) - 1) <= 0.02 and abs(float(t @ ROD_AXIS)) >= 0.995 for t in triples)
        ctx.expect(ok, f"outputs/rod_axis.txt has {found[:9]}, expected the unit vector {fmt(ROD_AXIS)} or its opposite")


# 352 — Oriented bounding box
def check_352(ctx):
    loaded_from(ctx, SEG, "mquant_rod.seg.nrrd")
    path = output_file(ctx, "rod_obb.txt")
    if path:
        found = numbers_in(path)
        expected, tol = ROD_OBB
        ok = any(all(abs(found[i + n] - expected[n]) <= tol for n in range(3)) for i in range(len(found) - 2))
        ctx.expect(ok, f"outputs/rod_obb.txt has {found[:9]}, expected about {expected} mm, longest side first")


# 353 — Segments sorted by their largest diameter
def check_353(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "diameter_order.txt")
    if path:
        text = text_of(path)
        at = [text.find(name) for name in ("Blob B", "Blob A", "Blob C")]
        ctx.expect(min(at) >= 0 and at == sorted(at), "outputs/diameter_order.txt does not list Blob B, Blob A, Blob C in this order")
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, BLOB_FERET[0], BLOB_FERET[1]), f"outputs/diameter_order.txt has {found[:9]}, expected the diameters {BLOB_FERET[0]} in this order")


# 354 — Percentiles inside a segment
def check_354(ctx):
    blob_inputs(ctx)
    path = output_file(ctx, "blob_a_percentiles.txt")
    if path:
        v = blob_values(ctx, "Blob A")
        p5, p95 = np.percentile(v, 5), np.percentile(v, 95)
        found = [n for n in numbers_in(path) if n > 100]   # not the 5 and 95 of a label
        ctx.expect(numbers_in_order(found, (p5, p95), 3.0), f"outputs/blob_a_percentiles.txt has {found[:8]}, expected {p5:.0f} and then {p95:.0f}")


# 355 — Volume after growing a segment
def check_355(ctx):
    seg = blob_inputs(ctx, image=False)
    if seg is None:
        return
    segment = segment_named(ctx, seg, "Blob C")
    if segment is None:
        return
    found = segment_set(segment)
    R, A, S = fixed_grid()
    expected = mask_set(((R + 6) ** 2 + (A - 10) ** 2 + (S - 8) ** 2 <= 36), FIXED_M)   # radius 4 + 2 mm
    d = 2 * len(found & expected) / max(len(found) + len(expected), 1)
    ctx.expect(d >= 0.85, f"'Blob C' has {len(found)} voxels, Dice {d:.3f} with a ball of radius 6 mm ({len(expected)} voxels); it was {int(blob_mask('Blob C').sum())} voxels before growing")
    has_number(ctx, "blob_c_grown.txt", float(len(found)), 0.06 * len(found) + 1, "the volume of the grown segment, about")


def world_centroid(seg, segment):
    P = np.array(sorted(segment_set(segment)), float)
    if len(P) == 0:
        return None
    c = P.mean(0)
    parent = seg.GetParentTransformNode()
    if parent is not None:
        m = vtk.vtkMatrix4x4()
        if not parent.GetMatrixTransformToWorld(m):
            return None
        c = (matrix_array(m) @ [*c, 1])[:3]
    return c


# 356 — Centroid of a segment under a transform
def check_356(ctx):
    seg = blob_inputs(ctx, image=False)
    transform = ctx.one_node("vtkMRMLLinearTransformNode", "Shift")
    if transform is not None:
        m = vtk.vtkMatrix4x4()
        transform.GetMatrixTransformToParent(m)
        M = matrix_array(m)
        ctx.expect(np.allclose(M[:3, :3], np.eye(3), atol=1e-4) and close(M[:3, 3], (15, -10, 5), 0.01),
                   f"'Shift' translates by {fmt(M[:3, 3])}, expected (15, -10, 5) without rotation")
    if seg is not None:
        segment = segment_named(ctx, seg, "Blob A")
        if segment is not None:
            c = world_centroid(seg, segment)
            ctx.expect(c is not None and close(c, (25, -4, 9), 0.3),
                       f"the center of 'Blob A' in world coordinates is {fmt(c) if c is not None else None}, expected (25, -4, 9): is the segmentation under 'Shift'?")
    in_order(ctx, "blob_a_world_center.txt", (25, -4, 9), 0.3, "the centroid")


# 357 — Statistics as a tab-separated file with chosen columns
def check_357(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    loaded_from(ctx, SEG, "labelmap.nrrd")
    path = output_file(ctx, "label_stats.tsv")
    if not path:
        return
    lines = [l.rstrip("\r\n").split("\t") for l in text_of(path).splitlines() if l.strip()]
    if not ctx.expect(len(lines) == 3, f"outputs/label_stats.tsv has {len(lines)} lines, expected a header and 2 rows"):
        return
    ctx.expect([c.strip().strip('"') for c in lines[0]] == ["Segment", "Voxels", "Mean"], f"header is {lines[0]}, expected Segment, Voxels, Mean separated by tabs")
    ct, labels = ct_array(ctx), read_volume(ctx.path("labelmap.nrrd"))[0]
    rows = {l[0].strip().strip('"'): [as_float(c) for c in l[1:]] for l in lines[1:]}
    for value, name in ((1, "Segment_1"), (2, "Segment_2")):
        expected = [float((labels == value).sum()), float(ct[labels == value].mean())]
        got = rows.get(name)
        ok = got is not None and len(got) == 2 and None not in got and abs(got[0] - expected[0]) <= 0.5 and abs(got[1] - expected[1]) <= 0.5
        ctx.expect(ok, f"row of '{name}' is {got}, expected {expected}")


# 358 — Volume ratio of two segments
def check_358(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "volume_ratio.txt")
    if path:
        found = rounded_tokens(path, 2)
        ctx.expect(any(VOLUME_RATIO[0] <= n <= VOLUME_RATIO[1] for n in found),
                   f"outputs/volume_ratio.txt has {numbers_in(path)[:6]}, expected the ratio (about 5.52) with at most two decimals")


# 359 — Segment with the highest mean intensity
def check_359(ctx):
    blob_inputs(ctx)
    path = output_file(ctx, "brightest_segment.txt")
    if path:
        text = text_of(path)
        ctx.expect("Blob C" in text and "Blob A" not in text and "Blob B" not in text, f"outputs/brightest_segment.txt says '{text.strip()[:80]}', expected only 'Blob C'")
        expected = blob_values(ctx, "Blob C").mean()
        found = numbers_in(path)
        ctx.expect(any(abs(n - expected) <= 0.5 for n in found), f"outputs/brightest_segment.txt has {found[:6]}, expected the mean {expected:.1f}")


# 360 — Statistics as JSON
def check_360(ctx):
    blob_inputs(ctx)
    data = load_json(ctx, "blob_stats.json")
    if data is None:
        return
    if not ctx.expect(isinstance(data, dict) and sorted(data) == sorted(BLOBS), f"outputs/blob_stats.json has keys {sorted(data) if isinstance(data, dict) else type(data).__name__}, expected {sorted(BLOBS)}"):
        return
    for name in BLOBS:
        v = blob_values(ctx, name)
        json_number(ctx, data[name], "volume_mm3", float(len(v)), 0.06 * len(v), name)
        json_number(ctx, data[name], "mean", float(v.mean()), 0.5, name)


# 361 — Mean intensity where one segment does not overlap the other
def check_361(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = loaded_from(ctx, SEG, "overlap.seg.nrrd")
    A, B = overlap_masks()
    if seg is not None:
        for name, mask in (("A", A), ("B", B)):
            segment = segment_named(ctx, seg, name)
            if segment is not None:
                ctx.expect(segment_set(segment) == mask_set(mask, CT_M), f"segment '{name}' was changed")
    has_number(ctx, "a_only_mean.txt", float(ct_array(ctx)[A & ~B].mean()), 0.5, "the mean in A outside B,")


# 362 — Jaccard index
def check_362(ctx):
    loaded_from(ctx, SEG, "overlap.seg.nrrd")
    A, B = overlap_masks()
    has_number(ctx, "jaccard.txt", (A & B).sum() / (A | B).sum(), 0.005, "the Jaccard index")


# 363 — Hausdorff distance
def check_363(ctx):
    from scipy.spatial import cKDTree
    loaded_from(ctx, SEG, "overlap.seg.nrrd")
    A, B = (np.argwhere(m).astype(float) for m in overlap_masks())
    expected = max(cKDTree(B).query(A)[0].max(), cKDTree(A).query(B)[0].max())
    has_number(ctx, "hausdorff.txt", float(expected), 0.75, "the Hausdorff distance, about")


# 364 — Labelmap volume and closed surface volume
def check_364(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "blob_a_volumes.txt")
    if not path:
        return
    text = text_of(path)
    voxels = float(blob_mask("Blob A").sum())
    lab = re.search(r"labelmap\s*[:=]\s*(-?\d+(?:\.\d+)?)", text, re.I)
    surf = re.search(r"surface\s*[:=]\s*(-?\d+(?:\.\d+)?)", text, re.I)
    if not ctx.expect(lab is not None and surf is not None, f"outputs/blob_a_volumes.txt is '{text.strip()[:100]}', expected the lines 'labelmap: <number>' and 'surface: <number>'"):
        return
    lab, surf = float(lab.group(1)), float(surf.group(1))
    ctx.expect(abs(lab - voxels) <= 0.5, f"labelmap volume is {lab}, expected {voxels:.0f} mm3")
    ctx.expect(abs(surf - voxels) <= 0.06 * voxels and abs(surf - voxels) > 0.5,
               f"surface volume is {surf}, expected the volume of the closed surface: near {voxels:.0f} mm3 but not the same number")


# 365 — Sizes of the islands in a table
def check_365(ctx):
    seg = loaded_from(ctx, SEG, "islands_sizes.seg.nrrd")
    if seg is not None:
        segs = segments_of(seg)
        ctx.expect(len(segs) == 1 and segs[0].GetName() == "TumorMask" and len(segment_set(segs[0])) == 187,
                   f"the loaded segmentation was changed: segments {[(s.GetName(), len(segment_set(s))) for s in segs]}, expected only TumorMask with 187 voxels")
    table = ctx.one_node(TABLE, "Island Sizes")
    if table is None:
        return
    if ctx.expect(column_names(table) == ["Voxels"], f"table 'Island Sizes' has columns {column_names(table)}, expected ['Voxels']"):
        values = [as_float(r[0]) for r in rows_of(table)]
        ctx.expect(values == [125, 40, 12, 6, 3, 1], f"'Island Sizes' holds {values}, expected [125, 40, 12, 6, 3, 1]")


# 366 — Dice coefficient of segments in two segmentations
def check_366(ctx):
    loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    loaded_from(ctx, SEG, "mquant_rod.seg.nrrd")
    a, b = blob_mask("Blob A"), rod_mask()
    has_number(ctx, "rod_blob_dice.txt", 2 * (a & b).sum() / (a.sum() + b.sum()), 0.004, "the Dice coefficient")


# --- markups ---------------------------------------------------------------------

# 367 — Line between two named landmarks
def check_367(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    a, b = np.array(LANDMARKS["L2"], float), np.array(LANDMARKS["L5"], float)
    line_named(ctx, "L2-L5", a, b)
    path = output_file(ctx, "l2_l5_length.txt")
    if path:
        expected = float(np.linalg.norm(a - b))
        ctx.expect(any(abs(n - expected) <= 0.051 for n in rounded_tokens(path, 1)),
                   f"outputs/l2_l5_length.txt has {numbers_in(path)[:6]}, expected {expected:.1f} (one decimal)")


# 368 — Angle between two lines
def check_368(ctx):
    line_named(ctx, "Line A", (0, 0, 0), (40, 0, 0))
    line_named(ctx, "Line B", (5, 5, 0), (25, 25, 10))
    has_number(ctx, "line_angle.txt", float(np.degrees(np.arccos(2 / 3))), 0.1, "the angle in degrees,")


def plane_named(ctx, name, origin, normal):
    plane = ctx.one_node("vtkMRMLMarkupsPlaneNode", name)
    if plane is not None:
        ctx.expect(close(plane.GetOrigin(), origin, 0.01), f"origin of '{name}' is {fmt(plane.GetOrigin())}, expected {origin}")
        n = np.array(normal, float) / np.linalg.norm(normal)
        ctx.expect(abs(float(np.array(plane.GetNormal()) @ n)) >= 0.9999, f"normal of '{name}' is {fmt(plane.GetNormal())}, expected along {normal}")


# 369 — Angle between two planes
def check_369(ctx):
    plane_named(ctx, "Plane A", (0, 0, 0), (0, 0, 1))
    plane_named(ctx, "Plane B", (0, 0, 0), (0, 1, 1))
    has_number(ctx, "plane_angle.txt", 45.0, 0.2, "the angle in degrees,")


ARC = [(25, 0, 0), (21.65, 12.5, 0), (12.5, 21.65, 0), (0, 25, 0), (-12.5, 21.65, 0), (-21.65, 12.5, 0), (-25, 0, 0)]


# 370 — Length and mean curvature of a curve
def check_370(ctx):
    curve = ctx.one_node("vtkMRMLMarkupsCurveNode", "Arc")
    if curve is not None:
        expect_points(ctx, curve, ARC, "Arc")
    path = output_file(ctx, "arc_measure.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(any(abs(n - 78.54) <= 1.2 for n in found), f"outputs/arc_measure.txt has {found[:6]}, expected the length, about 78.5 mm")
        ctx.expect(any(abs(n - ARC_CURVATURE[0]) <= ARC_CURVATURE[1] for n in found), f"outputs/arc_measure.txt has {found[:6]}, expected the mean curvature, about 0.04 per mm (0.033 to 0.043)")


# 371 — Perimeter and area of a triangle
def check_371(ctx):
    curve = ctx.one_node("vtkMRMLMarkupsClosedCurveNode", "Triangle")
    if curve is not None:
        expect_points(ctx, curve, [(0, 0, 0), (30, 0, 0), (30, 0, 40)], "Triangle")
    path = output_file(ctx, "triangle.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, (120.0, 600.0), 6.0) and any(abs(n - 120) <= 0.5 for n in found),
                   f"outputs/triangle.txt has {found[:6]}, expected the perimeter 120 mm and then the area 600 mm2")


# 372 — Distance from a point to a line
def check_372(ctx):
    line_named(ctx, "Axis", (-20, 0, 0), (20, 0, 0))
    target = ctx.one_node(POINTS, "Target")
    if target is not None:
        expect_points(ctx, target, [(5, 12, -9)], "Target")
    has_number(ctx, "point_line_distance.txt", 15.0, 0.05, "the distance")


# 373 — Distances between all pairs of landmarks
def check_373(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    table = table_with(ctx, "Landmark Distances", ("From", "To", "Distance"), 15)
    if table is None:
        return
    pairs = {}
    for a, b, d in rows_of(table):
        pairs[frozenset((a.strip(), b.strip()))] = as_float(d)
    wrong = []
    names = sorted(LANDMARKS)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            expected = float(np.linalg.norm(np.subtract(LANDMARKS[a], LANDMARKS[b])))
            d = pairs.get(frozenset((a, b)))
            if d is None or abs(d - expected) > 0.05:
                wrong.append(f"{a}-{b}: {d}, expected {expected:.2f}")
    ctx.expect(not wrong, f"'Landmark Distances': {'; '.join(wrong[:4])}" + (f" and {len(wrong) - 4} more" if len(wrong) > 4 else ""))


# 374 — Nearest landmark
def check_374(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    path = output_file(ctx, "nearest_landmark.txt")
    if path:
        text = text_of(path)
        named = set(re.findall(r"L[1-6]", text))
        ctx.expect(named == {"L1"}, f"outputs/nearest_landmark.txt names {sorted(named)}, expected only L1")
        found = numbers_in(path)
        ctx.expect(any(abs(n - 12 ** 0.5) <= 0.02 for n in found), f"outputs/nearest_landmark.txt has {found[:6]}, expected the distance 3.46")


def roi_named(ctx, name, center, size, tol=0.05):
    roi = ctx.one_node("vtkMRMLMarkupsROINode", name)
    if roi is not None:
        ctx.expect(close(roi.GetCenter(), center, tol) and close(roi.GetSize(), size, tol),
                   f"ROI '{name}' has center {fmt(roi.GetCenter())} and size {fmt(roi.GetSize())}, expected center {tuple(center)} and size {tuple(size)}")
    return roi


# 375 — Bounding box of landmarks as an ROI
def check_375(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    P = np.array(list(LANDMARKS.values()), float)
    roi_named(ctx, "Landmark Box", (P.min(0) + P.max(0)) / 2, P.max(0) - P.min(0))


# 376 — Volume of an ROI
def check_376(ctx):
    roi_named(ctx, "Box", (5, -5, 10), (30, 20, 12.5), 0.01)
    has_number(ctx, "box_volume.txt", 7.5, 0.005, "the volume in cm3,")


# 377 — Maximum and standard deviation inside an ROI
def check_377(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    roi_named(ctx, "Blob ROI", (9.5, 5.5, 3.5), (10, 10, 10), 0.01)
    R, A, S = fixed_grid()
    v = fixed_array(ctx)[(np.abs(R - 9.5) < 5) & (np.abs(A - 5.5) < 5) & (np.abs(S - 3.5) < 5)].astype(float)
    in_order(ctx, "roi_stats.txt", (v.max(), v.std()), 0.01 * v.std() + 0.5, "the maximum and the standard deviation")


# 378 — Point at half of the length of a curve
def check_378(ctx):
    curve = ctx.one_node("vtkMRMLMarkupsCurveNode", "Path")
    if curve is not None:
        expect_points(ctx, curve, [(0, 0, 0), (40, 0, 0), (40, 30, 0)], "Path")
    mid = ctx.one_node(POINTS, "Midpoint")
    if mid is not None:
        expect_points(ctx, mid, [(35, 0, 0)], "Midpoint", tol=0.2)


# --- intensity sampling ------------------------------------------------------------

def fixed_value(a, ras):
    return float(a[int(ras[2]) + 24, 32 - int(ras[1]), 32 - int(ras[0])])


# 379 — Intensities at landmarks in a table
def check_379(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    table = table_with(ctx, "Landmark Intensities", ("Label", "Intensity"), 6)
    if table is None:
        return
    a = fixed_array(ctx)
    rows = {r[0].strip(): as_float(r[1]) for r in rows_of(table)}
    for name, ras in LANDMARKS.items():
        expected = fixed_value(a, ras)
        ctx.expect(rows.get(name) is not None and abs(rows[name] - expected) <= 1.0, f"'Landmark Intensities' has {rows.get(name)} for {name}, expected {expected:.0f}")


# 380 — Intensity profile along a line in a table
def check_380(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    line = ctx.one_node(LINE, "Profile")
    if line is not None:
        expect_points(ctx, line, [(-30, 6, 4), (30, 6, 4)], "Profile")
    table = ctx.one_node(TABLE, "Line Profile")
    if table is None:
        return
    columns = column_names(table)   # the Line Profile module adds a third column, which is fine
    if not ctx.expect("Distance" in columns and "Intensity" in columns, f"table 'Line Profile' has columns {columns}, expected Distance and Intensity"):
        return
    if not ctx.expect(table.GetNumberOfRows() == 61, f"table 'Line Profile' has {table.GetNumberOfRows()} rows, expected 61"):
        return
    a = fixed_array(ctx)
    rows = [(as_float(r[columns.index("Distance")]), as_float(r[columns.index("Intensity")])) for r in rows_of(table)]
    wrong = []
    for n, (d, v) in enumerate(rows):
        expected = fixed_value(a, (-30 + n, 6, 4))
        if d is None or v is None or abs(d - n) > 0.02 or abs(v - expected) > 0.02 * expected + 2:
            wrong.append(f"row {n}: ({d}, {v}), expected ({n}, {expected:.0f})")
    ctx.expect(not wrong, f"'Line Profile': {'; '.join(wrong[:3])}" + (f" and {len(wrong) - 3} more" if len(wrong) > 3 else ""))


# 381 — Histogram in a table
def check_381(ctx):
    loaded_from(ctx, VOL, "MRHead.nrrd")
    table = table_with(ctx, "Head Histogram", ("Bin Start", "Count"), 10)
    if table is None:
        return
    counts = np.histogram(head_array(ctx), bins=10, range=(0, 300))[0]
    rows = [(as_float(s), as_float(c)) for s, c in rows_of(table)]
    ctx.expect([r[0] for r in rows] == [30.0 * n for n in range(10)], f"'Bin Start' holds {[r[0] for r in rows]}, expected 0, 30, ... 270")
    ctx.expect([r[1] for r in rows] == [float(c) for c in counts], f"'Count' holds {[r[1] for r in rows]}, expected {counts.tolist()}")


# 382 — Percentile of an image
def check_382(ctx):
    loaded_from(ctx, VOL, "MRHead.nrrd")
    has_number(ctx, "head_p99.txt", float(np.percentile(head_array(ctx), 99)), 1.0, "the 99th percentile")


# 383 — Voxels in an intensity range and their volume
def check_383(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    path = output_file(ctx, "mid_range.txt")
    if path:
        a = head_array(ctx)
        count = int(((a >= 100) & (a <= 150)).sum())
        found = numbers_in(path)
        ctx.expect(count in found, f"outputs/mid_range.txt has {found[:6]}, expected the voxel count {count}")
        ml = count * 1.3 / 1000.0
        ctx.expect(any(abs(n - ml) <= 0.5 for n in found), f"outputs/mid_range.txt has {found[:6]}, expected the volume {ml:.1f} mL")


# 384 — Position of the brightest voxel
def check_384(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    a = fixed_array(ctx)
    k, j, i = np.argwhere(a == a.max())[0]
    in_order(ctx, "brightest_voxel.txt", (32 - i, 32 - j, k - 24, float(a.max())), 0.01, "the RAS position and the intensity")


# 385 — Center of the metal region
def check_385(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    kji = np.argwhere(ct_array(ctx) > 1000).mean(0)
    in_order(ctx, "metal_center.txt", (-kji[2], -kji[1], kji[0]), 0.1, "the center (R, A, S)")


# 386 — Mean intensity of every slice in a table
def check_386(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    table = table_with(ctx, "Slice Means", ("Slice", "Mean"), 32)
    if table is None:
        return
    means = ct_array(ctx).astype(float).mean(axis=(1, 2))
    rows = [(as_float(s), as_float(m)) for s, m in rows_of(table)]
    wrong = [f"row {n}: {r}, expected ({n}, {means[n]:.2f})" for n, r in enumerate(rows)
             if r[0] is None or r[1] is None or r[0] != n or abs(r[1] - means[n]) > 0.05]
    ctx.expect(not wrong, f"'Slice Means': {'; '.join(wrong[:3])}" + (f" and {len(wrong) - 3} more" if len(wrong) > 3 else ""))


# 387 — Interpolated intensity between voxels
def check_387(ctx):
    loaded_from(ctx, VOL, "mquant_aniso.nrrd")
    has_number(ctx, "interpolated.txt", 46.8, 0.05, "the linearly interpolated intensity")   # i = 6.6, j = 10.5, k = 6.4; value = i + 2 j + 3 k


# --- models -------------------------------------------------------------------------

# 388 — Number of points and triangles of a model
def check_388(ctx):
    loaded_from(ctx, MODEL, "sphere_model.stl")
    path = output_file(ctx, "sphere_counts.txt")
    if path:
        poly = read_model(ctx, "sphere_model.stl")
        in_order(ctx, "sphere_counts.txt", (poly.GetNumberOfPoints(), poly.GetNumberOfCells()), 0.0, "the number of points and of triangles")


# 389 — Bounding box of a model
def check_389(ctx):
    loaded_from(ctx, MODEL, "sphere_model.stl")
    center, size = bounds_center(read_model(ctx, "sphere_model.stl"))
    in_order(ctx, "sphere_bounds.txt", (*size, *center), 0.05, "the size and then the center")


# 390 — Distance between the centers of two models
def check_390(ctx):
    loaded_from(ctx, MODEL, "sphere_model.stl")
    loaded_from(ctx, MODEL, "sphere_model_moved.stl")
    a, b = (bounds_center(read_model(ctx, f))[0] for f in ("sphere_model.stl", "sphere_model_moved.stl"))
    has_number(ctx, "model_distance.txt", float(np.linalg.norm(a - b)), 0.15, "the distance between the centers")


QUERY = (-10.0, -10.0, 30.0)


# 391 — Closest point of a model surface
def check_391(ctx):
    loaded_from(ctx, MODEL, "sphere_model.stl")
    locator = vtk.vtkCellLocator()
    locator.SetDataSet(read_model(ctx, "sphere_model.stl"))
    locator.BuildLocator()
    closest, cell, sub, d2 = [0.0, 0.0, 0.0], vtk.reference(0), vtk.reference(0), vtk.reference(0.0)
    locator.FindClosestPoint(QUERY, closest, cell, sub, d2)
    node = ctx.one_node(POINTS, "Closest")
    if node is not None:
        expect_points(ctx, node, [tuple(round(c, 2) for c in closest)], "Closest", tol=0.15)
    has_number(ctx, "closest_distance.txt", float(d2.get()) ** 0.5, 0.05, "the distance to the surface")


# 392 — Volume of a model after scaling
def check_392(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    expected = 8 * mass(read_model(ctx, "sphere_model.stl"))[1]
    if model is not None and model.GetPolyData() is not None:
        ctx.expect(model.GetParentTransformNode() is None, "the transform of the model is not hardened")
        volume = mass(model.GetPolyData())[1]
        ctx.expect(abs(volume - expected) <= 0.01 * expected, f"the mesh of the model has a volume of {volume:.0f} mm3, expected {expected:.0f} (twice as large in every direction)")
    has_number(ctx, "scaled_volume.txt", expected, 0.01 * expected, "the volume of the scaled model, about")


# 393 — Model measurements in cm units as JSON
def check_393(ctx):
    loaded_from(ctx, MODEL, "sphere_model.stl")
    data = load_json(ctx, "sphere_measure.json")
    if data is None:
        return
    area, volume = mass(read_model(ctx, "sphere_model.stl"))
    if ctx.expect(isinstance(data, dict) and sorted(data) == ["area_cm2", "volume_ml"], f"outputs/sphere_measure.json holds {data!r}, expected the keys area_cm2 and volume_ml"):
        json_number(ctx, data, "area_cm2", area / 100.0, 0.0015, "outputs/sphere_measure.json")
        json_number(ctx, data, "volume_ml", volume / 1000.0, 0.0015, "outputs/sphere_measure.json")


# --- volume geometry -----------------------------------------------------------------

# 394 — Physical size of an image
def check_394(ctx):
    loaded_from(ctx, VOL, "mquant_aniso.nrrd")
    in_order(ctx, "aniso_extent.txt", (20.0, 25.6, 50.0, 25.6), 0.01, "the size along R, A, S in mm and the volume in cm3")


# 395 — Voxel index to RAS and back
def check_395(ctx):
    loaded_from(ctx, VOL, "mquant_aniso.nrrd")
    in_order(ctx, "voxel_lookup.txt", (-15.0, -28.0, 17.5, 21, 5, 10, 61), 0.01, "the RAS position, the voxel index and the intensity")


# 396 — Image facts as JSON
def check_396(ctx):
    loaded_from(ctx, VOL, "MRHead.nrrd")
    data = load_json(ctx, "head_info.json")
    if data is None:
        return
    if not ctx.expect(isinstance(data, dict), "outputs/head_info.json is not a JSON object"):
        return
    a = head_array(ctx)

    def numbers(key, expected, tol):
        v = data.get(key)
        ok = isinstance(v, list) and len(v) == len(expected) and all(isinstance(x, (int, float)) and abs(x - e) <= tol for x, e in zip(v, expected))
        ctx.expect(ok, f"outputs/head_info.json: \"{key}\" is {v!r}, expected {list(expected)}")

    numbers("dimensions", a.shape[::-1], 0)
    numbers("spacing", (1.0, 1.0, 1.3), 0.001)
    json_number(ctx, data, "min", float(a.min()), 0.001, "outputs/head_info.json")
    json_number(ctx, data, "max", float(a.max()), 0.001, "outputs/head_info.json")
    json_number(ctx, data, "mean", float(a.mean()), 0.05, "outputs/head_info.json")


CHECKS = {str(i): globals()[f"check_{i}"] for i in range(347, 397)}
