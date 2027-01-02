---
description: Use when the user wants the surface area or the enclosed volume of a model (surface mesh, STL) measured, in mm2 and mm3 or in cm2 and mL (cm3), written to a text file or as a JSON file with keys such as area_cm2 and volume_ml rounded to some decimals
category: measure
sources: 173, 393
---
Load the model in a first script of its own, then:

```python
# script 2: send after the LOADED line
import vtk
model = slicer.util.getNode('MyModel')
mp = vtk.vtkMassProperties()
mp.SetInputData(model.GetPolyData())
mp.Update()
area = mp.GetSurfaceArea()     # mm2
volume = mp.GetVolume()        # mm3; divide by 1000 for cm3
measure_file = r'C:\data\out\measure.txt'            # None when the user wants no file
json_keys = None                 # {'area_cm2': round(area / 100.0, 3), 'volume_ml': round(volume / 1000.0, 3)} to write a JSON file with exactly these keys
if measure_file and json_keys:
    import json
    with open(measure_file, 'w') as f:
        json.dump(json_keys, f)
elif measure_file:
    with open(measure_file, 'w') as f:
        f.write('surface area ' + str(area) + ' mm2\n')
        f.write('volume ' + str(volume) + ' mm3\n')
print('DONE', model.GetName(), 'surface area mm2', area, 'volume mm3', volume)
```

When `DONE` is printed, reply with the two numbers. 1 cm2 = 100 mm2; 1 mL = 1 cm3 = 1000 mm3. These do NOT exist: `model.GetSurfaceArea()`, `model.GetVolume()`, `model.GetPolyData().GetSurfaceArea()`, `slicer.util.modelVolume`.
