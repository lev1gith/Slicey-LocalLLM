# Slicey chat - 2026-12-13 16:29:28

## You

Load `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json` as `Benchmark Fiducials`. Create a line markup named `Fiducial Distance` that goes from the control point labeled `Anterior` to the control point labeled `Posterior`.

### Tool call: run_python_in_slicer

```json
{
  "code": "p='/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json'\nn=slicer.util.loadMarkups(p)\nn.SetName('Benchmark Fiducials')\nlabels=[n.GetNthControlPointLabel(i) for i in range(n.GetNumberOfControlPoints())]\nprint(n.GetClassName(), labels)\ndef pos(l):\n    i=labels.index(l); import numpy as np; a=[0,0,0]; n.GetNthControlPointPositionWorld(i,a); return a\na,b=pos('Anterior'),pos('Posterior')\nline=slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsLineNode','Fiducial Distance')\nline.AddControlPointWorld(*a); line.AddControlPointWorld(*b)\nline.SetNthControlPointLabel(0,'Anterior'); line.SetNthControlPointLabel(1,'Posterior')\nprint(a,b,line.GetMeasurement('length').GetValue())"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "vtkMRMLMarkupsFiducialNode ['Anterior', 'Center', 'Posterior']\n[0.0, 20.0, 0.0] [0.0, -20.0, 0.0] 40.0\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

I loaded the file as **Benchmark Fiducials** and created the line **Fiducial Distance** from Anterior to Posterior.

- **Benchmark Fiducials:** has 3 control points: Anterior, Center and Posterior.
- **Fiducial Distance:**
  - Starts at Anterior (0, 20, 0) and ends at Posterior (0, −20, 0), in world coordinates.
  - Its end points are labeled Anterior and Posterior.
  - It's 40.0 mm long.

The line's end points are copies of the fiducial positions. If you move a fiducial later, the line won't update with it.
