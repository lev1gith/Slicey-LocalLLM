# Step 4, live mode: lets the slicer-researcher agent (.claude/agents/) use Slicey the way a person does: send a
# message, read the reply, glance at the scene, press the watcher's buttons. Needs an open Slicer with the Web
# Server and the watcher running (live.py start). The same file runs on both sides: the terminal part posts a
# call to Slicer, which runs in_slicer() from it. Every step goes to results/part4/live/user_sessions/<date>.jsonl
import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

STEP4_DIR = Path(__file__).resolve().parent
# one command's longest wait: below the 10 minutes a Bash call of the agent can take, with room for a slow last poll
WAIT_S = 450
POLL_S = 3
# polls in a row without an answer before giving up: a long script of Slicey's blocks Slicer, which then answers late
MAX_MISSED_POLLS = 4

# runpy reads the file again at every call, so an edit works without restarting Slicer
CALL = """
import runpy
__execResult = runpy.run_path({file!r})["in_slicer"]({command!r}, {text!r})
"""


# runs in Slicer: does one command and returns a dict for the terminal side, with "error" if it wasn't possible
def in_slicer(command, text=""):
    import slicer
    if str(STEP4_DIR) not in sys.path:
        sys.path.insert(0, str(STEP4_DIR))
    # the running watcher's module; importing it here could load a second copy
    watcher = getattr(sys.modules.get("watcher"), "WATCHER", None)
    if watcher is None:
        return {"error": "the watcher isn't running; start it with live.py start"}
    widget = slicer.modules.slicey.widgetRepresentation().self()

    if command == "status":
        return state(widget, watcher)
    if command == "summary":
        return {**state(widget, watcher), "scene": scene_summary()}
    if command == "scene":
        from scene_text import data_facts, output_files
        return {"scene": f"{scene_summary()}\n\nDetails:\n{data_facts()}\n\nOutput files:\n{output_files(outputs_folder())}"}

    # the commands below act on the chat, so they wait their turn like a person has to
    if is_busy(widget, watcher):
        return {"error": "Slicey is still working on the last message; use wait"}
    if command == "say":
        if widget.ui.inputEdit.plainText.strip():
            return {"error": "there is unsent text in Slicey's message box; it's the user's, so nothing was sent"}
        if not widget._isConnected():
            return {"error": "Slicey isn't connected to its model; connect it once in the Slicey panel"}
        widget.ui.inputEdit.plainText = text
        widget.onSendClicked()
        if not widget.logic.isBusy():
            return {"error": "Slicey didn't start on the message"}
    elif command == "new_chat":
        widget.onNewChatClicked()
    elif command == "wrong":
        if not watcher.wrong_button.enabled:
            return {"error": "the Wrong result button is off (no finished request, or it was already used)"}
        watcher.on_wrong_result()
    elif command in ("retry", "dismiss"):
        if watcher.pending is None:
            return {"error": "the watcher isn't asking anything"}
        watcher.on_retry() if command == "retry" else watcher.on_dismiss()
    return state(widget, watcher)


# a turn is running: the local model's, or the frontier model's redo, which the watcher drives
def is_busy(widget, watcher):
    return bool(widget.logic.isBusy() or watcher.driving)


# what the panel shows: the reply to the last message, the watcher's lines, and whether something waits for the user
def state(widget, watcher):
    reply, errors = [], []
    previous = watcher.previous or {}
    for message in reversed(widget.logic.messages):
        content = message["content"]
        if message["role"] == "user" and isinstance(content, str):   # list content holds only tool results
            # the watcher keeps the errors of the last request only; a redo's message isn't that request
            if content == previous.get("request"):
                errors = previous["errors"]
            break
        if message["role"] == "assistant":
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
            reply[:0] = [b["text"] for b in blocks if b.get("type") == "text"]
    return {"busy": is_busy(widget, watcher),
            "model": widget.ui.modelComboBox.currentText,
            "reply": "\n\n".join(reply).strip(),
            "errors": errors,
            "status": watcher.status_label.text,
            "ask": watcher.ask_label.text if watcher.pending is not None else "",
            "approval": widget._confirmLoop is not None}


# Slicey's first writable shared folder, the one the watcher takes for the user's results
def outputs_folder():
    from SliceyLib import Settings
    return next((f["path"] for f in Settings.getSharedFolders() if f.get("writable")), None)


# what a person sees at a glance: the data with colors and visibility, what the slice views show, the saved files
def scene_summary():
    import slicer
    from scene_text import DATA_CLASSES
    lines = []
    for node_class in DATA_CLASSES:
        for node in slicer.util.getNodesByClass(node_class):
            if node.GetHideFromEditors():
                continue
            line = f"- {node.GetName()!r} ({node.GetClassName()[len('vtkMRML'):-len('Node')]})"
            display = node.GetDisplayNode() if node.IsA("vtkMRMLDisplayableNode") else None
            if display is not None and display.IsA("vtkMRMLScalarVolumeDisplayNode"):
                line += f", window {display.GetWindow():.0f}, level {display.GetLevel():.0f}"
            elif display is not None and not node.IsA("vtkMRMLVolumeNode"):
                line += "" if display.GetVisibility() and display.GetOpacity() > 0 else ", hidden"
                if not node.IsA("vtkMRMLSegmentationNode"):
                    line += f", color {rounded(display.GetColor())}"
            lines.append(line)
            if node.IsA("vtkMRMLSegmentationNode"):
                segmentation = node.GetSegmentation()
                for segment_id in segmentation.GetSegmentIDs():
                    segment = segmentation.GetSegment(segment_id)
                    hidden = display is not None and not display.GetSegmentVisibility(segment_id)
                    lines.append(f"  - segment {segment.GetName()!r}, color {rounded(segment.GetColor())}"
                                 + (", hidden" if hidden else ""))
    if not lines:
        lines.append("(no data in the scene)")

    for view in slicer.util.getNodesByClass("vtkMRMLSliceNode"):
        if not view.IsMappedInLayout():   # not on screen
            continue
        composite = slicer.vtkMRMLSliceLogic.GetSliceCompositeNode(view)
        layers = [(layer, slicer.mrmlScene.GetNodeByID(node_id), opacity) for layer, node_id, opacity in
                  (("background", composite.GetBackgroundVolumeID(), 1),
                   ("foreground", composite.GetForegroundVolumeID(), composite.GetForegroundOpacity()),
                   ("label", composite.GetLabelVolumeID(), composite.GetLabelOpacity())) if node_id]
        shown = ", ".join(f"{layer} {node.GetName()!r}" + ("" if opacity == 1 else f" (opacity {opacity:.2g})")
                          for layer, node, opacity in layers if node is not None)
        if shown:
            lines.append(f"{view.GetLayoutName()} view: {shown}")
    for display in slicer.util.getNodesByClass("vtkMRMLVolumeRenderingDisplayNode"):
        if display.GetVisibility() and display.GetVolumeNode() is not None:
            lines.append(f"3D view: volume rendering of {display.GetVolumeNode().GetName()!r}")

    folder = outputs_folder()
    files = sorted(str(f.relative_to(folder)) for f in Path(folder).rglob("*")
                   if f.is_file() and not f.name.startswith(".")) if folder else []
    lines.append(f"Saved files: {', '.join(files) or 'none'}")
    return "\n".join(lines)


# a color as short numbers
def rounded(color):
    return [round(c, 2) for c in color]


# terminal side: one command to Slicer; exits with the reason if it wasn't possible, like run_in_slicer
def call(slicer_url, command, text=""):
    from live import run_in_slicer   # needs requests, so only here
    result = run_in_slicer(slicer_url, CALL.format(file=str(Path(__file__).resolve()), command=command, text=text))
    if "error" in result:
        sys.exit(result["error"])
    return result


# polls until the turn has ended; False if it's still running after WAIT_S or waits for the user's approval
def wait_for_turn(slicer_url):
    deadline = time.monotonic() + WAIT_S
    missed = 0
    while time.monotonic() < deadline:
        try:
            result = call(slicer_url, "status")
            if not result["busy"]:
                return True
            if result["approval"]:
                return False
            missed = 0
        except SystemExit:   # Slicer didn't answer
            missed += 1
            if missed == MAX_MISSED_POLLS:
                raise
        time.sleep(POLL_S)
    return False


# the finished turn as text: reply, errors, the watcher's lines and the scene
def turn_text(result):
    parts = [f"Slicey: {result['reply'] or '(no reply)'}"]
    if result["errors"]:
        parts.append("Slicey showed an error: " + "; ".join(result["errors"]))
    if "scene" in result:
        parts.append(f"Scene now:\n{result['scene']}")
    return "\n\n".join(parts + [watcher_text(result)])


# the watcher's status line, and its question if one is open
def watcher_text(result):
    lines = [f"Watcher: {result['status'] or '(nothing to report)'}"]
    if result["ask"]:
        lines.append(f"The watcher asks: {result['ask']} Answer with retry or dismiss.")
    if result["approval"]:
        lines.append("Slicey waits for the user to approve an action in its panel; this helper can't do that.")
    return "\n".join(lines)


# does one command and returns the text to print
def run_command(slicer_url, command, argument):
    if command == "pause":
        time.sleep(argument)
        return f"paused {argument} s"
    if command != "wait":
        result = call(slicer_url, command, argument or "")
        if command == "scene":
            return result["scene"]
        if command == "status":
            return f"Model: {result['model']}, {'working' if result['busy'] else 'idle'}\n{watcher_text(result)}"
        if command == "new_chat":
            return "started a new chat; the scene is unchanged"
        if not result["busy"]:   # dismissed, or "wrong" without a redo: the status line says why
            return watcher_text(result)
    if not wait_for_turn(slicer_url):
        return "still running; use wait\n" + watcher_text(call(slicer_url, "status"))
    return turn_text(call(slicer_url, "summary"))


# one line per command: what was done, what came back and how long it took.
# shortcut: one file per day, so two sessions on one day share it; add a session name if that gets confusing
def log_step(command, argument, output, seconds):
    folder = STEP4_DIR.parent.parent / "results" / "part4" / "live" / "user_sessions"
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    line = {"time": now.isoformat(timespec="seconds"), "command": command, "argument": argument,
            "output": output, "seconds": round(seconds, 1)}
    with open(folder / f"{now:%Y-%m-%d}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


# the terminal command; exits with 1 when the command wasn't possible
def main():
    sys.path.insert(0, str(STEP4_DIR))
    from live import SLICER_URL
    p = argparse.ArgumentParser(description="Use Slicey in the open Slicer like a user (live mode)")
    p.add_argument("--slicer_url", default=SLICER_URL, help="address of the Slicer WebServer (default: %(default)s)")
    commands = p.add_subparsers(dest="command", required=True)
    commands.add_parser("say", help="send a message and wait for the reply").add_argument("argument", metavar="message")
    commands.add_parser("pause", help="step away from the computer").add_argument("argument", metavar="seconds", type=int)
    for name, text in (("wait", "wait for the reply after 'still running'"), ("scene", "what the scene holds now"),
                       ("new_chat", "start a new chat; the scene stays"), ("wrong", "the Wrong result button"),
                       ("retry", "yes to the watcher's question"), ("dismiss", "no to the watcher's question"),
                       ("status", "the watcher's status line")):
        commands.add_parser(name, help=text)
    args = p.parse_args()
    argument = getattr(args, "argument", None)
    if args.command == "say" and not argument.strip():
        p.error("the message is empty")
    if args.command == "pause" and not 0 < argument <= WAIT_S:
        p.error(f"pause takes 1 to {WAIT_S} seconds")

    start = time.monotonic()
    try:
        output = run_command(args.slicer_url, args.command, argument)
    except SystemExit as e:   # not possible, or Slicer didn't answer; logged like any other step
        output = f"error: {e}"
    log_step(args.command, argument, output, time.monotonic() - start)
    print(output)
    if output.startswith("error: "):
        sys.exit(1)


if __name__ == "__main__":
    main()
