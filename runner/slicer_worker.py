# runs one benchmark task inside Slicer: run_benchmark.py sends this file to Slicer's web server with the
# task and settings in SLICER_BENCH_* env variables, and gets RESULT back as the task's record
import json
import os
import slicer
import qt
import time
from pathlib import Path
import runpy
import shutil
import tempfile
import sys
import re

TEST_FILES = Path(__file__).resolve().parent.parent / "checks" / "test_files"
PIPELINE_DIR = Path(__file__).resolve().parent.parent / "pipeline"


# resets Slicer, sends the task prompt to the model through Slicey, waits for the turn to finish,
# then runs the check and saves the scene and chat log; returns the record
def main():
    # load env variables
    task = json.loads(os.environ["SLICER_BENCH_TASK_JSON"])
    model_name = os.environ["SLICER_BENCH_MODEL"]
    CHECK_MANAGER = Path(__file__).resolve().parent.parent / "checks" / "checkManager.py"

    # start run with empty scene
    # initialize slicey and get its logic object
    slicer.mrmlScene.Clear(0)

    # reset view state
    lm = slicer.app.layoutManager()
    lm.setLayout(slicer.vtkMRMLLayoutNode.SlicerLayoutConventionalView)
    slicer.app.processEvents()
    for extra in slicer.util.getNodesByClass("vtkMRMLViewNode"):  # 3D views left by another layout:
        if not extra.IsMappedInLayout():                          # with them threeDWidget(0) is not the visible view
            slicer.mrmlScene.RemoveNode(extra)
    for name, orientation in (("Red", "Axial"), ("Yellow", "Sagittal"), ("Green", "Coronal")):
        slicer.mrmlScene.GetNodeByID(f"vtkMRMLSliceNode{name}").SetOrientation(orientation)
        lm.sliceWidget(name).sliceLogic().SetSliceOffset(0)

    if task.get("start_scene"):  # live mode: the user's scene before the request
        slicer.util.loadScene(task["start_scene"])

    # empty outputs so files from earlier can't pass the checks
    outputs = Path(__file__).resolve().parent.parent / "checks" / "test_files" / "outputs"
    outputs.mkdir(parents=True, exist_ok=True)
    for p in outputs.iterdir():
        shutil.rmtree(p) if p.is_dir() else p.unlink()
    slicer.util.selectModule("Slicey")
    slicer.app.processEvents()

    widget = slicer.modules.slicey.widgetRepresentation().self()
    combo = widget.ui.modelComboBox

    # the model list only shows the selected backend's models (local server, Claude subscription, ...)
    backends = widget.ui.backendComboBox
    for i in range(backends.count):
        if combo.findText(model_name) >= 0:
            break
        backends.currentIndex = i   # Slicey refills the model list for this backend
    if combo.findText(model_name) < 0:
        raise ValueError(f"Model not listed in slicey: {model_name}")

    combo.setCurrentText(model_name)
    logic = widget.logic
    logic.resetConversation()
    logic.resetSessionUsage()

    # create event loop so this script can wait while slicey works
    # slices sends the model request and processes the response async
    timeout = int(os.environ.get("SLICER_BENCH_TIMEOUT") or 150)   # run_benchmark's --timeout
    loop = qt.QEventLoop()
    finished = {"value": False, "timed_out": False, "errors": []}

    timer = qt.QTimer()
    timer.setSingleShot(True)

    def on_timeout():
        finished["timed_out"] = True
        print(f"Task: {task['id']} timed out")
        loop.quit()

    timer.timeout.connect(on_timeout)

    # keep slicey's existing event handler(which updates its UI), then
    # add a seperate handler to detect when the task is finished
    prev_handler = logic.onEvent

    def on_event(event, payload):
        if prev_handler:
            prev_handler(event, payload)
        if event == "error":
            finished["errors"].append(str(payload))
        # slicey emits "turn_finished" when it completed the request
        # and any tool calls for this turn
        if event == "turn_finished":
            finished["value"] = True
            loop.quit()

    # a script of the model can make Slicer show a modal error box (Segment Editor effects do); nobody
    # is there to click it, and it would block this task and every later one, so close such boxes
    dialogs = []
    def close_dialogs():
        for w in qt.QApplication.topLevelWidgets():
            if w.visible and w.className() in ("ctkMessageBox", "QMessageBox"):
                dialogs.append(str(w.text)[:300])
                w.close()
    dialog_timer = qt.QTimer()
    dialog_timer.timeout.connect(close_dialogs)
    dialog_timer.start(1000)

    start = time.perf_counter()
    timer.start(timeout * 1000)
    try:
        logic.onEvent = on_event
        if logic._busy:  # make sure not to have task leaks
            raise RuntimeError("Slicey still busy from previous task")
        qt.QTimer.singleShot(0, lambda: logic.sendUserMessage(task["prompt"]))
        # schedule the prompt after the event loop starts so it can receive
        # slicey's completion event while the request is running
        loop.exec_()  # wait here until slicey finishes
    finally:
        logic.onEvent = prev_handler  # restore slicey's original event handler
        timer.stop()
        dialog_timer.stop()
        close_dialogs()
    llm_s = time.perf_counter() - start  # time from sending prompt until loop ends
    restore_os_path()  # the check and the saving below need a working os

    if finished["timed_out"]:
        logic.cancel()
        deadline = time.perf_counter() + 20
        while logic._busy and time.perf_counter() < deadline:
            slicer.app.processEvents()
            time.sleep(0.05)
        result = {"outcome": "timeout", "reason": f"no turn finished within {timeout} s", "cancel_clean": not logic._busy,
                  "passed": False}
        # the turn failed, but record whether the scene was already right
        at_timeout = check_task(CHECK_MANAGER, task["id"])
        result["passed_at_timeout"] = at_timeout["passed"]
        result["failures_at_timeout"] = at_timeout.get("failures", [])
        if "checker_error" in at_timeout:
            result["checker_error"] = at_timeout["checker_error"]
    elif finished["errors"]:
        result = {"outcome": "slicey_error", "reason": finished["errors"][-1], "passed": False}
    else:
        result = {"outcome": "finished", "reason": "turn finished"}
        result.update(check_task(CHECK_MANAGER, task["id"]))  # sets passed
    result["llm_s"] = round(llm_s, 2)
    result["session_usage"] = {
            "inputTokens": logic.sessionInputTokens,
            "outputTokens": logic.sessionOutputTokens,
            "costUsd": logic.sessionCostUsd,
            "costEstimateIncomplete": logic.sessionCostEstimateIncomplete,
        }
    if finished["errors"]:
        result["errors"] = finished["errors"]
    if dialogs:
        result["dialogs_closed"] = dialogs

    # call save_scene, and save_chat log to save them along results
    scene_file = os.environ.get("SLICER_BENCH_SCENE_FILE")
    if scene_file:
        result.update(save_scene_text(scene_file, task["prompt"]))
        result.update(save_scene(scene_file))
        result.update(save_chat_log(logic, scene_file))
    return result

# a model can overwrite os.path (e.g. os.path = "/some/folder"), which breaks os
# for all of Slicer and hangs every later task, so put the real module back
def restore_os_path():
    # os.path is ntpath on Windows and posixpath elsewhere
    if os.name == "nt":
        import ntpath as real_path
    else:
        import posixpath as real_path
    if os.path is not real_path:
        os.path = real_path

# copies Slicey's chat log next to the saved scene; a failure goes into the record, not up
def save_chat_log(logic, scene_file):
    try:
        src = logic.chatLogPath
        if not src or not os.path.isfile(src):
            return {"chat_log": None, "chat_log_error": f"no chat log ({src})"}
        dst = Path(scene_file).with_name(
            Path(scene_file).name.replace("_outp.mrb", "_chat") + Path(src).suffix)
        shutil.copy(src, dst)
        return {"chat_log": f"outputs/{dst.name}"}
    except Exception as e:
        return {"chat_log": None, "chat_log_error": repr(e)}


# saves the text the judge gets next to the saved scene, a failure goes into the record not up;
# the request gives the input files the judge sees as the starting state
def save_scene_text(scene_file, request):
    try:
        make_text = runpy.run_path(str(PIPELINE_DIR / "step4-autoskill" / "scene_text.py"))["scene_text"]
        text = make_text(TEST_FILES / "outputs", request)
        desti = Path(scene_file).with_name(Path(scene_file).name.replace("_outp.mrb", "_scene.txt"))
        desti.write_text(text, encoding="utf-8")
        return {"scene_text": f"outputs/{desti.name}"}
    except Exception as e:
       return {"scene_text": None, "scene_text_error": repr(e)}


# saves the final scene as .mrb; a failure goes into the record, not up
def save_scene(path):
    try:
        if slicer.util.saveScene(path):
            return {"scene_file": f"outputs/{Path(path).name}"}
        return {"scene_file": None, "scene_error": "saveScene returned false"}
    except Exception as e:
        return {"scene_file": None, "scene_error": repr(e)}

# names of the skill files of skills_folder whose path appears in the chat log, i.e. that the model
# opened or tried to open with a file tool. The log has paths as JSON strings, so on Windows a path
# separator is "\\" there (or "/", if the model wrote the path as the index gives it): compare with
# all separators as "/". Only files that exist count, not a name the model made up
def opened_skills(skills_folder, chat_text):
    def slashes(text):
        return re.sub(r"[\\/]+", "/", text)
    folder = slashes(str(skills_folder)).rstrip("/")
    names = re.findall(re.escape(folder) + r"/(\w+)\.md", slashes(chat_text), flags=re.IGNORECASE)
    existing = {p.stem.lower(): p.stem for p in Path(skills_folder).glob("*.md")}
    return sorted({existing[n.lower()] for n in names if n.lower() in existing})

# runs the task's check on the current scene; a crashing check gives passed None, not a failed task
def check_task(check_manager, task_id):
    try:
        run_check = runpy.run_path(str(check_manager))["run_check"]
        return run_check(task_id)
    except Exception as e:
        return {"passed": None, "checker_error": repr(e)}

# sets up what main() needs (shared folders, skills prompt, empty DICOM database) and always puts
# the user's own Slicey settings back afterwards
def run():
    import builtins
    def refuse_exit(*args):
        raise RuntimeError("exit() would close Slicer; don't call it, report the problem instead")
    builtins.exit = builtins.quit = refuse_exit
    restore_os_path()

    # RESULT is sent back to the runner via __execResult, so turn worker
    # exceptions (e.g. model not listed) into a record instead of crashing
    try:
        # each task gets its own empty DICOM database, so series imported by an
        # earlier task or model can't help or confuse this one. It stays open
        # through the check, and the user's own database is restored afterwards
        from DICOMLib import DICOMUtils
        from SliceyLib import Settings as SliceySettings
        db_dir = tempfile.mkdtemp(prefix="bench_dicom_", dir=slicer.app.temporaryPath)

        # Slicey puts the shared folder list in the system prompt, so fix it for
        # every task and model: the test files read-only, outputs/ read-write
        # (export tasks write there, and a read-only folder makes careful models
        # refuse to save). Slicey uses the first folder that contains a path,
        # so outputs/ must come first. The user's own list is put back afterwards
        own_folders = SliceySettings.getSharedFolders()
        own_text = SliceySettings.getCustomSystemPromptText()

        # the mode decides how the skills reach the model (see skills_prompt in pipeline/retrieve.py);
        # budget is in characters, only for bm25 and hybrid
        skills_folder = os.environ.get("SLICER_BENCH_SKILLS", "")
        mode = os.environ.get("SLICER_BENCH_SKILLS_MODE", "full")
        budget = os.environ.get("SLICER_BENCH_SKILLS_BUDGET", "")
        budget = int(budget) if budget else None

        # live mode's task has the earlier chat in its prompt; skills are picked by the request alone
        task_json = json.loads(os.environ["SLICER_BENCH_TASK_JSON"])
        task_prompt = task_json.get("skills_query") or task_json["prompt"]
        task_prompt = task_prompt.replace(str(TEST_FILES), "{TEST_FILES}")  # make path words not count in bm25
        given = []  # skills put into the prompt whole
        skills_text = ""
        if skills_folder:
            if str(PIPELINE_DIR) not in sys.path:
                sys.path.insert(0, str(PIPELINE_DIR))
            # imported here, so an import error becomes a worker_error record. Slicer keeps these
            # modules loaded: restart it after editing library.py or retrieve.py
            from library import load_library
            from retrieve import skills_prompt

            skills_text, given = skills_prompt(load_library(skills_folder), mode, task_prompt, budget, skills_folder)

        (TEST_FILES / "outputs").mkdir(parents=True, exist_ok=True)
        folders = [
            {"path": str(TEST_FILES / "outputs"), "writable": True},
            {"path": str(TEST_FILES), "writable": False},
        ]

        # index/hybrid: the model opens skill files with read_text_file, which only reads shared folders
        if skills_folder and mode in ("index", "hybrid"):
            folders.append({"path": skills_folder, "writable": False})
        SliceySettings.setSharedFolders(folders)
        try:
            SliceySettings.setCustomSystemPromptText(skills_text)
            with DICOMUtils.TemporaryDICOMDatabase(db_dir):
                result = main()
                # save the length of the used skills, useful for checking if skills were actually set or not
                result["skills_chars"] = len(SliceySettings.getCustomSystemPromptText())
                result["skills_mode"] = mode
                result["skills_given"] = given

                # the skill files the model opened itself, from the paths in its chat log
                # (the log doesn't contain the system prompt, so the index itself isn't counted)
                result["skills_opened"] = []
                if skills_folder and result.get("chat_log"):
                    chat_file = Path(os.environ["SLICER_BENCH_SCENE_FILE"]).parent / Path(result["chat_log"]).name
                    chat_text = chat_file.read_text(encoding="utf-8")
                    result["skills_opened"] = opened_skills(skills_folder, chat_text)
                return result
        finally:
            SliceySettings.setCustomSystemPromptText(own_text)
            SliceySettings.setSharedFolders(own_folders)
            shutil.rmtree(db_dir, ignore_errors=True)
    except Exception as e:
        return {"outcome": "worker_error", "reason": repr(e), "passed": None}


RESULT = run()
