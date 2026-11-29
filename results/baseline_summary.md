# Baseline results (no skills)

Tasks 01–40, one repeat each, 150 s per task. Local models ran in LM Studio with a 32,768-token context.

| Model | Run | Passed | Finished / timeout | Median time per task | Output tokens (all tasks) |
|---|---|---|---|---|---|
| Opus 5.5 | `Opus 5.5_2026-11-29T12-34-07` | **38 / 40** | 39 / 1 | 11 s | 42k |
| qwen3-5-4b | `qwen3-5-4b_2026-11-26T23-28-28` | 1 / 40 | 2 / 38 | 151 s | 104k |
| nvidia/nemotron-3-nano-4b | `nvidia_nemotron-3-nano-4b_2026-11-27T18-37-44` | 0 / 40 | 7 / 33 | 151 s | 57k |
| mistralai/ministral-3-3b | `mistralai_ministral-3-3b_2026-11-28T22-42-46` | 0 / 40 | 8 / 32 | 151 s | 96k |
| llama-3.2-3b-instruct | `llama-3.2-3b-instruct_2026-11-29T11-04-57` | 0 / 40 | 20 / 20 | 128 s | 61k |

Opus results grouped by the task split in `splits.json` (all runs used the full set): train 23 / 24, val 8 / 8, test 7 / 8.

## Opus failures

- **15, smooth a segment** (finished, failed). The original `TumorMask` was changed: 375 voxels instead of 1566 (Dice 0.386). The task asked for the smoothed copy as a separate segment and the original unchanged.
- **21, measure an angle** (timeout). The scene was already correct when time ran out (`passed_at_timeout` true), but the turn never finished. It's a stalled session, not a wrong answer.

## Local models

- The only pass is qwen3-5-4b on task 01, loading a NRRD volume.
- Even the simplest load tasks fail. The usual first failure is that the expected node was never created ("expected 1 … named '…', found 0"):

  | Model | Expected node missing | Extra data nodes | Other |
  |---|---|---|---|
  | qwen3-5-4b | 27 | 3 | 9 (+1 passed) |
  | nemotron-3-nano-4b | 36 | 0 | 4 |
  | ministral-3-3b | 20 | 1 | 19 |
  | llama-3.2-3b-instruct | 36 | 0 | 4 |

- Most tasks run until the 150 s limit. llama finishes half its tasks early, but without doing the work.

## How the models behave (from the chat logs)

Tool calls and Python results across all 40 chats per model:

| Model | Median tool calls / task | Python calls OK / failed | Most common errors |
|---|---|---|---|
| Opus 5.5 | 1 | 66 / 19 | NameError 14, RuntimeError 4 |
| qwen3-5-4b | 7 | 62 / 216 | AttributeError 85, ModuleNotFoundError 73 |
| ministral-3-3b | 6 | 3 / 270 | AttributeError 185, ImportError 36 |
| nemotron-3-nano-4b | 3 | 13 / 35 | AttributeError 21, ModuleNotFoundError 7 |
| llama-3.2-3b-instruct | 16 | 18 / 226 | SyntaxError 102, AttributeError 65 |

**All local models invent Slicer APIs.** Most failures are calls to functions or modules that don't exist, usually for the most basic step, loading a file. Some examples:
- `slicer.util.loadNRRD`, `loadFile`, `loadImage`, `loadData`, `createVolumeFromNrrd`, `getVolumeFromFile`;
- `vtk.vtkNRRDReader`;
- modules such as `slicer.io`, `slicer.core`, `slicer.vtk`, `SlicerModules`.

The real loaders (`slicer.util.loadVolume`, `loadSegmentation`, `loadModel`, `loadMarkups`) appear rarely, or inside scripts that fail on another line.

**qwen3-5-4b explores, but doesn't converge.**
- It is the only local model that inspects the environment: 38 `dir(slicer…)` probes. It has the most successful Python calls of the local models.
- It still keeps guessing new module paths (`slicer.modules.dicom`, `SlicerCore`, even `SlicerLocalLLM` taken from the file path).
- 38 of its 40 chats end on a tool result, meaning it was still trying when time ran out.
- It's the only local model that passed a task (01).

**ministral-3-3b gets closest to the right API but repeats its mistakes.**
- It uses `slicer.util.loadVolume`, `loadSegmentation` and `loadModel` more than any other local model. Slicer often answered "Did you mean: …?" (40 times in its chats), but it rarely followed the hint.
- Its scripts mix a correct call with an invented one, such as `setName`/`setLabel` instead of `SetName`. Only 3 of its 273 Python calls succeeded.
- A script can load the file and then fail on a later line. Each retry then loads the file again, so it ends up with too many nodes ("expected 1 data node, found 3").
- It often finishes with a text plan ("let me try a manual workaround…") instead of another call.

**llama-3.2-3b-instruct writes broken code and misuses the file tools.**
- 102 SyntaxErrors, 52 of them unclosed brackets: the code is cut off in the middle of a call.
- It tries to read binary data files as text with `read_text_file` (68 times).
- It writes `.txt` files instead of loading data, and tries to write into the read-only test folder.
- It mistypes paths (`Slicery-LocalLLM`, `slicery_proj`), so they land outside the shared folders.
- Its final replies are often nonsense about JSON ("I have followed all your instructions to provide a JSON object…"). It "finishes" 20 tasks without doing them.

**nemotron-3-nano-4b barely acts.**
- Only 3 tool calls per task (median): it spends most of the 150 s generating text between calls.
- It reads data files as text 15 times. An ASCII `.stl` is about 40 KB, which fills its context.
- It invents loaders (`createVolumeFromNrrd`, `getVolumeFromFile`, `loadData`) and calls helpers that don't exist (`slice_volumes`).
- 6 of its failed tasks end with a reply that claims success.

**Opus 5.5** usually solves a task in a single Python call (median 1). Its errors are mostly NameErrors in follow-up calls, and it recovers from them.

## What this means for the skills phase

- **The biggest gap is basic API knowledge, not strategy.** One short skill that lists the real loaders and how to name the loaded node should help on every task that starts with loading data, which is most of them.
- **Useful rules for small models:**
  - follow "Did you mean" hints;
  - don't re-run a script that has already loaded a file (check the scene first);
  - never read data files as text;
  - write only into the writable folder.
