---
description: Use when the user wants a DICOM folder imported and one series, picked by its series description, loaded as a volume
category: load
sources: 03
---
Loading DICOM takes two steps. First import the folder into Slicer's DICOM database. Then load only the wanted series by its Series Instance UID. Use the `DICOMUtils` helpers from `DICOMLib` together with `slicer.dicomDatabase`.

These do NOT exist: `slicer.dicom`, `slicer.io`, `slicer.util.importDicomSeries`, `slicer.util.importDICOMSeries`, `slicer.util.getDICOMSeries`, `slicer.util.loadVolumeFromDICOMSeries`. Don't read `.dcm` files as text, and don't parse tags yourself.

Put `from DICOMLib import DICOMUtils` in every script that needs it. Imports from earlier calls are not kept.

```python
from DICOMLib import DICOMUtils
db = slicer.dicomDatabase
DICOMUtils.importDicom(folder, db)
wanted = None
for pat in db.patients():
    for st in db.studiesForPatient(pat):
        for se in db.seriesForStudy(st):
            desc = db.descriptionForSeries(se)
            print(se, desc, len(db.filesForSeries(se)))
            if desc == "MySeries":
                wanted = se
ids = DICOMUtils.loadSeriesByUID([wanted]) if wanted else []
vols = [slicer.mrmlScene.GetNodeByID(i) for i in ids]
vols = [v for v in vols if v.IsA('vtkMRMLVolumeNode')]
for v in vols:
    v.SetName("MyVolume")
print(ids, [(v.GetName(), v.GetClassName()) for v in vols])
```

If `wanted` is `None`, read the printed descriptions and pick the one that matches the user's request. Never load every series in the database.
