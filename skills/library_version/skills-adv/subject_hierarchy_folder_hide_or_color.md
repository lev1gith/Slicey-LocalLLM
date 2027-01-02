---
description: Use when the user wants a folder created in the subject hierarchy, loaded nodes (models, markups, volumes) moved or put into the folder, the folder hidden so that everything in it disappears from the views, or the folder given its own display color and opacity that is applied to everything in the folder and overrides the colors of the models
category: view
sources: 245, 246
---
Folders are items of the subject hierarchy node, `slicer.mrmlScene.GetSubjectHierarchyNode()`; an item is an integer id, not a node. Hiding and coloring a folder is done by the `Folder` plugin. Load the files in a first script of its own and give each node a name, then send this complete script ONCE:

```python
# script 2: send once after the LOADED line
import qt
import vtk
sh = slicer.mrmlScene.GetSubjectHierarchyNode()
folder_name = 'MyFolder'
node_names = ['MyModel', 'MyPoints']      # names of the loaded nodes that go into the folder
hide_folder = False          # True hides the folder and everything in it
folder_color = None          # such as (0.0, 1.0, 0.0) for green: display color of the folder for everything in it; None for no folder color
folder_opacity = 1.0         # opacity that goes with folder_color, such as 0.5
folder = sh.CreateFolderItem(sh.GetSceneItemID(), folder_name)
for node_name in node_names:
    sh.SetItemParent(sh.GetItemByDataNode(slicer.util.getNode(node_name)), folder)
plugin = slicer.qSlicerSubjectHierarchyPluginHandler.instance().pluginByName('Folder')
if hide_folder:
    plugin.setDisplayVisibility(folder, 0)
if folder_color:
    plugin.setDisplayColor(folder, qt.QColor.fromRgbF(folder_color[0], folder_color[1], folder_color[2]), {})
    d = sh.GetItemDataNode(folder)                    # the folder's display node, made by the line above
    d.SetOpacity(folder_opacity)
    d.SetApplyDisplayPropertiesOnBranch(True)         # apply to everything in the folder, overriding the nodes' own colors
ids = vtk.vtkIdList()
sh.GetItemChildren(folder, ids)
print('DONE folder', sh.GetItemName(folder), 'contains', [sh.GetItemName(ids.GetId(i)) for i in range(ids.GetNumberOfIds())],
      'visible', plugin.getDisplayVisibility(folder), 'color', sh.GetItemDataNode(folder).GetColor() if sh.GetItemDataNode(folder) else None,
      'opacity', sh.GetItemDataNode(folder).GetOpacity() if sh.GetItemDataNode(folder) else None)
```

When `DONE` shows the folder with the nodes in it the task is finished: reply. Never send the script again after it succeeded: each run makes another folder with the same name.

These do NOT exist: `slicer.modules.subjecthierarchy.logic().MoveToFolder`, `slicer.modules.subjecthierarchymodule`, `sh.CreateFolder`, `sh.AddFolder`, `sh.MoveItem`, `sh.SetItemVisibility`, `folder.SetVisible` or `folder.GetName()` (a folder is an integer id), `sh.SetItemColor`, `sh.SetItemParent(node, folder)` with a node instead of an item id, `slicer.util.createFolder`.
