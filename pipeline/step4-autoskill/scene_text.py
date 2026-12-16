# tunrs the open scene in Slicer into text for the judge
# it runs inside Slicer and does the same in benchmark and live mode


import slicer
import numpy as np
from pathlib import Path
from vtk.util import numpy_support as ns


# save the whole scene as a string without saving a file
def scene_xml():
    scene = slicer.mrmlScene
    unsaved = scene.GetModifiedSinceRead()
    scene.SetSaveToXMLString(1)
    try:
        scene.Commit()
        return scene.GetSceneXMLString()
    finally:
        scene.SetSaveToXMLString()
        if unsaved:  # Commit() marks the scene as saved, which would hide Slicer's unsaved changes warning
            slicer.app.applicationLogic().GetSelectionNode().Modified()
