You are reviewing skills for small language models (3–4B parameters) that operate 3D Slicer through an assistant called Slicey. The models run Python inside Slicer with `run_python_in_slicer`, and they read these skills in their system prompt before every request.

The skills below were drafted from a few specific example requests. Your job is to rewrite each one so it teaches the **general technique** and works for any similar request, including ones nobody has seen yet. You don't get the example requests, on purpose: a skill must make sense without them.

## Rewrite each skill so that

- **It describes the technique, not a request.** "Load a volume file and give the node a specific name", not "load the head scan and call it …".
- **It has no specifics from the examples:**
  - no file or folder names and no paths (use `path`, `folder`);
  - no node, segment or series names from a request (use `"MyVolume"`, `"MySegment"`, `"MySeries"`);
  - no specific numbers such as thresholds, sizes, coordinates or colors. **Keep the example values in the draft's code as they are:** the drafts already use placeholder values. Never replace them with typical real-world values (e.g. common CT thresholds), and only change a value that is listed as a problem below;
  - no task numbers.
- **It doesn't mention tests, the benchmark, checks or "the task".** The models are helping a user with a real request. Write "the user usually expects exactly one node", not "the check expects exactly one node".
- **Its wording is your own,** in short plain sentences. Don't keep phrases that read like they were copied from a request.
- **The useful content stays:** the exact Slicer API names, the code example, the "these functions do NOT exist" lists and the checks to run before replying. Don't invent new API calls. If a call in the draft looks wrong to you, remove it rather than guessing a replacement.
- **It stays short:** a few sentences and one code example. Cut repetition.

If a skill can't be made general, because it only makes sense for one specific request, leave it out of your reply.

## Output format

Reply with **only** a JSON list, with no text before or after it and no code fences. Keep each skill's `name`, `category` and `sources` exactly as they are, and rewrite `description` (one line, saying when the skill applies) and `body` (Markdown).



## Skills to rewrite

[
  {
    "name": "load_sample_data_by_name",
    "category": "load",
    "sources": [
      "esc-0012"
    ],
    "description": "Use when the user wants one of Slicer's built-in Sample Data datasets (e.g. CTChest, MRHead) downloaded and loaded into the scene, optionally under a given node name",
    "body": "Sample Data datasets are not files on disk. Don't look for them with `os.path` or in the Slicer app folder, and don't use `slicer.util.loadVolume`. Download and load a sample by its name with the module logic. The logic returns the loaded node. Rename that node with `SetName`.\n\n`import SampleData` works directly. These do NOT work: `slicer.modules.sampledata.logic()`, `slicer.util.downloadSample`, `import slicer.modules.sampledata`.\n\n```python\nimport SampleData\nvol = SampleData.SampleDataLogic().downloadSample('CTChest')\nvol.SetName('MyVolume')\nprint(vol.GetName(), vol.GetClassName(), vol.GetID(), vol.GetImageData().GetDimensions())\nprint([n.GetName() for n in slicer.util.getNodesByClass('vtkMRMLVolumeNode')])\n```\n\nThe sample name is case-sensitive and has no spaces (e.g. `MRHead`, `CTChest`, `CTACardio`). If the name is rejected, list the valid names once. `slicer.modules.sampleDataSources` is a dict whose keys are **categories**, not sample names. Each value is a list of sources with a `sampleName` attribute:\n\n```python\nfor cat, srcs in slicer.modules.sampleDataSources.items():\n    print(cat, [s.sampleName for s in srcs])\n```\n\nDownloading takes time, so call `downloadSample` only once. If a later line fails, fetch the node with `slicer.util.getNode(...)` instead of downloading again. Before replying, confirm that exactly one volume has the requested name and that its dimensions are non-zero."
  }
]
