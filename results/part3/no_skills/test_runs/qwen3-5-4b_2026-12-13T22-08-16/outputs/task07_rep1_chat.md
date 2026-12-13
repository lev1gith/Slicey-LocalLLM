# Slicey chat - 2026-12-13 22:08:30

## You

Load `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd` as `Benchmark CT`, `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd` as `Island Segmentation`, `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/sphere_model.stl` as `Benchmark Sphere`, and `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json` as `Benchmark Fiducials`. Write a concise scene summary to `/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/outputs/scene_summary.txt`, listing every node's name and node type. Include the four named nodes above.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\n\n# Load the four files with their specific names\nslicer.util.loadFile(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\", \n    name=\"Benchmark CT\"\n)\n\nslicer.util.loadFile(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd\", \n    name=\"Island Segmentation\"\n)\n\nslicer.util.loadFile(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/sphere_model.stl\", \n    name=\"Benchmark Sphere\"\n)\n\nslicer.util.loadFile(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json\", \n    name=\"Benchmark Fiducials\"\n)\n\n# Get all nodes from the scene\nscene = slicer.mrmlScene\nall_nodes = [node for node in scene.GetNodes()]\n\nprint(f\"Total nodes loaded: {len(all_nodes)}\")\nfor i, node in enumerate(all_nodes):\n    print(f\"{i+1}. {node.GetName()} - Type: {type(node).__name__}\")\n\n# Get unique types with counts\nfrom collections import Counter\ntype_counts = Counter(type(node).__name__ for node in all_nodes)\nprint(\"\\nNode type distribution:\")\nfor t, c in sorted(type_counts.items(), key=lambda x: -x[1]):\n    print(f\"  {c} nodes of type: {t}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 4, in <module>\nAttributeError: module 'slicer.util' has no attribute 'loadFile'. Did you mean: 'loadTable'?\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\n\n# Load the four files with their specific names\nslicer.util.loadTable(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\", \n    name=\"Benchmark CT\"\n)\n\nslicer.util.loadTable(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd\", \n    name=\"Island Segmentation\"\n)\n\nslicer.util.loadTable(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/sphere_model.stl\", \n    name=\"Benchmark Sphere\"\n)\n\nslicer.util.loadTable(\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json\", \n    name=\"Benchmark Fiducials\"\n)\n\n# Get all nodes from the scene\nscene = slicer.mrmlScene\nall_nodes = [node for node in scene.GetNodes()]\n\nprint(f\"\\nTotal nodes loaded: {len(all_nodes)}\")\nfor i, node in enumerate(all_nodes):\n    print(f\"{i+1}. {node.GetName()} - Type: {type(node).__name__}\")\n\n# Get unique types with counts\nfrom collections import Counter\ntype_counts = Counter(type(node).__name__ for node in all_nodes)\nprint(\"\\nNode type distribution:\")\nfor t, c in sorted(type_counts.items(), key=lambda x: -x[1]):\n    print(f\"  {c} nodes of type: {t}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 4, in <module>\nTypeError: loadTable() got an unexpected keyword argument 'name'\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\n\n# Load the four files - try different approaches\nfile_list = [\n    (\"Benchmark CT\", \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\"),\n    (\"Island Segmentation\", \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd\"),\n    (\"Benchmark Sphere\", \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/sphere_model.stl\"),\n    (\"Benchmark Fiducials\", \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json\")\n]\n\nfor name, filepath in file_list:\n    try:\n        slicer.util.loadFile(filepath)  # Try loadFile first\n        print(f\"Loaded {name} via loadFile\")\n    except Exception as e:\n        print(f\"loadFile failed for {name}: {e}\")\n        \n# If not loaded, try loadTable\nif len(slicer.mrmlScene.GetNodes()) == 0:\n    print(\"No nodes loaded yet, trying loadTable...\")\n    slicer.util.loadTable(\"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\", \"Benchmark CT\")\n\n# Get all nodes from the scene\nscene = slicer.mrmlScene\nall_nodes = [node for node in scene.GetNodes()]\n\nprint(f\"\\nTotal nodes loaded: {len(all_nodes)}\")\nfor i, node in enumerate(all_nodes):\n    print(f\"{i+1}. {node.GetName()} - Type: {type(node).__name__}\")\n\n# Get unique types with counts\nfrom collections import Counter\ntype_counts = Counter(type(node).__name__ for node in all_nodes)\nprint(\"\\nNode type distribution:\")\nfor t, c in sorted(type_counts.items(), key=lambda x: -x[1]):\n    print(f\"  {c} nodes of type: {t}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "loadFile failed for Benchmark CT: module 'slicer.util' has no attribute 'loadFile'\nloadFile failed for Island Segmentation: module 'slicer.util' has no attribute 'loadFile'\nloadFile failed for Benchmark Sphere: module 'slicer.util' has no attribute 'loadFile'\nloadFile failed for Benchmark Fiducials: module 'slicer.util' has no attribute 'loadFile'\n", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 19, in <module>\nTypeError: object of type 'vtkmodules.vtkCommonCore.vtkCollection' has no len()\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\nfrom slicer import qt\n\n# First, let's see what functions are available and check the scene state\nprint(\"Available functions in slicer.util:\")\nfor attr in dir(slicer.util):\n    if not attr.startswith('_'):\n        print(f\"  {attr}\")\n\n# Check current scene nodes\nscene = slicer.mrmlScene\nnodes = scene.GetNodes()\nprint(f\"\\nInitial nodes count: {len(nodes)}\")\n\n# Try loading files with different approach - using slice.fileio\ntry:\n    from slicer import fileio\n    print(\"\\nTrying to load benchmark_ct.nrrd...\")\n    fileio.loadFile(\"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\", \"Benchmark CT\")\n    print(\"Loaded Benchmark CT via fileio.loadFile\")\nexcept Exception as e:\n    print(f\"fileio.loadFile failed: {e}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 2, in <module>\nImportError: cannot import name 'qt' from 'slicer' (/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/bin/Python/slicer/__init__.py)\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\nfrom slicer import core\n\n# Check current scene nodes\nscene = slicer.mrmlScene\nnodes = scene.GetNodes()\nprint(f\"Initial nodes count: {len(nodes)}\")\n\n# Try loading files with different approach - using slice.fileio\ntry:\n    from slicer import fileio\n    print(\"\\nTrying to load benchmark_ct.nrrd...\")\n    fileio.loadFile(\"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\", \"Benchmark CT\")\n    print(\"Loaded Benchmark CT via fileio.loadFile\")\nexcept Exception as e:\n    print(f\"fileio.loadFile failed: {e}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 2, in <module>\nImportError: cannot import name 'core' from 'slicer' (/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/bin/Python/slicer/__init__.py)\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Check current scene nodes\nscene = slicer.mrmlScene\nnodes = scene.GetNodes()\nprint(f\"Initial nodes count: {len(nodes)}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 4, in <module>\nTypeError: object of type 'vtkmodules.vtkCommonCore.vtkCollection' has no len()\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Check current scene nodes - iterate differently since vtkCollection doesn't support len()\nscene = slicer.mrmlScene\nnodes = scene.GetNodes()\n\nprint(\"Current scene nodes:\")\nfor node in nodes:\n    print(f\"  {node.GetName()}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Current scene nodes:\n  Crosshair\n  Selection\n  Interaction\n  View1\n  Red\n  Green\n  Yellow\n  Layout\n  SliceComposite\n  SliceComposite_1\n  SliceComposite_2\n  Camera\n  Labels\n  FullRainbow\n  Grey\n  Iron\n  Rainbow\n  Ocean\n  Desert\n  InvertedGrey\n  ReverseRainbow\n  fMRI\n  fMRIPA\n  Random\n  Red\n  Green\n  Blue\n  Yellow\n  Cyan\n  Magenta\n  Warm1\n  Warm2\n  Warm3\n  Cool1\n  Cool2\n  Cool3\n  WarmShade1\n  WarmShade2\n  WarmShade3\n  CoolShade1\n  CoolShade2\n  CoolShade3\n  WarmTint1\n  WarmTint2\n  WarmTint3\n  CoolTint1\n  CoolTint2\n  CoolTint3\n  RandomIntegers\n  RedGreenBlue\n  PET-Heat\n  PET-Rainbow\n  PET-Rainbow2\n  PET-DICOM\n  PET-HotMetalBlue\n  PET-MaximumIntensityProjection\n  dGEMRIC-1.5T\n  dGEMRIC-3T\n  DivergingBlueRed\n  Slicer3_2010_Brain_Labels\n  Magma\n  64Color-Nonsemantic\n  DarkBrightChartColors\n  AbdomenColors\n  PelvisColor\n  SPL-BrainAtlas-2009-ColorFile\n  ColdToHotRainbow\n  GenericAnatomyColors\n  Cividis\n  SPL-BrainAtlas-ColorFile\n  Inferno\n  GenericColors\n  Viridis\n  LightPaleChartColors\n  Slicer3_2010_Label_Colors\n  Plasma\n  HotToColdRainbow\n  MediumChartColors\n  SPL-BrainAtlas-2012-ColorFile\n  ApplicationLength\n  ApplicationArea\n  ApplicationVolume\n  ApplicationTime\n  ApplicationFrequency\n  ApplicationVelocity\n  ApplicationIntensity\n  ScriptedModule\n  UserStatistics\n  SegmentEditor\n  SubjectHierarchy\n  Red Display\n  Red Transform\n  Red Volume Slice\n  Green Display\n  Green Transform\n  Green Volume Slice\n  Yellow Display\n  Yellow Transform\n  Yellow Volume Slice\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\n\n# Try loading files - first let's check how to properly use slicer.util functions\nprint(\"Testing file loading...\")\n\n# Check what loadTable does with positional args vs keyword\ntry:\n    # Method 1: Just the filename as position argument\n    slicer.util.loadTable(\"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\")\n    print(\"Loaded benchmark_ct.nrrd via loadTable with just path\")\nexcept Exception as e:\n    print(f\"loadTable failed (positional): {e}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Testing file loading...\nloadTable failed (positional): Failed to load node from file: /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\nError: Loading /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd -  load failed.\n\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Let's verify the files exist and check their properties\nimport os\n\nfile_paths = [\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\",\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd\", \n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/sphere_model.stl\",\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json\"\n]\n\nfor path in file_paths:\n    exists = os.path.exists(path)\n    print(f\"{path}: exists={exists}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd: exists=True\n/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd: exists=True\n/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/sphere_model.stl: exists=True\n/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/fiducials.mrk.json: exists=True\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\nprint(f\"Slicer version: {slicer.versionString()}\")\n\n# Check how to properly load files\nhelp(slicer.util.loadTable)\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 2, in <module>\nAttributeError: module 'slicer' has no attribute 'versionString'\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\nfrom slicer import fileio\n\n# Try loading with fileio instead\nprint(\"Testing fileio.loadFile...\")\n\nfile_paths = [\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\",\n    \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/islands.seg.nrrd\", \n]\n\nfor path in file_paths:\n    try:\n        # Try with just filename as second arg\n        slicer.util.loadTable(path)\n        print(f\"loadTable({path}) - loaded successfully\")\n    except Exception as e:\n        print(f\"loadTable({path}) failed: {e}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 2, in <module>\nImportError: cannot import name 'fileio' from 'slicer' (/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/bin/Python/slicer/__init__.py)\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\nprint(\"Testing loadTable with just path:\")\ntry:\n    result = slicer.util.loadTable(\"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\")\n    print(f\"Result type: {type(result)}\")\n    print(\"File loaded successfully!\")\nexcept Exception as e:\n    print(f\"Error: {e}\")\n\n# Check scene nodes after load attempt\nscene = slicer.mrmlScene\nnodes = list(scene.GetNodes())\nprint(f\"\\nNodes count after attempted load: {len(nodes)}\")\nnode_names = [node.GetName() for node in nodes]\nfor name in sorted(node_names):\n    if 'Benchmark' in name or 'Island' in name:\n        print(f\"  Found: {name}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "Testing loadTable with just path:\nError: Failed to load node from file: /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\nError: Loading /Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd -  load failed.\n\n\nNodes count after attempted load: 99\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Try using vtk directly to read the file content first\nimport os, sys\n\nfile_path = \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\"\n\ntry:\n    with open(file_path, 'rb') as f:\n        content = f.read()\n    \n    print(f\"File size: {len(content)} bytes\")\n    print(f\"First 200 chars: {content[:200]}\")\nexcept Exception as e:\n    print(f\"Error reading file: {e}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "File size: 1423 bytes\nFirst 200 chars: b'NRRD0005\\n# Synthetic benchmark fixture; dimensions are 48 x 48 x 32 mm at 1 mm spacing.\\ndimension: 3\\nsizes: 48 48 32\\nspace: left-posterior-superior\\nspace directions: (1,0,0) (0,1,0) (0,0,1)\\nkinds: dom'\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "# Try using loadData function which might be more flexible\nimport slicer.util\n\nfile_path = \"/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/benchmark_ct.nrrd\"\n\ntry:\n    # Try different variants of load functions\n    node = slicer.util.loadData(file_path)\n    print(f\"Loaded with loadData: {node}\")\nexcept Exception as e:\n    print(f\"dataLoad failed: {e}\")\n\n# Check what functions are available in slicer.util that might help\nprint(\"\\nAvailable loading-related functions:\")\nfor attr in dir(slicer.util):\n    if 'load' in attr.lower():\n        print(f\"  {attr}\")\n"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "dataLoad failed: module 'slicer.util' has no attribute 'loadData'\n\nAvailable loading-related functions:\n  __loader__\n  downloadAndExtractArchive\n  downloadFile\n  loadAnnotationFiducial\n  loadAnnotationROI\n  loadAnnotationRuler\n  loadColorTable\n  loadFiberBundle\n  loadLabelVolume\n  loadMarkups\n  loadMarkupsClosedCurve\n  loadMarkupsCurve\n  loadMarkupsFiducialList\n  loadModel\n  loadNodeFromFile\n  loadNodesFromFile\n  loadScalarOverlay\n  loadScene\n  loadSegmentation\n  loadSequence\n  loadShaderProperty\n  loadTable\n  loadText\n  loadTransform\n  loadUI\n  loadVolume\n  reloadScriptedModule\n", "stderr": "", "success": true, "error": null, "result": null}
```
