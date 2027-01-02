---
description: Use when the user wants the terminology of a segment set to a standard entry (DICOM or SNOMED CT code, category such as "Anatomical Structure", type such as "Liver", "Kidney", "Bone"), or the status of segments set in the status column of the segment list: not started, in progress, completed, flagged
category: segment
sources: 331, 332
---
Load the segmentation in a first script of its own (`seg = slicer.util.loadSegmentation(path)`, also for a label map file loaded "as a segmentation"; `seg.SetName('MySegmentation')`; `print('LOADED', seg.GetName())`). Then send this script once. Change only the names and the three settings at the top; keep every other line.

```python
# script 2: send after the LOADED line; after an error fix and resend only this script
statuses = {}        # segment name: status, for example {'MySegmentA': 'Completed', 'MySegmentB': 'Flagged'}. Status words: 'NotStarted', 'InProgress', 'Completed', 'Flagged'
terminology = {}     # segment name: (category code, category name, type code, type name), for example {'Segment_1': ('123037004', 'Anatomical Structure', '10200004', 'Liver')}
rename = {}          # old name: new name, applied last, for example {'Segment_1': 'Liver'}
L = slicer.vtkSlicerSegmentationsModuleLogic
seg = slicer.util.getNode('MySegmentation')
s = seg.GetSegmentation()
for name, status in statuses.items():
    L.SetSegmentStatus(s.GetSegment(s.GetSegmentIdBySegmentName(name)), getattr(L, status))
for name, (category_code, category_name, type_code, type_name) in terminology.items():
    entry = 'Segmentation category and type - DICOM master list~SCT^' + category_code + '^' + category_name + '~SCT^' + type_code + '^' + type_name + '~^^~Anatomic codes - DICOM master list~^^~^^'
    segment = s.GetSegment(s.GetSegmentIdBySegmentName(name))
    segment.SetTag(segment.GetTerminologyEntryTagName(), entry)
    print('TERMINOLOGY', name, entry)
for old_name, new_name in rename.items():
    sid = s.GetSegmentIdBySegmentName(old_name)
    if sid:
        s.GetSegment(sid).SetName(new_name)
words = {L.NotStarted: 'not started', L.InProgress: 'in progress', L.Completed: 'completed', L.Flagged: 'flagged'}
print('DONE', [(s.GetSegment(i).GetName(), words[L.GetSegmentStatus(s.GetSegment(i))]) for i in s.GetSegmentIDs()])
```

When the `DONE` line shows the wanted names and statuses the task is finished: reply and do not run another script. Segments that are not named in `statuses` keep their status.

- The category "Anatomical Structure" has the SNOMED CT code `123037004`; "Tissue" is `85756007`, "Body Substance" `91720002`. The type code is the one the user gives (Liver `10200004`).
- `L` is a class, used without `()`. The status is stored by `L.SetSegmentStatus(segment, L.Completed)`. These do NOT exist: `segment.SetStatus`, `s.SetSegmentStatus`, `segment.SetTerminology`, `seg.SetTerminologyEntry`.
