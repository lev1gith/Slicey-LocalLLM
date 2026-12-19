# Step 4, live mode: watches a user's requests in Slicey inside a running Slicer and runs the same
# loop as benchmark mode (detector, ledger, Opus redo, skill writing, verification) around them.
# Started and stopped by hand from Slicer's Python console (import watcher; watcher.start() / watcher.stop()),
# never at Slicer startup, so it doesn't react to benchmark runs.
import slicer
import qt
import sys
import traceback
from pathlib import Path
import time
from datetime import datetime

STEP4_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(STEP4_DIR.parent))   # pipeline/: build, library, retrieve
sys.path.insert(0, str(STEP4_DIR))          # step4-autoskill/: detector, escalate, ...
from build import RESULTS_DIR, ROOT
from escalate import FRONTIER_MODEL
from retrieve import skills_prompt
from library import SKILLS_PATH, load_library
from detector import load_profiles, should_escalate
from signals import chat_signals
from ledger import load_ledger, append, update

LIVE_DIR = RESULTS_DIR / "part4" / "live"
# the user's own custom instructions while the watcher runs, so a Slicer crash can't lose them
OWN_TEXT_FILE = LIVE_DIR / "own_instructions.txt"
# run folders with the library, for each model's pass rate (run_tasks.py's default)
PROFILE_FOLDERS = [RESULTS_DIR / "part3" / "final_skills" / "test_runs"]

WATCHER = None   # the running watcher, None when stopped


class Watcher:
    # empty until start() reads Slicey's current state
    def __init__(self):
        self.widget = None
        self.logic = None
        self.prev_handler = None
        self.own_text = None
        self.own_model = None
        self.profiles = None
        self.driving = False
        self.current = None    # the request whose turn is running, see on_turn_started
        self.previous = None   # the last finished request, whose snapshot "Wrong result" may still need
        self.pending = None    # the escalated request waiting for Retry/Dismiss
        self.frame = None      # the watcher's part of the Slicey panel, None when not shown

    # puts the skills after the user's custom instructions, loads the model profiles and hooks
    # Slicey's events last, so a failure before that leaves Slicey's handler alone
    def start(self):
        from SliceyLib import Settings
        self.widget = slicer.modules.slicey.widgetRepresentation().self()
        self.logic = self.widget.logic
        self.own_model = self.widget.ui.modelComboBox.currentText

        # a leftover file means an earlier session didn't stop cleanly: its text is the user's own
        if OWN_TEXT_FILE.exists():
            Settings.setCustomSystemPromptText(OWN_TEXT_FILE.read_text(encoding="utf-8"))
        self.own_text = Settings.getCustomSystemPromptText()
        LIVE_DIR.mkdir(parents=True, exist_ok=True)
        OWN_TEXT_FILE.write_text(self.own_text, encoding="utf-8")

        skills, _ = skills_prompt(load_library(SKILLS_PATH), "full", "", None, str(SKILLS_PATH))
        Settings.setCustomSystemPromptText(f"{self.own_text}\n\n{skills}" if self.own_text else skills)
        self.profiles = load_profiles(PROFILE_FOLDERS)

        self.prev_handler = self.logic.onEvent
        self.logic.onEvent = self.on_event
        self.add_ui()

    # Slicey's events, on Slicer's main thread: Slicey's own panel handler first, then the watcher's part.
    # Turns the watcher runs itself (Opus redo, verification) aren't user requests
    def on_event(self, event, payload):
        if self.prev_handler:
            self.prev_handler(event, payload)
        if self.driving:
            return
        # an exception here would surface inside Slicey's own turn handling
        try:
            if event == "turn_started":
                self.on_turn_started()
            elif event == "turn_finished":
                self.on_turn_finished()
            elif event == "error" and self.current is not None:
                self.current["errors"].append(str(payload))
        except Exception:
            traceback.print_exc()

    # undoes start(); safe after a half-finished start(), so each part is checked before it's undone
    def stop(self):
        from SliceyLib import Settings
        if self.driving and self.logic._busy:
            self.logic.cancel()

        if self.logic is not None:
            if self.logic.onEvent == self.on_event:
                self.logic.onEvent = self.prev_handler
            else:
                print("watcher: Slicey's event handler was replaced since start(), left as it is")

        # restore first: if it fails, the file still holds the user's text for the next start()
        if self.own_text is not None:
            Settings.setCustomSystemPromptText(self.own_text)
            OWN_TEXT_FILE.unlink(missing_ok=True)

        if self.frame is not None:
            self.remove_ui()

    # a new request from the user: runs inside sendUserMessage, after the message is in the chat and
    # before any tool runs, so the snapshot is the scene before the request
    def on_turn_started(self):
        self.wrong_button.enabled = False
        if self.pending:   # a new request while the ask row is open counts as Dismiss
            self.on_dismiss()
        # only the latest finished request can still be marked wrong; escalated ones keep theirs
        if self.previous and self.previous["snapshot"] and self.previous.get("decision") != "escalate":
            Path(self.previous["snapshot"]).unlink(missing_ok=True)

        stamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
        folder = LIVE_DIR / "requests" / stamp
        n = 1
        while folder.exists():   # two requests in the same second
            n += 1
            folder = LIVE_DIR / "requests" / f"{stamp}_{n}"
        folder.mkdir(parents=True)
        chat_path = self.logic.chatLogPath
        self.current = {
            "request": self.logic.messages[-1]["content"],
            "model": self.widget.ui.modelComboBox.currentText,
            "folder": folder,
            "snapshot": self.save_snapshot(folder / "snapshot.mrb"),
            # Slicey rewrites its whole log after each message, so the turn is what comes after this
            "chat_offset": len(Path(chat_path).read_text(encoding="utf-8")) if chat_path else None,
            "start": time.perf_counter(),
            "start_tokens": self.logic.sessionOutputTokens,
            "errors": [],
        }

    # saves the scene as .mrb without moving the user's scene: saving sets the scene's URL and root
    # folder to the bundle, so the next File > Save would go there. Returns the path, None if it failed.
    # shortcut: loaded nodes are left marked as modified, so Save offers to re-save them; harmless
    def save_snapshot(self, path):
        scene = slicer.mrmlScene
        url, root = scene.GetURL(), scene.GetRootDirectory()
        try:
            saved = slicer.util.saveScene(str(path))
        finally:
            scene.SetURL(url)
            scene.SetRootDirectory(root)
        if not saved:
            print(f"watcher: snapshot failed ({path}), this request can't be redone")
            return None
        return str(path)

    # the local model's turn ended: this turn's part of the chat, its signals, the detector's decision
    # and a ledger line (mode "live"); an escalation shows the ask row. Requests the user stopped, or sent to
    # the frontier model, are only logged
    def on_turn_finished(self):
        current = self.current
        if current is None:   # the watcher was started in the middle of a turn
            return
        try:
            chat_path = self.logic.chatLogPath
            turn_chat = None
            if chat_path and current["chat_offset"] is not None:
                turn_chat = Path(chat_path).read_text(encoding="utf-8")[current["chat_offset"]:]
                (current["folder"] / "chat.md").write_text(turn_chat, encoding="utf-8")

            record = {"outcome": "slicey_error" if current["errors"] else "finished",
                      "wall_s": round(time.perf_counter() - current["start"], 2),
                      "session_usage": {"outputTokens": self.logic.sessionOutputTokens - current["start_tokens"]}}
            signals = chat_signals(turn_chat, record) if turn_chat is not None else None
            current["signals"] = signals   # "Wrong result" decides again from these

            if self.logic._cancelRequested:
                decision, reason = "skip", "cancelled by user"
            elif current["model"] == FRONTIER_MODEL:
                decision, reason = "skip", "the frontier model answered"
            elif signals is None:
                decision, reason = "skip", "no chat log"
            else:
                decision, reason = should_escalate(signals, current["model"], current["request"],
                                                   load_ledger(), self.profiles)

            entry = append({"mode": "live",
                            "model": current["model"],
                            "task_id": None,
                            "request": current["request"],
                            "decision": decision,
                            "reason": reason,
                            "passed": None,
                            "run": str(current["folder"].relative_to(ROOT)),
                            "errors": current["errors"],
                            "signals": signals})
            current["decision"] = decision
            current["entry_id"] = entry["id"]
            self.status_label.text = f"{entry['id']}: {decision} ({reason})"
            print(f"watcher: {self.status_label.text}")
            if decision == "escalate":
                if current["snapshot"]:
                    self.ask(current, reason)
                else:   # nothing to redo from; "infra" doesn't block similar requests later
                    update(entry["id"], {"outcome": "infra"})
                    self.status_label.text += ", no snapshot so it can't be retried"
        finally:
            self.previous = current
            self.current = None
            # .get: decision is missing if the try failed early; the frontier model's own answer isn't flagged
            self.wrong_button.enabled = (bool(current.get("snapshot")) and current.get("decision") != "escalate"
                                         and current["model"] != FRONTIER_MODEL)

    # builds one frame holding the wrong result(from model) button,
    # the ask row(bar at the bottom asking whether to retry request with Opus, only seen if detector thinks there is an issue)
    # status line
    def add_ui(self):
        self.frame = qt.QFrame()
        layout = qt.QVBoxLayout(self.frame)

        self.wrong_button = qt.QPushButton("Wrong results from model")
        self.wrong_button.enabled = False
        self.wrong_button.clicked.connect(lambda: self.on_wrong_result())
        layout.addWidget(self.wrong_button)

        self.ask_row = qt.QWidget()
        row = qt.QHBoxLayout(self.ask_row)
        row.setContentsMargins(0, 0, 0, 0)
        self.ask_label = qt.QLabel()
        self.ask_label.wordWrap = True
        row.addWidget(self.ask_label, 1)

        retry = qt.QPushButton("Retry with Opus")
        retry.clicked.connect(lambda: self.on_retry())
        row.addWidget(retry)

        dismiss = qt.QPushButton("Dismiss")
        dismiss.clicked.connect(lambda: self.on_dismiss())
        row.addWidget(dismiss)
        self.ask_row.hide()
        layout.addWidget(self.ask_row)

        self.status_label = qt.QLabel()
        layout.addWidget(self.status_label)
        self.widget.layout.addWidget(self.frame)

    # takes the frame off Slicey's panel; Qt deletes the buttons with it
    def remove_ui(self):
        self.widget.layout.removeWidget(self.frame)
        self.frame.deleteLater()
        self.frame = None

    # shows the retry/dismiss row for one escalated request
    def ask(self, request, reason):
        self.pending = request
        self.ask_label.text = f"This looks like it failed ({reason}). Retry with a Frontier Model?"
        self.ask_row.show()

    # the user said yes: hands the request to the frontier model's redo.
    # pending is cleared first, so the next request's auto-dismiss can't mark this one dismissed
    def on_retry(self):
        self.ask_row.hide()
        request, self.pending = self.pending, None
        self.status_label.text = f"{request['entry_id']}: retrying with the frontier model comes in part 3"
        print(f"watcher: {self.status_label.text}")

    # the user said no, or moved on to a new request (no fix needed); nothing will redo it, so its snapshot goes
    def on_dismiss(self):
        self.ask_row.hide()
        update(self.pending["entry_id"], {"outcome": "dismissed"})
        if self.pending["snapshot"]:
            Path(self.pending["snapshot"]).unlink(missing_ok=True)
        self.status_label.text = f"{self.pending['entry_id']}: dismissed"
        self.pending = None

    # the user marked the last finished request wrong: the detector decides again without its failed()
    # check (budget, profile and similar requests still apply). The click counts as yes, so no ask row
    def on_wrong_result(self):
        prev = self.previous
        self.wrong_button.enabled = False   # one flag per request
        if prev.get("signals") is None:
            self.status_label.text = "no chat log for the last request, can't check it"
            return
        decision, reason = should_escalate(prev["signals"], prev["model"], prev["request"],
                                           load_ledger(), self.profiles, flagged=True)
        update(prev["entry_id"], {"decision": decision, "reason": reason,
                                  "user_flagged": True, "detector_decision": prev["decision"]})
        prev["decision"] = decision   # an escalated request keeps its snapshot (see on_turn_started)
        if decision == "escalate":
            self.pending = prev
            self.on_retry()
        else:
            self.status_label.text = f"{prev['entry_id']}: not retried ({reason})"


# starts the watcher once; a second call while it runs only says so
def start():
    global WATCHER
    if WATCHER is not None:
        print("watcher already running")
        return
    watcher = Watcher()
    watcher.start()
    WATCHER = watcher
    print("watcher started")


# stops the running watcher and puts Slicey back as it was
def stop():
    global WATCHER
    if WATCHER is None:
        print("watcher not running")
        return
    WATCHER.stop()
    WATCHER = None
    print("watcher stopped")
