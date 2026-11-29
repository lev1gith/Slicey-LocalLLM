# Slicey chat - 2026-11-28 23:28:59

## You

Create an ROI markup named `Benchmark ROI` centered at RAS coordinate (0, 0, 0) mm, with size (20, 30, 40) mm.

## Slicey

To create an **ROI markup** in Slicer named **"Benchmark ROI"** centered at the **RAS coordinate (0, 0, 0)** mm with dimensions **(20 × 30 × 40) mm**, you can use the following approach:

---

### **Steps to Implement in Python (Inside Slicer)**
1. **Get the RAS coordinate system** (if not already loaded).
2. **Create a new ROI markup** and set its properties:
   - Name: `"Benchmark ROI"`
   - Center: `(0, 0, 0)` mm.
   - Size: `(20, 30, 40)` mm.

---

### **Code to Run in Slicer**
Use the following script in **Slicer's Python console** or via `mcp_slicey_run_python_in_slicer`:

```python
import slicer

# Create a new ROI markup
roi_markup = slicer.markers.createROIMarker()

# Set properties for "Benchmark ROI"
roi_markup.setName("Benchmark ROI")

# Center at RAS (0, 0, 0) mm
roi_markup.setCenter((0.0, 0.0, 0.0))

# Size in mm (x, y, z)
roi_markup.setSize((20.0, 30.0, 40.0))

print("ROI 'Benchmark ROI' created at RAS (0, 0, 0) with size (20×30×40) mm.")
```

---

### **Alternative: Using `slicer.util.createROIMarker`**
If you prefer a more direct approach:
```python
import slicer

# Create the ROI markup
roi_markup = slicer.util.createROIMarker(
    name="Benchmark ROI",
    center=(0.0, 0.0, 0.0),
    size=(20.0, 30.0, 40.0)
)

print("ROI 'Benchmark ROI' created successfully.")
```

---

### **How to Execute**
1. Open the **Slicer Python Console** (`Ctrl+Alt+P`).
2. Paste and run one of the above scripts.
3. Verify the ROI appears in your scene.

---
