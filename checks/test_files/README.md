Synthetic benchmark fixtures

- benchmark_ct.nrrd: 48x48x32 short CT-like phantom, 1 mm isotropic; intensity bands at -1000, 50, 600, and 1200 HU.
- MRHead.nrrd and brain.nii.gz: existing MRI volume fixtures.
- dicom_series/: three-slice explicit-VR CT series (description: Synthetic Test CT).
- islands.seg.nrrd: one TumorMask segment with one large component and three isolated voxels.
- islands_sizes.seg.nrrd: one TumorMask segment on benchmark_ct's geometry with islands of 125, 40, 12, 6, 3 and 1 voxels, at least 2 voxels apart, so a size threshold changes the result (Step 4 task 64).
- labelmap.nrrd: unsigned-char labelmap with labels 1 and 2.
- sphere_model.stl: small closed triangulated sphere surface.
- fiducials.mrk.json: three RAS fiducials.
- Inputs of tasks 67-396 (small synthetic volumes, segmentations, landmark lists, transforms, models and a table): the other `.seg.nrrd`, `.mrk.json`, `.h5`, `.tfm`, `.stl`, `.vtp` and `.csv` files and the `reg_`, `mreg_`, `mseg_`, `mquant_` and `mviz_` files. The numbers they were generated with are the constants at the top of the check file that uses them (`checks/checkExtended.py`, `checkAdvanced*.py`, `checkMore*.py`).
- outputs/: destination for generated benchmark results.
