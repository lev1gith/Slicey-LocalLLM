import gzip
import os
import re
import runpy
from pathlib import Path

import numpy as np
import slicer
import vtk
from vtk.util import numpy_support

# Checks for tasks 297-346: more segmentation tasks (Segment Editor effects with other parameters, masking,
# segment management, representations, geometry, export and files).
# Expected results are computed from the fixture files or from the shapes the fixtures were generated with.

_e = runpy.run_path(str(Path(__file__).with_name("checkExtended.py")))
_b = runpy.run_path(str(Path(__file__).with_name("checkAdvancedB.py")))
close, fmt, matrix_array, read_volume, mask_set, node_volume, to_set = (
    _e[k] for k in ("close", "fmt", "matrix_array", "read_volume", "mask_set", "node_volume", "to_set"))
segment_set, segments_of, segment_named, same_mask, output_file, loaded_from = (
    _e[k] for k in ("segment_set", "segments_of", "segment_named", "same_mask", "output_file", "loaded_from"))
CT_M, CT_SHAPE, FIXED_M, FIXED_SHAPE = (_b[k] for k in ("CT_M", "CT_SHAPE", "FIXED_M", "FIXED_SHAPE"))
ct_grid, ball, ct_distance, blob_mask, ct_array, fixed_array, ct_set = (
    _b[k] for k in ("ct_grid", "ball", "ct_distance", "blob_mask", "ct_array", "fixed_array", "ct_set"))
dice, expect_dice, one_segment, overlap_sets, label_sets, seg_file_segments, text_of = (
    _b[k] for k in ("dice", "expect_dice", "one_segment", "overlap_sets", "label_sets", "seg_file_segments", "text_of"))

VOL = "vtkMRMLScalarVolumeNode"
LABEL = "vtkMRMLLabelMapVolumeNode"
SEG = "vtkMRMLSegmentationNode"
COARSE_M = np.array([[-2, 0, 0, -0.5], [0, -2, 0, -0.5], [0, 0, 2, 0.5], [0, 0, 0, 1]], float)   # mseg_coarse.nrrd, 24 x 24 x 16
COARSE_SHAPE = (16, 24, 24)
BLOB_NAMES = ("Blob A", "Blob B", "Blob C")


# --- helpers -----------------------------------------------------------------

def names_of(seg):
    return [s.GetName() for s in segments_of(seg)]


def segmentation_count(ctx, n):
    found = [s.GetName() for s in slicer.util.getNodesByClass(SEG)]
    return ctx.expect(len(found) == n, f"the scene has {len(found)} segmentations {found}, expected {n}")


def scene_segment(ctx, name):
    # the only segment with this name in the scene: (segmentation node, segment)
    found = [(seg, s) for seg in slicer.util.getNodesByClass(SEG) for s in segments_of(seg) if s.GetName() == name]
    if not ctx.expect(len(found) == 1, f"expected 1 segment named '{name}', found {len(found)}"):
        return None, None
    return found[0]


def unchanged(ctx, seg, expected):
    # segments that the task must leave alone: {name: voxel set}
    for name, voxels in expected.items():
        found = one_segment(ctx, seg, name)
        if found is not None:
            same_mask(ctx, found, voxels, f"'{name}' (must stay unchanged)")


def between(ctx, found, inner, outer, label):
    return ctx.expect(inner <= found and found <= outer,
                      f"{label}: {len(found)} voxels, {len(inner - found)} of the {len(inner)} required voxels missing, "
                      f"{len(found - outer)} voxels outside the allowed region of {len(outer)}")


def blob_set(name):
    return mask_set(blob_mask(name), FIXED_M)


def bone_mask(ctx):
    a = ct_array(ctx)
    return (a >= 300) & (a <= 800)


def read_nrrd(path):
    # (header, array indexed [..., k, j, i]) of a NRRD file with attached data, or None
    try:
        with open(path, "rb") as f:
            raw = f.read()
        head, _, data = raw.partition(b"\n\n")
        header = {}
        for line in head.decode("utf-8", errors="replace").splitlines()[1:]:
            if line.startswith("#") or ":" not in line:
                continue
            key, value = line.split(":", 1)
            header[key.strip()] = value.lstrip("=").strip()
        types = {"signed char": "i1", "int8": "i1", "int8_t": "i1", "uchar": "u1", "unsigned char": "u1", "uint8": "u1", "uint8_t": "u1",
                 "short": "i2", "short int": "i2", "signed short": "i2", "int16": "i2", "int16_t": "i2",
                 "ushort": "u2", "unsigned short": "u2", "uint16": "u2", "uint16_t": "u2",
                 "int": "i4", "signed int": "i4", "int32": "i4", "int32_t": "i4", "uint": "u4", "unsigned int": "u4", "uint32": "u4",
                 "float": "f4", "double": "f8"}
        if header.get("encoding") in ("gzip", "gz"):
            data = gzip.decompress(data)
        elif header.get("encoding") != "raw":
            return None
        order = ">" if header.get("endian") == "big" else "<"
        sizes = [int(s) for s in header["sizes"].split()]
        return header, np.frombuffer(data, order + types[header["type"]]).reshape(sizes[::-1])
    except Exception:
        return None


def islands(ctx):
    # the islands of islands_sizes.seg.nrrd as voxel sets, largest first
    from scipy import ndimage
    a = read_nrrd(ctx.path("islands_sizes.seg.nrrd"))[1]
    labels, n = ndimage.label(a > 0)
    sets = [ct_set(labels == i) for i in range(1, n + 1)]
    return sorted(sets, key=len, reverse=True), labels


def segment_voxels(segment):
    # (IJK indices of the segment's voxels, image-to-world matrix) of the segment's binary labelmap
    image = segment.GetRepresentation(slicer.vtkSegmentationConverter.GetBinaryLabelmapRepresentationName())
    if image is None or image.GetPointData().GetScalars() is None:
        return np.zeros((0, 3)), np.eye(4)
    m = vtk.vtkMatrix4x4()
    image.GetImageToWorldMatrix(m)
    e = image.GetExtent()
    dims = image.GetDimensions()
    array = numpy_support.vtk_to_numpy(image.GetPointData().GetScalars()).reshape(dims[2], dims[1], dims[0])
    return np.argwhere(array == segment.GetLabelValue())[:, ::-1] + [e[0], e[2], e[4]], matrix_array(m)


def world_points(ijk, M):
    return np.asarray(ijk, float) @ M[:3, :3].T + M[:3, 3]


def spacing_of(M):
    return np.linalg.norm(M[:3, :3], axis=0)


def geometry_matches(ctx, node, shape, M, label):
    if not ctx.expect(node.GetImageData() is not None, f"'{label}' is empty"):
        return False
    a, m = node_volume(node)
    return ctx.expect(a.shape == shape and np.allclose(m, M, atol=0.01),
                      f"'{label}' has {a.shape[::-1]} voxels and IJK to RAS matrix {m.round(2).tolist()}, expected {shape[::-1]} voxels and {M.tolist()}")


def label_sets_of(node):
    # {label value: voxel set} of a label map volume node
    a, m = node_volume(node)
    return {int(v): mask_set(a == v, m) for v in np.unique(a) if v != 0}


def surface_bounds_ok(bounds, lps_bounds, tol):
    # a surface file may be written in LPS (the default) or in RAS
    lps = np.array(lps_bounds, float)
    ras = np.array([-lps[1], -lps[0], -lps[3], -lps[2], lps[4], lps[5]])
    return bool(np.abs(np.array(bounds) - lps).max() <= tol or np.abs(np.array(bounds) - ras).max() <= tol)


# --- 297-302: threshold, grow from seeds, mask and crop -----------------------

# 297 — Maximum entropy threshold
def check_297(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    seg = ctx.one_node(SEG, "Auto Threshold")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Bright")
    if found is None:
        return
    # SimpleITK and Slicer's own threshold calculator (used by the Threshold effect) bin the histogram differently
    # and give slightly different thresholds; either is right
    import SimpleITK as sitk
    import vtkITK
    a = fixed_array(ctx)
    f = sitk.MaximumEntropyThresholdImageFilter()
    f.Execute(sitk.GetImageFromArray(a))
    image = vtk.vtkImageData()
    image.SetDimensions(a.shape[2], a.shape[1], a.shape[0])
    image.GetPointData().SetScalars(numpy_support.numpy_to_vtk(a.ravel(), deep=True))
    c = vtkITK.vtkITKImageThresholdCalculator()
    c.SetInputData(image)
    c.SetMethodToMaximumEntropy()
    c.Update()
    thresholds = sorted({float(f.GetThreshold()), float(c.GetThreshold())})
    best = max(dice(found, mask_set(a > t, FIXED_M)) for t in thresholds)
    ctx.expect(best >= 0.97, f"'Bright' has {len(found)} voxels, Dice {best:.3f} with the voxels above the maximum entropy threshold "
                             f"({' or '.join(f'{t:.0f}' for t in thresholds)}; {int((a > thresholds[-1]).sum())} to {int((a > thresholds[0]).sum())} voxels)")


# 298 — Air below the Otsu threshold
def check_298(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Air Segmentation")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Air")
    if found is not None:
        # Otsu's threshold lies between the air (-1000) and the lowest tissue value (50)
        same_mask(ctx, found, ct_set(ct_array(ctx) < 0), "Air")


# 299 — Two intensity ranges in one segment
def check_299(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Tissue Segmentation")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Soft And Metal")
    if found is not None:
        a = ct_array(ctx)
        same_mask(ctx, found, ct_set(((a >= 0) & (a <= 100)) | (a >= 1000)), "Soft And Metal")


# 300 — Threshold only the upper half
def check_300(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Upper Bone")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Bone Top")
    if found is not None:
        k, j, i = ct_grid()
        same_mask(ctx, found, ct_set(bone_mask(ctx) & (k >= 16)), "Bone Top")


# 301 — Grow two seeds and drop the background
def check_301(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = loaded_from(ctx, SEG, "ct_seeds.seg.nrrd")
    if seg is None:
        return
    ctx.expect(names_of(seg) == ["Bone"], f"the segmentation has segments {names_of(seg)}, expected only 'Bone'")
    found = one_segment(ctx, seg, "Bone")
    if found is not None:
        # the metal has no seed of its own; Grow from seeds gives it to 'Bone', its neighbor of the closest intensity
        a = ct_array(ctx)
        best = max(dice(found, ct_set(a == 600)), dice(found, ct_set(a >= 600)))
        ctx.expect(best >= 0.95, f"'Bone' has {len(found)} voxels, Dice {best:.3f} with the bone ({int((a == 600).sum())} voxels, "
                                 f"or {int((a >= 600).sum())} with the metal that has no seed)")


# 302 — Cut a structure out of the image
def check_302(ctx):
    image = loaded_from(ctx, VOL, "reg_fixed.nrrd")
    loaded_from(ctx, SEG, "blob_structures.seg.nrrd")
    out = ctx.one_node(VOL, "Blob B Crop")
    a = fixed_array(ctx)
    if image is not None:
        ctx.expect(np.array_equal(slicer.util.arrayFromVolume(image), a), "the original image was changed")
    if out is None or not ctx.expect(out.GetImageData() is not None, "'Blob B Crop' is empty"):
        return
    mask = blob_mask("Blob B")
    idx = np.argwhere(mask)
    lo, hi = idx.min(0), idx.max(0) + 1
    expected = np.where(mask, a, 0)[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
    M = FIXED_M.copy()
    M[:3, 3] = (FIXED_M @ [lo[2], lo[1], lo[0], 1])[:3]
    found, m = node_volume(out)
    if not ctx.expect(found.shape == expected.shape, f"'Blob B Crop' has {found.shape[::-1]} voxels, the bounding box of 'Blob B' has {expected.shape[::-1]}"):
        return
    ctx.expect(np.allclose(m, M, atol=0.01), f"'Blob B Crop' has IJK to RAS matrix {m.round(2).tolist()}, expected {M.tolist()} (same place as in the image)")
    wrong = int((found != expected).sum())
    ctx.expect(wrong == 0, f"{wrong} voxels of 'Blob B Crop' differ from the image with everything outside 'Blob B' set to 0")


# --- 303-306: margin, smoothing -----------------------------------------------

def distance_outside(mask):
    # distance in mm (1 mm voxels) of each voxel from the mask; 0 inside
    from scipy import ndimage
    return ndimage.distance_transform_edt(~mask)


# 303 — Grow one segment without touching the other
def check_303(ctx):
    seg = loaded_from(ctx, SEG, "overlap.seg.nrrd")
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A})
    found = one_segment(ctx, seg, "B")
    if found is not None:
        d = distance_outside(ball((16, 24, 27), 8))
        between(ctx, found, ct_set(d <= 2.0), ct_set(d <= 4.0), "'B' grown by 3 mm")


# 304 — Rim around a segment
def check_304(ctx):
    seg = ctx.one_node(SEG, "Label Segmentation")
    segmentation_count(ctx, 1)
    if seg is None:
        return
    big, small = label_sets(ctx)
    unchanged(ctx, seg, {"Segment_1": big, "Segment_2": small})
    found = one_segment(ctx, seg, "Rim")
    if found is not None:
        a = read_volume(ctx.path("labelmap.nrrd"), LABEL)[0]
        d = distance_outside(a == 1)
        ctx.expect(not (found & big), f"'Rim' contains {len(found & big)} voxels of 'Segment_1'")
        between(ctx, found, ct_set((d > 0) & (d <= 1.42)), ct_set((d > 0) & (d <= 3.0)), "'Rim' (2 mm layer around 'Segment_1')")


# 305 — Median smoothing of a noisy segment
def check_305(ctx):
    seg = loaded_from(ctx, SEG, "mseg_noisy.seg.nrrd")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Noisy")
    if found is None:
        return
    d = ct_distance((16, 24, 24))
    core = ct_set(d <= 7.5)
    ctx.expect(core <= found, f"{len(core - found)} voxels inside the ball are not in 'Noisy' (holes not filled)")
    specks = found - ct_set(d <= 10)
    ctx.expect(not specks, f"{len(specks)} voxels away from the ball are still in 'Noisy' (specks not removed)")
    expect_dice(ctx, found, ct_set(d <= 9), "'Noisy' against the clean ball", 0.95)


# 306 — Joint smoothing
def check_306(ctx):
    seg = loaded_from(ctx, SEG, "mseg_blocks.seg.nrrd")
    if seg is None:
        return
    k, j, i = ct_grid()
    box = (k >= 8) & (k <= 23) & (j >= 16) & (j <= 31)
    blocks = {"Block One": box & (i >= 12) & (i <= 23), "Block Two": box & (i >= 24) & (i <= 35)}
    # the 8 corners of the two boxes together: smoothing rounds them off
    union = blocks["Block One"] | blocks["Block Two"]
    corners = ct_set(union & ((k == 8) | (k == 23)) & ((j == 16) | (j == 31)) & ((i == 12) | (i == 35)))
    found = {}
    for name, mask in blocks.items():
        voxels = one_segment(ctx, seg, name)
        if voxels is None:
            continue
        found[name] = voxels
        from scipy import ndimage
        deep = ct_set(ndimage.binary_erosion(mask, iterations=3))
        ctx.expect(deep <= voxels, f"'{name}' lost {len(deep - voxels)} voxels deep inside the box")
        grown = ct_set(ndimage.binary_dilation(mask, iterations=1))
        ctx.expect(voxels <= grown, f"'{name}' has {len(voxels - grown)} voxels away from its box")
        expect_dice(ctx, voxels, ct_set(mask), name, 0.9)
        ctx.expect(not (voxels & corners), f"'{name}' still has {len(voxels & corners)} of its sharp corner voxels (not smoothed)")
    if len(found) == 2:
        both = found["Block One"] & found["Block Two"]
        ctx.expect(not both, f"the two segments overlap in {len(both)} voxels")
        # the middle of the shared face: still touching
        face = ct_set(box & (k >= 12) & (k <= 19) & (j >= 20) & (j <= 27) & ((i == 23) | (i == 24)))
        covered = found["Block One"] | found["Block Two"]
        ctx.expect(face <= covered, f"{len(face - covered)} voxels at the shared face are in neither segment (a gap opened)")


# --- 307-311: islands ---------------------------------------------------------

def island_task(ctx):
    seg = loaded_from(ctx, SEG, "islands_sizes.seg.nrrd")
    if seg is None:
        return None, None, None
    sets, labels = islands(ctx)
    return seg, sets, labels


# 307 — Keep the island at a point
def check_307(ctx):
    seg, sets, labels = island_task(ctx)
    if seg is None:
        return
    found = one_segment(ctx, seg, "TumorMask")
    if found is not None:
        same_mask(ctx, found, ct_set(labels == labels[4, 22, 6]), "'TumorMask' (the 40-voxel island at the point)")


# 308 — Remove the largest island
def check_308(ctx):
    seg, sets, labels = island_task(ctx)
    if seg is None:
        return
    found = one_segment(ctx, seg, "TumorMask")
    if found is not None:
        same_mask(ctx, found, set().union(*sets[1:]), "'TumorMask' (all islands but the largest)")


# 309 — Keep the two largest islands
def check_309(ctx):
    seg, sets, labels = island_task(ctx)
    if seg is None:
        return
    found = one_segment(ctx, seg, "TumorMask")
    if found is not None:
        same_mask(ctx, found, sets[0] | sets[1], "'TumorMask' (the two largest islands)")


# 310 — Split islands, dropping tiny ones
def check_310(ctx):
    seg, sets, labels = island_task(ctx)
    if seg is None:
        return
    found = [segment_set(s) for s in segments_of(seg)]
    sizes = sorted((len(s) for s in found), reverse=True)
    ctx.expect(sizes == [125, 40, 12, 6], f"segments have {sizes} voxels, expected one segment per island of at least 5 voxels: [125, 40, 12, 6]")
    expected = sets[0] | sets[1] | sets[2] | sets[3]
    same_mask(ctx, set().union(*found) if found else set(), expected, "the segments together")


# 311 — Move the largest island into its own segment
def check_311(ctx):
    seg, sets, labels = island_task(ctx)
    if seg is None:
        return
    ctx.expect(sorted(names_of(seg)) == ["Main", "TumorMask"], f"the segmentation has segments {names_of(seg)}, expected 'TumorMask' and 'Main'")
    main, rest = one_segment(ctx, seg, "Main"), one_segment(ctx, seg, "TumorMask")
    if main is not None:
        same_mask(ctx, main, sets[0], "'Main' (the largest island)")
    if rest is not None:
        same_mask(ctx, rest, set().union(*sets[1:]), "'TumorMask' (the other islands)")


# --- 312-315: logical operators ------------------------------------------------

def overlap_task(ctx, ct=False):
    if ct:
        loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    return loaded_from(ctx, SEG, "overlap.seg.nrrd")


# 312 — Overwrite a segment with a copy of another
def check_312(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    ctx.expect(sorted(names_of(seg)) == ["A", "B"], f"the segmentation has segments {names_of(seg)}, expected 'A' and 'B'")
    unchanged(ctx, seg, {"A": A})
    found = one_segment(ctx, seg, "B")
    if found is not None:
        same_mask(ctx, found, A, "'B' (a copy of 'A')")


# 313 — Voxels in exactly one of two segments
def check_313(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A, "B": B})
    found = one_segment(ctx, seg, "Either")
    if found is not None:
        same_mask(ctx, found, A ^ B, "Either")


# 314 — Clear a segment
def check_314(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    ctx.expect(sorted(names_of(seg)) == ["A", "B"], f"the segmentation has segments {names_of(seg)}, expected 'A' and 'B'")
    unchanged(ctx, seg, {"B": B})
    found = one_segment(ctx, seg, "A")
    if found is not None:
        ctx.expect(not found, f"'A' still has {len(found)} voxels")


# 315 — Fill a segment completely
def check_315(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A})
    found = one_segment(ctx, seg, "B")
    if found is not None:
        same_mask(ctx, found, ct_set(np.ones(CT_SHAPE, bool)), "'B' (the whole grid)")


# --- 316-318: hollow, fill between slices -------------------------------------

# 316 — Hollow around the surface
def check_316(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"B": B})
    found = one_segment(ctx, seg, "A")
    if found is None:
        return
    d = ct_distance((16, 24, 20))
    ctx.expect(not (found & ct_set(d <= 4.5)), "the inside of 'A' was not removed")
    ctx.expect(found <= ct_set(d <= 11.0), f"the shell has {len(found - ct_set(d <= 11.0))} voxels more than 3 mm outside the old surface")
    ring = ct_set((d > 6.7) & (d <= 9.3))
    ctx.expect(len(found & ring) >= 0.9 * len(ring), f"the shell covers {len(found & ring)} of the {len(ring)} voxels within 1.3 mm of the old surface")
    outside = found - A
    ctx.expect(len(outside) >= 500, f"the shell has only {len(outside)} voxels outside the old surface; a medial shell extends to both sides")


# 317 — Wall around a segment
def check_317(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A, "B": B})
    found = one_segment(ctx, seg, "A Wall")
    if found is None:
        return
    d = ct_distance((16, 24, 20))
    ctx.expect(not (found & ct_set(d <= 7.0)), f"'A Wall' has {len(found & ct_set(d <= 7.0))} voxels inside 'A'")
    ctx.expect(found <= ct_set(d <= 11.0), f"'A Wall' has {len(found - ct_set(d <= 11.0))} voxels more than 3 mm outside 'A'")
    ring = ct_set((d > 8.3) & (d <= 9.5))
    ctx.expect(len(found & ring) >= 0.9 * len(ring), f"'A Wall' covers {len(found & ring)} of the {len(ring)} voxels just outside 'A'")


# 318 — Two discs and fill between them
def check_318(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Interp")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Tube")
    if found is None:
        return
    k, j, i = ct_grid()
    r = np.sqrt((j - 24) ** 2 + (i - 24) ** 2)
    discs = ct_set((r <= 5.5) & ((k == 8) | (k == 24)))
    ctx.expect(discs <= found, f"{len(discs - found)} voxels of the two discs are missing from 'Tube'")
    allowed = ct_set((r <= 7.0) & (k >= 8) & (k <= 24))
    ctx.expect(found <= allowed, f"'Tube' has {len(found - allowed)} voxels outside the tube between S = 8 and S = 24")
    inside = ct_set((r <= 5.5) & (k > 8) & (k < 24))
    ctx.expect(len(found & inside) >= 0.9 * len(inside), f"only {len(found & inside)} of the {len(inside)} voxels between the two discs were filled")


# --- 319-324: mask volume, cutting with shapes ---------------------------------

# 319 — Blank out a segment in the image
def check_319(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    loaded_from(ctx, SEG, "overlap.seg.nrrd")
    out = ctx.one_node(VOL, "CT Hole")
    if ct is None or out is None:
        return
    a = ct_array(ctx)
    ctx.expect(np.array_equal(slicer.util.arrayFromVolume(ct), a), "the original CT was changed")
    if geometry_matches(ctx, out, CT_SHAPE, CT_M, "CT Hole"):
        wrong = int((slicer.util.arrayFromVolume(out) != np.where(ball((16, 24, 20), 8), 0, a)).sum())
        ctx.expect(wrong == 0, f"{wrong} voxels of 'CT Hole' differ from the CT with everything inside 'A' set to 0")


# 320 — Binary mask volume from a segment
def check_320(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    loaded_from(ctx, SEG, "overlap.seg.nrrd")
    out = ctx.one_node(VOL, "A Mask")
    if out is not None and geometry_matches(ctx, out, CT_SHAPE, CT_M, "A Mask"):
        found = slicer.util.arrayFromVolume(out)
        wrong = int((found != np.where(ball((16, 24, 20), 8), 255, 0)).sum())
        ctx.expect(wrong == 0, f"{wrong} voxels of 'A Mask' are not 255 inside 'A' and 0 outside (values found: {np.unique(found)[:6].tolist()})")


# 321 — Cut a spherical hole
def check_321(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"B": B})
    found = one_segment(ctx, seg, "A")
    if found is not None:
        d = ct_distance((16, 24, 20))
        ctx.expect(found <= A, f"'A' gained {len(found - A)} voxels")
        ctx.expect(not (found & ct_set(d < 4.5)), f"{len(found & ct_set(d < 4.5))} voxels within 5 mm of the point are still in 'A'")
        keep = A & ct_set(d > 5.5)
        ctx.expect(keep <= found, f"{len(keep - found)} voxels of 'A' farther than 5 mm from the point were removed")


# 322 — Split a segment into left and right halves
def check_322(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A, "B": B})
    for name, part in (("A Right", {p for p in A if p[0] > -19.5}), ("A Left", {p for p in A if p[0] < -19.5})):
        found = one_segment(ctx, seg, name)
        if found is not None:
            same_mask(ctx, found, part, name)


# 323 — Keep the part above a plane
def check_323(ctx):
    seg = overlap_task(ctx)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A})
    found = one_segment(ctx, seg, "B")
    if found is not None:
        same_mask(ctx, found, {p for p in B if p[2] > 15.5}, "'B' (the part above S = 15.5)")


# 324 — Cylinder-shaped segment
def check_324(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Rod Segmentation")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Rod")
    if found is not None:
        k, j, i = ct_grid()
        r = np.sqrt((j - 24) ** 2 + (i - 24) ** 2)
        between(ctx, found, ct_set((r <= 3.5) & (k >= 6) & (k <= 24)), ct_set((r <= 4.5) & (k >= 5) & (k <= 25)), "'Rod' (cylinder of radius 4 mm, S from 5 to 25)")


# --- 325-327: masking settings ------------------------------------------------

# 325 — Add a threshold segment that may overlap
def check_325(ctx):
    seg = overlap_task(ctx, ct=True)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"A": A, "B": B})
    found = one_segment(ctx, seg, "Bone")
    if found is not None:
        same_mask(ctx, found, ct_set(bone_mask(ctx)), "Bone")


# 326 — Add a threshold segment that overwrites the others
def check_326(ctx):
    seg = overlap_task(ctx, ct=True)
    if seg is None:
        return
    A, B = overlap_sets()
    bone = ct_set(bone_mask(ctx))
    for name, expected in (("Bone", bone), ("A", A - bone), ("B", B - bone)):
        found = one_segment(ctx, seg, name)
        if found is not None:
            same_mask(ctx, found, expected, f"'{name}'" + ("" if name == "Bone" else " (without the bone voxels)"))


# 327 — Grow only into soft tissue
def check_327(ctx):
    seg = overlap_task(ctx, ct=True)
    if seg is None:
        return
    A, B = overlap_sets()
    unchanged(ctx, seg, {"B": B})
    found = one_segment(ctx, seg, "A")
    if found is None:
        return
    tissue = ct_set(ct_array(ctx) >= 0)
    d = distance_outside(ball((16, 24, 20), 8))
    ctx.expect(A <= found, f"'A' lost {len(A - found)} of its voxels")
    added = found - A
    ctx.expect(added <= tissue, f"'A' grew into {len(added - tissue)} voxels below 0 (air)")
    must = ct_set(d <= 2.0) & tissue
    ctx.expect(must <= found, f"{len(must - found)} tissue voxels within 2 mm of 'A' were not added")
    ctx.expect(found <= ct_set(d <= 4.0), f"'A' grew by more than 3 mm ({len(found - ct_set(d <= 4.0))} voxels farther than 4 mm)")


# --- 328-334: segment management ------------------------------------------------

def blob_task(ctx, export=None):
    return loaded_from(ctx, SEG, "blob_structures.seg.nrrd", export)


# 328 — Reorder segments
def check_328(ctx):
    seg = blob_task(ctx)
    if seg is None:
        return
    ctx.expect(names_of(seg) == ["Blob C", "Blob B", "Blob A"], f"the segments are in the order {names_of(seg)}, expected ['Blob C', 'Blob B', 'Blob A']")
    unchanged(ctx, seg, {name: blob_set(name) for name in BLOB_NAMES})


# 329 — Clean up a segment list
def check_329(ctx):
    seg = loaded_from(ctx, SEG, "ct_seeds4.seg.nrrd")
    if seg is None:
        return
    ctx.expect(sorted(names_of(seg)) == ["Bone", "Implant"], f"the segmentation has segments {names_of(seg)}, expected 'Bone' and 'Implant'")
    unchanged(ctx, seg, {"Bone": ct_set(ball((16, 24, 24), 2.5)), "Implant": ct_set(ball((16, 20, 14), 1.8))})


# 330 — Move a segment to another segmentation
def check_330(ctx):
    source = overlap_task(ctx)
    target = ctx.one_node(SEG, "Label Segmentation")
    segmentation_count(ctx, 2)
    A, B = overlap_sets()
    big, small = label_sets(ctx)
    if source is not None:
        ctx.expect(names_of(source) == ["A"], f"the segmentation loaded from overlap.seg.nrrd has segments {names_of(source)}, expected only 'A'")
        unchanged(ctx, source, {"A": A})
    if target is not None and target is not source:
        ctx.expect(sorted(names_of(target)) == ["B", "Segment_1", "Segment_2"], f"'Label Segmentation' has segments {names_of(target)}, expected 'Segment_1', 'Segment_2' and 'B'")
        unchanged(ctx, target, {"B": B, "Segment_1": big, "Segment_2": small})
    else:
        ctx.expect(target is None, "'Label Segmentation' is the segmentation loaded from overlap.seg.nrrd")


# 331 — Set the terminology of a segment
def check_331(ctx):
    seg = ctx.one_node(SEG, "Label Segmentation")
    segmentation_count(ctx, 1)
    if seg is None:
        return
    big, small = label_sets(ctx)
    ctx.expect(sorted(names_of(seg)) == ["Liver", "Segment_2"], f"the segmentation has segments {names_of(seg)}, expected 'Liver' and 'Segment_2'")
    segment = segment_named(ctx, seg, "Liver")
    if segment is None:
        return
    same_mask(ctx, segment_set(segment), big, "'Liver' (the former 'Segment_1')")
    entry = vtk.reference("")
    segment.GetTag(slicer.vtkSegment.GetTerminologyEntryTagName(), entry)
    entry = str(entry)
    ctx.expect("10200004" in entry and "Liver" in entry, f"the terminology entry of the segment is '{entry}', expected the type Liver (SCT 10200004)")
    ctx.expect("123037004" in entry and "Anatomical Structure" in entry, f"the terminology entry of the segment is '{entry}', expected the category Anatomical Structure (SCT 123037004)")


# 332 — Segment status
def check_332(ctx):
    seg = blob_task(ctx)
    if seg is None:
        return
    logic = slicer.vtkSlicerSegmentationsModuleLogic
    names = {logic.NotStarted: "not started", logic.InProgress: "in progress", logic.Completed: "completed", logic.Flagged: "flagged"}
    for name, expected in (("Blob A", logic.Completed), ("Blob B", logic.Flagged), ("Blob C", logic.NotStarted)):
        segment = segment_named(ctx, seg, name)
        if segment is not None:
            status = logic.GetSegmentStatus(segment)
            ctx.expect(status == expected, f"the status of '{name}' is {names.get(status, status)}, expected {names[expected]}")
    unchanged(ctx, seg, {name: blob_set(name) for name in BLOB_NAMES})


# 333 — Name segments by size
def check_333(ctx):
    seg = ctx.one_node(SEG, "Label Segmentation")
    segmentation_count(ctx, 1)
    if seg is None:
        return
    big, small = label_sets(ctx)
    ctx.expect(sorted(names_of(seg)) == ["Large", "Small"], f"the segmentation has segments {names_of(seg)}, expected 'Large' and 'Small'")
    unchanged(ctx, seg, {"Large": big, "Small": small})


# 334 — Collect segments from two segmentations
def check_334(ctx):
    first = overlap_task(ctx)
    second = ctx.one_node(SEG, "Label Segmentation")
    merged = ctx.one_node(SEG, "Merged")
    segmentation_count(ctx, 3)
    A, B = overlap_sets()
    big, small = label_sets(ctx)
    if first is not None:
        ctx.expect(sorted(names_of(first)) == ["A", "B"], f"the segmentation loaded from overlap.seg.nrrd now has segments {names_of(first)}")
    if second is not None:
        ctx.expect(sorted(names_of(second)) == ["Segment_1", "Segment_2"], f"'Label Segmentation' now has segments {names_of(second)}")
    if merged is not None:
        ctx.expect(sorted(names_of(merged)) == ["A", "B", "Segment_1", "Segment_2"], f"'Merged' has segments {names_of(merged)}, expected 'A', 'B', 'Segment_1' and 'Segment_2'")
        unchanged(ctx, merged, {"A": A, "B": B, "Segment_1": big, "Segment_2": small})


# --- 335-339: representations, export, import -----------------------------------

# 335 — Decimated closed surface
def check_335(ctx):
    seg = blob_task(ctx)
    if seg is None:
        return
    value = seg.GetSegmentation().GetConversionParameter("Decimation factor")
    try:
        ok = abs(float(value) - 0.5) < 1e-6
    except ValueError:
        ok = False
    ctx.expect(ok, f"conversion parameter 'Decimation factor' is '{value}', expected 0.5")
    name = slicer.vtkSegmentationConverter.GetSegmentationClosedSurfaceRepresentationName()
    # marching cubes on these ellipsoids gives 2 triangles per surface voxel face or more; half of them stay after decimation
    limits = {"Blob A": 1500, "Blob B": 1300, "Blob C": 500}
    for segment in segments_of(seg):
        surface = segment.GetRepresentation(name)
        if not ctx.expect(surface is not None and surface.GetNumberOfPoints() > 10, f"segment '{segment.GetName()}' has no closed surface"):
            continue
        limit = limits.get(segment.GetName())
        if limit:
            ctx.expect(surface.GetNumberOfCells() <= limit, f"the surface of '{segment.GetName()}' has {surface.GetNumberOfCells()} cells; it was not decimated (expected at most {limit})")
    ctx.expect(sorted(names_of(seg)) == list(BLOB_NAMES), f"the segmentation has segments {names_of(seg)}")


# 336 — Label map with chosen label values
def check_336(ctx):
    blob_task(ctx)
    lab = ctx.one_node(LABEL, "Blob Labels")
    if lab is None or not ctx.expect(lab.GetImageData() is not None, "'Blob Labels' is empty"):
        return
    found = label_sets_of(lab)
    ctx.expect(sorted(found) == [10, 20, 30], f"'Blob Labels' has the label values {sorted(found)}, expected [10, 20, 30]")
    for name, value in zip(BLOB_NAMES, (10, 20, 30)):
        if value in found:
            same_mask(ctx, found[value], blob_set(name), f"label {value} ('{name}')")


# 337 — Export two segments on a reference grid
def check_337(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    blob_task(ctx)
    lab = ctx.one_node(LABEL, "BC Labels")
    if lab is None or not geometry_matches(ctx, lab, FIXED_SHAPE, FIXED_M, "BC Labels"):
        return
    found = list(label_sets_of(lab).values())
    if not ctx.expect(len(found) == 2, f"'BC Labels' has {len(found)} label values, expected 2"):
        return
    found.sort(key=len, reverse=True)
    same_mask(ctx, found[0], blob_set("Blob B"), "the larger label ('Blob B')")
    same_mask(ctx, found[1], blob_set("Blob C"), "the smaller label ('Blob C')")


# 338 — Import a label map with segment names
def check_338(ctx):
    lab = ctx.one_node(LABEL, "Labels")
    seg = ctx.one_node(SEG, "From Labels")
    segmentation_count(ctx, 1)
    big, small = label_sets(ctx)
    if lab is not None and ctx.expect(lab.GetImageData() is not None, "'Labels' is empty"):
        counts = np.bincount(slicer.util.arrayFromVolume(lab).ravel().astype(np.int64)).tolist()
        ctx.expect(counts[1:] == [733, 93], f"'Labels' has label counts {counts[1:6]}, expected [733, 93] as in labelmap.nrrd")
    if seg is not None:
        ctx.expect(sorted(names_of(seg)) == ["Core", "Satellite"], f"'From Labels' has segments {names_of(seg)}, expected 'Core' and 'Satellite'")
        for name, expected in (("Core", big), ("Satellite", small)):
            found = one_segment(ctx, seg, name)
            if found is not None:
                same_mask(ctx, found, expected, name)


def obj_vertices(path):
    points = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("v "):
                try:
                    points.append([float(x) for x in line.split()[1:4]])
                except ValueError:
                    pass
    return np.array(points)


# 339 — One OBJ file per segment
def check_339(ctx):
    blob_task(ctx)
    blobs = _b["BLOBS"]
    for name in BLOB_NAMES:
        path = output_file(ctx, f"blobs/{name}.obj")
        if not path:
            continue
        p = obj_vertices(path)
        if not ctx.expect(len(p) >= 20, f"outputs/blobs/{name}.obj has {len(p)} vertices"):
            continue
        c, r = blobs[name]   # center and radii in RAS
        bounds = np.array([p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max()])
        lps = [-c[0] - r[0], -c[0] + r[0], -c[1] - r[1], -c[1] + r[1], c[2] - r[2], c[2] + r[2]]
        ctx.expect(surface_bounds_ok(bounds, lps, 1.6),
                   f"outputs/blobs/{name}.obj spans {bounds.round(1).tolist()}, expected the ellipsoid of '{name}': {lps} in LPS (or its mirror in RAS)")


# --- 340-343: geometry ---------------------------------------------------------

# 340 — Threshold on a finer grid
def check_340(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Fine Segmentation")
    if seg is None:
        return
    segment = segment_named(ctx, seg, "Bone")
    if segment is None:
        return
    ijk, M = segment_voxels(segment)
    spacing = spacing_of(M)
    ctx.expect(np.allclose(spacing, 0.5, atol=0.01), f"the labelmap of 'Bone' has spacing {spacing.round(3).tolist()}, expected 0.5 mm")
    if not ctx.expect(len(ijk) > 0, "'Bone' is empty"):
        return
    volume = len(ijk) * float(np.prod(spacing))
    expected = float(bone_mask(ctx).sum())
    ctx.expect(abs(volume - expected) <= 0.15 * expected, f"'Bone' has a volume of {volume:.0f} mm3, expected about {expected:.0f} mm3")
    center = world_points(ijk, M).mean(0)
    ctx.expect(np.abs(center - (-24, -24, 16)).max() <= 1.5, f"'Bone' is centered at {fmt(center)}, expected about (-24, -24, 16)")


def coarse_ball(ctx, points, count, voxel_volume, center, label):
    # a ball of radius 8 mm resampled to 2 mm voxels: on the coarse grid, inside the ball, about the same volume
    index = (points - COARSE_M[:3, 3]) / np.diag(COARSE_M)[:3]
    ctx.expect(np.abs(index - index.round()).max() <= 0.02, f"the voxels of {label} are not on the grid of 'Coarse CT'")
    far = int((np.linalg.norm(points - center, axis=1) > 8 + 1.8).sum())
    ctx.expect(far == 0, f"{far} voxels of {label} lie outside the original segment")
    volume, expected = count * voxel_volume, 4 / 3 * np.pi * 8 ** 3
    ctx.expect(abs(volume - expected) <= 0.15 * expected, f"{label} has a volume of {volume:.0f} mm3, expected about {expected:.0f} mm3")


# 341 — Export a segment on a coarser grid
def check_341(ctx):
    loaded_from(ctx, VOL, "mseg_coarse.nrrd")
    overlap_task(ctx)
    lab = ctx.one_node(LABEL, "A Coarse")
    if lab is None or not geometry_matches(ctx, lab, COARSE_SHAPE, COARSE_M, "A Coarse"):
        return
    a = slicer.util.arrayFromVolume(lab)
    if not ctx.expect(len(np.unique(a)) == 2, f"'A Coarse' has the values {np.unique(a)[:6].tolist()}, expected 0 and one label"):
        return
    ijk = np.argwhere(a > 0)[:, ::-1]
    coarse_ball(ctx, world_points(ijk, COARSE_M), len(ijk), 8.0, (-20, -24, 16), "'A Coarse'")


# 342 — Resample a segmentation to another grid
def check_342(ctx):
    loaded_from(ctx, VOL, "mseg_coarse.nrrd")
    seg = overlap_task(ctx)
    if seg is None:
        return
    ctx.expect(sorted(names_of(seg)) == ["A", "B"], f"the segmentation has segments {names_of(seg)}, expected 'A' and 'B'")
    for name, center in (("A", (-20, -24, 16)), ("B", (-27, -24, 16))):
        segment = segment_named(ctx, seg, name)
        if segment is None:
            continue
        ijk, M = segment_voxels(segment)
        spacing = spacing_of(M)
        if not ctx.expect(np.allclose(spacing, 2.0, atol=0.01), f"the labelmap of '{name}' has spacing {spacing.round(3).tolist()}, expected 2 mm"):
            continue
        if ctx.expect(len(ijk) > 0, f"'{name}' is empty"):
            coarse_ball(ctx, world_points(ijk, M), len(ijk), float(np.prod(spacing)), center, f"'{name}'")


# 343 — Reference geometry from another volume
def check_343(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    seg = ctx.one_node(SEG, "Label Segmentation")
    segmentation_count(ctx, 1)
    if seg is None:
        return
    big, small = label_sets(ctx)
    unchanged(ctx, seg, {"Segment_1": big, "Segment_2": small})
    text = seg.GetSegmentation().GetConversionParameter(slicer.vtkSegmentationConverter.GetReferenceImageGeometryParameterName())
    try:
        numbers = [float(x) for x in text.split(";") if x.strip()]
    except ValueError:
        numbers = []
    ok = (len(numbers) == 22 and np.allclose(np.array(numbers[:16]).reshape(4, 4), FIXED_M, atol=0.01)
          and [int(n) for n in numbers[16:]] == [0, 63, 0, 63, 0, 47])
    ctx.expect(ok, f"the reference image geometry is '{text}', expected the geometry of reg_fixed.nrrd "
                   f"(matrix {FIXED_M.tolist()}, extent 0 63 0 63 0 47)")


# --- 344-346: files -------------------------------------------------------------

# 344 — Edit a segmentation and save it
def check_344(ctx):
    seg = blob_task(ctx, "blobs_edit.seg.nrrd")
    if seg is not None:
        ctx.expect(sorted(names_of(seg)) == ["Blob B", "Lesion"], f"the segmentation has segments {names_of(seg)}, expected 'Lesion' and 'Blob B'")
        unchanged(ctx, seg, {"Lesion": blob_set("Blob A"), "Blob B": blob_set("Blob B")})
    path = output_file(ctx, "blobs_edit.seg.nrrd")
    if not path:
        return
    names = sorted(n.strip() for n in seg_file_segments(path))
    ctx.expect(names == ["Blob B", "Lesion"], f"outputs/blobs_edit.seg.nrrd holds segments {names}, expected 'Lesion' and 'Blob B'")
    data = read_nrrd(path)
    if ctx.expect(data is not None, "outputs/blobs_edit.seg.nrrd can't be read as a NRRD file"):
        counts = sorted(np.bincount(data[1].ravel().astype(np.int64))[1:].tolist(), reverse=True)
        counts = [c for c in counts if c]
        expected = [int(blob_mask("Blob A").sum()), int(blob_mask("Blob B").sum())]
        ctx.expect(counts == expected, f"outputs/blobs_edit.seg.nrrd has labels with {counts} voxels, expected {expected}")


# 345 — Two segments in one STL file
def check_345(ctx):
    overlap_task(ctx)
    path = output_file(ctx, "overlap_merged.stl")
    files = sorted(f for _, _, names in os.walk(ctx.path("outputs")) for f in names if f.lower().endswith(".stl"))
    ctx.expect(files == ["overlap_merged.stl"], f"the outputs folder holds the STL files {files}, expected only overlap_merged.stl")
    if not path:
        return
    reader = vtk.vtkSTLReader()
    reader.SetFileName(path)
    reader.Update()
    mesh = reader.GetOutput()
    if not ctx.expect(mesh.GetNumberOfCells() >= 100, f"outputs/overlap_merged.stl has {mesh.GetNumberOfCells()} triangles"):
        return
    # 'A' spans i = 12..28 and 'B' i = 19..35 (j = 16..32, k = 8..24); voxel borders are half a voxel farther out
    lps = [11.5, 35.5, 15.5, 32.5, 7.5, 24.5]
    ctx.expect(surface_bounds_ok(mesh.GetBounds(), lps, 1.5),
               f"the surface in outputs/overlap_merged.stl spans {[round(b, 1) for b in mesh.GetBounds()]}, expected 'A' and 'B' together: {lps} in LPS (or its mirror in RAS)")


# 346 — Label map file with its color table
def check_346(ctx):
    blob_task(ctx)
    path = output_file(ctx, "blob_labels.nrrd")
    table = output_file(ctx, "blob_colors.ctbl")
    sizes = {name: int(blob_mask(name).sum()) for name in BLOB_NAMES}
    counts = {}
    if path:
        data = read_nrrd(path)
        if ctx.expect(data is not None and data[1].ndim == 3, "outputs/blob_labels.nrrd can't be read as a 3D NRRD file"):
            counts = {v: c for v, c in enumerate(np.bincount(data[1].ravel().astype(np.int64)).tolist()) if v and c}
            ctx.expect(sorted(counts.values()) == sorted(sizes.values()),
                       f"outputs/blob_labels.nrrd has labels with {counts} voxels, expected the three blobs: {sizes}")
    if table:
        rows = {}   # color name -> index
        for line in text_of(table).splitlines():
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("#") and parts[0].isdigit():
                rows[" ".join(parts[1:-4] if len(parts) >= 6 else parts[1:]).replace("_", " ")] = int(parts[0])
        for name in BLOB_NAMES:
            if ctx.expect(name in rows, f"outputs/blob_colors.ctbl has no color named '{name}' (names: {list(rows)[:8]})") and counts:
                ctx.expect(counts.get(rows[name]) == sizes[name],
                           f"the color table gives '{name}' the label {rows[name]}, which has {counts.get(rows[name], 0)} voxels in the label map, expected {sizes[name]}")


CHECKS = {str(i): globals()[f"check_{i}"] for i in range(297, 347)}
