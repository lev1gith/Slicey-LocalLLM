# Slicey chat - 2026-11-28 23:24:51

## You

Create a Markups point list named `Target Point` with one point at RAS coordinate (5, 10, 15) mm.

## Slicey

To create a **Markups point list** named **"Target Point"** with a single point at the **RAS coordinate (5, 10, 15)** mm in **3D Slicer**, you can use the following approach:

### Steps:
1. Open **3D Slicer**.
2. Go to **Markups Module** → **Create Markup** → **Point List**.
3. Name it **"Target Point"**.
4. Add a point at **(5, 10, 15)** mm in RAS coordinates.

---

### Automated Script (Run via Python Console):
Since you're using **Slicey**, I'll generate the script to create this markup programmatically:

```python
import slicer

# Create or get the Markups module
markups = slicer.modules.markups.getNode()

# Create a new point list named "Target Point"
point_list = markups.createPointList("Target Point")

# Add a single point at RAS coordinate (5, 10, 15) mm
point = point_list.addPoint(5.0, 10.0, 15.0)

print(f"Created 'Target Point' with point at {point.getCoordinates()}")
```

---

### How to Run:
1. Open the **Python Console** in Slicer (`Ctrl+Alt+N`).
2. Paste the script above and press `Enter`.
3. Verify that **"Target Point"** appears in the Markups Module.

Would you like me to execute this directly inside your running Slicer session? Let me know!
