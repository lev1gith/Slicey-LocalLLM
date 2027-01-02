import os
import re
import runpy
from pathlib import Path

import numpy as np
import slicer
import vtk

# Checks for tasks 147-196: segmentation (147-171) and quantification (172-196).
# Expected values are computed from the fixture files or from the shapes that the fixtures were
# generated with (see the constants below).

_h = runpy.run_path(str(Path(__file__).with_name("checkExtended.py")))
close, fmt, matrix_array, read_volume, mask_set = (_h[k] for k in ("close", "fmt", "matrix_array", "read_volume", "mask_set"))
segment_set, segments_of, segment_named, same_mask, output_file, numbers_in = (
    _h[k] for k in ("segment_set", "segments_of", "segment_named", "same_mask", "output_file", "numbers_in"))
loaded_from, control_points = (_h[k] for k in ("loaded_from", "control_points"))

VOL = "vtkMRMLScalarVolumeNode"
SEG = "vtkMRMLSegmentationNode"
POINTS = "vtkMRMLMarkupsFiducialNode"

CT_M = np.array([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)   # benchmark_ct.nrrd, 48 x 48 x 32
CT_SHAPE = (32, 48, 48)
FIXED_M = np.array([[-1, 0, 0, 32], [0, -1, 0, 32], [0, 0, 1, -24], [0, 0, 0, 1]], float)   # reg_fixed.nrrd, 64 x 64 x 48
FIXED_SHAPE = (48, 64, 64)
BLOBS = {"Blob A": ((10, 6, 4), (7, 7, 7)), "Blob B": ((-9, -5, -3), (6, 9, 5)), "Blob C": ((-6, 10, 8), (4, 4, 4))}


def ct_grid():
    return np.meshgrid(np.arange(32), np.arange(48), np.arange(48), indexing="ij")   # k, j, i


def ball(c, r):
    k, j, i = ct_grid()
    return (k - c[0]) ** 2 + (j - c[1]) ** 2 + (i - c[2]) ** 2 <= r * r


def ct_distance(c):
    k, j, i = ct_grid()
    return np.sqrt((k - c[0]) ** 2 + (j - c[1]) ** 2 + (i - c[2]) ** 2)


def blob_mask(name):
    c, r = BLOBS[name]
    k, j, i = np.meshgrid(np.arange(48), np.arange(64), np.arange(64), indexing="ij")
    R, A, S = 32 - i, 32 - j, k - 24
    return ((R - c[0]) / r[0]) ** 2 + ((A - c[1]) / r[1]) ** 2 + ((S - c[2]) / r[2]) ** 2 <= 1


def ct_array(ctx):
    return read_volume(ctx.path("benchmark_ct.nrrd"))[0]


def fixed_array(ctx):
    return read_volume(ctx.path("reg_fixed.nrrd"))[0]


def ct_set(mask):
    return mask_set(mask, CT_M)


def dice(a, b):
    return 2 * len(a & b) / max(len(a) + len(b), 1)


def expect_dice(ctx, found, expected, label, limit):
    d = dice(found, expected)
    return ctx.expect(d >= limit, f"{label}: {len(found)} voxels, Dice {d:.3f} with the expected {len(expected)} voxels (needs {limit})")


def one_segment(ctx, seg, name):
    segment = segment_named(ctx, seg, name)
    return segment_set(segment) if segment is not None else None


def named_or_loaded(ctx, fixture):
    return loaded_from(ctx, SEG, fixture)


def text_of(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def has_number(ctx, name, expected, tol, what):
    path = output_file(ctx, name)
    if not path:
        return False
    found = numbers_in(path)
    return ctx.expect(any(abs(n - expected) <= tol for n in found), f"outputs/{name} has {found[:8]}, expected {what} {expected:.4g}")


def numbers_in_order(found, expected, tol):
    i = 0
    for n in found:
        if i < len(expected) and abs(n - expected[i]) <= tol:
            i += 1
    return i == len(expected)


def seed_truth(ctx):
    a = ct_array(ctx)
    return {"Bone": ct_set(a == 600), "Metal": ct_set(a == 1200), "Soft Tissue": ct_set(a == 50), "Air": ct_set(a == -1000)}


def grown_ct_seeds(ctx, seg):
    truth = seed_truth(ctx)
    for name in ("Bone", "Metal", "Soft Tissue", "Air"):
        found = one_segment(ctx, seg, name)
        if found is not None:
            expect_dice(ctx, found, truth[name], name, 0.95)


def grown_blob(ctx, seg):
    found = one_segment(ctx, seg, "Blob")
    if found is None:
        return None
    expect_dice(ctx, found, mask_set(blob_mask("Blob A"), FIXED_M), "Blob", 0.9)
    return found


# --- 147-171: segmentation ---------------------------------------------------

# 147 — Grow from seeds
def check_147(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = named_or_loaded(ctx, "ct_seeds4.seg.nrrd")
    if seg is not None:
        grown_ct_seeds(ctx, seg)


# 148 — Grow a seed into a blob
def check_148(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    seg = named_or_loaded(ctx, "blob_seeds.seg.nrrd")
    if seg is not None:
        grown_blob(ctx, seg)


# 149 — Make seeds and grow them
def check_149(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Seeded")
    if seg is None:
        return
    truth = seed_truth(ctx)
    for name in ("Bone", "Metal"):
        found = one_segment(ctx, seg, name)
        if found is not None:
            expect_dice(ctx, found, truth[name], name, 0.95)
    segment_named(ctx, seg, "Other")


def seg_file_segments(path):
    # segment names from the header of a .seg.nrrd file
    with open(path, "rb") as f:
        header = f.read(20000).split(b"\n\n")[0].decode("utf-8", errors="replace")
    return re.findall(r"Segment\d+_Name:=(.*)", header)


# 150 — Grow seeds and save the segmentation
def check_150(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = named_or_loaded_or_saved(ctx, "ct_seeds4.seg.nrrd", "grown.seg.nrrd")
    if seg is not None:
        grown_ct_seeds(ctx, seg)
    path = output_file(ctx, "grown.seg.nrrd")
    if path:
        names = [n.strip() for n in seg_file_segments(path)]
        ctx.expect(sorted(names) == ["Air", "Bone", "Metal", "Soft Tissue"], f"outputs/grown.seg.nrrd holds segments {names}")


def named_or_loaded_or_saved(ctx, fixture, export):
    return loaded_from(ctx, SEG, fixture, export)


# 151 — Grow a blob and report its volume
def check_151(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    seg = named_or_loaded(ctx, "blob_seeds.seg.nrrd")
    if seg is None:
        return
    found = grown_blob(ctx, seg)
    if found is not None:
        cm3 = len(found) / 1000.0
        has_number(ctx, "blob_volume.txt", cm3, 0.03 * cm3 + 0.001, "the volume of 'Blob' in cm3,")


# 152 — Fill between slices
def check_152(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = named_or_loaded(ctx, "slices.seg.nrrd")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Sparse")
    if found is None:
        return
    k, j, i = ct_grid()
    drawn = np.zeros(CT_SHAPE, bool)
    for z, r in ((6, 8), (14, 5), (22, 8)):
        drawn[z] = (j[z] - 24) ** 2 + (i[z] - 24) ** 2 <= r * r
    ctx.expect(ct_set(drawn) <= found, "voxels of the drawn slices are missing from 'Sparse'")
    between = {p for p in found if 6 < p[2] < 22 and p[2] not in (14,)}
    ctx.expect(len(between) >= 1200, f"only {len(between)} voxels were filled in between the drawn slices")
    ctx.expect(all(6 <= p[2] <= 22 for p in found), "'Sparse' has voxels outside the range of the drawn slices")
    ctx.expect(len(found) <= 3400, f"'Sparse' has {len(found)} voxels, more than an interpolation between the slices can give")


# 153 — Hollow a segment
def check_153(ctx):
    seg = named_or_loaded(ctx, "overlap.seg.nrrd")
    if seg is None:
        return
    found = one_segment(ctx, seg, "A")
    if found is None:
        return
    d = ct_distance((16, 24, 20))
    ctx.expect(found <= ct_set(d <= 8.0), "the shell has voxels outside the original segment")
    ctx.expect(not (found & ct_set(d <= 4.5)), "the inside of the segment was not removed")
    rim = ct_set((d > 7.0) & (d <= 8.0))
    ctx.expect(len(found & rim) >= 0.9 * len(rim), f"the shell is missing {len(rim - found)} of the {len(rim)} outer voxels of the segment")
    other = one_segment(ctx, seg, "B")
    if other is not None:
        same_mask(ctx, other, ct_set(ball((16, 24, 27), 8)), "B")


def overlap_sets():
    return ct_set(ball((16, 24, 20), 8)), ct_set(ball((16, 24, 27), 8))


# 154 — Subtract one segment from another
def check_154(ctx):
    seg = named_or_loaded(ctx, "overlap.seg.nrrd")
    if seg is None:
        return
    A, B = overlap_sets()
    a, b = one_segment(ctx, seg, "A"), one_segment(ctx, seg, "B")
    if a is not None:
        same_mask(ctx, a, A - B, "A")
    if b is not None:
        same_mask(ctx, b, B, "B")


# 155 — Intersection of two segments
def check_155(ctx):
    seg = named_or_loaded(ctx, "overlap.seg.nrrd")
    if seg is None:
        return
    A, B = overlap_sets()
    for name, expected in (("A", A), ("B", B), ("Both", A & B)):
        found = one_segment(ctx, seg, name)
        if found is not None:
            same_mask(ctx, found, expected, name)


def island_sizes(mask, full=False):
    from scipy import ndimage
    structure = np.ones((3, 3, 3)) if full else None
    labels, n = ndimage.label(mask, structure=structure)
    return sorted(np.bincount(labels.ravel())[1:].tolist(), reverse=True)


# 156 — Split islands into segments
def check_156(ctx):
    seg = named_or_loaded(ctx, "islands_sizes.seg.nrrd")
    if seg is None:
        return
    sets = [segment_set(s) for s in segments_of(seg)]
    sizes = sorted((len(s) for s in sets), reverse=True)
    ctx.expect(sizes == [125, 40, 12, 6, 3, 1], f"segments have {sizes} voxels, expected one segment per island: [125, 40, 12, 6, 3, 1]")
    ctx.expect(len(set().union(*sets)) == 187 if sets else False, "the segments together don't cover the original 187 voxels")


# 157 — Fill small holes
def check_157(ctx):
    seg = named_or_loaded(ctx, "holes.seg.nrrd")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Holey")
    if found is None:
        return
    full = ct_set(ball((16, 24, 24), 9))
    ctx.expect(full <= found, f"{len(full - found)} voxels of the solid ball are not in the segment (holes not filled)")
    ctx.expect(len(found) <= len(full) + 80, f"the segment grew to {len(found)} voxels, the solid ball has {len(full)}")


# 158 — Threshold inside another segment
def check_158(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = named_or_loaded(ctx, "overlap.seg.nrrd")
    if seg is None:
        return
    A, B = overlap_sets()
    a = ct_array(ctx)
    found = one_segment(ctx, seg, "Bone In A")
    if found is not None:
        same_mask(ctx, found, ct_set((a >= 300) & (a <= 800)) & A, "Bone In A")
    original = one_segment(ctx, seg, "A")
    if original is not None:
        same_mask(ctx, original, A, "A")


# 159 — Mask a volume with a segment
def check_159(ctx):
    ct = loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    out = ctx.one_node(VOL, "CT Masked")
    if ct is None or out is None:
        return
    a = ct_array(ctx)
    ctx.expect(np.array_equal(slicer.util.arrayFromVolume(ct), a), "the original CT was changed")
    expected = np.where(ball((16, 24, 20), 8), a, -1000)
    if not ctx.expect(out.GetImageData() is not None and slicer.util.arrayFromVolume(out).shape == a.shape, "'CT Masked' does not have the size of the CT"):
        return
    wrong = int((slicer.util.arrayFromVolume(out) != expected).sum())
    ctx.expect(wrong == 0, f"{wrong} voxels of 'CT Masked' differ from the CT with everything outside 'A' set to -1000")


# 160 — Export segments to models
def check_160(ctx):
    if named_or_loaded(ctx, "labelmap.nrrd") is None:
        return
    sh = slicer.mrmlScene.GetSubjectHierarchyNode()
    for name in ("Segment_1", "Segment_2"):
        model = ctx.one_node("vtkMRMLModelNode", name)
        if model is None:
            continue
        ctx.expect(model.GetPolyData() is not None and model.GetPolyData().GetNumberOfPoints() > 10, f"model '{name}' is empty")
        folder = sh.GetItemName(sh.GetItemParent(sh.GetItemByDataNode(model)))
        ctx.expect(folder == "Label Models", f"model '{name}' is in folder '{folder}', expected 'Label Models'")


def label_sets(ctx):
    a = read_volume(ctx.path("labelmap.nrrd"), "vtkMRMLLabelMapVolumeNode")[0]
    return ct_set(a == 1), ct_set(a == 2)


# 161 — Delete the smaller segment
def check_161(ctx):
    seg = named_or_loaded(ctx, "labelmap.nrrd")
    if seg is None:
        return
    big, small = label_sets(ctx)
    sets = [segment_set(s) for s in segments_of(seg)]
    if ctx.expect(len(sets) == 1, f"the segmentation has {len(sets)} segments, expected 1"):
        same_mask(ctx, sets[0], big, "the remaining segment")


# 162 — Closed surface without smoothing
def check_162(ctx):
    seg = named_or_loaded(ctx, "labelmap.nrrd")
    if seg is None:
        return
    value = seg.GetSegmentation().GetConversionParameter("Smoothing factor")
    try:
        ok = float(value) == 0.0
    except ValueError:
        ok = False
    ctx.expect(ok, f"conversion parameter 'Smoothing factor' is '{value}', expected 0")
    name = slicer.vtkSegmentationConverter.GetSegmentationClosedSurfaceRepresentationName()
    for segment in segments_of(seg):
        surface = segment.GetRepresentation(name)
        ctx.expect(surface is not None and surface.GetNumberOfPoints() > 10, f"segment '{segment.GetName()}' has no closed surface")


# 163 — Copy a segment into another segmentation
def check_163(ctx):
    source = named_or_loaded(ctx, "labelmap.nrrd")
    target = ctx.one_node(SEG, "Small Only")
    big, small = label_sets(ctx)
    if source is not None:
        sizes = sorted(len(segment_set(s)) for s in segments_of(source))
        ctx.expect(sizes == [93, 733], f"the source segmentation now has segments of {sizes} voxels, expected [93, 733]")
    if target is not None:
        sets = [segment_set(s) for s in segments_of(target)]
        if ctx.expect(len(sets) == 1, f"'Small Only' has {len(sets)} segments, expected 1"):
            same_mask(ctx, sets[0], small, "the segment of 'Small Only'")


# 164 — Box-shaped segment
def check_164(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Box Segmentation")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Box")
    if found is None:
        return
    k, j, i = ct_grid()
    dr, da, ds = np.abs(-i + 24), np.abs(-j + 24), np.abs(k - 16)
    inner = ct_set((dr < 5) & (da < 6) & (ds < 4))
    outer = ct_set((dr <= 5) & (da <= 6) & (ds <= 4))
    ctx.expect(inner <= found and found <= outer,
               f"'Box' has {len(found)} voxels ({len(inner - found)} of the box missing, {len(found - outer)} outside it); the box holds {len(inner)} to {len(outer)}")


# 165 — Otsu threshold
def check_165(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    segs = slicer.util.getNodesByClass(SEG)
    found = [s for seg in segs for s in segments_of(seg) if s.GetName() == "Otsu"]
    if not ctx.expect(len(found) == 1, f"expected 1 segment named 'Otsu', found {len(found)}"):
        return
    import SimpleITK as sitk
    a = fixed_array(ctx)
    f = sitk.OtsuThresholdImageFilter()
    f.Execute(sitk.GetImageFromArray(a))
    expect_dice(ctx, segment_set(found[0]), mask_set(a > f.GetThreshold(), FIXED_M), "Otsu", 0.97)


# 166 — Bone and its core
def check_166(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    seg = ctx.one_node(SEG, "Bone Segmentation")
    if seg is None:
        return
    a = ct_array(ctx)
    bone = one_segment(ctx, seg, "Bone")
    if bone is not None:
        same_mask(ctx, bone, ct_set((a >= 300) & (a <= 800)), "Bone")
    core = one_segment(ctx, seg, "Bone Core")
    if core is not None:
        from scipy import ndimage
        depth = ndimage.distance_transform_edt((a >= 300) & (a <= 800))   # distance of each bone voxel from the bone surface, in mm
        inner, outer = ct_set(depth > 3.0), ct_set(depth > 1.4)
        ctx.expect(inner <= core and core <= outer,
                   f"'Bone Core' has {len(core)} voxels ({len(inner - core)} deep voxels missing, {len(core - outer)} too close to the surface); "
                   f"a 2 mm shrink of 'Bone' holds {len(inner)} to {len(outer)}")


# 167 — Remove a thin bridge
def check_167(ctx):
    seg = named_or_loaded(ctx, "bridge.seg.nrrd")
    if seg is None:
        return
    found = one_segment(ctx, seg, "Bridged")
    if found is None:
        return
    bar = np.zeros(CT_SHAPE, bool)
    bar[16, 24, 20:29] = True
    ctx.expect(not (found & ct_set(bar)), f"{len(found & ct_set(bar))} voxels of the bridge are still in the segment")
    balls = ct_set(ball((16, 24, 12), 5) | ball((16, 24, 36), 5))
    ctx.expect(balls <= found, f"{len(balls - found)} voxels of the two balls were removed")
    ctx.expect(found <= ct_set(ball((16, 24, 12), 6) | ball((16, 24, 36), 6)), "the segment has voxels outside the two balls")


# 168 — Count islands
def check_168(ctx):
    if named_or_loaded(ctx, "islands_sizes.seg.nrrd") is None:
        return
    path = output_file(ctx, "island_count.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(6 in found, f"outputs/island_count.txt has {found[:6]}, expected 6 islands")


# 169 — Invert a segment
def check_169(ctx):
    seg = named_or_loaded(ctx, "overlap.seg.nrrd")
    if seg is None:
        return
    A, B = overlap_sets()
    found = one_segment(ctx, seg, "Not A")
    if found is not None:
        same_mask(ctx, found, ct_set(~ball((16, 24, 20), 8)), "Not A")
    original = one_segment(ctx, seg, "A")
    if original is not None:
        same_mask(ctx, original, A, "A")


# 170 — Segment the head
def check_170(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    output_file(ctx, "head.seg.nrrd")
    found = [(seg, s) for seg in slicer.util.getNodesByClass(SEG) for s in segments_of(seg) if s.GetName() == "Head"]
    if head is None or not ctx.expect(len(found) == 1, f"expected 1 segment named 'Head', found {len(found)}"):
        return
    seg, segment = found[0]
    from scipy import ndimage
    a = slicer.util.arrayFromVolume(head)
    labels, n = ndimage.label(a > 30)
    expected = labels == (np.argmax(np.bincount(labels.ravel())[1:]) + 1)
    # compare on the grid of the volume
    lab = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLLabelMapVolumeNode", "check_tmp")
    try:
        ids = vtk.vtkStringArray()
        ids.InsertNextValue(seg.GetSegmentation().GetSegmentIdBySegment(segment))
        slicer.modules.segmentations.logic().ExportSegmentsToLabelmapNode(seg, ids, lab, head)
        mask = slicer.util.arrayFromVolume(lab) > 0 if lab.GetImageData() is not None else np.zeros(a.shape, bool)
    finally:
        slicer.mrmlScene.RemoveNode(lab)
    if not ctx.expect(mask.shape == expected.shape, "the segment can't be compared on the grid of MRHead"):
        return
    d = 2 * (mask & expected).sum() / max(mask.sum() + expected.sum(), 1)
    ctx.expect(d >= 0.99, f"'Head' has {int(mask.sum())} voxels, Dice {d:.3f} with the largest island above 30 ({int(expected.sum())} voxels)")


# 171 — Grow seeds and export a label map
def check_171(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    lab = ctx.one_node("vtkMRMLLabelMapVolumeNode", "Grown Labels")
    if lab is None or not ctx.expect(lab.GetImageData() is not None, "'Grown Labels' is empty"):
        return
    a = slicer.util.arrayFromVolume(lab)
    counts = sorted(np.bincount(a.ravel().astype(np.int64))[1:].tolist())
    counts = [c for c in counts if c > 0]
    expected = [403, 1203, 5230]
    # air may be label 0 (left out) or a label of its own
    ok = len(counts) in (3, 4) and all(abs(c - e) <= 0.05 * e for c, e in zip(counts[:3], expected))
    ctx.expect(ok, f"'Grown Labels' has labels with {counts} voxels, expected about {expected} (and the air)")


# --- 172-196: quantification -------------------------------------------------

def blob_values(ctx, name):
    return fixed_array(ctx)[blob_mask(name)].astype(float)


def blob_inputs(ctx, image=True):
    if image:
        loaded_from(ctx, VOL, "reg_fixed.nrrd")
    return loaded_from(ctx, SEG, "blob_structures.seg.nrrd")


# 172 — Mean intensity per segment
def check_172(ctx):
    blob_inputs(ctx)
    path = output_file(ctx, "blob_means.csv")
    if not path:
        return
    lines = text_of(path).splitlines()
    for name in BLOBS:
        expected = blob_values(ctx, name).mean()
        rows = [l for l in lines if name in l]
        if ctx.expect(len(rows) >= 1, f"outputs/blob_means.csv has no line for '{name}'"):
            numbers = [float(n) for l in rows for n in re.findall(r"-?\d+(?:\.\d+)?", l.replace(name, ""))]
            ctx.expect(any(abs(n - expected) <= 0.5 for n in numbers), f"line of '{name}' has {numbers[:6]}, expected mean {expected:.2f}")


# 173 — Surface area and volume of a model
def check_173(ctx):
    loaded_from(ctx, "vtkMRMLModelNode", "sphere_model.stl")
    path = output_file(ctx, "sphere_measure.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(any(abs(n - 778.67) <= 8 for n in found), f"outputs/sphere_measure.txt has {found[:6]}, expected the surface area 778.67 mm2")
        ctx.expect(any(abs(n - 2010.43) <= 20 for n in found), f"outputs/sphere_measure.txt has {found[:6]}, expected the volume 2010.43 mm3")


# 174 — Minimum, maximum and median in a segment
def check_174(ctx):
    blob_inputs(ctx)
    path = output_file(ctx, "blob_a_range.txt")
    if path:
        v = blob_values(ctx, "Blob A")
        found = numbers_in(path)
        for what, expected in (("minimum", v.min()), ("maximum", v.max()), ("median", np.median(v))):
            ctx.expect(any(abs(n - expected) <= 1 for n in found), f"outputs/blob_a_range.txt has {found[:8]}, expected the {what} {expected:.0f}")


# 175 — Segment statistics table saved as CSV
def check_175(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    loaded_from(ctx, SEG, "labelmap.nrrd")
    table = ctx.one_node("vtkMRMLTableNode", "Label Stats")
    if table is not None:
        ctx.expect(table.GetNumberOfRows() == 2, f"table 'Label Stats' has {table.GetNumberOfRows()} rows, expected 2")
    path = output_file(ctx, "label_stats.csv")
    if path:
        found = numbers_in(path)
        ctx.expect(733 in found and 93 in found, "outputs/label_stats.csv does not contain the voxel counts 733 and 93")
        ctx.expect(any(abs(n - 600) <= 0.5 for n in found), "outputs/label_stats.csv does not contain the mean intensity 600 of Segment_1")


# 176 — Name of the largest segment
def check_176(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "largest_segment.txt")
    if path:
        text = text_of(path)
        ctx.expect("Blob A" in text and "Blob B" not in text and "Blob C" not in text,
                   f"outputs/largest_segment.txt says '{text.strip()[:80]}', expected only 'Blob A'")


# 177 — Center of a segment
def check_177(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "blob_b_center.txt")
    if path:
        found = numbers_in(path)
        ctx.expect(numbers_in_order(found, (-9, -5, -3), 0.3), f"outputs/blob_b_center.txt has {found[:8]}, expected -9, -5, -3 in this order")


# 178 — Longest diameter of a segment
def check_178(ctx):
    blob_inputs(ctx, image=False)
    has_number(ctx, "blob_b_diameter.txt", 18.0, 1.0, "the largest diameter of 'Blob B', about")


# 179 — Count voxels per intensity value
def check_179(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    path = output_file(ctx, "intensity_counts.txt")
    if path:
        found = numbers_in(path)
        for value, count in ((-1000, 66892), (50, 5230), (600, 1203), (1200, 403)):
            ctx.expect(value in found and count in found, f"outputs/intensity_counts.txt lacks value {value} with its count {count}")


def line_points(node):
    return [np.array(node.GetNthControlPointPosition(i)) for i in range(node.GetNumberOfControlPoints())]


# 180 — Distance between segment centers
def check_180(ctx):
    blob_inputs(ctx, image=False)
    a, b = np.array(BLOBS["Blob A"][0], float), np.array(BLOBS["Blob B"][0], float)
    line = ctx.one_node("vtkMRMLMarkupsLineNode", "Center Distance")
    if line is not None:
        P = line_points(line)
        ok = len(P) == 2 and ((np.linalg.norm(P[0] - a) <= 0.5 and np.linalg.norm(P[1] - b) <= 0.5)
                              or (np.linalg.norm(P[0] - b) <= 0.5 and np.linalg.norm(P[1] - a) <= 0.5))
        ctx.expect(ok, f"line points are {[fmt(p) for p in P]}, expected the centers {fmt(a)} and {fmt(b)}")
    has_number(ctx, "center_distance.txt", float(np.linalg.norm(a - b)), 0.3, "the distance")


# 181 — Area of a closed curve
def check_181(ctx):
    curve = ctx.one_node("vtkMRMLMarkupsClosedCurveNode", "Square")
    if curve is not None:
        P = line_points(curve)
        corners = [(0, 0, 0), (20, 0, 0), (20, 20, 0), (0, 20, 0)]
        ctx.expect(len(P) == 4 and all(close(p, c, 0.01) for p, c in zip(P, corners)), f"curve points are {[fmt(p) for p in P]}, expected {corners}")
    has_number(ctx, "square_area.txt", 400.0, 4.0, "the area")


# 182 — Length of a curve through loaded points
def check_182(ctx):
    loaded_from(ctx, POINTS, "fiducials.mrk.json")
    curves = [n for n in slicer.util.getNodesByClass("vtkMRMLMarkupsCurveNode") if n.GetNumberOfControlPoints() > 0]
    if ctx.expect(len(curves) == 1, f"expected 1 curve, found {len(curves)}"):
        P = line_points(curves[0])
        expected = [(0, 20, 0), (0, 0, 0), (0, -20, 0)]
        ctx.expect(len(P) == 3 and all(close(p, e, 0.01) for p, e in zip(P, expected)), f"curve points are {[fmt(p) for p in P]}, expected {expected}")
    has_number(ctx, "curve_length.txt", 40.0, 0.5, "the length")


# 183 — Distance from a point to a plane
def check_183(ctx):
    plane = ctx.one_node("vtkMRMLMarkupsPlaneNode", "Reference Plane")
    if plane is not None:
        ctx.expect(close(plane.GetOrigin(), (0, 0, 10), 0.01), f"plane origin is {fmt(plane.GetOrigin())}, expected (0, 0, 10)")
        normal = plane.GetNormal()
        ctx.expect(abs(abs(normal[2]) - 1) <= 0.001, f"plane normal is {fmt(normal)}, expected (0, 0, 1)")
    probe = ctx.one_node(POINTS, "Probe")
    if probe is not None:
        P = line_points(probe)
        ctx.expect(len(P) == 1 and close(P[0], (5, 5, 25), 0.01), f"'Probe' points are {[fmt(p) for p in P]}, expected one point at (5, 5, 25)")
    has_number(ctx, "plane_distance.txt", 15.0, 0.1, "the distance")


# 184 — Intensity at two positions
def check_184(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    path = output_file(ctx, "point_values.txt")
    if path:
        found = [n for n in numbers_in(path)]
        ctx.expect(numbers_in_order(found, (600, 1200), 0.5), f"outputs/point_values.txt has {found[:10]}, expected 600 and then 1200")


# 185 — Highest intensity along a line
def check_185(ctx):
    loaded_from(ctx, VOL, "reg_fixed.nrrd")
    line = ctx.one_node("vtkMRMLMarkupsLineNode", "Profile Line")
    if line is not None:
        P = line_points(line)
        ctx.expect(len(P) == 2 and {fmt(P[0]), fmt(P[1])} == {(-25.0, 0.0, 0.0), (25.0, 0.0, 0.0)},
                   f"line points are {[fmt(p) for p in P]}, expected (-25, 0, 0) and (25, 0, 0)")
    a = fixed_array(ctx)
    expected = float(a[24, 32, 7:58].max())   # voxels on the line: R = 32 - i, A = 0, S = 0
    has_number(ctx, "profile_max.txt", expected, 15, "the highest intensity on the line, about")


# 186 — Mean intensity inside an ROI
def check_186(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    roi = ctx.one_node("vtkMRMLMarkupsROINode", "Stats ROI")
    if roi is not None:
        ctx.expect(close(roi.GetCenter(), (-24, -24, 16), 0.01) and close(roi.GetSize(), (20, 20, 10), 0.01),
                   f"ROI center {fmt(roi.GetCenter())} size {fmt(roi.GetSize())}, expected center (-24, -24, 16) size (20, 20, 10)")
    path = output_file(ctx, "roi_mean.txt")
    if path:
        a = ct_array(ctx).astype(float)
        k, j, i = ct_grid()
        dr, da, ds = np.abs(-i + 24), np.abs(-j + 24), np.abs(k - 16)
        means = [a[(dr <= 10) & (da <= 10) & (ds <= 5)].mean(), a[(dr < 10) & (da < 10) & (ds < 5)].mean()]
        found = numbers_in(path)
        ctx.expect(any(min(means) - 2 <= n <= max(means) + 2 for n in found),
                   f"outputs/roi_mean.txt has {found[:6]}, expected a mean between {min(means):.1f} and {max(means):.1f}")


# 187 — Control points in a table
def check_187(ctx):
    loaded_from(ctx, POINTS, "fiducials.mrk.json")
    table = ctx.one_node("vtkMRMLTableNode", "Fiducial Table")
    if table is None:
        return
    ctx.expect(table.GetNumberOfRows() == 3, f"'Fiducial Table' has {table.GetNumberOfRows()} rows, expected 3")
    cells = {table.GetCellText(r, c) for r in range(table.GetNumberOfRows()) for c in range(table.GetNumberOfColumns())}
    for label in ("Anterior", "Center", "Posterior"):
        ctx.expect(label in cells, f"'Fiducial Table' has no cell '{label}'")
    values = set()
    for cell in cells:
        try:
            values.add(round(float(cell), 3))
        except ValueError:
            pass
    ctx.expect(20.0 in values and -20.0 in values, "'Fiducial Table' does not hold the point coordinates")


def fixed_landmarks(ctx):
    import json
    with open(ctx.path("landmarks_fixed.mrk.json"), encoding="utf-8") as f:
        data = json.load(f)["markups"][0]
    P = np.array([cp["position"] for cp in data["controlPoints"]], float)
    return P * [-1, -1, 1] if data.get("coordinateSystem", "LPS") in ("LPS", 0, "0") else P


# 188 — Centroid of landmarks
def check_188(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    node = ctx.one_node(POINTS, "Centroid")
    if node is not None:
        P = line_points(node)
        expected = fixed_landmarks(ctx).mean(0)
        ctx.expect(len(P) == 1 and close(P[0], expected, 0.05), f"'Centroid' points are {[fmt(p) for p in P]}, expected one point at {fmt(expected)}")


# 189 — Largest distance between landmarks
def check_189(ctx):
    loaded_from(ctx, POINTS, "landmarks_fixed.mrk.json")
    P = fixed_landmarks(ctx)
    expected = max(float(np.linalg.norm(p - q)) for p in P for q in P)
    has_number(ctx, "max_distance.txt", expected, 0.1, "the largest distance")


# 190 — Volume of the overlap of two segments
def check_190(ctx):
    loaded_from(ctx, SEG, "overlap.seg.nrrd")
    A, B = overlap_sets()
    has_number(ctx, "overlap_volume.txt", float(len(A & B)), 1.0, "the overlap volume in mm3,")


# 191 — Dice coefficient
def check_191(ctx):
    loaded_from(ctx, SEG, "overlap.seg.nrrd")
    A, B = overlap_sets()
    has_number(ctx, "dice.txt", dice(A, B), 0.005, "the Dice coefficient")


# 192 — Bounding box of a segment
def check_192(ctx):
    blob_inputs(ctx, image=False)
    path = output_file(ctx, "blob_b_bbox.txt")
    if path:
        idx = np.argwhere(blob_mask("Blob B"))
        voxels = (idx.max(0) - idx.min(0) + 1)[::-1]   # R, A, S
        found = numbers_in(path)
        # the box of the voxels, or the box of the voxel centers (one voxel smaller)
        ok = numbers_in_order(found, voxels, 0.11) or numbers_in_order(found, voxels - 1, 0.11)
        ctx.expect(ok, f"outputs/blob_b_bbox.txt has {found[:8]}, expected {voxels.tolist()} (or {(voxels - 1).tolist()} between voxel centers) along R, A, S")


# 193 — Standard deviation in a segment
def check_193(ctx):
    blob_inputs(ctx)
    v = blob_values(ctx, "Blob C")
    has_number(ctx, "blob_c_std.txt", float(v.std()), 0.02 * float(v.std()), "the standard deviation")


# 194 — Mean intensity in a spherical probe
def check_194(ctx):
    head = loaded_from(ctx, VOL, "MRHead.nrrd")
    seg = ctx.one_node(SEG, "Probe Segmentation")
    if seg is not None:
        segment_named(ctx, seg, "Probe")
    if head is None:
        return
    a = slicer.util.arrayFromVolume(head).astype(float)
    m = vtk.vtkMatrix4x4()
    head.GetIJKToRASMatrix(m)
    M = matrix_array(m)
    k, j, i = np.meshgrid(*(np.arange(n) for n in a.shape), indexing="ij")
    ras = np.stack([i, j, k], -1) @ M[:3, :3].T + M[:3, 3]
    expected = float(a[np.linalg.norm(ras, axis=-1) <= 10].mean())
    has_number(ctx, "probe_mean.txt", expected, 0.03 * expected, "the mean intensity in the sphere, about")


# 195 — Percentage of bone voxels
def check_195(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    path = output_file(ctx, "bone_percent.txt")
    if path:
        found = numbers_in(path)
        expected = 100.0 * 1203 / 73728
        ctx.expect(any(abs(n - expected) <= 0.02 for n in found), f"outputs/bone_percent.txt has {found[:6]}, expected {expected:.2f} percent")


# 196 — Mean of the voxels above a threshold
def check_196(ctx):
    loaded_from(ctx, VOL, "benchmark_ct.nrrd")
    a = ct_array(ctx).astype(float)
    has_number(ctx, "bright_mean.txt", float(a[a > 0].mean()), 0.5, "the mean of the voxels above 0,")


CHECKS = {str(i): globals()[f"check_{i}"] for i in range(147, 197)}
