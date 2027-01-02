---
description: Use when the user wants a curve markup or closed curve markup created through given points (smooth, or with straight linear segments) and measured: the length of the curve, its mean or maximum curvature, the perimeter and area of a closed curve such as a triangle, written to a file, or a point list with a point on the curve at half of the curve's length (a distance along the curve)
category: measure
sources: 86, 181, 370, 371, 378
---
Use these two scripts as they are; change only the names, the class, the switches, the points and the file path.

```python
# script 1: create the curve
node_class = 'CHOOSE'            # replace CHOOSE: 'vtkMRMLMarkupsCurveNode' for a curve; 'vtkMRMLMarkupsClosedCurveNode' ONLY when the user says closed curve (triangle, square, perimeter, area)
curve = slicer.mrmlScene.AddNewNodeByClass(node_class, 'MyCurve')
straight_segments = 'CHOOSE'     # replace CHOOSE with True or False: True when the user says straight or linear segments, False for a smooth curve
if straight_segments:
    curve.SetCurveTypeToLinear()
for p in [[0.0, 0.0, 0.0], [40.0, 0.0, 0.0], [40.0, 30.0, 0.0]]:
    curve.AddControlPoint(p)
print('CREATED', curve.GetName(), curve.GetClassName(), curve.GetNumberOfControlPoints(), 'points')
```

```python
# script 2: send after the CREATED line
curve = slicer.util.getNode('MyCurve')
results = {'length': curve.GetCurveLengthWorld()}          # mm; for a closed curve this is the perimeter
for name in ['curvature mean', 'curvature max', 'area']:  # 'area' (mm2) exists only for a closed curve, curvature is in 1/mm
    measurement = curve.GetMeasurement(name)
    if measurement:
        measurement.SetEnabled(True)
        curve.UpdateAllMeasurements()
        results[name] = measurement.GetValue()

wanted = ['CHOOSE']     # replace CHOOSE with the keys of results the user asked for, in the order asked: 'length' (perimeter), 'area', 'curvature mean', 'curvature max'; [] when no file is wanted
if wanted:
    with open(r'C:\data\out\result.txt', 'w') as f:
        for w in wanted:
            f.write(str(results[w]) + '\n')

point_name = None                # the name the user gave, such as 'MyPoint': add a point list with one point on the curve ...
fraction = 0.5                   # ... at this fraction of the curve's length (0.5 = half of the length)
if point_name:
    position = [0.0, 0.0, 0.0]
    curve.GetPositionAlongCurveWorld(position, 0, results['length'] * fraction)
    pts = slicer.mrmlScene.GetFirstNodeByName(point_name) or slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', point_name)
    pts.RemoveAllControlPoints()
    pts.AddControlPoint(position)
    print('POINT', pts.GetName(), position)
print('DONE', curve.GetName(), results)
```

When `DONE` is printed the task is finished: reply with the printed values and do not run it again.

Notes: half of the length is not the middle control point and not the average of the points; use `GetPositionAlongCurveWorld`. These do NOT exist: `curve.GetLength()`, `curve.GetArea()`, `curve.GetCurvature()`, `curve.GetMeanCurvature()`, `curve.GetPerimeter()`, `curve.SetCurveType('linear')`, `curve.GetPointAtLength`.
