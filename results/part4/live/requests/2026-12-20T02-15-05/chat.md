
### Tool call: run_python_in_slicer

```json
{
  "code": "import numpy as np, vtk\nvol = slicer.util.loadVolume('/Users/leventel/Desktop/personalCode/slicey_proj/slicey_tester/Slicey-LocalLLM/checks/test_files/MRHead.nrrd')\nvol.SetName('MRHead')\n\n# Create color legend\nlegend = slicer.modules.colors.logic().AddDefaultColorLegendDisplayNode(vol)\nlegend.SetVisibility(True)\n\n# Show only in Red slice view\nlm = slicer.app.layoutManager()\nredView = lm.sliceWidget(\"Red\")\nredViewId = redView.mrmlSliceNode().GetID()\nlegend.SetViewNodeIDs([redViewId])\n\n# Fit the view\nredView.sliceLogic().FitSliceToAll()\nslicer.app.processEvents()\n\nprint(vol.GetName(), vol.GetClassName())\nprint(legend.GetClassName(), legend.GetVisibility())\nprint(redViewId, [legend.GetNthViewNodeID(i) for i in range(legend.GetNumberOfViewNodeIDs())])\nprint([(n.GetName(), n.GetClassName()) for n in slicer.util.getNodesByClass('vtkMRMLScalarVolumeNode') + slicer.util.getNodesByClass('vtkMRMLColorLegendDisplayNode')])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "MRHead vtkMRMLScalarVolumeNode\nvtkMRMLColorLegendDisplayNode 1\nvtkMRMLSliceNodeRed ['vtkMRMLSliceNodeRed']\n[('MRHead', 'vtkMRMLScalarVolumeNode'), ('MRHead color legend', 'vtkMRMLColorLegendDisplayNode')]\n", "stderr": "", "success": true, "error": null, "result": null}
```

## Slicey

Done! 

- **Volume**: `MRHead` (vtkMRMLScalarVolumeNode) was loaded successfully
- **Color legend**: Created with visibility enabled, set to show only in the Red slice view
- The legend view ID matches the Red slice view's node ID
