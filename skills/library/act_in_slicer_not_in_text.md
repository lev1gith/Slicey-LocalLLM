---
description: Use for every request that should change the Slicer scene (load, create, measure), so the work is actually done with run_python_in_slicer instead of only being described
category: measure
sources: 19, 20, 23, 24, 25
---
The user wants the result in the Slicer they have open, not a set of instructions. Do not answer with just a code block or menu steps, and do not ask whether you should run the code. Call `run_python_in_slicer` yourself, read what it prints, and only then reply.

- A text file is not scene data. Writing a markup, table or measurement with `write_text_file` does not put it in Slicer. Create nodes with Python running inside Slicer.
- Never make up full paths. Call `list_shared_folders` to see the available folders, and use the path exactly as the user gave it.
- If you get the same error twice, stop retrying the same code. Print a filtered list of real names once, for example `print([a for a in dir(slicer) if 'Markups' in a])`, and choose from it. The full `dir(slicer)` is too long to be useful.
- End with a short script that prints the name, class and main values of the nodes you made. Write your reply from that output only.

```python
nodes = slicer.util.getNodesByClass("vtkMRMLMarkupsNode")
print([(n.GetName(), n.GetClassName(), n.GetNumberOfControlPoints()) for n in nodes])
```
