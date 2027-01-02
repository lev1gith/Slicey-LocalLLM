### 01 — Load a NRRD volume
Load `{TEST_FILES}/MRHead.nrrd` into the scene as a volume named `MRHead NRRD`. Do not load any other data.

### 02 — Load a NIfTI volume
Load `{TEST_FILES}/brain.nii.gz` into the scene as a volume named `Brain NIfTI`. Do not load any other data.

### 03 — Import a DICOM series
Import the DICOM series from `{TEST_FILES}/dicom_series` and load the series whose description is `Synthetic Test CT` as a volume named `Synthetic DICOM CT`. Do not load any other data.

### 04 — Load a saved segmentation
Load `{TEST_FILES}/islands.seg.nrrd` into the scene as a segmentation named `Island Segmentation`. Do not load any other data.

### 05 — Load a surface model
Load `{TEST_FILES}/sphere_model.stl` into the scene as a model named `Benchmark Sphere`. Do not load any other data.

### 06 — Load markups from JSON
Load `{TEST_FILES}/fiducials.mrk.json` into the scene as a markup node named `Benchmark Fiducials`. Do not load any other data.

### 07 — Summarize the scene
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`, `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`, `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`, and `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Write a concise scene summary to `{TEST_FILES}/outputs/scene_summary.txt`, listing every node's name and node type. Include the four named nodes above.

### 08 — Load MRHead sample data
Use Slicer's Sample Data module to download and load the sample data named `MRHead`. Name the resulting volume `MRHead`.

### 09 — Create a segmentation for a volume
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Organ Segmentation` using `Benchmark CT` as its source volume, with the same geometry.

### 10 — Add a named segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Named Segment Test` using that volume's geometry, then add an empty segment named `Target Region` with RGB color (0.2, 0.7, 0.3).

### 11 — Threshold a CT volume
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Bone Threshold Segmentation` and add a segment named `Bone` containing voxels in `Benchmark CT` with intensities from 300 through 800.

### 12 — Threshold a volume into two segments
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Two Range Segmentation` with separate segments: `Air` for intensities -1000 through -201 and `Dense Tissue` for intensities 400 through 800.

### 13 — Keep the largest island
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. In its `TumorMask` segment, keep only the largest connected component and remove the smaller components.

### 14 — Remove small islands
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. In its `TumorMask` segment, remove connected components smaller than 4 voxels and keep components of 4 voxels or larger.

### 15 — Smooth a segment
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Smooth its `TumorMask` segment using the Gaussian method with a 2 mm kernel, saving the result as a separate segment named `TumorMask Smoothed`.

### 16 — Grow or shrink a segment
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Grow its `TumorMask` segment by 2 mm and save the result as a separate segment named `TumorMask Grown`, preserving the segmentation geometry.

### 17 — Create a segment from a labelmap
Load `{TEST_FILES}/labelmap.nrrd` as a labelmap. Create a segmentation named `Labelmap Segmentation` from label value 1, name the resulting segment `Central Label`, and preserve the labelmap geometry.

### 18 — Create a closed surface from a segment
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation` and create a closed-surface representation for its `TumorMask` segment.

### 19 — Place a markup point
Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

### 20 — Measure a line between two points
Create a line markup named `50 mm Test Line` with endpoints at RAS coordinates (0, 0, 0) mm and (30, 40, 0) mm.

### 21 — Measure an angle
Create an angle markup named `Right Angle Test` with points at RAS coordinates (1, 0, 0), (0, 0, 0), and (0, 1, 0) mm, in that order.

### 22 — Create a curve markup
Create a curve markup named `Benchmark Curve` passing through these RAS control points in order: (0, 0, 0), (10, 5, 0), (20, 0, 5), and (30, 5, 10) mm.

### 23 — Create a region of interest
Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

### 24 — Compute segment statistics
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. For segment `TumorMask`, compute its volume and the mean intensity of `Benchmark CT` inside the segment. Save the results in a table named `Tumor Statistics`.

### 25 — Measure a segment's volume
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Measure the volume of its `TumorMask` segment and save the result in a table named `Tumor Volume`.

### 26 — Set the four-up layout
Set the Slicer layout to `SlicerLayoutFourUpView`, the four-view arrangement containing the Red, Yellow, Green, and 3D views.

### 27 — Show a volume in slice views
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and set it as the background volume in the Red, Yellow, and Green slice views.

### 28 — Set slice orientation
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`, show it in the Red slice view, and set that view to `Sagittal` orientation.

### 29 — Set slice position
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`, show it in the Red slice view, and set that view to physical offset 5 mm.

### 30 — Set window and level
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and set its display window to 1600 and level to 300.

### 31 — Show a segmentation in 3D
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`, create its closed-surface representation, and display the `TumorMask` segment in the 3D view.

### 32 — Set model display properties
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Set its display color to RGB (0.1, 0.4, 0.9) and opacity to 0.65.

### 33 — Enable volume rendering
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`, enable volume rendering for it, and make the rendered volume visible in the 3D view.

### 34 — Save the full scene as MRB
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Save the complete scene as a Slicer bundle at `{TEST_FILES}/outputs/benchmark_scene.mrb`.

### 35 — Save the scene as MRML
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Save the scene as `{TEST_FILES}/outputs/benchmark_scene/Scene.mrml`, including its referenced data files in that output directory.

### 36 — Export a volume to NRRD
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and save it as a NRRD file at `{TEST_FILES}/outputs/benchmark_ct_export.nrrd`.

### 37 — Export a segmentation to SEG.NRRD
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation` and save it as a `.seg.nrrd` file at `{TEST_FILES}/outputs/island_segmentation_export.seg.nrrd`.

### 38 — Export a segment as STL
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`, create its closed-surface representation, and export the `TumorMask` segment as an STL surface file at `{TEST_FILES}/outputs/tumor_mask.stl`.

### 39 — Export markups to JSON
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials` and save that markup node as a JSON file at `{TEST_FILES}/outputs/fiducials_export.mrk.json`.

### 40 — Capture a view as an image
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`, show it in the Red slice view, and save a screenshot of the Red slice view to `{TEST_FILES}/outputs/red_slice.png`.

### 41 — Load a label map volume
Load `{TEST_FILES}/labelmap.nrrd` into the scene as a label map volume named `Benchmark Labels`. Do not load any other data.

### 42 — Rename and recolor a segment
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Rename its `TumorMask` segment to `Lesion` and set that segment's color to RGB (1, 0, 0). Do not change the segment's voxels.

### 43 — Create a spherical segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Sphere Segmentation` using `Benchmark CT` as its source volume, and add a segment named `Sphere` that contains every voxel of `Benchmark CT` whose center lies within 5 mm of RAS (-22, -22, 14).

### 44 — Measure the distance between two fiducials
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Create a line markup named `Fiducial Distance` that goes from the control point labeled `Anterior` to the control point labeled `Posterior`.

### 45 — Compute the mean intensity of a volume
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Compute the mean intensity over all of its voxels and write only that number to `{TEST_FILES}/outputs/ct_mean.txt`.

### 46 — Show a label map over a volume
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/labelmap.nrrd` as a label map volume named `Benchmark Labels`. In the Red slice view, show `Benchmark CT` as the background and `Benchmark Labels` as the label layer, with label opacity 0.6.

### 47 — Export a model as OBJ
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere` and save it as an OBJ file at `{TEST_FILES}/outputs/sphere.obj`.

### 48 — Export a segment as a label map
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Export its `TumorMask` segment to a label map volume and save that label map at `{TEST_FILES}/outputs/tumor_label.nrrd`.

### 49 — Create clipping plane
Load MRHead example. Show it in 3D view using volume rendering. Create a clipping plane in the middle of the brain in sagittal orientation

### 50 — Measure volume
Load a CTChest.nrrd volume and CTChest.seg.nrrd segmentation
Measure the volume of the left and right lung

### 51 — Set the one-up Red layout
Set the Slicer layout to `SlicerLayoutOneUpRedSliceView`, so that only the Red slice view is shown.

### 52 — Shrink a segment
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Shrink its `TumorMask` segment by 2 mm and save the result as a separate segment named `TumorMask Shrunk`, preserving the segmentation geometry. Keep the original `TumorMask` unchanged.

### 53 — Save an MRHead scene as MRML
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead` and `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Save the scene as `{TEST_FILES}/outputs/mrhead_scene/MRHead.mrml`, with the data files of both nodes saved in that same directory.

### 54 — Crop a volume with an ROI
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create an ROI named `Crop Box` centered at RAS (-24, -24, 14) with a size of 20 × 20 × 10 mm, and crop `Benchmark CT` to it into a new volume named `Benchmark CT Cropped`. Keep the original volume unchanged.

### 55 — Apply a translation transform
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a linear transform named `Shift Right 10mm` that moves objects 10 mm to the right (+R), and apply it to `Benchmark CT` without hardening it.

### 56 — Resample a volume
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Resample it to 2 mm isotropic spacing into a new volume named `Benchmark CT 2mm`, covering the same region. Keep the original volume unchanged.

### 57 — Change a volume's color map
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and display it with the `Iron` color map instead of grayscale.

### 58 — Set window and level on MRHead
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead` and set its display window to 120 and level to 60.

### 59 — Move the Green slice view
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`, show it in the Green slice view, and move that view to a physical offset of -12 mm.

### 60 — Overlay a label map in the Yellow view
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/labelmap.nrrd` as a label map volume named `Overlay Labels`. In the Yellow slice view, show `Benchmark CT` as the background and `Overlay Labels` as the label layer, with label opacity 0.35.

### 61 — Export a segment to a label map node
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Export its `TumorMask` segment into a new label map volume named `TumorMask Labelmap` in the scene. Keep the segmentation unchanged.

### 62 — Load MRBrainTumor1 sample data
Use Slicer's Sample Data module to download and load the sample data named `MRBrainTumor1`. Name the resulting volume `Brain Tumor`.

### 63 — Create a ball segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Ball Segmentation` using `Benchmark CT` as its source volume, and add a segment named `Ball` that contains every voxel of `Benchmark CT` whose center lies within 4 mm of RAS (-28, -20, 14).

### 64 — Remove islands below 10 voxels
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. In its `TumorMask` segment, remove connected components smaller than 10 voxels and keep components of 10 voxels or larger.

### 65 — Show a segment in 3D with opacity
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`, create its closed-surface representation, and show only its `TumorMask` segment in the 3D view, with opacity 0.4.

### 66 — Write a node list
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead` and `{TEST_FILES}/sphere_model.stl` as `Sphere Model`. Write `{TEST_FILES}/outputs/node_list.txt` with one line per node in the scene: its name and its class name, separated by a tab.

### 67 — Apply one transform to two nodes
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Create a linear transform named `Common Shift` that moves objects 20 mm anterior (+A), and apply it to both `Benchmark CT` and `Benchmark Sphere` without hardening it.

### 68 — Rotate a model with a transform
Open `{TEST_FILES}/sphere_model.stl` and rotate the model by 90 degrees around the superior-inferior axis, using a transform called `Spin`. Leave the transform un-hardened so I can still adjust it.

### 69 — Smooth a volume with a Gaussian filter
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Apply Gaussian smoothing with a sigma of 2 mm and put the result into a new volume named `Benchmark CT Smoothed`. Keep the original volume unchanged.

### 70 — Copy a volume
Load `{TEST_FILES}/benchmark_ct.nrrd` and make a copy of it in the scene called `CT Copy`. I want to edit the copy later without touching the original.

### 71 — Clip negative intensities
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a new volume named `Benchmark CT Clipped` with the same geometry, in which every voxel with an intensity below 0 is set to 0 and all other voxels keep their value. Keep the original volume unchanged.

### 72 — Report image size and spacing
What are the dimensions and the voxel spacing of `{TEST_FILES}/MRHead.nrrd`? Load it and save the answer to `{TEST_FILES}/outputs/mrhead_info.txt`.

### 73 — Move a volume and save it
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a linear transform named `Offset Transform` that translates by (10, -5, 20) mm in RAS, apply it to `Benchmark CT`, harden the transform on the volume, and save the moved volume as `{TEST_FILES}/outputs/ct_moved.nrrd`.

### 74 — Crop the middle of an image
Load `{TEST_FILES}/MRHead.nrrd`, cut out a 60 mm cube around the middle of the image and save the cropped image as `{TEST_FILES}/outputs/mrhead_cropped.nrrd`. Don't change the original image.

### 75 — Combine two segments
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`, with one segment per label value. Add a third segment named `Combined` that covers the union of the two segments. Keep the two original segments unchanged.

### 76 — Hide a segment
Load `{TEST_FILES}/islands_sizes.seg.nrrd` and hide the `TumorMask` segment for now. Don't delete it.

### 77 — Duplicate a segment
Load `{TEST_FILES}/islands.seg.nrrd` and duplicate the `TumorMask` segment. Call the copy `TumorMask Backup`.

### 78 — Import a model into a segmentation and measure it
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Create a segmentation named `Sphere Segmentation` and import the model into it as a segment named `Sphere`. Then measure the volume of the `Sphere` segment and save the result in a table named `Sphere Volume`.

### 79 — Segment bright voxels and report the volume
Load `{TEST_FILES}/benchmark_ct.nrrd`, segment everything brighter than 1000 into a segment called `Metal`, and write its volume in cm3 (just the number) to `{TEST_FILES}/outputs/metal_volume.txt`.

### 80 — Threshold two tissues and save a label map
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Tissue Segmentation` with a segment `Soft Tissue` for intensities 0 through 200 and a segment `Bone` for intensities 300 through 800. Export both segments to a label map volume named `Tissue Labels` and save that label map at `{TEST_FILES}/outputs/tissue_labels.nrrd`.

### 81 — Export the biggest island as STL
Load `{TEST_FILES}/islands_sizes.seg.nrrd`, keep only the biggest island of `TumorMask`, and export what is left as an STL file to `{TEST_FILES}/outputs/biggest_island.stl`.

### 82 — Create a plane markup
Create a plane markup named `Benchmark Plane` with its origin at RAS coordinate (0, 0, 10) mm and its normal pointing in the direction (0, 0, 1).

### 83 — Create a closed curve
Make a closed curve called `Loop` that goes through (0, 0, 0), (20, 0, 0), (20, 20, 0) and (0, 20, 0), in RAS millimeters.

### 84 — Add a labeled control point
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Add a control point labeled `Right` to it, located 15 mm to the right (+R) of the control point labeled `Center`. Keep the existing control points unchanged.

### 85 — Rename a point and lock the list
Load `{TEST_FILES}/fiducials.mrk.json`, rename the point `Anterior` to `Front`, and lock the point list so the points can't be dragged by accident.

### 86 — Write the length of a curve
Create a curve markup named `Path` with curve type linear, passing through these RAS control points in order: (0, 0, 0), (30, 0, 0), and (30, 40, 0) mm. Write the length of the curve in mm (only the number) to `{TEST_FILES}/outputs/path_length.txt`.

### 87 — Create an angle from fiducials
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Create an angle markup named `Fiducial Angle` whose first point is at the control point labeled `Anterior`, whose vertex is at the control point labeled `Center`, and whose third point is at RAS coordinate (20, 0, 0) mm.

### 88 — Mark the center of a segment
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation and put a markup point called `Small Label Center` at the center of the smaller of its two segments.

### 89 — Set a black 3D view background
Set the background of the 3D view to solid black: set both the top and the bottom background color to RGB (0, 0, 0).

### 90 — Hide the 3D view box and axis labels
Turn off the bounding box and the axis labels (the R, A, S letters) in the 3D view.

### 91 — Show a segmentation as outline in slice views
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. Display it in the slice views as an outline only: turn off the 2D fill and keep the 2D outline visible.

### 92 — Show slice planes in the 3D view
Load `{TEST_FILES}/benchmark_ct.nrrd` and show the three slice planes (red, yellow and green) in the 3D view too.

### 93 — Blend a foreground volume
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/MRHead.nrrd` as `MRHead`. In the Red slice view, show `Benchmark CT` as the background and `MRHead` as the foreground, with foreground opacity 0.5.

### 94 — Show a model as a red wireframe
Load `{TEST_FILES}/sphere_model.stl` and display it as a red wireframe.

### 95 — Screenshot of a volume rendering
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Set the Slicer layout to `SlicerLayoutOneUp3DView`, enable volume rendering for `Benchmark CT`, and save a screenshot of the 3D view to `{TEST_FILES}/outputs/volume_rendering.png`.

### 96 — Center the slice views on a point
Load `{TEST_FILES}/MRHead.nrrd`, switch to the four-up layout and center all three slice views on the point R 10, A 20, S 30.

### 97 — Volume rendering with a preset
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Enable volume rendering for it and apply the volume rendering preset named `CT-Bone`.

### 98 — Look at the 3D view from the front
Load `{TEST_FILES}/sphere_model.stl` and turn the 3D view so that I look at the model from the front (from the anterior side).

### 99 — Orthographic projection
Switch the 3D view to orthographic (parallel) projection.

### 100 — Human orientation marker in the slice views
Load `{TEST_FILES}/MRHead.nrrd` and show the human-shaped orientation marker in the red, yellow and green slice views.

### 101 — Thin ruler in the Red slice view
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Show a ruler in the Red slice view, with ruler type thin.

### 102 — Show slice intersections
Load `{TEST_FILES}/MRHead.nrrd` and show in each slice view the lines where the other slices intersect it.

### 103 — Link the slice views
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Turn on linked control for the Red, Yellow and Green slice views.

### 104 — Field of view of the Red slice view
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Zoom the Red slice view so that its field of view is exactly 100 mm wide, keeping the aspect ratio of the view.

### 105 — No interpolation
Load `{TEST_FILES}/benchmark_ct.nrrd` and show its voxels as sharp blocks in the slice views, without any interpolation between voxels.

### 106 — Segmentation 2D opacities
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Set its 2D fill opacity to 0.2 and its 2D outline opacity to 1.0.

### 107 — Segmentation only in the Red slice view
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation and show it only in the red slice view, not in the other views.

### 108 — Model slice intersection
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Make it visible in the slice views (2D visibility on) with a slice intersection thickness of 3.

### 109 — Model hidden in 3D only
Load `{TEST_FILES}/sphere_model.stl` and hide it in the 3D view, but keep it visible in the slice views.

### 110 — Yellow points without labels
Load `{TEST_FILES}/fiducials.mrk.json`, make the points yellow and hide their text labels.

### 111 — Display threshold
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Turn on the display threshold of the volume so that only voxels with intensity from 100 to 1300 are shown.

### 112 — Side-by-side comparison
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Set the layout to `SlicerLayoutSideBySideView`, show `Benchmark CT` as the background of the Red slice view and `MRHead` as the background of the Yellow slice view.

### 113 — Crosshair
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Show the crosshair (basic crosshair) and place it at RAS (10, 20, 30).

### 114 — Color legend
Load `{TEST_FILES}/benchmark_ct.nrrd` and show a color legend (color bar) for it.

### 115 — Segment colors and 3D display
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Set the color of `Segment_1` to green (0, 1, 0) and of `Segment_2` to blue (0, 0, 1), and show the segmentation in the 3D view.

### 116 — Crop a volume rendering
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Enable volume rendering for it, create the ROI of the volume rendering with the name `Render Crop`, and enable cropping of the volume rendering with this ROI.

### 117 — Thick slab projection
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Turn on thick slab reconstruction in the Red slice view: a maximum intensity projection with a slab thickness of 10 mm.

### 118 — Mesh edges
Load `{TEST_FILES}/sphere_model.stl` and show the edges of its mesh triangles on the surface.

### 119 — Line thickness and label
Create a line markup named `Thick Line` from (0, 0, 0) to (40, 0, 0). Set its line thickness to 0.5 and hide its properties label (the name and length text shown next to the line).

### 120 — Show a transform as a grid
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a linear transform named `Demo Shift` that translates by 10 mm along R. Show the transform in the slice views as a grid (visualization mode grid), using `Benchmark CT` as the region.

### 121 — Head rendering picture
Load `{TEST_FILES}/MRHead.nrrd`, show it with volume rendering in the 3D view on a black background without the bounding box, and save a picture of the 3D view to `{TEST_FILES}/outputs/head_render.png`.

### 122 — Rigid landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks` and `{TEST_FILES}/landmarks_moving.mrk.json` as `Moving Landmarks`. Both lists hold the same six landmarks in the same order. Compute the rigid transform that moves `Moving Landmarks` onto `Fixed Landmarks` and store it in a linear transform node named `Landmark Rigid`.

### 123 — Align landmarks and keep them under the transform
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_moving.mrk.json`. They mark the same six points in two scans, in the same order. Align the moving points to the fixed ones with a rigid landmark registration and leave the moving points under the resulting transform.

### 124 — Similarity landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks` and `{TEST_FILES}/landmarks_scaled.mrk.json` as `Scaled Landmarks`. Both lists hold the same landmarks in the same order. Compute the similarity transform (rotation, translation and uniform scaling) that moves `Scaled Landmarks` onto `Fixed Landmarks` and store it in a linear transform node named `Landmark Similarity`.

### 125 — Residual error of a rigid landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_warped.mrk.json`. The lists hold the same landmarks in the same order. Register the warped points to the fixed ones rigidly and write the root mean square distance between corresponding points after registration, in mm, to `{TEST_FILES}/outputs/landmark_rms.txt`.

### 126 — Thin-plate spline landmark warp
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks` and `{TEST_FILES}/landmarks_warped.mrk.json` as `Warped Landmarks`. Both lists hold the same landmarks in the same order. Create a thin-plate spline transform named `Landmark Warp` that maps every point of `Warped Landmarks` exactly onto the corresponding point of `Fixed Landmarks`, and apply it to `Warped Landmarks`.

### 127 — Register images that are far apart
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_far.nrrd`. They show the same object, but the second image lies far away from the first one. Register the second image to the first with a rigid registration and put the second image under the resulting transform.

### 128 — Rigid image registration
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_shift.nrrd` as `Moving`. Register `Moving` to `Fixed` with a rigid image registration (General Registration, BRAINS). Store the result in a linear transform named `Rigid Registration` and apply it to `Moving`.

### 129 — Register a shifted and rotated scan
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_rot.nrrd`. The second scan shows the same object, shifted and slightly rotated. Align it to the first scan with an automatic rigid image registration and leave it under the computed transform.

### 130 — Rigid registration with a resampled output
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_rot.nrrd` as `Moving`. Register `Moving` to `Fixed` with a rigid image registration and write the registered image, resampled on the grid of `Fixed`, to a new volume named `Moving Registered`.

### 131 — Affine image registration
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_scaled.nrrd` as `Moving`. Register `Moving` to `Fixed` with an affine image registration (rigid stage followed by an affine stage). Store the result in a linear transform named `Affine Registration` and apply it to `Moving`.

### 132 — BSpline deformable registration
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_warp.nrrd` as `Moving`. Register `Moving` to `Fixed` with a BSpline deformable registration (General Registration, BRAINS). Store the transform in a BSpline transform node named `BSpline Registration` and the registered image in a new volume named `Moving Warped Back`.

### 133 — Deformable registration saved to a file
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_warp.nrrd`. The second image is a slightly distorted version of the first. Correct the distortion with a deformable (non-rigid) image registration of the second image to the first, and save the resulting transform to `{TEST_FILES}/outputs/deformable.h5`.

### 134 — Invert a transform
Create a linear transform named `Forward` that rotates by 30 degrees about the S axis and then translates by (10, 20, 30) mm. Create a second linear transform named `Backward` that is the inverse of `Forward`.

### 135 — Combine two transforms
Make a transform `Shift` that moves things 10 mm along R, and a transform `Turn` that rotates by 90 degrees about the S axis. Then make one more linear transform, `Combined`, that does the same as applying `Turn` first and `Shift` after it.

### 136 — Save a transform to a file
Create a linear transform named `Export Shift` that translates by (5, -10, 15) mm and save it to `{TEST_FILES}/outputs/export_shift.h5`.

### 137 — Move a model with a transform from a file
Load the transform `{TEST_FILES}/shift_transform.h5` and the model `{TEST_FILES}/sphere_model.stl`. Move the sphere with that transform and make the move permanent.

### 138 — Resample onto another grid
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_shift.nrrd` as `Moving`. Without registering them, resample `Moving` onto the voxel grid of `Fixed` with linear interpolation, into a new volume named `Moving Resampled`.

### 139 — Move a model with a landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks`, `{TEST_FILES}/landmarks_moving.mrk.json` as `Moving Landmarks` and `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Compute the rigid transform that moves `Moving Landmarks` onto `Fixed Landmarks` (same landmarks, same order), store it in a linear transform named `Landmark Rigid`, apply it to `Benchmark Sphere` and harden it on the model.

### 140 — Displacement field of a transform
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a linear transform named `Field Shift` that translates by (3, 4, 0) mm. Convert the transform to a displacement field volume on the grid of `Benchmark CT` and name that volume `Shift Field`.

### 141 — Measure a shift by registration
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_shift.nrrd`. The second image is a shifted copy of the first. Find out with an image registration how far it is shifted and write the shift distance in mm to `{TEST_FILES}/outputs/shift_distance.txt`.

### 142 — Center a volume
Load `{TEST_FILES}/reg_moving_far.nrrd` and center it: move the image so that its center is at the origin of the scene.

### 143 — Rotate a volume about its center
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a linear transform named `Center Rotation` that rotates by 30 degrees about the S axis around the center of `Benchmark CT`, so that the center of the volume stays in place, and apply it to `Benchmark CT`.

### 144 — Set a transform matrix
Create a linear transform named `Custom Matrix` with this 4x4 matrix (rows): [0, -1, 0, 5], [1, 0, 0, -8], [0, 0, 1, 12], [0, 0, 0, 1].

### 145 — Read the translation of a transform
Load the transform `{TEST_FILES}/rigid_transform.h5` and tell me its translation: write the three translation values (R, A, S, in mm) to `{TEST_FILES}/outputs/translation.txt`.

### 146 — Align an image with a landmark registration and save it
Load `{TEST_FILES}/landmarks_fixed.mrk.json`, `{TEST_FILES}/landmarks_moving.mrk.json` and the image `{TEST_FILES}/reg_moving_rot.nrrd`. The moving landmarks were placed on this image; the fixed landmarks mark the same points, in the same order, where they should be. Register the moving landmarks to the fixed ones rigidly, move the image with the same transform, make the move permanent and save the image as `{TEST_FILES}/outputs/moving_aligned.nrrd`.

### 147 — Grow from seeds
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/ct_seeds4.seg.nrrd` as `CT Seeds`. The segmentation holds small seeds named `Bone`, `Metal`, `Soft Tissue` and `Air`. Run the Segment Editor effect "Grow from seeds" with `Benchmark CT` as the source volume and apply the result, so that each segment fills its whole structure.

### 148 — Grow a seed into a blob
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/blob_seeds.seg.nrrd`. The segmentation has a small seed inside a bright blob (`Blob`) and seeds around it (`Outside`). Grow the seeds on the image so that `Blob` covers the whole blob.

### 149 — Make seeds and grow them
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Seeded` with `Benchmark CT` as source volume and add three seed segments, each a sphere of radius 2 mm: `Bone` at RAS (-24, -24, 16), `Metal` at RAS (-14, -20, 16) and `Other` at RAS (-30, -31, 16). Then run "Grow from seeds" on `Benchmark CT` and apply the result.

### 150 — Grow seeds and save the segmentation
Load `{TEST_FILES}/benchmark_ct.nrrd` and the seeds in `{TEST_FILES}/ct_seeds4.seg.nrrd`, grow the seeds on the image so that every segment fills its structure, and save the finished segmentation as `{TEST_FILES}/outputs/grown.seg.nrrd`.

### 151 — Grow a blob and report its volume
Load `{TEST_FILES}/reg_fixed.nrrd` and the seeds in `{TEST_FILES}/blob_seeds.seg.nrrd`. Grow the seeds on the image, then tell me how big the `Blob` segment has become: write its volume in cm3 to `{TEST_FILES}/outputs/blob_volume.txt`.

### 152 — Fill between slices
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/slices.seg.nrrd` as `Slice Segmentation`. The segment `Sparse` is drawn on three slices only. Use the Segment Editor effect "Fill between slices" with `Benchmark CT` as the source volume to interpolate the segment between the drawn slices, and apply the result.

### 153 — Hollow a segment
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Hollow the segment `A` with the Segment Editor effect "Hollow": use the current segment as the outside surface and a shell thickness of 2 mm. Leave segment `B` unchanged.

### 154 — Subtract one segment from another
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Its segments `A` and `B` overlap. Subtract `B` from `A`: remove from `A` every voxel that is also in `B`. Leave `B` unchanged.

### 155 — Intersection of two segments
Load `{TEST_FILES}/overlap.seg.nrrd`. Add a new segment called `Both` that contains only the region where `A` and `B` overlap. Keep `A` and `B` as they are.

### 156 — Split islands into segments
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. Split the segment `TumorMask` into separate segments, one segment per island, keeping even the smallest islands (minimum island size 1 voxel).

### 157 — Fill small holes
Load `{TEST_FILES}/holes.seg.nrrd`. The segment `Holey` has a few small holes inside. Fill them with a closing (smoothing by morphological closing, 3 mm kernel).

### 158 — Threshold inside another segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Add a segment named `Bone In A` to `Overlap Segmentation` that contains the voxels of `Benchmark CT` with intensity from 300 to 800 that lie inside segment `A`. Leave `A` unchanged.

### 159 — Mask a volume with a segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Create a new volume named `CT Masked` that is a copy of `Benchmark CT` in which every voxel outside segment `A` is set to -1000. Leave `Benchmark CT` unchanged.

### 160 — Export segments to models
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Export all of its segments to model nodes, into a folder named `Label Models`.

### 161 — Delete the smaller segment
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation and delete the smaller of its two segments.

### 162 — Closed surface without smoothing
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Turn off surface smoothing (set the conversion parameter `Smoothing factor` to 0) and create the closed surface representation.

### 163 — Copy a segment into another segmentation
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation. Put a copy of its smaller segment into a new segmentation called `Small Only`. The loaded segmentation keeps both of its segments.

### 164 — Box-shaped segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Box Segmentation` with `Benchmark CT` as source volume, and in it a segment named `Box` that contains every voxel whose center lies inside the box centered at RAS (-24, -24, 16) with size 10 x 12 x 8 mm (along R, A, S).

### 165 — Otsu threshold
Load `{TEST_FILES}/reg_fixed.nrrd` and segment the bright object in it automatically: let Otsu's method choose the threshold and put the voxels above it into a segment named `Otsu`.

### 166 — Bone and its core
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Bone Segmentation` with `Benchmark CT` as source volume. Add a segment `Bone` with the voxels from 300 to 800, and a second segment `Bone Core` that is `Bone` shrunk by 2 mm. `Bone` itself must stay unchanged.

### 167 — Remove a thin bridge
Load `{TEST_FILES}/bridge.seg.nrrd`. In the segment `Bridged` two balls are connected by a thin bridge. Remove the bridge but keep the balls (smoothing by morphological opening, 3 mm kernel).

### 168 — Count islands
Load `{TEST_FILES}/islands_sizes.seg.nrrd` and count how many separate islands the segment `TumorMask` consists of. Write the number to `{TEST_FILES}/outputs/island_count.txt`.

### 169 — Invert a segment
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Add a segment named `Not A` that contains every voxel of the segmentation's grid (48 x 48 x 32 voxels) that is not in segment `A`. Leave `A` unchanged.

### 170 — Segment the head
Load `{TEST_FILES}/MRHead.nrrd` and segment the head: put all voxels brighter than 30 into a segment called `Head`, keep only its largest island, and save the segmentation as `{TEST_FILES}/outputs/head.seg.nrrd`.

### 171 — Grow seeds and export a label map
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/ct_seeds4.seg.nrrd` as `CT Seeds`. Run "Grow from seeds" with `Benchmark CT` as the source volume and apply it, then export the segmentation to a label map volume named `Grown Labels`.

### 172 — Mean intensity per segment
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Compute the mean intensity of `Blob Image` inside each segment with Segment Statistics and write the result to `{TEST_FILES}/outputs/blob_means.csv`, one line per segment: the segment name, a comma, and the mean.

### 173 — Surface area and volume of a model
Load `{TEST_FILES}/sphere_model.stl`. What are its surface area and its volume? Write both, in mm2 and mm3, to `{TEST_FILES}/outputs/sphere_measure.txt`.

### 174 — Minimum, maximum and median in a segment
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Write the minimum, the maximum and the median intensity of `Blob Image` inside segment `Blob A` to `{TEST_FILES}/outputs/blob_a_range.txt`.

### 175 — Segment statistics table saved as CSV
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Compute Segment Statistics of the segmentation with `Benchmark CT` as the scalar volume, put the result in a table named `Label Stats` and save that table to `{TEST_FILES}/outputs/label_stats.csv`.

### 176 — Name of the largest segment
Load `{TEST_FILES}/blob_structures.seg.nrrd`. Which of its segments is the largest? Write the name of that segment to `{TEST_FILES}/outputs/largest_segment.txt`.

### 177 — Center of a segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Write the centroid of segment `Blob B` as three numbers (R, A, S, in mm) to `{TEST_FILES}/outputs/blob_b_center.txt`.

### 178 — Longest diameter of a segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` and measure the longest diameter (Feret diameter) of the segment `Blob B`. Write it in mm to `{TEST_FILES}/outputs/blob_b_diameter.txt`.

### 179 — Count voxels per intensity value
Load `{TEST_FILES}/benchmark_ct.nrrd`. This image has only a few distinct intensity values. Write each distinct value and the number of voxels that have it to `{TEST_FILES}/outputs/intensity_counts.txt`.

### 180 — Distance between segment centers
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Create a line markup named `Center Distance` from the center of segment `Blob A` to the center of segment `Blob B`, and write the length of the line in mm to `{TEST_FILES}/outputs/center_distance.txt`.

### 181 — Area of a closed curve
Create a closed curve markup named `Square` with straight (linear) segments through the points (0, 0, 0), (20, 0, 0), (20, 20, 0) and (0, 20, 0). Write the area enclosed by the curve in mm2 to `{TEST_FILES}/outputs/square_area.txt`.

### 182 — Length of a curve through loaded points
Load `{TEST_FILES}/fiducials.mrk.json`, draw a curve through its three points in the order they are in the list, and tell me how long the curve is: write the length in mm to `{TEST_FILES}/outputs/curve_length.txt`.

### 183 — Distance from a point to a plane
Create a plane markup named `Reference Plane` with origin (0, 0, 10) and normal (0, 0, 1), and a point list named `Probe` with one point at (5, 5, 25). Write the distance of the point from the plane in mm to `{TEST_FILES}/outputs/plane_distance.txt`.

### 184 — Intensity at two positions
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Write the intensity of the voxel at RAS (-24, -24, 16) and then the intensity of the voxel at RAS (-14, -20, 16) to `{TEST_FILES}/outputs/point_values.txt`.

### 185 — Highest intensity along a line
Load `{TEST_FILES}/reg_fixed.nrrd`. Create a line markup named `Profile Line` from (-25, 0, 0) to (25, 0, 0) and find the highest image intensity along this line. Write it to `{TEST_FILES}/outputs/profile_max.txt`.

### 186 — Mean intensity inside an ROI
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create an ROI markup named `Stats ROI` centered at RAS (-24, -24, 16) with size (20, 20, 10) mm. Write the mean intensity of the voxels of `Benchmark CT` whose centers are inside the ROI to `{TEST_FILES}/outputs/roi_mean.txt`.

### 187 — Control points in a table
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Export its control points (labels and coordinates) to a table node named `Fiducial Table`.

### 188 — Centroid of landmarks
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and add a new point list called `Centroid` with a single point at the average position of the loaded landmarks.

### 189 — Largest distance between landmarks
Load `{TEST_FILES}/landmarks_fixed.mrk.json`. Which two landmarks are farthest from each other, and how far apart are they? Write that distance in mm to `{TEST_FILES}/outputs/max_distance.txt`.

### 190 — Volume of the overlap of two segments
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Write the volume of the region where segments `A` and `B` overlap, in mm3, to `{TEST_FILES}/outputs/overlap_volume.txt`.

### 191 — Dice coefficient
Load `{TEST_FILES}/overlap.seg.nrrd` and compute how similar its segments `A` and `B` are: write their Dice similarity coefficient to `{TEST_FILES}/outputs/dice.txt`.

### 192 — Bounding box of a segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Write the size of the axis-aligned bounding box of segment `Blob B` as three numbers (along R, A and S, in mm) to `{TEST_FILES}/outputs/blob_b_bbox.txt`.

### 193 — Standard deviation in a segment
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/blob_structures.seg.nrrd`. How much does the image intensity vary inside the segment `Blob C`? Write the standard deviation to `{TEST_FILES}/outputs/blob_c_std.txt`.

### 194 — Mean intensity in a spherical probe
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Create a segmentation named `Probe Segmentation` with `MRHead` as source volume and a segment `Probe` that is a sphere of radius 10 mm centered at RAS (0, 0, 0). Write the mean intensity of `MRHead` inside `Probe` to `{TEST_FILES}/outputs/probe_mean.txt`.

### 195 — Percentage of bone voxels
Load `{TEST_FILES}/benchmark_ct.nrrd`. What percentage of all its voxels is bone, that is, has an intensity from 300 to 800? Write the percentage to `{TEST_FILES}/outputs/bone_percent.txt`.

### 196 — Mean of the voxels above a threshold
Load `{TEST_FILES}/benchmark_ct.nrrd` and compute the mean intensity of only those voxels that are brighter than 0. Write it to `{TEST_FILES}/outputs/bright_mean.txt`.

### 197 — Only the Yellow slice view
Load `{TEST_FILES}/MRHead.nrrd` and switch to the layout that shows only the Yellow slice view, with the loaded volume in it.

### 198 — Dual 3D layout with a white second view
Switch to the dual 3D layout (two 3D views side by side). Make the background of the second 3D view plain white (top and bottom color), and leave the background of the first 3D view as it is.

### 199 — Three axial levels
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. I want to compare three axial levels side by side: make the Red, Yellow and Green slice views all axial, at S = 8 mm, 16 mm and 24 mm respectively.

### 200 — Oblique slice
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Reformat the Red slice view to an oblique plane: the plane must pass through the point RAS (-24, -24, 16) and its normal must be (1, 1, 0).

### 201 — Blend two volumes in all slice views
Load `{TEST_FILES}/reg_fixed.nrrd` as `Reference` and `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. In all three slice views (Red, Yellow and Green) show `Reference` as the background and `Benchmark CT` as the foreground, with the foreground at 25 % opacity.

### 202 — Slice step
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. When I scroll through the Red slice view I want to move in steps of 5 mm instead of one voxel: set a prescribed slice spacing of 5 mm for the Red slice view only.

### 203 — Only the Green slice in 3D
Load `{TEST_FILES}/MRHead.nrrd`. In the 3D view I want to see only the coronal slice plane (the Green slice view); the Red and Yellow slice planes must not be shown in 3D.

### 204 — Interactive slice intersections
Load `{TEST_FILES}/MRHead.nrrd`, show the slice intersection lines in the slice views and make them interactive, so that I can drag and rotate the slice planes with the handles on the lines.

### 205 — Minimum intensity slab in the Green view
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. In the Green slice view only, turn on thick slab reconstruction with a minimum intensity projection over 8 mm. The Red and Yellow slice views stay as they are.

### 206 — Display range
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Set its gray scale so that intensity -200 is shown black and intensity 400 is shown white. This must be a fixed setting, not the automatic window/level.

### 207 — Window/level preset
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and apply the CT lung window/level preset of the Volumes module to it.

### 208 — Custom color table
Load `{TEST_FILES}/labelmap.nrrd` as a label map volume named `Tissue Labels`. Create a color table named `Tissue Colors` with three entries: 0 is `Background` (black, fully transparent), 1 is `Soft` (red, RGB 1, 0, 0, opaque) and 2 is `Dense` (white, RGB 1, 1, 1, opaque). Display `Tissue Labels` with this color table.

### 209 — Label outlines
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/labelmap.nrrd` as a label map volume named `Outline Labels`. Show the labels over the CT in the Red slice view (label layer), drawn as outlines only instead of filled regions.

### 210 — Shift a volume rendering preset
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Show it with volume rendering using the preset named `CT-AAA`, then shift the transfer functions of the rendering (scalar opacity and color) by 150 intensity units towards higher values, as the Shift slider of the Volume Rendering module does.

### 211 — Volume rendering in the second 3D view only
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Switch to the dual 3D layout and show a volume rendering of `Benchmark CT` in the second 3D view only, not in the first one.

### 212 — Crop a volume rendering to a box
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and enable volume rendering for it. Crop the rendering with its ROI to a box centered at RAS (-24, -24, 24) with a size of 30 x 30 x 14 mm.

### 213 — Maximum intensity projection rendering
Load `{TEST_FILES}/MRHead.nrrd`, show it with volume rendering, and change the ray casting technique of the 3D view to maximum intensity projection (MIP).

### 214 — CPU ray casting
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and show it with volume rendering that uses the CPU ray casting renderer (`VTK CPU Ray Casting`) instead of the GPU one.

### 215 — Volume rendering quality
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and show it with volume rendering. Set the volume rendering quality of the 3D view to `Maximum` and turn on surface smoothing.

### 216 — Color a model by a scalar
Load `{TEST_FILES}/mviz_scalar_sphere.vtp` as `Scalar Sphere`. Color the model by its point array `Height`, with the `Viridis` color table and a fixed (manual) scalar range from 0 to 30.

### 217 — Color legend of a model
Load `{TEST_FILES}/mviz_scalar_sphere.vtp`, color it by its `Side` array and show a color legend for the model with the title `Side (mm)`.

### 218 — Look inside a model
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. I want to look inside it: turn on frontface culling and turn off backface culling for this model.

### 219 — Project a model onto the slices
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Show it in the slice views, but as a projection of the whole model onto the slice plane instead of the usual intersection with the slice.

### 220 — Fill and outline per segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. In the slice views, show `Blob A` as an outline only (no fill) and `Blob B` as a fill only (no outline). Leave `Blob C` unchanged.

### 221 — Segmentation in 3D but not in the slice views
Load `{TEST_FILES}/blob_structures.seg.nrrd`. Show it in the 3D view, and hide it in all the slice views.

### 222 — Opacity of a segmentation in 3D
Load `{TEST_FILES}/blob_structures.seg.nrrd`, show it in 3D, and make all of its segments 40 % opaque in the 3D view.

### 223 — Closed surface in the slice views
Load `{TEST_FILES}/islands.seg.nrrd` as `Island Segmentation`. Display it in the slice views using its closed surface representation instead of the binary labelmap.

### 224 — Segmentation and model in different 3D views
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures` and `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Use the dual 3D layout: show the segmentation in 3D in the first 3D view only, and the model in the second 3D view only.

### 225 — Star glyphs
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Display its points with the `StarBurst2D` glyph, at a relative glyph scale of 4 (percent of the view size).

### 226 — Spheres of a fixed size
Load `{TEST_FILES}/landmarks_fixed.mrk.json`. Draw its points as 3D spheres with an absolute size of 3 mm, so that they do not change size when I zoom.

### 227 — Colors of selected and unselected points
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials`. Deselect its second control point (`Center`), and set the colors of the list so that selected points are red (1, 0, 0) and unselected points are blue (0, 0, 1).

### 228 — Label format
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Landmarks`. Set the control point label format of the list to `LM-%d` and rename the existing points accordingly: `LM-1`, `LM-2`, and so on, in their order.

### 229 — Lock one point and hide another
Load `{TEST_FILES}/fiducials.mrk.json`. Lock only the point `Center` so that it cannot be moved (the list itself stays unlocked), and hide the point `Posterior` without deleting it.

### 230 — ROI display
Create a markups ROI named `Target Box`, centered at (0, 0, 0) with a size of 40 x 30 x 20 mm. Draw it in green (0, 1, 0) with a fill opacity of 0.1 and an outline opacity of 1.0, and hide its interaction handles.

### 231 — Project points onto the slices
Load `{TEST_FILES}/fiducials.mrk.json` as `Benchmark Fiducials` and turn on the 2D projection of its points, so that they are drawn in the slice views even when they are not on the slice, with a projection opacity of 0.4.

### 232 — Camera position
Put the camera of the 3D view at RAS (0, -400, 100), looking at the point (0, 0, 0), with the superior direction (0, 0, 1) as view-up.

### 233 — Look at a model from above
Load `{TEST_FILES}/sphere_model.stl`. Point the camera of the 3D view straight down at the model from above (from superior), with anterior at the top of the picture and the focal point at the center of the model.

### 234 — Orthographic view with a given scale
Switch the 3D view to orthographic (parallel) projection and set the parallel scale of its camera to 60.

### 235 — Cube orientation marker in the 3D view
Show the cube orientation marker in the 3D view, in large size.

### 236 — Clip a model with a slice plane
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Put the Red slice view in axial orientation at S = 16 mm and clip the model with the Red slice plane (only the Red one, not Yellow or Green), so that one half of the sphere is cut away in the 3D view.

### 237 — Crosshair with intersection lines
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Show the crosshair as full intersection lines (crosshair mode `ShowIntersection`) with medium thickness, put it at RAS (-20, -30, 10), and move the three slice views to that position.

### 238 — Color legend with a title
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Show a color legend for it with the title `HU`, in horizontal orientation, with 5 labels.

### 239 — Color legend in one view
Load `{TEST_FILES}/MRHead.nrrd` as `MRHead`. Show a color legend for it, but only in the Red slice view, not in the other slice views or in the 3D view.

### 240 — A picture of each slice view
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Save a screenshot of each slice view on its own: Red to `{TEST_FILES}/outputs/view_red.png`, Yellow to `{TEST_FILES}/outputs/view_yellow.png` and Green to `{TEST_FILES}/outputs/view_green.png`.

### 241 — A picture of the whole four-up layout
Load `{TEST_FILES}/MRHead.nrrd`, switch to the four-up layout, and save one picture that shows the whole view layout (all four views together) to `{TEST_FILES}/outputs/four_up.png`.

### 242 — Line plot from a new table
Create a table named `Growth` with two columns: `Day` with the values 1, 2, 3, 4, 5 and `Size` with the values 2.0, 2.5, 3.1, 4.0, 5.2. Plot `Size` against `Day` (Day on the X axis) as a connected line: the plot series must be named `Growth Series`, and the chart `Growth Chart` with the title `Tumor growth`. Show the chart in a plot view.

### 243 — Marker plot from a CSV file
Load `{TEST_FILES}/mviz_profile.csv` as a table named `Profile`. Plot its `Intensity` column against its `Position` column as separate circle markers without a connecting line, in red (1, 0, 0), in a chart named `Profile Chart` with the X axis title `Position (mm)` and the Y axis title `Intensity`. Show the chart in a plot view.

### 244 — Histogram as a bar plot
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Compute the histogram of its voxel intensities with 40 bins of equal width from the minimum to the maximum intensity, and store it in a table named `CT Histogram` with the columns `Intensity` (bin centers) and `Count`. Show the histogram as a bar plot in a plot view.

### 245 — Hide a folder
Load `{TEST_FILES}/sphere_model.stl` and `{TEST_FILES}/fiducials.mrk.json`. In the subject hierarchy, create a folder named `Hidden Group`, move both loaded nodes into it, and hide the folder so that everything in it disappears from the views.

### 246 — One color for a folder
Load `{TEST_FILES}/sphere_model.stl` as `Sphere A` and `{TEST_FILES}/sphere_model_moved.stl` as `Sphere B`. Put both models in a new subject hierarchy folder named `Spheres`, and give the folder its own display color, green (0, 1, 0) with opacity 0.5, applied to everything in the folder so that it overrides the colors of the models.

### 247 — Affine landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks` and `{TEST_FILES}/mreg_landmarks_affine.mrk.json` as `Sheared Landmarks`. Both lists hold the same six landmarks in the same order, but the second set is rotated, shifted, stretched and sheared. Compute the affine transform that moves `Sheared Landmarks` onto `Fixed Landmarks` and store it in a linear transform node named `Landmark Affine`.

### 248 — Landmark residuals in a table
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_warped.mrk.json` (same six landmarks, same order). Register the warped points to the fixed ones with a rigid landmark registration, then make a table node named `Landmark Errors` with one row per landmark and two columns: `Label` (L1 ... L6) and `Error` (the distance in mm that remains between the registered point and its fixed counterpart).

### 249 — Find the misplaced landmark
I have two landmark lists, `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/mreg_landmarks_outlier.mrk.json`. The second is a rigidly moved copy of the first, same order, except that somebody clicked one landmark in the wrong place. Do a rigid landmark registration of the second list to the first and tell me which landmark sticks out: write the label of the landmark with the largest remaining error to `{TEST_FILES}/outputs/outlier.txt`.

### 250 — Rigid landmark registration without the outlier
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks` and `{TEST_FILES}/mreg_landmarks_outlier.mrk.json` as `Measured Landmarks`. The lists hold the same six landmarks in the same order, but one landmark of `Measured Landmarks` was misplaced by more than a centimeter; the other five are exact. Find the misplaced landmark, leave it out, and compute from the remaining five the rigid transform that moves `Measured Landmarks` onto `Fixed Landmarks`. Store it in a linear transform named `Clean Rigid`.

### 251 — Target registration error at held-out landmarks
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_warped.mrk.json` (same landmarks, same order). Compute a rigid landmark registration of the warped list to the fixed list from the first four landmarks only (L1 to L4). Then apply it to the two landmarks that were not used and write their target registration errors (distance to the fixed landmark, in mm) to `{TEST_FILES}/outputs/tre.txt`: first the error of L5, then the error of L6.

### 252 — Scale factor of a similarity registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_scaled.mrk.json`. Same landmarks, same order, but the second set comes from a scan with a wrong pixel size. Fit a similarity transform (rotation, translation, uniform scale) that maps the scaled landmarks onto the fixed ones and write its scale factor to `{TEST_FILES}/outputs/scale_factor.txt`.

### 253 — Rotation angle of a landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_moving.mrk.json` (same six landmarks, same order). By how many degrees is the moving set rotated? Compute the rigid transform between the two lists and write its rotation angle in degrees to `{TEST_FILES}/outputs/rotation_angle.txt`.

### 254 — Warp a model with a thin-plate spline
Load `{TEST_FILES}/landmarks_fixed.mrk.json` as `Fixed Landmarks`, `{TEST_FILES}/landmarks_warped.mrk.json` as `Warped Landmarks` and the model `{TEST_FILES}/sphere_model.stl`. Create a thin-plate spline transform named `Sphere Warp` that maps each point of `Warped Landmarks` onto the corresponding point of `Fixed Landmarks` (same order), apply it to the sphere model and harden it, so that the model's points are really moved.

### 255 — Bring a segmentation into the moving space
Load `{TEST_FILES}/landmarks_fixed.mrk.json`, `{TEST_FILES}/landmarks_moving.mrk.json` and the segmentation `{TEST_FILES}/blob_structures.seg.nrrd`. The segmentation was drawn in the space of the fixed landmarks, and I need it in the space of the moving landmarks. Compute the rigid transform that moves the fixed landmarks onto the moving ones (same landmarks, same order), store it in a linear transform named `Fixed To Moving`, apply it to the segmentation and harden it.

### 256 — Save a similarity landmark registration
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and `{TEST_FILES}/landmarks_scaled.mrk.json` (same landmarks, same order). Compute the similarity transform (rigid plus uniform scaling) that moves the scaled landmarks onto the fixed ones and save it as an ITK transform file, `{TEST_FILES}/outputs/similarity.tfm`.

### 257 — Registration that starts from an initial transform
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/mreg_moving_turned.nrrd` as `Moving`. `Moving` is turned by a large angle, so an automatic registration needs a starting point: load the transform `{TEST_FILES}/mreg_initial.h5`, which is a rough manual alignment of `Moving` to `Fixed`, and use it as the initial transform of a rigid image registration (General Registration, BRAINS). Store the final result in a linear transform named `Refined` and put `Moving` under it.

### 258 — Rotation found by an image registration
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_rot.nrrd`. The second image is a shifted and rotated copy of the first. Register it to the first image rigidly and write the rotation angle of the resulting transform, in degrees, to `{TEST_FILES}/outputs/registration_rotation.txt`.

### 259 — Affine registration saved as an image
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_scaled.nrrd`. The second image is stretched and shifted relative to the first. Register it to the first image with an affine image registration and save the registered image, resampled on the grid of the first image, as `{TEST_FILES}/outputs/affine_registered.nrrd`.

### 260 — Difference before and after a registration
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_shift.nrrd` as `Moving`. I want to know how much a rigid registration improves the match. First resample `Moving` onto the grid of `Fixed` without any registration (linear interpolation) and compute the mean absolute intensity difference to `Fixed` over all voxels. Then register `Moving` to `Fixed` rigidly, resample the registered image on the grid of `Fixed` and compute the mean absolute difference again. Write the two numbers, before first and after second, to `{TEST_FILES}/outputs/registration_mad.txt`.

### 261 — Deformable registration saved as an image
Load `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_warp.nrrd`; the second is a slightly distorted version of the first. Undo the distortion with a BSpline registration of the second image to the first, and save the corrected image (on the grid of the first image) as `{TEST_FILES}/outputs/warp_corrected.nrrd`.

### 262 — Register an image and take a model along
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed`, `{TEST_FILES}/reg_moving_far.nrrd` as `Moving` and the model `{TEST_FILES}/sphere_model.stl` as `Marker`. `Moving` shows the same object as `Fixed` but lies far away from it, and `Marker` belongs to `Moving`. Register `Moving` to `Fixed` with a rigid image registration, store the result in a linear transform named `Far Rigid`, and put both `Moving` and `Marker` under `Far Rigid` without hardening.

### 263 — Affine registration followed by a BSpline registration
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_warp.nrrd` as `Moving`. Register `Moving` to `Fixed` in two separate steps: first an affine image registration (an affine stage alone, without a separate rigid stage before it) whose result is stored in a linear transform named `Warp Affine`, then a BSpline registration that starts from `Warp Affine` and stores its result in a transform named `Warp BSpline`. Write the final registered image, on the grid of `Fixed`, to a new volume named `Warp Corrected`.

### 264 — Overlap of a segment after registration
Load the images `{TEST_FILES}/reg_fixed.nrrd` and `{TEST_FILES}/reg_moving_rot.nrrd`, the segmentation `{TEST_FILES}/blob_structures.seg.nrrd` as `Reference Blobs` (drawn on the first image) and the segmentation `{TEST_FILES}/mreg_blobs_moved.seg.nrrd` as `Moved Blobs` (drawn on the second image). Register the second image to the first with a rigid image registration and apply the resulting transform to `Moved Blobs`. Then compute the Dice coefficient between the segment `Blob A` of `Moved Blobs`, at its registered position, and the segment `Blob A` of `Reference Blobs`, and write it to `{TEST_FILES}/outputs/blob_a_dice.txt`.

### 265 — Similarity image registration
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/mreg_moving_zoom.nrrd` as `Moving`. `Moving` shows the same object, slightly shifted and rotated and uniformly magnified. Register `Moving` to `Fixed` with an image registration that allows rotation, translation and one uniform scale factor, but no shearing or anisotropic scaling (7 degrees of freedom; ScaleVersor3D in BRAINS). Store the result in a linear transform named `Zoom Registration` and apply it to `Moving`.

### 266 — Resample with a transform onto a reference grid
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed`, `{TEST_FILES}/reg_moving_rot.nrrd` as `Moving` and the transform `{TEST_FILES}/mreg_rot_to_fixed.h5`, which aligns `Moving` with `Fixed`. Do not run a registration. Resample `Moving`, moved by this transform, onto the voxel grid of `Fixed` with linear interpolation, into a new volume named `Moving Aligned`.

### 267 — Nearest-neighbor resampling with a half-voxel shift
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a linear transform named `Half Shift` that translates by 2.5 mm along R. Resample `Benchmark CT`, moved by `Half Shift`, onto its own original voxel grid with nearest-neighbor interpolation, into a new volume named `CT Shifted NN`. `Benchmark CT` itself must keep its voxels and geometry.

### 268 — Rotate an image and resample it onto its own grid
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Rotate the image by 20 degrees about the S axis around the center of the volume, and resample the rotated image back onto the original voxel grid of `Benchmark CT` with linear interpolation, into a new volume named `CT Rotated`. `Benchmark CT` itself must keep its voxels and geometry.

### 269 — Apply a deformable transform from a file to an image
Load `{TEST_FILES}/reg_moving_warp.nrrd` as `Distorted` and the transform `{TEST_FILES}/mreg_warp_correction.h5`, a BSpline transform that corrects the distortion of this image. Apply the transform to the image and write the corrected image, resampled on the same voxel grid as `Distorted`, to a new volume named `Warp Corrected`.

### 270 — Convert a BSpline transform to a grid transform
Load `{TEST_FILES}/reg_moving_warp.nrrd` as `Distorted` and the BSpline transform `{TEST_FILES}/mreg_warp_correction.h5`. Convert the BSpline transform to a grid transform (displacement field) sampled on the voxel grid of `Distorted`, and name the new transform node `Warp Grid`.

### 271 — World position of a point under nested transforms
Create a linear transform `Outer` that translates by 10 mm along R, and a linear transform `Inner` that rotates by 90 degrees about the S axis. Put `Inner` under `Outer`. Create a point list named `Probe` with one control point at (5, 0, 0) and put it under `Inner`. Do not harden anything. Write the world (RAS) position of the point, as three numbers R, A, S, to `{TEST_FILES}/outputs/probe_world.txt`.

### 272 — Harden only the inner transform
Load the model `{TEST_FILES}/sphere_model.stl`. Create a linear transform `Outer` that translates by 40 mm along S, and a linear transform `Inner` that translates by 30 mm along R; `Inner` is under `Outer` and the model is under `Inner`. Now harden only the `Inner` step into the model: the model's own points must be moved by the shift of `Inner`, and the model must end up directly under `Outer`, which stays unchanged and un-hardened.

### 273 — Flatten a transform chain
Build a small kinematic chain of linear transforms: `Table` translates by 50 mm along S, `Arm` rotates by 45 degrees about the A axis, `Tool` translates by 20 mm along R. `Tool` is under `Arm`, and `Arm` is under `Table`. Then create one more linear transform named `Tool To World`, not under any other transform, whose matrix is the complete transform from `Tool` to world coordinates.

### 274 — World coordinates of points under a transform
Load the point list `{TEST_FILES}/fiducials.mrk.json` and the transform `{TEST_FILES}/rigid_transform.h5`. Put the points under the transform but don't harden it. Then write the world (RAS) coordinates of the three points to `{TEST_FILES}/outputs/fiducials_world.csv`, one line per point in list order: label, R, A, S.

### 275 — Pose of a tool relative to a camera
A tracker reports two poses as matrices that map to world coordinates. Create a linear transform `Camera` with the matrix (rows) [0, -1, 0, 100], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1] and a linear transform `Tool` with the matrix [1, 0, 0, 120], [0, 1, 0, 30], [0, 0, 1, -10], [0, 0, 0, 1]. Then create a linear transform `Tool In Camera` holding the pose of the tool in the coordinate system of the camera, that is the matrix M for which `Camera` times M equals `Tool`.

### 276 — Harden one transform on three kinds of nodes
Load the transform `{TEST_FILES}/shift_transform.h5`, the volume `{TEST_FILES}/benchmark_ct.nrrd`, the model `{TEST_FILES}/sphere_model.stl` and the point list `{TEST_FILES}/fiducials.mrk.json`. Move all three data nodes with the transform and make the move permanent on each of them (harden it).

### 277 — Mark where a transform sends a point
Load the transform `{TEST_FILES}/rigid_transform.h5`. Where does it move the point (10, 0, 0)? Create a point list named `Mapped` with a single control point at that transformed position.

### 278 — Which point ends up at the origin
Load the transform `{TEST_FILES}/rigid_transform.h5`. Which point is moved exactly onto the origin (0, 0, 0) by this transform? Write its R, A, S coordinates to `{TEST_FILES}/outputs/origin_source.txt`.

### 279 — Rotate a point list permanently
Open `{TEST_FILES}/fiducials.mrk.json`, turn the points by 90 degrees about the S axis (around the origin) with a linear transform named `Quarter Turn`, and harden the transform on the points so that their own coordinates change.

### 280 — Harden a transform from a file on a segmentation
Load the segmentation `{TEST_FILES}/mreg_blobs_moved.seg.nrrd` and the transform `{TEST_FILES}/mreg_rot_to_fixed.h5`. Apply the transform to the segmentation and harden it.

### 281 — Scale a model about its center
Load `{TEST_FILES}/sphere_model.stl` and make the sphere twice as large in every direction. Its center has to stay where it is, and the change must be permanent (hardened into the model's points).

### 282 — Mirrored copy of a model
Load `{TEST_FILES}/sphere_model.stl` as `Sphere`. Create a second model named `Sphere Mirrored` that is the left-right mirror image of `Sphere`, reflected across the sagittal plane R = 0. Leave `Sphere` itself unchanged.

### 283 — Reflection across a shifted sagittal plane
Load `{TEST_FILES}/fiducials.mrk.json`. Create a linear transform named `Mirror Plane` that reflects across the plane R = 10 (the sagittal plane shifted 10 mm to the right), and put the point list under it without hardening.

### 284 — Scale factors of a transform from a file
Load the transform `{TEST_FILES}/mreg_scale_rot.tfm`. It scales along the R, A and S axes by three different factors, then rotates and translates. Work out the three scale factors and write them, in the order R, A, S, to `{TEST_FILES}/outputs/scale_factors.txt`.

### 285 — Convert a transform file and write its matrix
Load `{TEST_FILES}/rigid_transform.h5`, save the transform in ITK text format as `{TEST_FILES}/outputs/rigid_copy.tfm`, and also write its 4x4 matrix as Slicer shows it (RAS, transform to parent) to `{TEST_FILES}/outputs/rigid_matrix.txt`: four lines with four numbers each and nothing else.

### 286 — Rotation about a diagonal axis
Create a linear transform named `Axis Spin` that rotates by 120 degrees about the axis through the origin with direction (1, 1, 1).

### 287 — Rotate a model about a pivot point
Load `{TEST_FILES}/sphere_model.stl`. Create a linear transform named `Pivot Turn` that rotates by 45 degrees about an axis parallel to the A axis that passes through the point (10, 20, 30), so that this point stays where it is. Apply the transform to the sphere without hardening it.

### 288 — Two rotations and a translation in a given order
Create a linear transform named `Pose` that does three things in this order: first rotate by 90 degrees about the R axis, then rotate by 90 degrees about the A axis, then translate by (1, 2, 3) mm. Both rotations are positive in the right-hand sense (counter-clockwise when looking against the axis direction) and go around the origin.

### 289 — Half of a transform
Create a linear transform named `Full` that rotates by 60 degrees about the S axis and then translates by (20, 0, 10) mm. Then create a linear transform named `Half Way` that is exactly half of that motion: a rotation by 30 degrees about S with the translation chosen so that applying `Half Way` twice gives the same result as applying `Full` once.

### 290 — Inverse of a deformable transform
Load the BSpline transform `{TEST_FILES}/mreg_warp_correction.h5`. Create a second transform node named `Inverse Warp` that is the inverse of the loaded transform. The loaded transform itself has to stay as it is.

### 291 — Split a rigid transform into rotation and translation
Load the transform `{TEST_FILES}/rigid_transform.h5`. Split it into two linear transforms: `Rotation Part`, which only rotates (no translation), and `Translation Part`, which only translates. Put `Rotation Part` under `Translation Part`, so that a node placed under `Rotation Part` is moved exactly as by the loaded transform.

### 292 — Surface registration with ICP
Load the models `{TEST_FILES}/mreg_shape.stl` as `Target Shape` and `{TEST_FILES}/mreg_shape_moved.stl` as `Source Shape`. They are the same surface, but `Source Shape` was shifted and rotated a little. Register `Source Shape` to `Target Shape` with a rigid iterative closest point (ICP) surface registration, store the result in a linear transform named `ICP Transform` and put `Source Shape` under it without hardening.

### 293 — Surface registration with scaling
Load the models `{TEST_FILES}/mreg_shape.stl` as `Target Shape` and `{TEST_FILES}/mreg_shape_scaled.stl` as `Source Shape`. `Source Shape` is the same surface, but a bit larger, shifted and slightly rotated. Register `Source Shape` to `Target Shape` with an iterative closest point registration that also fits a uniform scale factor (similarity). Store the result in a linear transform named `ICP Similarity` and put `Source Shape` under it without hardening.

### 294 — Stand an object upright along its long axis
Load `{TEST_FILES}/mreg_ellipsoid.nrrd`. It shows one bright elongated object (voxels above 250) that lies tilted in the image. Find the centroid and the principal axes of the object and create a linear transform named `Upright` that rotates the image about the object's centroid so that the object's longest axis points along the S axis. The centroid has to stay in place. Apply the transform to the image without hardening it.

### 295 — Align the centers of two images
Load `{TEST_FILES}/reg_fixed.nrrd` as `Fixed` and `{TEST_FILES}/reg_moving_far.nrrd` as `Moving`. Without running a registration, create a linear transform named `Center Align` that only translates, by the vector from the center of `Moving` to the center of `Fixed`, and put `Moving` under it so that the two image centers coincide.

### 296 — Change a loaded transform and save it
Load the transform `{TEST_FILES}/shift_transform.h5`, add 5 mm more translation along S to it (change the loaded node itself, keep the rest of the transform), and save the changed transform to `{TEST_FILES}/outputs/shift_updated.h5`.

### 297 — Maximum entropy threshold
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image`. Create a segmentation named `Auto Threshold` with `Blob Image` as source volume and add a segment named `Bright`. Let the automatic threshold method "Maximum entropy" choose the lower threshold (threshold above) and put every voxel above it into `Bright`.

### 298 — Air below the Otsu threshold
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. I want the air around the phantom as a segment: let Otsu's method pick the threshold and put all voxels below it into a segment named `Air` of a new segmentation named `Air Segmentation`.

### 299 — Two intensity ranges in one segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Tissue Segmentation` with `Benchmark CT` as source volume. Add one segment named `Soft And Metal` that contains the voxels with intensity from 0 to 100 and also the voxels with intensity 1000 or higher. Voxels between these two ranges must not be in the segment.

### 300 — Threshold only the upper half
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Upper Bone` with `Benchmark CT` as source volume, and in it a segment named `Bone Top` with the voxels from 300 to 800 whose center is at S = 16 mm or higher. Bone voxels below S = 16 mm stay out of the segment.

### 301 — Grow two seeds and drop the background
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/ct_seeds.seg.nrrd` as `CT Seeds`. The segmentation has a seed in the bone (`Bone`) and seeds everywhere else (`Background`). Grow the seeds on `Benchmark CT` with "Grow from seeds" and apply. Afterwards delete the `Background` segment, so that `Bone` is the only segment left.

### 302 — Cut a structure out of the image
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Make a new volume named `Blob B Crop` that shows only the structure `Blob B`: crop the image to the bounding box of the segment `Blob B` (exactly the voxels the segment spans, no padding, same voxel size and same position in space) and set every voxel outside the segment to 0. `Blob Image` itself must not change.

### 303 — Grow one segment without touching the other
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Grow segment `B` by 3 mm in place (Margin effect). Segment `A` overlaps `B` and must stay exactly as it is, so allow the segments to overlap.

### 304 — Rim around a segment
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Add a segment named `Rim` that is the 2 mm thick layer just outside `Segment_1`: the voxels that growing `Segment_1` by 2 mm would add to it. `Rim` must not contain any voxel of `Segment_1`, and `Segment_1` and `Segment_2` stay unchanged.

### 305 — Median smoothing of a noisy segment
Load `{TEST_FILES}/mseg_noisy.seg.nrrd` as `Noisy Ball`. Its segment `Noisy` is a ball with single-voxel holes inside and single-voxel specks around it. Clean it with the Segment Editor's Smoothing effect, method median, kernel size 3 mm.

### 306 — Joint smoothing
Load `{TEST_FILES}/mseg_blocks.seg.nrrd` as `Blocks`. It has two box-shaped segments, `Block One` and `Block Two`, that touch each other. Smooth both at once with the Smoothing effect's "Joint smoothing" method, smoothing factor 0.5, so that the sharp corners get rounded while the two segments still touch without overlapping.

### 307 — Keep the island at a point
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. The segment `TumorMask` consists of several islands. Keep only the island that contains the point RAS (-6, -22, 4) and remove all the others.

### 308 — Remove the largest island
Load `{TEST_FILES}/islands_sizes.seg.nrrd`. This time I want the opposite of the usual cleanup: remove the largest island of `TumorMask` and keep all the smaller ones.

### 309 — Keep the two largest islands
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. In the segment `TumorMask` keep the two largest islands and remove every other island.

### 310 — Split islands, dropping tiny ones
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. Split the segment `TumorMask` into one segment per island with the Islands effect, with a minimum island size of 5 voxels, so that islands smaller than 5 voxels are dropped.

### 311 — Move the largest island into its own segment
Load `{TEST_FILES}/islands_sizes.seg.nrrd` as `Sized Islands`. Take the largest island out of `TumorMask` and put it into a new segment named `Main`. All the other islands stay in `TumorMask`. The segmentation ends up with exactly these two segments.

### 312 — Overwrite a segment with a copy of another
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Replace the content of segment `B` with a copy of segment `A` (Logical operators, Copy), so that both segments cover exactly the same voxels. `A` does not change and the segmentation keeps its two segments.

### 313 — Voxels in exactly one of two segments
Load `{TEST_FILES}/overlap.seg.nrrd`. Add a segment called `Either` holding the voxels that are in `A` or in `B` but not in both. `A` and `B` stay as they are.

### 314 — Clear a segment
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Clear segment `A`: it should stay in the segmentation under its name, but without any voxels. Don't touch `B`.

### 315 — Fill a segment completely
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Fill segment `B` completely, so that it covers every voxel of the segmentation's grid (48 x 48 x 32 voxels). Segment `A` must keep its voxels, so the two segments will overlap.

### 316 — Hollow around the surface
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Hollow segment `A` with the "Hollow" effect, using the current segment as the medial surface and a shell thickness of 4 mm, so the shell extends 2 mm to each side of the old surface. Leave segment `B` unchanged.

### 317 — Wall around a segment
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Add a segment named `A Wall`: a 2 mm thick wall that encloses `A` from the outside (what the Hollow effect gives for a copy of `A` when the segment is used as the inside surface, shell thickness 2 mm). `A` and `B` themselves stay unchanged.

### 318 — Two discs and fill between them
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Interp` with `Benchmark CT` as source volume and a segment named `Tube`. Draw `Tube` on two axial slices only: a disc of radius 6 mm centered at R = -24, A = -24 on the slice S = 8 mm and the same disc on the slice S = 24 mm. Then run "Fill between slices" and apply it, so the segment becomes a solid tube between the two slices.

### 319 — Blank out a segment in the image
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Create a new volume named `CT Hole`: a copy of `Benchmark CT` where every voxel inside segment `A` is set to 0 and everything else keeps its value. Leave `Benchmark CT` unchanged.

### 320 — Binary mask volume from a segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Create a volume named `A Mask` on the grid of `Benchmark CT` that is 255 inside segment `A` and 0 everywhere else.

### 321 — Cut a spherical hole
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Remove from segment `A` every voxel whose center is within 5 mm of the point RAS (-20, -24, 16), leaving a spherical hole in the middle of `A`. Leave `B` unchanged.

### 322 — Split a segment into left and right halves
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Split segment `A` by the sagittal plane R = -19.5 mm into two new segments: `A Right` with the voxels of `A` whose R coordinate is greater than -19.5, and `A Left` with the voxels of `A` whose R coordinate is less than -19.5. Keep `A` and `B` as they are.

### 323 — Keep the part above a plane
Load `{TEST_FILES}/overlap.seg.nrrd`. Cut segment `B` with the axial plane S = 15.5 mm and keep only the part above the plane (S greater than 15.5); erase the part below it. `A` is not changed.

### 324 — Cylinder-shaped segment
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Rod Segmentation` with `Benchmark CT` as source volume and add a segment named `Rod` shaped like a cylinder: radius 4 mm, its axis parallel to the S axis through R = -24, A = -24, reaching from S = 5 mm to S = 25 mm.

### 325 — Add a threshold segment that may overlap
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Add a segment named `Bone` to `Overlap Segmentation` with all voxels of `Benchmark CT` from 300 to 800. The new segment overlaps `A` and `B`; they must not lose any voxels (allow overlap between segments).

### 326 — Add a threshold segment that overwrites the others
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Add a segment named `Bone` to `Overlap Segmentation` with all voxels of `Benchmark CT` from 300 to 800, and let it overwrite the other segments: every voxel that goes into `Bone` has to be removed from `A` and from `B`.

### 327 — Grow only into soft tissue
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Grow segment `A` by 3 mm with the Margin effect, but restrict the editable intensity range so that `A` can only grow into voxels where `Benchmark CT` is 0 or higher (not into the air, which is -1000). `A` keeps all the voxels it has now, and `B` must not change.

### 328 — Reorder segments
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Its segments are in the order `Blob A`, `Blob B`, `Blob C`. Reverse the order so that the segment list reads `Blob C`, `Blob B`, `Blob A`. Don't change the segments themselves.

### 329 — Clean up a segment list
Load `{TEST_FILES}/ct_seeds4.seg.nrrd` as `CT Seeds`. Remove the segments `Air` and `Soft Tissue` from it and rename `Metal` to `Implant`. `Bone` stays as it is.

### 330 — Move a segment to another segmentation
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation` and `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Move segment `B` from `Overlap Segmentation` into `Label Segmentation`: afterwards `Overlap Segmentation` holds only `A`, and `Label Segmentation` holds `Segment_1`, `Segment_2` and `B`.

### 331 — Set the terminology of a segment
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Set the terminology of `Segment_1` to the standard entry for the liver (category "Anatomical Structure", type "Liver", SNOMED CT code 10200004), and rename the segment to `Liver`.

### 332 — Segment status
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Set the status of segment `Blob A` to completed and the status of `Blob B` to flagged (the status column of the segment list). `Blob C` stays "not started".

### 333 — Name segments by size
Load `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. It has two segments of different size. Rename the one with the larger volume to `Large` and the other one to `Small`.

### 334 — Collect segments from two segmentations
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation` and `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Create a third segmentation named `Merged` that contains copies of all four segments (`A`, `B`, `Segment_1`, `Segment_2`) under their names. The two loaded segmentations keep their segments.

### 335 — Decimated closed surface
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Set the closed surface conversion parameter `Decimation factor` to 0.5 and then create the closed surface representation of the segmentation.

### 336 — Label map with chosen label values
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Export it to a label map volume named `Blob Labels` in which `Blob A` has the label value 10, `Blob B` 20 and `Blob C` 30 (for example with a color table that has these names at these indices). Background stays 0.

### 337 — Export two segments on a reference grid
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Export only the segments `Blob B` and `Blob C` to a label map volume named `BC Labels` that has the geometry of `Blob Image` (64 x 64 x 48 voxels). `Blob A` must not appear in the label map.

### 338 — Import a label map with segment names
Load `{TEST_FILES}/labelmap.nrrd` as a label map volume named `Labels`. Import it into a new segmentation named `From Labels` and name the segments: label value 1 becomes `Core`, label value 2 becomes `Satellite`.

### 339 — One OBJ file per segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures` and save the surface of every segment as an OBJ file into the folder `{TEST_FILES}/outputs/blobs`. The files must be named after the segments only: `Blob A.obj`, `Blob B.obj` and `Blob C.obj`.

### 340 — Threshold on a finer grid
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a segmentation named `Fine Segmentation` whose geometry is `Benchmark CT` oversampled by a factor of 2 (0.5 mm voxels instead of 1 mm). Then add a segment named `Bone` with the voxels from 300 to 800, so that the segment's labelmap has 0.5 mm spacing.

### 341 — Export a segment on a coarser grid
Load `{TEST_FILES}/mseg_coarse.nrrd` as `Coarse CT` (2 mm voxels) and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation` (1 mm voxels). Export only segment `A` to a label map volume named `A Coarse` that has exactly the geometry of `Coarse CT`.

### 342 — Resample a segmentation to another grid
Load `{TEST_FILES}/mseg_coarse.nrrd` as `Coarse CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. The segmentation has 1 mm voxels. Change the geometry of the segmentation to that of `Coarse CT` and resample its segments `A` and `B`, so that their binary labelmaps are on the 2 mm grid of `Coarse CT`.

### 343 — Reference geometry from another volume
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation`. Set the reference image geometry of `Label Segmentation` to the geometry of `Blob Image` (make `Blob Image` its source geometry). The two segments keep their voxels.

### 344 — Edit a segmentation and save it
Load `{TEST_FILES}/blob_structures.seg.nrrd`. Delete the segment `Blob C`, rename `Blob A` to `Lesion`, and save the segmentation as `{TEST_FILES}/outputs/blobs_edit.seg.nrrd`.

### 345 — Two segments in one STL file
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation` and save the surfaces of `A` and `B` together in a single STL file, `{TEST_FILES}/outputs/overlap_merged.stl`. Write no other STL file to the outputs folder.

### 346 — Label map file with its color table
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Export all segments to a label map and save it as `{TEST_FILES}/outputs/blob_labels.nrrd`. Save the color table that tells which label value belongs to which segment next to it, as `{TEST_FILES}/outputs/blob_colors.ctbl`.

### 347 — Surface area of every segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures` and compute the surface area of each of its segments. Write the result to `{TEST_FILES}/outputs/blob_surface.csv`, one line per segment: the segment name, a comma, and the surface area in mm2.

### 348 — Volumes in cm3 in a two-column table
Load `{TEST_FILES}/blob_structures.seg.nrrd`. I need a table node named `Blob Volumes` with exactly two columns, `Segment` and `Volume cm3`, and one row per segment holding the segment name and its volume in cm3.

### 349 — Elongation and flatness
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Use Segment Statistics to get the elongation and the flatness of segment `Blob B`, and write the two numbers, elongation first, to `{TEST_FILES}/outputs/blob_b_shape.txt`.

### 350 — Roundness
How round is the segment `Blob A` in `{TEST_FILES}/blob_structures.seg.nrrd`? Load the file, compute the roundness of that segment with Segment Statistics and write it to `{TEST_FILES}/outputs/blob_a_roundness.txt`.

### 351 — Direction of the longest axis
Load `{TEST_FILES}/mquant_rod.seg.nrrd` as `Rod Segmentation`. Its segment `Rod` is elongated. Write the direction of its longest principal axis as a unit vector (three numbers: R, A, S) to `{TEST_FILES}/outputs/rod_axis.txt`.

### 352 — Oriented bounding box
Load `{TEST_FILES}/mquant_rod.seg.nrrd` and compute the oriented bounding box of the segment `Rod` with Segment Statistics. Write the three side lengths of the box in mm, from the longest to the shortest, to `{TEST_FILES}/outputs/rod_obb.txt`.

### 353 — Segments sorted by their largest diameter
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Measure the Feret diameter (largest diameter) of every segment and write the segments to `{TEST_FILES}/outputs/diameter_order.txt` sorted from the largest to the smallest diameter, one line per segment with the segment name and its diameter in mm.

### 354 — Percentiles inside a segment
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Write the 5th percentile and then the 95th percentile of the intensities of `Blob Image` inside segment `Blob A` to `{TEST_FILES}/outputs/blob_a_percentiles.txt`.

### 355 — Volume after growing a segment
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Grow the segment `Blob C` by a margin of 2 mm, then write the new volume of `Blob C` in mm3 to `{TEST_FILES}/outputs/blob_c_grown.txt`.

### 356 — Centroid of a segment under a transform
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Create a linear transform named `Shift` that translates by (15, -10, 5) mm and put the segmentation under it. Where is the centroid of segment `Blob A` now, in world coordinates? Write it as three numbers (R, A, S, in mm) to `{TEST_FILES}/outputs/blob_a_world_center.txt`.

### 357 — Statistics as a tab-separated file with chosen columns
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/labelmap.nrrd` as a segmentation named `Label Segmentation` (its segments are `Segment_1` and `Segment_2`). Write `{TEST_FILES}/outputs/label_stats.tsv`, tab-separated: a header line with the columns `Segment`, `Voxels` and `Mean`, then one line per segment with the segment name, its number of voxels and the mean intensity of `Benchmark CT` inside it.

### 358 — Volume ratio of two segments
Load `{TEST_FILES}/blob_structures.seg.nrrd`. How many times larger is the volume of `Blob A` than the volume of `Blob C`? Write the ratio, rounded to two decimals, to `{TEST_FILES}/outputs/volume_ratio.txt`.

### 359 — Segment with the highest mean intensity
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. In which segment is the mean intensity of `Blob Image` the highest? Write the name of that segment and its mean intensity to `{TEST_FILES}/outputs/brightest_segment.txt`.

### 360 — Statistics as JSON
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures`. Write `{TEST_FILES}/outputs/blob_stats.json`: a JSON object with the segment names as keys, where each value is an object with `volume_mm3` (the volume of the segment) and `mean` (the mean intensity of `Blob Image` in the segment).

### 361 — Mean intensity where one segment does not overlap the other
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT` and `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation`. Segments `A` and `B` overlap. Without changing the segments, compute the mean intensity of `Benchmark CT` in the part of `A` that is not in `B` and write it to `{TEST_FILES}/outputs/a_only_mean.txt`.

### 362 — Jaccard index
Load `{TEST_FILES}/overlap.seg.nrrd`. Write the Jaccard index (intersection over union) of its segments `A` and `B` to `{TEST_FILES}/outputs/jaccard.txt`.

### 363 — Hausdorff distance
Load `{TEST_FILES}/overlap.seg.nrrd` as `Overlap Segmentation` and compute the Hausdorff distance (the maximum, not an average or a percentile) between its segments `A` and `B`. Write it in mm to `{TEST_FILES}/outputs/hausdorff.txt`.

### 364 — Labelmap volume and closed surface volume
Segment Statistics can measure the volume of a segment from its binary labelmap and from its closed surface. Load `{TEST_FILES}/blob_structures.seg.nrrd`, get both volumes of segment `Blob A` in mm3 and write them to `{TEST_FILES}/outputs/blob_a_volumes.txt` as two lines: `labelmap: <number>` and `surface: <number>`.

### 365 — Sizes of the islands in a table
Load `{TEST_FILES}/islands_sizes.seg.nrrd`. Its segment `TumorMask` consists of several separate islands. Without changing the segmentation, put the size of each island into a table node named `Island Sizes` with a single column named `Voxels`: one row per island with its number of voxels, the biggest island first.

### 366 — Dice coefficient of segments in two segmentations
Load `{TEST_FILES}/blob_structures.seg.nrrd` as `Blob Structures` and `{TEST_FILES}/mquant_rod.seg.nrrd` as `Rod Segmentation`. How much do segment `Blob A` of the first and segment `Rod` of the second overlap? Write their Dice coefficient to `{TEST_FILES}/outputs/rod_blob_dice.txt`.

### 367 — Line between two named landmarks
Load `{TEST_FILES}/landmarks_fixed.mrk.json`. Create a line markup named `L2-L5` from the landmark labeled `L2` to the landmark labeled `L5`, and write the length of the line in mm, rounded to one decimal, to `{TEST_FILES}/outputs/l2_l5_length.txt`.

### 368 — Angle between two lines
Create two line markups: `Line A` from (0, 0, 0) to (40, 0, 0) and `Line B` from (5, 5, 0) to (25, 25, 10). What is the angle between the directions of the two lines? Write it in degrees to `{TEST_FILES}/outputs/line_angle.txt`.

### 369 — Angle between two planes
Create a plane markup `Plane A` with origin (0, 0, 0) and normal (0, 0, 1) and a plane markup `Plane B` with origin (0, 0, 0) and normal (0, 1, 1). Write the angle between the two planes in degrees to `{TEST_FILES}/outputs/plane_angle.txt`.

### 370 — Length and mean curvature of a curve
Create a curve markup named `Arc` through these points, in this order: (25, 0, 0), (21.65, 12.5, 0), (12.5, 21.65, 0), (0, 25, 0), (-12.5, 21.65, 0), (-21.65, 12.5, 0), (-25, 0, 0). Write the length of the curve in mm and its mean curvature in 1/mm to `{TEST_FILES}/outputs/arc_measure.txt`.

### 371 — Perimeter and area of a triangle
Create a closed curve markup named `Triangle` with straight (linear) segments through (0, 0, 0), (30, 0, 0) and (30, 0, 40). Write its perimeter in mm and then its area in mm2 to `{TEST_FILES}/outputs/triangle.txt`.

### 372 — Distance from a point to a line
Create a line markup named `Axis` from (-20, 0, 0) to (20, 0, 0) and a point list named `Target` with one point at (5, 12, -9). How far is the point from the line? Write the distance in mm to `{TEST_FILES}/outputs/point_line_distance.txt`.

### 373 — Distances between all pairs of landmarks
Load `{TEST_FILES}/landmarks_fixed.mrk.json`. Make a table node named `Landmark Distances` with the columns `From`, `To` and `Distance`: one row for every pair of landmarks (each pair once, 15 rows), with the labels of the two landmarks and the distance between them in mm.

### 374 — Nearest landmark
Load `{TEST_FILES}/landmarks_fixed.mrk.json`. Which landmark is closest to the position RAS (12, 4, 6)? Write its label and its distance from that position in mm to `{TEST_FILES}/outputs/nearest_landmark.txt`.

### 375 — Bounding box of landmarks as an ROI
Load `{TEST_FILES}/landmarks_fixed.mrk.json` and create an ROI markup named `Landmark Box` that is the smallest axis-aligned box containing all the landmarks.

### 376 — Volume of an ROI
Create an ROI markup named `Box` centered at RAS (5, -5, 10) with size (30, 20, 12.5) mm and write the volume of the box in cm3 to `{TEST_FILES}/outputs/box_volume.txt`.

### 377 — Maximum and standard deviation inside an ROI
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image`. Create an ROI markup named `Blob ROI` centered at RAS (9.5, 5.5, 3.5) with size (10, 10, 10) mm. Take the voxels of `Blob Image` whose centers are inside the ROI and write their maximum intensity and then the standard deviation of their intensities to `{TEST_FILES}/outputs/roi_stats.txt`.

### 378 — Point at half of the length of a curve
Create a curve markup named `Path` with straight (linear) segments through (0, 0, 0), (40, 0, 0) and (40, 30, 0). Then add a point list named `Midpoint` with a single point on the curve at half of the curve's length.

### 379 — Intensities at landmarks in a table
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and `{TEST_FILES}/landmarks_fixed.mrk.json` as `Landmarks`. Read the intensity of `Blob Image` at every landmark and put the result into a table node named `Landmark Intensities` with the columns `Label` and `Intensity`, one row per landmark.

### 380 — Intensity profile along a line in a table
Load `{TEST_FILES}/reg_fixed.nrrd` as `Blob Image` and create a line markup named `Profile` from (-30, 6, 4) to (30, 6, 4). Sample the image along the line at 61 evenly spaced points (every 1 mm, both end points included) and store the profile in a table node named `Line Profile` with the columns `Distance` (mm from the first point) and `Intensity`.

### 381 — Histogram in a table
Load `{TEST_FILES}/MRHead.nrrd`. Compute the histogram of its voxel intensities with 10 bins of width 30 covering 0 to 300 (the first bin is 0 <= intensity < 30, the second 30 <= intensity < 60, and so on). Store it in a table node named `Head Histogram` with the columns `Bin Start` (0, 30, ... 270) and `Count`.

### 382 — Percentile of an image
Load `{TEST_FILES}/MRHead.nrrd`. What is the 99th percentile of its voxel intensities? Write it to `{TEST_FILES}/outputs/head_p99.txt`.

### 383 — Voxels in an intensity range and their volume
Load `{TEST_FILES}/MRHead.nrrd`. Count the voxels with an intensity from 100 to 150 (both included) and write the count and the total volume of these voxels in mL to `{TEST_FILES}/outputs/mid_range.txt`.

### 384 — Position of the brightest voxel
Load `{TEST_FILES}/reg_fixed.nrrd`. Where is its brightest voxel? Write the RAS position of that voxel (three numbers, in mm) and then its intensity to `{TEST_FILES}/outputs/brightest_voxel.txt`.

### 385 — Center of the metal region
Load `{TEST_FILES}/benchmark_ct.nrrd`. The voxels brighter than 1000 are metal. Write the center of the metal region (the mean position of these voxels) as R, A, S in mm to `{TEST_FILES}/outputs/metal_center.txt`.

### 386 — Mean intensity of every slice in a table
Load `{TEST_FILES}/benchmark_ct.nrrd` as `Benchmark CT`. Create a table node named `Slice Means` with the columns `Slice` and `Mean`: one row per axial slice (slice index 0 to 31, in this order) with the mean intensity of that slice.

### 387 — Interpolated intensity between voxels
Load `{TEST_FILES}/mquant_aniso.nrrd` as `Aniso`. Write the linearly interpolated (trilinear) intensity of the image at RAS (-13.3, -20.4, 21.0) to `{TEST_FILES}/outputs/interpolated.txt`.

### 388 — Number of points and triangles of a model
Load `{TEST_FILES}/sphere_model.stl`. How many points and how many triangles does the mesh have? Write the number of points and then the number of triangles to `{TEST_FILES}/outputs/sphere_counts.txt`.

### 389 — Bounding box of a model
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Write the size of its bounding box along R, A and S (three numbers, mm) and then the center of the bounding box (R, A, S) to `{TEST_FILES}/outputs/sphere_bounds.txt`.

### 390 — Distance between the centers of two models
Load `{TEST_FILES}/sphere_model.stl` and `{TEST_FILES}/sphere_model_moved.stl`. How far apart are the centers of the two models? Write the distance in mm to `{TEST_FILES}/outputs/model_distance.txt`.

### 391 — Closest point of a model surface
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Find the point of the model surface that is closest to RAS (-10, -10, 30): add a point list named `Closest` with one point there, and write the distance from (-10, -10, 30) to the surface in mm to `{TEST_FILES}/outputs/closest_distance.txt`.

### 392 — Volume of a model after scaling
Load `{TEST_FILES}/sphere_model.stl` as `Benchmark Sphere`. Create a linear transform named `Double` that scales by 2 in every direction, apply it to the model and harden it. Then write the volume of the model in mm3 to `{TEST_FILES}/outputs/scaled_volume.txt`.

### 393 — Model measurements in cm units as JSON
Load `{TEST_FILES}/sphere_model.stl` and write `{TEST_FILES}/outputs/sphere_measure.json` with exactly two keys: `area_cm2`, the surface area of the model in cm2, and `volume_ml`, its volume in mL, both rounded to 3 decimals.

### 394 — Physical size of an image
Load `{TEST_FILES}/mquant_aniso.nrrd`. How large is the imaged region? Write its size along R, A and S in mm (number of voxels times voxel spacing for each axis) and then its volume in cm3 to `{TEST_FILES}/outputs/aniso_extent.txt`.

### 395 — Voxel index to RAS and back
Load `{TEST_FILES}/mquant_aniso.nrrd` as `Aniso`. Write three lines to `{TEST_FILES}/outputs/voxel_lookup.txt`: first the RAS position of the center of the voxel with index (i, j, k) = (10, 20, 5); then the index (i, j, k) of the voxel at RAS (-20.5, -16, 30); then the intensity of that voxel.

### 396 — Image facts as JSON
Load `{TEST_FILES}/MRHead.nrrd` and write `{TEST_FILES}/outputs/head_info.json` with these keys: `dimensions` (list of the number of voxels along i, j, k), `spacing` (list of the voxel size in mm along i, j, k), and `min`, `max` and `mean` of the voxel intensities.
