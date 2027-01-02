import os
import re
import runpy
from pathlib import Path

import numpy as np
import slicer
import vtk

# Checks for tasks 247-296: registration and transforms (landmark, image and surface registration,
# resampling, transform hierarchies, hardening, transform files and matrix arithmetic).
# Inputs are found by the file they were loaded from. Expected values come from the fixture files or
# from the numbers that the fixtures were generated with (the constants below; the mreg_ fixtures are
# made by gen_reg.py).

_h = runpy.run_path(str(Path(__file__).with_name("checkExtended.py")))
_a = runpy.run_path(str(Path(__file__).with_name("checkAdvancedA.py")))
close, fmt, matrix_array, read_volume = (_h[k] for k in ("close", "fmt", "matrix_array", "read_volume"))
segment_set, segment_named, output_file, numbers_in = (_h[k] for k in ("segment_set", "segment_named", "output_file", "numbers_in"))
loaded_from, to_parent_matrix = (_h[k] for k in ("loaded_from", "to_parent_matrix"))
rot_z, shift, points_of, fixture_points, apply, world_matrix = (_a[k] for k in ("rot_z", "shift", "points_of", "fixture_points", "apply", "world_matrix"))
is_rigid, named_transform, aligned_to_fixed, kabsch, same_grid_as_fixed = (_a[k] for k in ("is_rigid", "named_transform", "aligned_to_fixed", "kabsch", "same_grid_as_fixed"))
read_transform, numbers_in_order, image_pair = (_a[k] for k in ("read_transform", "numbers_in_order", "image_pair"))
FIXED_M, FIXED_DIMS, MOVED, WARP_MAD, SPHERE_CENTER = (_a[k] for k in ("FIXED_M", "FIXED_DIMS", "MOVED", "WARP_MAD", "SPHERE_CENTER"))

VOL = "vtkMRMLScalarVolumeNode"
SEG = "vtkMRMLSegmentationNode"
MODEL = "vtkMRMLModelNode"
POINTS = "vtkMRMLMarkupsFiducialNode"
TRANSFORM = "vtkMRMLTransformNode"


def rot(axis, deg):
    t = vtk.vtkTransform()
    getattr(t, "Rotate" + axis)(deg)
    return matrix_array(t.GetMatrix())


# how the fixtures were made (see gen_reg.py and the generator of tasks 97-196)
TRUE = MOVED["reg_moving_rot.nrrd"]                       # landmarks_moving = TRUE applied to landmarks_fixed
RIGID_FILE = shift((12, -7, 5)) @ rot_z(30)               # rigid_transform.h5
SHIFT_FILE = shift((10, 20, 30))                          # shift_transform.h5
FIDS = np.array([(0, 20, 0), (0, 0, 0), (0, -20, 0)], float)   # fiducials.mrk.json: Anterior, Center, Posterior
CT_M = np.diag([-1.0, -1.0, 1.0, 1.0])                    # benchmark_ct.nrrd, 48 x 48 x 32
OUTLIER = 3                                               # L4 of mreg_landmarks_outlier.mrk.json is misplaced
TURN = shift((6, -4, 2)) @ rot_z(50)                      # mreg_moving_turned.nrrd
ZOOM = shift((3, -2, 2)) @ rot_z(6) @ np.diag([1.12, 1.12, 1.12, 1.0])   # mreg_moving_zoom.nrrd
SCALE_ROT = shift((8, -5, 3)) @ rot_z(25) @ np.diag([1.2, 0.9, 1.5, 1.0])   # mreg_scale_rot.tfm
SHAPE_MOVE = shift((5, -4, 3)) @ rot("Z", 12) @ rot("X", 6)                 # mreg_shape_moved.stl
SHAPE_SCALE = shift((4, 3, -2)) @ rot("Z", 8) @ np.diag([1.15, 1.15, 1.15, 1.0])   # mreg_shape_scaled.stl
ELL_CENTER = np.array([3.0, -2.0, 4.0])                   # mreg_ellipsoid.nrrd: centroid and long axis
ELL_AXIS = np.array([0.5, 0.0, np.sqrt(0.75)])
BLOB_CENTERS = {"Blob A": (10, 6, 4), "Blob B": (-9, -5, -3), "Blob C": (-6, 10, 8)}
BLOB_COUNTS = {"Blob A": 1419, "Blob B": 1105, "Blob C": 257}


# --- helpers -----------------------------------------------------------------

def expect_matrix(ctx, node, expected, what, tol=0.01):
    M = to_parent_matrix(node)
    return ctx.expect(np.allclose(M, expected, atol=tol), f"'{node.GetName()}' is {np.round(M, 3).tolist()}, expected {what}")


def either(M, a, b, tol=0.01):
    return np.allclose(M, a, atol=tol) or np.allclose(M, b, atol=tol)


def parent_is(ctx, node, transform, what):
    parent = node.GetParentTransformNode()
    return ctx.expect(parent is not None and parent.GetID() == transform.GetID(), f"{what} is not under '{transform.GetName()}'")


def no_parent(ctx, node, what):
    return ctx.expect(node.GetParentTransformNode() is None, f"{what} is still under a transform")


def fit_error(M, P, Q):
    return float(np.linalg.norm(apply(M, P) - Q, axis=1).max())


def is_similarity(M, tol=0.02):
    R = M[:3, :3]
    det = np.linalg.det(R)
    if det <= 0:
        return False, 0.0
    s = det ** (1 / 3)
    return bool(np.allclose(R @ R.T, s * s * np.eye(3), atol=tol * s * s + 1e-9)), float(s)


def rotation_angle(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def has_number(ctx, name, expected, tol, what, absolute=False):
    path = output_file(ctx, name)
    if not path:
        return False
    found = numbers_in(path)
    return ctx.expect(any(abs((abs(n) if absolute else n) - expected) <= tol for n in found),
                      f"outputs/{name} has {found[:8]}, expected {what} {expected:.4g}")


def text_of(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def read_model_points(path):
    # points of a model file (in RAS), read into a throwaway scene
    scene = slicer.vtkMRMLScene()
    node = scene.AddNewNodeByClass("vtkMRMLModelNode")
    storage = scene.AddNewNodeByClass("vtkMRMLModelStorageNode")
    storage.SetFileName(path)
    if not storage.ReadData(node) or node.GetPolyData() is None:
        return None
    return slicer.util.arrayFromModelPoints(node).astype(float).copy()


def local_points(model):
    if model.GetPolyData() is None or model.GetPolyData().GetNumberOfPoints() == 0:
        return np.zeros((0, 3))
    return slicer.util.arrayFromModelPoints(model).astype(float)


def world_points(model):
    P = local_points(model)
    parent = model.GetParentTransformNode()
    if parent is None or len(P) == 0:
        return P
    general = vtk.vtkGeneralTransform()
    slicer.vtkMRMLTransformNode.GetTransformBetweenNodes(parent, None, general)
    return np.array([general.TransformPoint(p) for p in P])


def center_extent(P):
    return (P.max(0) + P.min(0)) / 2, P.max(0) - P.min(0)


def sphere(ctx):
    return read_model_points(ctx.path("sphere_model.stl"))


def segment_centroid(ctx, seg, name):
    # (world centroid, voxel count) of a segment; None if it is missing, empty or under a nonlinear transform
    segment = segment_named(ctx, seg, name)
    if segment is None:
        return None
    pts = np.array(sorted(segment_set(segment)), float)
    if not ctx.expect(len(pts) > 0, f"segment '{name}' is empty"):
        return None
    world = world_matrix(seg)
    if not ctx.expect(world is not None, "the segmentation is under a nonlinear transform"):
        return None
    return apply(world, pts).mean(0), len(pts)


def sample_grid():
    return np.array([[r, a, s] for r in (-12, 0, 12) for a in (-10, 0, 10) for s in (-8, 0, 8)], float)


def transform_points(general, P):
    return np.array([general.TransformPoint(p) for p in P])


def fixed_file_array(ctx):
    return read_volume(ctx.path("reg_fixed.nrrd"))[0].astype(float)


def correlation(a, b):
    a, b = np.asarray(a, float).ravel(), np.asarray(b, float).ravel()
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else 0.0


def landmark_lists(ctx, moving_file):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    loaded_from(ctx, POINTS, moving_file)
    return fixture_points(ctx, "landmarks_fixed.mrk.json"), fixture_points(ctx, moving_file)


def volume_on_fixed_grid(ctx, name):
    # a saved volume that has to be on the grid of reg_fixed.nrrd; returns its array
    path = output_file(ctx, name)
    if not path:
        return None
    data = read_volume(path)
    if not ctx.expect(data is not None, f"outputs/{name} can't be read as a volume"):
        return None
    array, M = data
    if not ctx.expect(array.shape == (48, 64, 64), f"outputs/{name} is {array.shape[::-1]}, expected {FIXED_DIMS}"):
        return None
    if not ctx.expect(np.allclose(M, FIXED_M, atol=0.01), f"outputs/{name} is not on the grid of the fixed image"):
        return None
    return array.astype(float)


# --- 247-256: landmark registration ------------------------------------------

# 247 — Affine landmark registration
def check_247(ctx):
    F, P = landmark_lists(ctx, "mreg_landmarks_affine.mrk.json")
    transform = named_transform(ctx, "Landmark Affine")
    if transform is not None:
        err = fit_error(to_parent_matrix(transform), P, F)
        ctx.expect(err <= 0.1, f"'Landmark Affine' leaves the sheared landmarks up to {err:.2f} mm from the fixed ones (allowed 0.1)")


def table_columns(table):
    t = table.GetTable()
    return [[t.GetColumn(c).GetVariantValue(r).ToString() for r in range(t.GetNumberOfRows())] for c in range(t.GetNumberOfColumns())]


def as_floats(values):
    try:
        return [float(v) for v in values]
    except ValueError:
        return None


def rigid_residuals(P, F, use=None):
    use = list(range(len(P))) if use is None else use
    return np.linalg.norm(apply(kabsch(P[use], F[use]), P) - F, axis=1)


# 248 — Landmark residuals in a table
def check_248(ctx):
    F, P = landmark_lists(ctx, "landmarks_warped.mrk.json")
    table = ctx.one_node("vtkMRMLTableNode", "Landmark Errors")
    if table is None:
        return
    columns = table_columns(table)
    if not ctx.expect(len(columns) >= 2 and len(columns[0]) == 6, f"'Landmark Errors' has {len(columns)} columns and {len(columns[0]) if columns else 0} rows, expected 2 columns and 6 rows"):
        return
    ctx.expect(any([v.strip() for v in c] == [f"L{i}" for i in range(1, 7)] for c in columns), "no column of 'Landmark Errors' lists the labels L1 ... L6 in order")
    expected = rigid_residuals(P, F)
    numeric = [as_floats(c) for c in columns]
    ctx.expect(any(c is not None and np.allclose(c, expected, atol=0.05) for c in numeric),
               f"no column of 'Landmark Errors' holds the residual distances {np.round(expected, 2).tolist()}")


# 249 — Find the misplaced landmark
def check_249(ctx):
    landmark_lists(ctx, "mreg_landmarks_outlier.mrk.json")
    path = output_file(ctx, "outlier.txt")
    if path:
        labels = set(re.findall(r"\bL[1-6]\b", text_of(path)))
        ctx.expect(labels == {f"L{OUTLIER + 1}"}, f"outputs/outlier.txt names {sorted(labels)}, expected only L{OUTLIER + 1}")


# 250 — Rigid landmark registration without the outlier
def check_250(ctx):
    F, P = landmark_lists(ctx, "mreg_landmarks_outlier.mrk.json")
    transform = named_transform(ctx, "Clean Rigid")
    if transform is None:
        return
    M = to_parent_matrix(transform)
    good = [i for i in range(len(F)) if i != OUTLIER]
    err = fit_error(M, P[good], F[good])
    ctx.expect(err <= 0.1, f"'Clean Rigid' leaves the five correct landmarks up to {err:.2f} mm from the fixed ones (allowed 0.1); the misplaced one must be left out")
    ctx.expect(is_rigid(M), "'Clean Rigid' is not a rigid transform")


# 251 — Target registration error at held-out landmarks
def check_251(ctx):
    F, P = landmark_lists(ctx, "landmarks_warped.mrk.json")
    path = output_file(ctx, "tre.txt")
    if path:
        e = rigid_residuals(P, F, [0, 1, 2, 3])
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, (e[4], e[5]), 0.05), f"outputs/tre.txt has {found[:8]}, expected {e[4]:.3f} (L5) and then {e[5]:.3f} (L6)")


# 252 — Scale factor of a similarity registration
def check_252(ctx):
    landmark_lists(ctx, "landmarks_scaled.mrk.json")
    has_number(ctx, "scale_factor.txt", 1 / 1.2, 0.005, "the scale factor")


# 253 — Rotation angle of a landmark registration
def check_253(ctx):
    landmark_lists(ctx, "landmarks_moving.mrk.json")
    has_number(ctx, "rotation_angle.txt", 10.0, 0.1, "the rotation angle", absolute=True)


def tps_points(source, target, P, basis):
    def vp(A):
        pts = vtk.vtkPoints()
        for p in A:
            pts.InsertNextPoint(p)
        return pts
    tps = vtk.vtkThinPlateSplineTransform()
    tps.SetSourceLandmarks(vp(source))
    tps.SetTargetLandmarks(vp(target))
    getattr(tps, "SetBasisTo" + basis)()
    tps.Update()
    return transform_points(tps, P)


# 254 — Warp a model with a thin-plate spline
def check_254(ctx):
    F, P = landmark_lists(ctx, "landmarks_warped.mrk.json")
    transform = named_transform(ctx, "Sphere Warp", linear=False)
    if transform is not None:
        ctx.expect(not transform.IsLinear(), "'Sphere Warp' is a linear transform, expected a thin-plate spline")
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    if model is None:
        return
    no_parent(ctx, model, "the model")
    original = sphere(ctx)
    found = local_points(model)
    if not ctx.expect(len(found) == len(original), f"the model has {len(found)} points, the sphere file has {len(original)}"):
        return
    errors = [float(np.linalg.norm(found - tps_points(P, F, original, basis), axis=1).max()) for basis in ("R", "R2LogR")]
    ctx.expect(min(errors) <= 0.3, f"the model points are up to {min(errors):.2f} mm from where the thin-plate spline of the landmarks puts them")


# 255 — Bring a segmentation into the moving space
def check_255(ctx):
    F, P = landmark_lists(ctx, "landmarks_moving.mrk.json")
    transform = named_transform(ctx, "Fixed To Moving")
    if transform is not None:
        M = to_parent_matrix(transform)
        err = fit_error(M, F, P)
        ctx.expect(err <= 0.1, f"'Fixed To Moving' leaves the fixed landmarks up to {err:.2f} mm from the moving ones (allowed 0.1)")
        ctx.expect(is_rigid(M), "'Fixed To Moving' is not a rigid transform")
    seg = loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    if seg is None:
        return
    no_parent(ctx, seg, "the segmentation")
    for name in ("Blob A", "Blob B"):
        found = segment_centroid(ctx, seg, name)
        if found is not None:
            expected = apply(TRUE, np.array(BLOB_CENTERS[name], float))
            ctx.expect(np.linalg.norm(found[0] - expected) <= 1.0, f"'{name}' is centered at {fmt(found[0])}, expected {fmt(expected)}")
            ctx.expect(abs(found[1] - BLOB_COUNTS[name]) <= 0.15 * BLOB_COUNTS[name], f"'{name}' has {found[1]} voxels, expected about {BLOB_COUNTS[name]}")


def linear_file(ctx, name):
    path = output_file(ctx, name)
    if not path:
        return None
    node, scene = read_transform(path)
    if not ctx.expect(node is not None and node.IsLinear(), f"outputs/{name} can't be read as a linear transform"):
        return None
    return to_parent_matrix(node)


# 256 — Save a similarity landmark registration
def check_256(ctx):
    F, P = landmark_lists(ctx, "landmarks_scaled.mrk.json")
    M = linear_file(ctx, "similarity.tfm")
    if M is not None:
        err = fit_error(M, P, F)
        ctx.expect(err <= 0.1, f"the saved transform leaves the scaled landmarks up to {err:.2f} mm from the fixed ones (allowed 0.1)")


# --- 257-265: image registration ---------------------------------------------

def registered_under(ctx, moving_file, name, tol=1.5):
    fixed, moving = image_pair(ctx, moving_file)
    transform = named_transform(ctx, name)
    if moving is None or transform is None:
        return None
    parent_is(ctx, moving, transform, "the moving image")
    aligned_to_fixed(ctx, moving, tol)
    return to_parent_matrix(transform)


# 257 — Registration that starts from an initial transform
def check_257(ctx):
    M = registered_under(ctx, "mreg_moving_turned.nrrd", "Refined")
    if M is not None:
        ctx.expect(is_rigid(M, 0.02), "'Refined' is not a rigid transform")


# 258 — Rotation found by an image registration
def check_258(ctx):
    image_pair(ctx, "reg_moving_rot.nrrd")
    has_number(ctx, "registration_rotation.txt", 10.0, 1.0, "a rotation angle of about", absolute=True)


# 259 — Affine registration saved as an image
def check_259(ctx):
    image_pair(ctx, "reg_moving_scaled.nrrd")
    array = volume_on_fixed_grid(ctx, "affine_registered.nrrd")
    if array is not None:
        corr = correlation(array, fixed_file_array(ctx))
        ctx.expect(corr >= 0.97, f"the saved image correlates {corr:.3f} with the fixed image, expected at least 0.97")


# 260 — Difference before and after a registration
def check_260(ctx):
    image_pair(ctx, "reg_moving_shift.nrrd")
    path = output_file(ctx, "registration_mad.txt")
    if not path:
        return
    f = fixed_file_array(ctx)
    shifted = np.zeros_like(f)
    shifted[4:, 3:, :-5] = f[:-4, :-3, 5:]   # the moving image on the fixed grid: the fixed one shifted by (5, -3, 4) mm
    before = float(np.abs(shifted - f).mean())
    found = numbers_in(path)
    first = [i for i, n in enumerate(found) if abs(n - before) <= 0.05 * before]
    if ctx.expect(len(first) > 0, f"outputs/registration_mad.txt has {found[:8]}, expected the difference before registration ({before:.2f}) first"):
        ctx.expect(any(0 <= n <= 0.3 * before for n in found[first[0] + 1:]),
                   f"outputs/registration_mad.txt has {found[:8]}; the difference after registration should follow and be below {0.3 * before:.2f}")


# 261 — Deformable registration saved as an image
def check_261(ctx):
    image_pair(ctx, "reg_moving_warp.nrrd")
    array = volume_on_fixed_grid(ctx, "warp_corrected.nrrd")
    if array is not None:
        mad = float(np.abs(array - fixed_file_array(ctx)).mean())
        ctx.expect(mad <= 0.5 * WARP_MAD, f"the saved image differs from the fixed image by {mad:.1f} on average; before registration it was {WARP_MAD}, expected at most {0.5 * WARP_MAD:.1f}")


# 262 — Register an image and take a model along
def check_262(ctx):
    M = registered_under(ctx, "reg_moving_far.nrrd", "Far Rigid")
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    transform = named_transform(ctx, "Far Rigid")
    if M is not None:
        ctx.expect(is_rigid(M, 0.02), "'Far Rigid' is not a rigid transform")
    if model is not None and transform is not None:
        parent_is(ctx, model, transform, "the model")
        ctx.expect(len(local_points(model)) > 0 and np.linalg.norm(center_extent(local_points(model))[0] - SPHERE_CENTER) <= 0.2,
                   "the model itself was changed; it should only be put under the transform")


def warp_corrected_node(ctx, name):
    out = ctx.one_node(VOL, name)
    if out is not None and same_grid_as_fixed(ctx, out):
        mad = float(np.abs(slicer.util.arrayFromVolume(out).astype(float) - fixed_file_array(ctx)).mean())
        ctx.expect(mad <= 0.5 * WARP_MAD, f"'{name}' differs from the fixed image by {mad:.1f} on average; before it was {WARP_MAD}, expected at most {0.5 * WARP_MAD:.1f}")


# 263 — Affine registration followed by a BSpline registration
def check_263(ctx):
    image_pair(ctx, "reg_moving_warp.nrrd")
    named_transform(ctx, "Warp Affine")
    bspline = named_transform(ctx, "Warp BSpline", linear=False)
    if bspline is not None:
        ctx.expect(not bspline.IsLinear(), "'Warp BSpline' is a linear transform")
    warp_corrected_node(ctx, "Warp Corrected")


# 264 — Overlap of a segment after registration
def check_264(ctx):
    image_pair(ctx, "reg_moving_rot.nrrd")
    reference = loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    moved = loaded_from(ctx, SEG, "mreg_blobs_moved.seg.nrrd")
    if reference is not None:
        found = segment_centroid(ctx, reference, "Blob A")
        if found is not None:
            ctx.expect(np.linalg.norm(found[0] - BLOB_CENTERS["Blob A"]) <= 0.3, "the reference segmentation was moved")
    if moved is not None:
        found = segment_centroid(ctx, moved, "Blob A")
        if found is not None:
            d = float(np.linalg.norm(found[0] - BLOB_CENTERS["Blob A"]))
            ctx.expect(d <= 1.0, f"'Blob A' of the moved segmentation is {d:.2f} mm from the reference 'Blob A' after registration (allowed 1.0)")
    path = output_file(ctx, "blob_a_dice.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(any(0.85 <= n <= 1.0 for n in found), f"outputs/blob_a_dice.txt has {found[:6]}, expected a Dice coefficient between 0.85 and 1")


# 265 — Similarity image registration
def check_265(ctx):
    M = registered_under(ctx, "mreg_moving_zoom.nrrd", "Zoom Registration", 2.0)
    if M is not None:
        ok, s = is_similarity(M, 0.03)
        ctx.expect(ok, "'Zoom Registration' is not a rotation with uniform scaling and translation")
        ctx.expect(abs(s - 1 / 1.12) <= 0.03, f"'Zoom Registration' scales by {s:.3f}, expected about {1 / 1.12:.3f}")


# --- 266-270: resampling and nonlinear transforms ----------------------------

# 266 — Resample with a transform onto a reference grid
def check_266(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_rot.nrrd")
    loaded_from(ctx, TRANSFORM, "mreg_rot_to_fixed.h5")
    out = ctx.one_node(VOL, "Moving Aligned")
    if out is None or not same_grid_as_fixed(ctx, out):
        return
    no_parent(ctx, out, "'Moving Aligned'")
    corr = correlation(slicer.util.arrayFromVolume(out), fixed_file_array(ctx))
    ctx.expect(corr >= 0.98, f"'Moving Aligned' correlates {corr:.3f} with the fixed image, expected at least 0.98")


def ct_file_array(ctx):
    return read_volume(ctx.path("benchmark_ct.nrrd"))[0]


def on_ct_grid(ctx, node):
    m = vtk.vtkMatrix4x4()
    node.GetIJKToRASMatrix(m)
    ok = ctx.expect(node.GetImageData() is not None and tuple(node.GetImageData().GetDimensions()) == (48, 48, 32),
                    f"'{node.GetName()}' does not have the size of the CT (48, 48, 32)")
    return ctx.expect(np.allclose(matrix_array(m), CT_M, atol=0.01), f"'{node.GetName()}' is not on the grid of the CT") and ok


def ct_unchanged(ctx, ct):
    if ct is not None:
        m = vtk.vtkMatrix4x4()
        ct.GetIJKToRASMatrix(m)
        ctx.expect(np.allclose(matrix_array(m), CT_M, atol=0.001) and np.array_equal(slicer.util.arrayFromVolume(ct), ct_file_array(ctx)),
                   "the loaded CT was changed")


# 267 — Nearest-neighbor resampling with a half-voxel shift
def check_267(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    ct_unchanged(ctx, ct)
    transform = named_transform(ctx, "Half Shift")
    if transform is not None:
        expect_matrix(ctx, transform, shift((2.5, 0, 0)), "a shift of (2.5, 0, 0)")
    out = ctx.one_node(VOL, "CT Shifted NN")
    if out is None or not on_ct_grid(ctx, out):
        return
    no_parent(ctx, out, "'CT Shifted NN'")
    a = ct_file_array(ctx)
    o = slicer.util.arrayFromVolume(out)
    extra = sorted(set(np.unique(o).tolist()) - set(np.unique(a).tolist()) - {0})
    ctx.expect(not extra, f"'CT Shifted NN' has intensities that the CT does not have ({extra[:5]}): it was not resampled with nearest neighbor")
    # moving the content 2.5 mm towards +R brings voxel i+2 or i+3 to voxel i (R decreases with i)
    match = (o[:, :, :45] == a[:, :, 2:47]) | (o[:, :, :45] == a[:, :, 3:48])
    ctx.expect(match.mean() >= 0.995, f"only {100 * match.mean():.1f}% of the voxels of 'CT Shifted NN' are the CT moved 2.5 mm towards R")
    moved = (o[:, :, :45] != a[:, :, :45]).mean()
    ctx.expect(moved > 0.005, "'CT Shifted NN' is the same as the CT")


def rotated_ct(a, deg):
    k, j, i = np.meshgrid(np.arange(32), np.arange(48), np.arange(48), indexing="ij")
    c, s = np.cos(np.radians(-deg)), np.sin(np.radians(-deg))
    di, dj = i - 23.5, j - 23.5
    si = np.rint(c * di - s * dj + 23.5).astype(int)
    sj = np.rint(s * di + c * dj + 23.5).astype(int)
    inside = (si >= 0) & (si < 48) & (sj >= 0) & (sj < 48)
    out = np.zeros(a.shape, float)
    out[inside] = a[k[inside], sj[inside], si[inside]]
    return out, inside


# 268 — Rotate an image and resample it onto its own grid
def check_268(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    ct_unchanged(ctx, ct)
    out = ctx.one_node(VOL, "CT Rotated")
    if out is None or not on_ct_grid(ctx, out):
        return
    no_parent(ctx, out, "'CT Rotated'")
    a = ct_file_array(ctx).astype(float)
    o = slicer.util.arrayFromVolume(out).astype(float)
    best = 0.0
    for deg in (20, -20):
        expected, inside = rotated_ct(a, deg)
        best = max(best, correlation(o[inside], expected[inside]))
    ctx.expect(best >= 0.96, f"'CT Rotated' correlates {best:.3f} with the CT rotated by 20 degrees about S around its center, expected at least 0.96")


# 269 — Apply a deformable transform from a file to an image
def check_269(ctx):
    loaded_from(ctx, VOL, "reg_moving_warp.nrrd")
    loaded_from(ctx, TRANSFORM, "mreg_warp_correction.h5")
    warp_corrected_node(ctx, "Warp Corrected")


def holds_grid(node):
    for getter in (node.GetTransformToParentAs, node.GetTransformFromParentAs):
        if getter("vtkOrientedGridTransform", False) is not None:
            return True
    return False


def fixture_transform(ctx, name):
    node, scene = read_transform(ctx.path(name))
    return node, scene


# 270 — Convert a BSpline transform to a grid transform
def check_270(ctx):
    loaded_from(ctx, VOL, "reg_moving_warp.nrrd")
    grid = named_transform(ctx, "Warp Grid", linear=False)
    if grid is None:
        return
    if not ctx.expect(not grid.IsLinear() and holds_grid(grid), "'Warp Grid' is not a grid (displacement field) transform"):
        return
    original, scene = fixture_transform(ctx, "mreg_warp_correction.h5")
    g = sample_grid()
    err = float(np.linalg.norm(transform_points(grid.GetTransformToParent(), g) - transform_points(original.GetTransformToParent(), g), axis=1).max())
    ctx.expect(err <= 0.3, f"'Warp Grid' moves points up to {err:.2f} mm differently from the BSpline transform of the file (allowed 0.3)")


# --- 271-278: transform hierarchies and points --------------------------------

def transforms(ctx, *names):
    nodes = {name: named_transform(ctx, name) for name in names}
    return None if None in nodes.values() else nodes


# 271 — World position of a point under nested transforms
def check_271(ctx):
    nodes = transforms(ctx, "Outer", "Inner")
    probe = ctx.one_node(POINTS, "Probe")
    if nodes is None or probe is None:
        return
    expect_matrix(ctx, nodes["Outer"], shift((10, 0, 0)), "a shift of 10 mm along R")
    I = to_parent_matrix(nodes["Inner"])
    ctx.expect(either(I, rot_z(90), rot_z(-90)), f"'Inner' is {np.round(I, 3).tolist()}, expected a 90 degree rotation about S")
    parent_is(ctx, nodes["Inner"], nodes["Outer"], "'Inner'")
    ctx.expect(nodes["Outer"].GetParentTransformNode() is None, "'Outer' is under another transform")
    parent_is(ctx, probe, nodes["Inner"], "'Probe'")
    P = points_of(probe)
    if not ctx.expect(len(P) == 1 and np.allclose(P[0], (5, 0, 0), atol=0.01), f"'Probe' has the points {P.tolist()}, expected one point at (5, 0, 0)"):
        return
    world = points_of(probe, True)[0]
    path = output_file(ctx, "probe_world.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, world, 0.01), f"outputs/probe_world.txt has {found[:8]}, expected the world position {fmt(world)}")


# 272 — Harden only the inner transform
def check_272(ctx):
    nodes = transforms(ctx, "Outer", "Inner")
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    if nodes is not None:
        expect_matrix(ctx, nodes["Outer"], shift((0, 0, 40)), "a shift of 40 mm along S")
    if model is None or nodes is None:
        return
    parent_is(ctx, model, nodes["Outer"], "the model")
    P = local_points(model)
    if ctx.expect(len(P) > 0, "the model has no points"):
        c = center_extent(P)[0]
        expected = SPHERE_CENTER + (30, 0, 0)
        ctx.expect(np.linalg.norm(c - expected) <= 0.2, f"the model's own points are centered at {fmt(c)}, expected {fmt(expected)} (the shift of 'Inner' hardened, the one of 'Outer' not)")


# 273 — Flatten a transform chain
def check_273(ctx):
    nodes = transforms(ctx, "Table", "Arm", "Tool", "Tool To World")
    if nodes is None:
        return
    T, A, L, W = (to_parent_matrix(nodes[k]) for k in ("Table", "Arm", "Tool", "Tool To World"))
    ctx.expect(np.allclose(T, shift((0, 0, 50)), atol=0.01), "'Table' is not a shift of 50 mm along S")
    ctx.expect(either(A, rot("Y", 45), rot("Y", -45)), f"'Arm' is {np.round(A, 3).tolist()}, expected a 45 degree rotation about the A axis")
    ctx.expect(np.allclose(L, shift((20, 0, 0)), atol=0.01), "'Tool' is not a shift of 20 mm along R")
    parent_is(ctx, nodes["Tool"], nodes["Arm"], "'Tool'")
    parent_is(ctx, nodes["Arm"], nodes["Table"], "'Arm'")
    ctx.expect(nodes["Tool To World"].GetParentTransformNode() is None, "'Tool To World' is under another transform")
    ctx.expect(np.allclose(W, T @ A @ L, atol=0.01), f"'Tool To World' is {np.round(W, 3).tolist()}, expected {np.round(T @ A @ L, 3).tolist()}")


# 274 — World coordinates of points under a transform
def check_274(ctx):
    points = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    transform = loaded_from(ctx, TRANSFORM, "rigid_transform.h5")
    if points is not None and transform is not None:
        parent_is(ctx, points, transform, "the point list")
        P = points_of(points)
        ctx.expect(len(P) == 3 and np.allclose(P, FIDS, atol=0.01), "the points themselves were moved (the transform should not be hardened)")
    path = output_file(ctx, "fiducials_world.csv")
    if path:
        expected = apply(RIGID_FILE, FIDS).ravel()
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, expected, 0.01), f"outputs/fiducials_world.csv has {found[:12]}, expected {np.round(expected, 2).tolist()} in this order")
        text = text_of(path)
        ctx.expect(all(label in text for label in ("Anterior", "Center", "Posterior")), "outputs/fiducials_world.csv does not have the point labels")


CAMERA = np.array([[0, -1, 0, 100], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)
TOOL = np.array([[1, 0, 0, 120], [0, 1, 0, 30], [0, 0, 1, -10], [0, 0, 0, 1]], float)


# 275 — Pose of a tool relative to a camera
def check_275(ctx):
    nodes = transforms(ctx, "Camera", "Tool", "Tool In Camera")
    if nodes is None:
        return
    expect_matrix(ctx, nodes["Camera"], CAMERA, CAMERA.tolist(), 0.001)
    expect_matrix(ctx, nodes["Tool"], TOOL, TOOL.tolist(), 0.001)
    expected = np.linalg.inv(CAMERA) @ TOOL
    expect_matrix(ctx, nodes["Tool In Camera"], expected, np.round(expected, 3).tolist())


# 276 — Harden one transform on three kinds of nodes
def check_276(ctx):
    loaded_from(ctx, TRANSFORM, "shift_transform.h5")
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    points = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    if ct is not None:
        no_parent(ctx, ct, "the CT")
        m = vtk.vtkMatrix4x4()
        ct.GetIJKToRASMatrix(m)
        ctx.expect(np.allclose(matrix_array(m), SHIFT_FILE @ CT_M, atol=0.01), f"the CT origin is {fmt(matrix_array(m)[:3, 3])}, expected (10, 20, 30) with unchanged axes")
    if model is not None:
        no_parent(ctx, model, "the model")
        P = local_points(model)
        if ctx.expect(len(P) > 0, "the model has no points"):
            c = center_extent(P)[0]
            ctx.expect(np.linalg.norm(c - SPHERE_CENTER - (10, 20, 30)) <= 0.2, f"the model is centered at {fmt(c)}, expected {fmt(SPHERE_CENTER + (10, 20, 30))}")
    if points is not None:
        no_parent(ctx, points, "the point list")
        P = points_of(points)
        ctx.expect(len(P) == 3 and np.allclose(P, FIDS + (10, 20, 30), atol=0.01), f"the points are at {np.round(P, 2).tolist()}, expected {(FIDS + (10, 20, 30)).tolist()}")


# 277 — Mark where a transform sends a point
def check_277(ctx):
    loaded_from(ctx, TRANSFORM, "rigid_transform.h5")
    mapped = ctx.one_node(POINTS, "Mapped")
    if mapped is None:
        return
    P = points_of(mapped, True)
    expected = apply(RIGID_FILE, np.array([10.0, 0, 0]))
    ctx.expect(len(P) == 1 and np.linalg.norm(P[0] - expected) <= 0.05, f"'Mapped' has the points {np.round(P, 2).tolist()}, expected one point at {fmt(expected)}")


# 278 — Which point ends up at the origin
def check_278(ctx):
    loaded_from(ctx, TRANSFORM, "rigid_transform.h5")
    path = output_file(ctx, "origin_source.txt")
    if path:
        expected = apply(np.linalg.inv(RIGID_FILE), np.zeros(3))
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, expected, 0.02), f"outputs/origin_source.txt has {found[:8]}, expected {np.round(expected, 3).tolist()}")


# --- 279-283: hardening, scaling and mirroring --------------------------------

# 279 — Rotate a point list permanently
def check_279(ctx):
    points = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    transform = named_transform(ctx, "Quarter Turn")
    if transform is not None:
        M = to_parent_matrix(transform)
        ctx.expect(either(M, rot_z(90), rot_z(-90)), f"'Quarter Turn' is {np.round(M, 3).tolist()}, expected a 90 degree rotation about S")
    if points is None:
        return
    no_parent(ctx, points, "the point list")
    P = points_of(points)
    ctx.expect(len(P) == 3 and (np.allclose(P, apply(rot_z(90), FIDS), atol=0.01) or np.allclose(P, apply(rot_z(-90), FIDS), atol=0.01)),
               f"the points are at {np.round(P, 2).tolist()}, expected them on the R axis at -20, 0 and 20")


# 280 — Harden a transform from a file on a segmentation
def check_280(ctx):
    loaded_from(ctx, TRANSFORM, "mreg_rot_to_fixed.h5")
    seg = loaded_from(ctx, SEG, "mreg_blobs_moved.seg.nrrd")
    if seg is None:
        return
    no_parent(ctx, seg, "the segmentation")
    for name in ("Blob A", "Blob B", "Blob C"):
        found = segment_centroid(ctx, seg, name)
        if found is not None:
            ctx.expect(np.linalg.norm(found[0] - BLOB_CENTERS[name]) <= 0.8, f"'{name}' is centered at {fmt(found[0])}, expected {BLOB_CENTERS[name]}")
            ctx.expect(abs(found[1] - BLOB_COUNTS[name]) <= 0.15 * BLOB_COUNTS[name], f"'{name}' has {found[1]} voxels, expected about {BLOB_COUNTS[name]}")


# 281 — Scale a model about its center
def check_281(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    if model is None:
        return
    no_parent(ctx, model, "the model")
    P = local_points(model)
    if not ctx.expect(len(P) > 0, "the model has no points"):
        return
    c, e = center_extent(P)
    c0, e0 = center_extent(sphere(ctx))
    ctx.expect(np.linalg.norm(c - c0) <= 0.2, f"the model is centered at {fmt(c)}, expected it to stay at {fmt(c0)}")
    ctx.expect(np.allclose(e, 2 * e0, rtol=0.02), f"the model measures {fmt(e)} mm, expected twice the original {fmt(e0)}")


# 282 — Mirrored copy of a model
def check_282(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    mirrored = ctx.one_node(MODEL, "Sphere Mirrored")
    original = sphere(ctx)
    c0, e0 = center_extent(original)
    if model is not None:
        P = world_points(model)
        ctx.expect(len(P) == len(original) and np.allclose(P, original, atol=0.01), "the loaded model was changed or moved")
    if mirrored is None:
        return
    ctx.expect(model is None or mirrored.GetID() != model.GetID(), "'Sphere Mirrored' is the loaded model itself, not a copy")
    P = world_points(mirrored)
    if not ctx.expect(len(P) > 0, "'Sphere Mirrored' has no points"):
        return
    c, e = center_extent(P)
    expected = c0 * (-1, 1, 1)
    ctx.expect(np.linalg.norm(c - expected) <= 0.2, f"'Sphere Mirrored' is centered at {fmt(c)}, expected {fmt(expected)}")
    ctx.expect(np.allclose(e, e0, rtol=0.02), f"'Sphere Mirrored' measures {fmt(e)} mm, expected {fmt(e0)}")
    if len(P) == len(original):
        # a mirror image, not a shifted copy: every mirrored original point has a point of the copy on it
        target = original * (-1, 1, 1)
        far = max(float(np.linalg.norm(P - t, axis=1).min()) for t in target[:: max(1, len(target) // 50)])
        ctx.expect(far <= 0.05, "'Sphere Mirrored' is not the left-right mirror image of the sphere")


# 283 — Reflection across a shifted sagittal plane
def check_283(ctx):
    points = loaded_from(ctx, POINTS, "fiducials.mrk.json")
    transform = named_transform(ctx, "Mirror Plane")
    if transform is None:
        return
    expected = np.array([[-1, 0, 0, 20], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)
    expect_matrix(ctx, transform, expected, expected.tolist())
    if points is not None:
        parent_is(ctx, points, transform, "the point list")
        P = points_of(points)
        ctx.expect(len(P) == 3 and np.allclose(P, FIDS, atol=0.01), "the points themselves were moved (the transform should not be hardened)")


# --- 284-291: matrices, files and conversions ---------------------------------

# 284 — Scale factors of a transform from a file
def check_284(ctx):
    loaded_from(ctx, TRANSFORM, "mreg_scale_rot.tfm")
    path = output_file(ctx, "scale_factors.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, (1.2, 0.9, 1.5), 0.01), f"outputs/scale_factors.txt has {found[:8]}, expected 1.2, 0.9, 1.5 in this order")


# 285 — Convert a transform file and write its matrix
def check_285(ctx):
    loaded_from(ctx, TRANSFORM, "rigid_transform.h5", "rigid_copy.tfm")
    M = linear_file(ctx, "rigid_copy.tfm")
    if M is not None:
        ctx.expect(np.allclose(M, RIGID_FILE, atol=0.001), f"outputs/rigid_copy.tfm holds {np.round(M, 3).tolist()}, expected the transform of rigid_transform.h5")
    path = output_file(ctx, "rigid_matrix.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(len(found) == 16 and np.allclose(found, RIGID_FILE.ravel(), atol=0.002),
                   f"outputs/rigid_matrix.txt has {found[:16]}, expected the 16 matrix elements row by row: {np.round(RIGID_FILE, 4).tolist()}")


# 286 — Rotation about a diagonal axis
def check_286(ctx):
    transform = named_transform(ctx, "Axis Spin")
    if transform is not None:
        M = to_parent_matrix(transform)
        P = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
        ctx.expect(either(M, P, P.T), f"'Axis Spin' is {np.round(M, 3).tolist()}, expected a 120 degree rotation about the axis (1, 1, 1) through the origin")


# 287 — Rotate a model about a pivot point
def check_287(ctx):
    model = loaded_from(ctx, MODEL, "sphere_model.stl")
    transform = named_transform(ctx, "Pivot Turn")
    if transform is None:
        return
    M = to_parent_matrix(transform)
    ctx.expect(either(M[:3, :3], rot("Y", 45)[:3, :3], rot("Y", -45)[:3, :3]), f"the rotation part of 'Pivot Turn' is {np.round(M[:3, :3], 3).tolist()}, expected 45 degrees about the A axis")
    pivot = np.array([10.0, 20.0, 30.0])
    moved = apply(M, pivot)
    ctx.expect(np.linalg.norm(moved - pivot) <= 0.02, f"'Pivot Turn' moves the pivot point (10, 20, 30) to {fmt(moved)}; it should stay in place")
    if model is not None:
        parent_is(ctx, model, transform, "the model")
        ctx.expect(np.linalg.norm(center_extent(local_points(model))[0] - SPHERE_CENTER) <= 0.2, "the model itself was changed (the transform should not be hardened)")


# 288 — Two rotations and a translation in a given order
def check_288(ctx):
    transform = named_transform(ctx, "Pose")
    if transform is not None:
        expected = shift((1, 2, 3)) @ rot("Y", 90) @ rot("X", 90)
        expect_matrix(ctx, transform, expected, f"{np.round(expected, 3).tolist()} (rotation about R first, then about A, then the shift)")


# 289 — Half of a transform
def check_289(ctx):
    nodes = transforms(ctx, "Full", "Half Way")
    if nodes is None:
        return
    F, H = to_parent_matrix(nodes["Full"]), to_parent_matrix(nodes["Half Way"])
    ctx.expect(either(F, shift((20, 0, 10)) @ rot_z(60), shift((20, 0, 10)) @ rot_z(-60)),
               f"'Full' is {np.round(F, 3).tolist()}, expected a 60 degree rotation about S followed by a shift of (20, 0, 10)")
    ctx.expect(np.allclose(H @ H, F, atol=0.02), f"applying 'Half Way' twice gives {np.round(H @ H, 3).tolist()}, not 'Full'")
    angle = rotation_angle(H[:3, :3])
    ctx.expect(abs(angle - 30) <= 0.5, f"'Half Way' rotates by {angle:.1f} degrees, expected 30")


# 290 — Inverse of a deformable transform
def check_290(ctx):
    original, scene = fixture_transform(ctx, "mreg_warp_correction.h5")
    forward = original.GetTransformToParent()
    g = sample_grid()
    target = transform_points(forward, g)
    inverse = named_transform(ctx, "Inverse Warp", linear=False)
    target_file = os.path.realpath(ctx.path("mreg_warp_correction.h5"))
    loaded = [n for n in slicer.util.getNodesByClass(TRANSFORM) if n.GetStorageNode() and n.GetStorageNode().GetFileName()
              and os.path.realpath(n.GetStorageNode().GetFileName()) == target_file and n.GetName() != "Inverse Warp"]
    if ctx.expect(len(loaded) == 1, f"expected 1 transform loaded from mreg_warp_correction.h5 besides 'Inverse Warp', found {len(loaded)}"):
        err = float(np.linalg.norm(transform_points(loaded[0].GetTransformToParent(), g) - target, axis=1).max())
        ctx.expect(err <= 0.05, "the loaded transform was changed; it should stay as it is in the file")
    if inverse is None:
        return
    ctx.expect(not inverse.IsLinear(), "'Inverse Warp' is a linear transform")
    back = transform_points(inverse.GetTransformToParent(), target)
    err = float(np.linalg.norm(back - g, axis=1).max())
    ctx.expect(err <= 0.2, f"'Inverse Warp' brings points moved by the file's transform back only to within {err:.2f} mm (allowed 0.2)")


# 291 — Split a rigid transform into rotation and translation
def check_291(ctx):
    loaded_from(ctx, TRANSFORM, "rigid_transform.h5")
    nodes = transforms(ctx, "Rotation Part", "Translation Part")
    if nodes is None:
        return
    R, T = to_parent_matrix(nodes["Rotation Part"]), to_parent_matrix(nodes["Translation Part"])
    ctx.expect(np.allclose(R[:3, 3], 0, atol=0.01) and is_rigid(R), f"'Rotation Part' is {np.round(R, 3).tolist()}, expected a rotation without translation")
    ctx.expect(np.allclose(T[:3, :3], np.eye(3), atol=0.001), f"'Translation Part' is {np.round(T, 3).tolist()}, expected a translation without rotation")
    ctx.expect(np.allclose(T @ R, RIGID_FILE, atol=0.01), "'Translation Part' applied after 'Rotation Part' is not the transform of the file")
    parent_is(ctx, nodes["Rotation Part"], nodes["Translation Part"], "'Rotation Part'")
    ctx.expect(nodes["Translation Part"].GetParentTransformNode() is None, "'Translation Part' is under another transform")


# --- 292-296: surfaces, principal axes and centers ----------------------------

def surface_registration(ctx, source_file, name, truth):
    target = loaded_from(ctx, MODEL, "mreg_shape.stl")
    source = loaded_from(ctx, MODEL, source_file)
    transform = named_transform(ctx, name)
    if target is not None:
        ctx.expect(target.GetParentTransformNode() is None, "the target model was put under a transform")
    if transform is None:
        return None
    if source is not None:
        parent_is(ctx, source, transform, "the source model")
    M = to_parent_matrix(transform)
    V = read_model_points(ctx.path("mreg_shape.stl"))
    err = float(np.linalg.norm(apply(M @ truth, V) - V, axis=1).mean())
    ctx.expect(err <= 1.0, f"'{name}' leaves the source surface {err:.2f} mm from the target on average (allowed 1.0)")
    return M


# 292 — Surface registration with ICP
def check_292(ctx):
    M = surface_registration(ctx, "mreg_shape_moved.stl", "ICP Transform", SHAPE_MOVE)
    if M is not None:
        ctx.expect(is_rigid(M, 0.02), "'ICP Transform' is not a rigid transform")


# 293 — Surface registration with scaling
def check_293(ctx):
    M = surface_registration(ctx, "mreg_shape_scaled.stl", "ICP Similarity", SHAPE_SCALE)
    if M is not None:
        ok, s = is_similarity(M, 0.03)
        ctx.expect(ok, "'ICP Similarity' is not a rotation with uniform scaling and translation")
        ctx.expect(abs(s - 1 / 1.15) <= 0.03, f"'ICP Similarity' scales by {s:.3f}, expected about {1 / 1.15:.3f}")


# 294 — Stand an object upright along its long axis
def check_294(ctx):
    volume = loaded_from(ctx, VOL, "mreg_ellipsoid.nrrd")
    transform = named_transform(ctx, "Upright")
    if transform is None:
        return
    M = to_parent_matrix(transform)
    ctx.expect(is_rigid(M), "'Upright' is not a rigid transform")
    along_s = abs(float((M[:3, :3] @ ELL_AXIS)[2]))
    ctx.expect(along_s >= 0.995, f"after 'Upright' the long axis of the object is {np.degrees(np.arccos(min(along_s, 1.0))):.1f} degrees off the S axis (allowed 5.7)")
    moved = apply(M, ELL_CENTER)
    ctx.expect(np.linalg.norm(moved - ELL_CENTER) <= 1.0, f"'Upright' moves the object's centroid from {fmt(ELL_CENTER)} to {fmt(moved)}; it should stay in place")
    if volume is not None:
        parent_is(ctx, volume, transform, "the image")


# 295 — Align the centers of two images
def check_295(ctx):
    fixed, moving = image_pair(ctx, "reg_moving_far.nrrd")
    transform = named_transform(ctx, "Center Align")
    if transform is None:
        return
    M = to_parent_matrix(transform)
    ctx.expect(np.allclose(M[:3, :3], np.eye(3), atol=0.001), "'Center Align' is not a pure translation")
    ctx.expect(np.linalg.norm(M[:3, 3] - (-40, -30, 20)) <= 0.6, f"'Center Align' translates by {fmt(M[:3, 3])}, expected (-40, -30, 20)")
    if moving is not None:
        parent_is(ctx, moving, transform, "the moving image")


# 296 — Change a loaded transform and save it
def check_296(ctx):
    transform = loaded_from(ctx, TRANSFORM, "shift_transform.h5", "shift_updated.h5")
    expected = shift((10, 20, 35))
    if transform is not None and ctx.expect(transform.IsLinear(), "the loaded transform is not linear"):
        expect_matrix(ctx, transform, expected, "a shift of (10, 20, 35)")
    M = linear_file(ctx, "shift_updated.h5")
    if M is not None:
        ctx.expect(np.allclose(M, expected, atol=0.01), f"outputs/shift_updated.h5 holds a shift of {fmt(M[:3, 3])}, expected (10, 20, 35)")


CHECKS = {str(i): globals()[f"check_{i}"] for i in range(247, 297)}
