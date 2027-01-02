---
description: Use when the user wants facts about a model (mesh, STL) written to a file: how many points and triangles the mesh has, the size and the center of its bounding box along R, A and S, how far apart the centers of two models are (distance between the centers), or the point of the model surface that is closest to a RAS position, as a point list, with the distance to the surface
category: measure
sources: 388, 389, 390, 391
---
Load each model in a first script of its own (`model = slicer.util.loadModel(path)`, `model.SetName('MyModel')`, print `LOADED`). Then send this script once; change only the names, `wanted`, the two switches and the file path.

```python
# script 2: send after the LOADED line
import vtk, numpy as np
model = slicer.util.getNode('MyModel')
poly = model.GetPolyData()

def box(node):                                  # size and center of the bounding box of a model, along R, A, S
    b = [0.0] * 6
    node.GetRASBounds(b)
    return [b[1] - b[0], b[3] - b[2], b[5] - b[4]], [(b[0] + b[1]) / 2.0, (b[2] + b[3]) / 2.0, (b[4] + b[5]) / 2.0]

size, center = box(model)
results = {'points': [poly.GetNumberOfPoints()], 'triangles': [poly.GetNumberOfCells()], 'box_size': size, 'box_center': center}

other_model_name = None          # 'MyOtherModel': distance between the centers of the two models
if other_model_name:
    other_size, other_center = box(slicer.util.getNode(other_model_name))
    results['center_distance'] = [float(np.linalg.norm(np.array(center) - np.array(other_center)))]

wanted = ['points', 'triangles']     # keys of results that the user asked for, in the order asked: one line each
with open(r'C:\data\out\result.txt', 'w') as f:
    for w in wanted:
        f.write(' '.join(str(x) for x in results[w]) + '\n')
print('DONE', [(w, results[w]) for w in wanted])
```

When `DONE` is printed the file is written: reply with the printed values and do not run it again.

**Only the closest surface point to a position** (complete script 2 for that request; copy every line, change the names, the position and the path):

```python
import vtk
model = slicer.util.getNode('MyModel')
query = [-12.0, 8.0, 25.0]                  # the RAS position
finder = vtk.vtkImplicitPolyDataDistance()
finder.SetInput(model.GetPolyData())
closest = [0.0, 0.0, 0.0]                   # filled by the next line
distance = abs(finder.EvaluateFunctionAndGetClosestPoint(query, closest))
pts = slicer.mrmlScene.AddNewNodeByClass('vtkMRMLMarkupsFiducialNode', 'MyClosestPoint')
pts.AddControlPoint(closest)
with open(r'C:\data\out\distance.txt', 'w') as f:
    f.write(str(distance))
print('DONE closest point', closest, 'distance', distance)
```

These do NOT exist: `model.GetNumberOfPoints()`, `model.GetBounds()` filled without an argument (use `GetRASBounds(b)`), `model.GetCenter()`, `poly.GetNumberOfTriangles()`, `model.GetClosestPoint`, `slicer.util.arrayFromModel`, `vtk.vtkPointLocator().FindClosestPoint` on the surface (it finds a mesh vertex only).
