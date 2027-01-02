---
description: Use when the user wants a DICOM folder imported and one series, chosen by its series description, loaded as a volume
category: load
sources: 03
---
Import the folder into Slicer's DICOM database. Then find the series whose description matches, load only that series by its UID with `DICOMUtils`, and rename the loaded node.

`slicer.dicomDatabase` is an attribute, not a module: write `db = slicer.dicomDatabase`. `import slicer.dicomDatabase` and `import DICOMUtils` both fail. Use `from DICOMLib import DICOMUtils`, and repeat it in every script.

These do NOT exist: `slicer.dicom`, `slicer.io`, `slicer.util.importDicomSeries`, `slicer.util.loadVolumeFromDICOMSeries`, `db.importDicom`. Don't read `.dcm` files as text. Don't make a new volume node just to carry the name; call `SetName` on the node that was loaded.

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
            if desc == 'MySeries':
                wanted = se
ids = DICOMUtils.loadSeriesByUID([wanted]) if wanted else []
vols = [slicer.mrmlScene.GetNodeByID(i) for i in ids]
vols = [v for v in vols if v.IsA('vtkMRMLVolumeNode')]
for v in vols:
    v.SetName('MyVolume')
print(ids, [(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode')])
```

If `wanted` stays `None`, read the printed descriptions and choose the one that fits the user's request. Never load every series. Reply once the listing shows exactly one volume with the requested name.
