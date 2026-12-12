# Slicey chat - 2026-12-12 15:41:46

## You

Set the Slicer layout to `SlicerLayoutFourUpView`, the four-view arrangement containing the Red, Yellow, Green, and 3D views.

### Tool call: run_python_in_slicer

```json
{
  "code": "import slicer.util\nprint([f for f in dir(slicer.util) if 'set' in f.lower()])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "['resetSliceViews', 'resetThreeDViews', 'setApplicationLogoVisible', 'setDataProbeVisible', 'setErrorLogVisible', 'setMenuBarsVisible', 'setModuleHelpSectionVisible', 'setModulePanelTitleVisible', 'setPythonConsoleVisible', 'setSliceViewerLayers', 'setStatusBarVisible', 'setToolbarsVisible', 'setViewControllersVisible', 'settingsValue']\n", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "slicer.util.setSliceViewerLayers(SlicerLayoutFourUpView)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": false, "error": "Traceback (most recent call last):\n  File \"/Applications/3D Slicer 5.13.0 2026-10-30.app/Contents/Extensions-35439/Sandbox/lib/Slicer-5.13/qt-scripted-modules/SliceyLib/PythonExecutor.py\", line 117, in executeInProcess\n    exec(code, execGlobals)\n  File \"<string>\", line 1, in <module>\nNameError: name 'SlicerLayoutFourUpView' is not defined\n", "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "[f for f in dir(slicer) if 'layout' in f.lower()]"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "[m for m in dir(slicer) if 'slice' in m.lower()]"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "dir(slicer)"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "", "stderr": "", "success": true, "error": null, "result": null}
```

### Tool call: run_python_in_slicer

```json
{
  "code": "print([f for f in dir(slicer) if 'layout' in f.lower() or 'slice' in f.lower() or 'view' in f.lower()])"
}
```

**Result of run_python_in_slicer:**

```json
{"stdout": "['QWebEngineView', 'pqAbstractItemViewEventPlayerBase', 'pqAbstractItemViewEventTranslatorBase', 'pqTreeViewEventPlayer', 'pqTreeViewEventTranslator', 'qMRMLAbstractViewWidget', 'qMRMLColorListView', 'qMRMLColorTableView', 'qMRMLDisplayNodeViewComboBox', 'qMRMLExpandingWebView', 'qMRMLLayoutManager', 'qMRMLLayoutViewFactory', 'qMRMLLayoutWidget', 'qMRMLNavigationView', 'qMRMLNodeAttributeTableView', 'qMRMLPlotView', 'qMRMLPlotViewControllerWidget', 'qMRMLSegmentationRepresentationsListView', 'qMRMLSegmentsTableView', 'qMRMLSimpleColorTableView', 'qMRMLSliceControllerWidget', 'qMRMLSliceInformationWidget', 'qMRMLSliceVerticalControllerWidget', 'qMRMLSliceView', 'qMRMLSliceWidget', 'qMRMLSubjectHierarchyTreeView', 'qMRMLTableView', 'qMRMLTableViewControllerWidget', 'qMRMLThreeDView', 'qMRMLThreeDViewControllerWidget', 'qMRMLThreeDViewInformationWidget', 'qMRMLTreeView', 'qMRMLTreeViewEventPlayer', 'qMRMLTreeViewEventTranslator', 'qMRMLViewControllerBar', 'qSlicerAboutDialog', 'qSlicerAbstractModule', 'qSlicerAbstractModuleFactoryManager', 'qSlicerAbstractModulePanel', 'qSlicerAbstractModuleWidget', 'qSlicerActionsDialog', 'qSlicerApplicationHelper', 'qSlicerApplicationUpdateManager', 'qSlicerCLIModule', 'qSlicerCLIModuleWidget', 'qSlicerCLIModuleWidgetEventPlayer', 'qSlicerCLIProgressBar', 'qSlicerCPURayCastVolumeRenderingPropertiesWidget', 'qSlicerColorTableTerminologyDelegate', 'qSlicerCoreIOManager', 'qSlicerCorePythonManager', 'qSlicerDICOMExportDialog', 'qSlicerDICOMExportable', 'qSlicerDICOMLoadable', 'qSlicerDICOMTagEditorWidget', 'qSlicerDTISliceDisplayWidget', 'qSlicerDataDialog', 'qSlicerDiffusionTensorVolumeDisplayWidget', 'qSlicerDiffusionWeightedVolumeDisplayWidget', 'qSlicerDirectoryListView', 'qSlicerErrorReportDialog', 'qSlicerExportNodeDialog', 'qSlicerExtensionsLocalWidget', 'qSlicerExtensionsManagerDialog', 'qSlicerExtensionsManagerModel', 'qSlicerExtensionsManagerWidget', 'qSlicerExtensionsServerWidget', 'qSlicerFileDialog', 'qSlicerFileWriter', 'qSlicerFileWriterOptionsWidget', 'qSlicerGPUMemoryComboBox', 'qSlicerGPURayCastVolumeRenderingPropertiesWidget', 'qSlicerGenericIOOptionsWidget', 'qSlicerIO', 'qSlicerIOManager', 'qSlicerIOOptionsWidget', 'qSlicerLabelMapVolumeDisplayWidget', 'qSlicerLayoutManager', 'qSlicerLoadableModule', 'qSlicerMainWindow', 'qSlicerMarkupsPlaceWidget', 'qSlicerModelsDialog', 'qSlicerModuleFactoryFilterModel', 'qSlicerModuleFactoryManager', 'qSlicerModuleFinderDialog', 'qSlicerModuleManager', 'qSlicerModulePanel', 'qSlicerModuleSelectorToolBar', 'qSlicerModulesListView', 'qSlicerModulesMenu', 'qSlicerMouseModeToolBar', 'qSlicerMultiVolumeRenderingPropertiesWidget', 'qSlicerNodeWriter', 'qSlicerNodeWriterOptionsWidget', 'qSlicerPresetComboBox', 'qSlicerPythonManager', 'qSlicerSaveDataDialog', 'qSlicerScalarVolumeDisplayWidget', 'qSlicerScriptedFileDialog', 'qSlicerScriptedLoadableModule', 'qSlicerScriptedLoadableModuleWidget', 'qSlicerSegmentEditorAbstractEffect', 'qSlicerSegmentEditorAbstractLabelEffect', 'qSlicerSegmentEditorEffectFactory', 'qSlicerSegmentEditorEraseEffect', 'qSlicerSegmentEditorPaintEffect', 'qSlicerSegmentEditorScissorsEffect', 'qSlicerSegmentEditorScriptedEffect', 'qSlicerSegmentEditorScriptedLabelEffect', 'qSlicerSegmentEditorScriptedPaintEffect', 'qSlicerSettingsCachePanel', 'qSlicerSettingsDeveloperPanel', 'qSlicerSettingsExtensionsPanel', 'qSlicerSettingsGeneralPanel', 'qSlicerSettingsInternationalizationPanel', 'qSlicerSettingsModulesPanel', 'qSlicerSettingsPythonPanel', 'qSlicerSettingsStylesPanel', 'qSlicerSettingsUserInformationPanel', 'qSlicerSettingsViewsPanel', 'qSlicerSimpleMarkupsWidget', 'qSlicerSingletonViewFactory', 'qSlicerStandardFileDialog', 'qSlicerSubjectHierarchyAbstractPlugin', 'qSlicerSubjectHierarchyCloneNodePlugin', 'qSlicerSubjectHierarchyColorLegendPlugin', 'qSlicerSubjectHierarchyDICOMPlugin', 'qSlicerSubjectHierarchyDefaultPlugin', 'qSlicerSubjectHierarchyDiffusionTensorVolumesPlugin', 'qSlicerSubjectHierarchyDynamicModelerPlugin', 'qSlicerSubjectHierarchyExpandToDepthPlugin', 'qSlicerSubjectHierarchyExportPlugin', 'qSlicerSubjectHierarchyFolderPlugin', 'qSlicerSubjectHierarchyLabelMapsPlugin', 'qSlicerSubjectHierarchyMarkupsPlugin', 'qSlicerSubjectHierarchyModelsPlugin', 'qSlicerSubjectHierarchyOpacityPlugin', 'qSlicerSubjectHierarchyParseLocalDataPlugin', 'qSlicerSubjectHierarchyPlotsPlugin', 'qSlicerSubjectHierarchyPluginHandler', 'qSlicerSubjectHierarchyPluginLogic', 'qSlicerSubjectHierarchyRegisterPlugin', 'qSlicerSubjectHierarchyScriptedPlugin', 'qSlicerSubjectHierarchySegmentationsPlugin', 'qSlicerSubjectHierarchySegmentsPlugin', 'qSlicerSubjectHierarchyTablesPlugin', 'qSlicerSubjectHierarchyTextsPlugin', 'qSlicerSubjectHierarchyTransformsPlugin', 'qSlicerSubjectHierarchyViewContextMenuPlugin', 'qSlicerSubjectHierarchyVisibilityPlugin', 'qSlicerSubjectHierarchyVolumeRenderingPlugin', 'qSlicerSubjectHierarchyVolumesPlugin', 'qSlicerTableColumnPropertiesWidget', 'qSlicerTerminologyEditorButton', 'qSlicerTerminologyEditorDialog', 'qSlicerTerminologyEditorWidget', 'qSlicerTerminologyNavigatorWidget', 'qSlicerTerminologySelectorButton', 'qSlicerTerminologySelectorDialog', 'qSlicerUtils', 'qSlicerVTKFileWriter', 'qSlicerViewersToolBar', 'qSlicerVolumeDisplayWidget', 'qSlicerVolumeRenderingPresetComboBox', 'qSlicerVolumeRenderingPropertiesWidget', 'qSlicerWebDownloadWidget', 'qSlicerWebPythonProxy', 'qSlicerWebWidget', 'qSlicerWidget', 'vtkMRMLAbstractLayoutNode', 'vtkMRMLAbstractSliceViewDisplayableManager', 'vtkMRMLAbstractThreeDViewDisplayableManager', 'vtkMRMLAbstractViewNode', 'vtkMRMLDiffusionTensorVolumeSliceDisplayNode', 'vtkMRMLGlyphableVolumeSliceDisplayNode', 'vtkMRMLLayoutLogic', 'vtkMRMLLayoutNode', 'vtkMRMLModelSliceDisplayableManager', 'vtkMRMLPlotViewNode', 'vtkMRMLSceneViewNode', 'vtkMRMLSceneViewStorageNode', 'vtkMRMLSliceCompositeNode', 'vtkMRMLSliceDisplayNode', 'vtkMRMLSliceEdgeWidgetRepresentation', 'vtkMRMLSliceIntersectionInteractionRepresentation', 'vtkMRMLSliceIntersectionInteractionRepresentationHelper', 'vtkMRMLSliceIntersectionRepresentation2D', 'vtkMRMLSliceIntersectionWidget', 'vtkMRMLSliceLayerLogic', 'vtkMRMLSliceLinkLogic', 'vtkMRMLSliceLogic', 'vtkMRMLSliceNode', 'vtkMRMLSliceViewDisplayableManagerFactory', 'vtkMRMLSliceViewInteractorStyle', 'vtkMRMLTableViewNode', 'vtkMRMLThreeDSliceEdgeDisplayableManager', 'vtkMRMLThreeDViewDisplayableManagerFactory', 'vtkMRMLThreeDViewInteractorStyle', 'vtkMRMLViewDisplayableManager', 'vtkMRMLViewInteractorStyle', 'vtkMRMLViewLinkLogic', 'vtkMRMLViewLogic', 'vtkMRMLViewNode', 'vtkMRMLVolumeGlyphSliceDisplayableManager', 'vtkSlicerAngleRepresentation2D', 'vtkSlicerAngleRepresentation3D', 'vtkSlicerAngleWidget', 'vtkSlicerAnnotationModuleLogic', 'vtkSlicerAnnotationsReader', 'vtkSlicerApplicationLogic', 'vtkSlicerCLIModuleLogic', 'vtkSlicerCamerasModuleLogic', 'vtkSlicerColorLogic', 'vtkSlicerColorsModuleMRMLDisplayableManagerObjectFactory', 'vtkSlicerColorsReader', 'vtkSlicerCropVolumeLogic', 'vtkSlicerCurveRepresentation2D', 'vtkSlicerCurveRepresentation3D', 'vtkSlicerCurveWidget', 'vtkSlicerDICOMExportable', 'vtkSlicerDICOMLoadable', 'vtkSlicerDataModuleLogic', 'vtkSlicerDijkstraGraphGeodesicPath', 'vtkSlicerDynamicModelerAppendTool', 'vtkSlicerDynamicModelerBoundaryCutTool', 'vtkSlicerDynamicModelerCurveCutTool', 'vtkSlicerDynamicModelerExtrudeTool', 'vtkSlicerDynamicModelerHollowTool', 'vtkSlicerDynamicModelerLogic', 'vtkSlicerDynamicModelerMarginTool', 'vtkSlicerDynamicModelerMirrorTool', 'vtkSlicerDynamicModelerPlaneCutTool', 'vtkSlicerDynamicModelerROICutTool', 'vtkSlicerDynamicModelerRevolveTool', 'vtkSlicerDynamicModelerSelectByPointsTool', 'vtkSlicerDynamicModelerSubdivideTool', 'vtkSlicerDynamicModelerTool', 'vtkSlicerDynamicModelerToolFactory', 'vtkSlicerGeneralizedReformatLogic', 'vtkSlicerLayerDMLogic', 'vtkSlicerLayerDMModuleMRMLDisplayableManagerObjectFactory', 'vtkSlicerLineRepresentation2D', 'vtkSlicerLineRepresentation3D', 'vtkSlicerLineWidget', 'vtkSlicerMarkupsInteractionWidget', 'vtkSlicerMarkupsInteractionWidgetRepresentation', 'vtkSlicerMarkupsLogic', 'vtkSlicerMarkupsModuleMRMLDisplayableManagerObjectFactory', 'vtkSlicerMarkupsReader', 'vtkSlicerMarkupsWidget', 'vtkSlicerMarkupsWidgetRepresentation', 'vtkSlicerMarkupsWidgetRepresentation2D', 'vtkSlicerMarkupsWidgetRepresentation3D', 'vtkSlicerMarkupsWriter', 'vtkSlicerModelsLogic', 'vtkSlicerModelsReader', 'vtkSlicerModuleLogic', 'vtkSlicerMultiVolumeExplorerLogic', 'vtkSlicerPlaneRepresentation2D', 'vtkSlicerPlaneRepresentation3D', 'vtkSlicerPlaneWidget', 'vtkSlicerPlotsLogic', 'vtkSlicerPointsRepresentation2D', 'vtkSlicerPointsRepresentation3D', 'vtkSlicerPointsWidget', 'vtkSlicerROIRepresentation2D', 'vtkSlicerROIRepresentation3D', 'vtkSlicerROIWidget', 'vtkSlicerReformatLogic', 'vtkSlicerScalarBarActor', 'vtkSlicerSceneReader', 'vtkSlicerSceneViewsModuleLogic', 'vtkSlicerSceneWriter', 'vtkSlicerScriptedFileReader', 'vtkSlicerScriptedFileReaderBridge', 'vtkSlicerScriptedFileWriter', 'vtkSlicerScriptedFileWriterBridge', 'vtkSlicerScriptedLoadableModuleLogic', 'vtkSlicerSegmentEditorLogic', 'vtkSlicerSegmentationGeometryLogic', 'vtkSlicerSegmentationsModuleLogic', 'vtkSlicerSegmentationsModuleMRMLDisplayableManagerObjectFactory', 'vtkSlicerSegmentationsNodeWriter', 'vtkSlicerSegmentationsReader', 'vtkSlicerSequencesLogic', 'vtkSlicerSequencesReader', 'vtkSlicerShaderPropertyReader', 'vtkSlicerSubjectHierarchyModuleLogic', 'vtkSlicerTablesLogic', 'vtkSlicerTablesReader', 'vtkSlicerTask', 'vtkSlicerTemplateKeyLogic', 'vtkSlicerTerminologiesModuleLogic', 'vtkSlicerTerminologiesReader', 'vtkSlicerTerminologyCategory', 'vtkSlicerTerminologyEntry', 'vtkSlicerTerminologyType', 'vtkSlicerTestLineRepresentation2D', 'vtkSlicerTestLineRepresentation3D', 'vtkSlicerTestLineWidget', 'vtkSlicerTextsLogic', 'vtkSlicerTextsReader', 'vtkSlicerTransformLogic', 'vtkSlicerTransformsModuleMRMLDisplayableManagerObjectFactory', 'vtkSlicerTransformsReader', 'vtkSlicerUnitsLogic', 'vtkSlicerViewControllersLogic', 'vtkSlicerVolumeRenderingLogic', 'vtkSlicerVolumeRenderingModuleMRMLDisplayableManagerObjectFactory', 'vtkSlicerVolumeRenderingReader', 'vtkSlicerVolumesLogic', 'vtkSlicerVolumesReader']\n", "stderr": "", "success": true, "error": null, "result": null}
```
