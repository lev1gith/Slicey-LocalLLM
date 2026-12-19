# Step 4, live mode: watches a user's requests in Slicey inside a running Slicer and runs the same
# loop as benchmark mode (detector, ledger, Opus redo, skill writing, verification) around them.
# Started and stopped by hand from Slicer's Python console (import watcher; watcher.start() / watcher.stop()),
# never at Slicer startup, so it doesn't react to benchmark runs.
import slicer
import sys
import traceback
from pathlib import Path

STEP4_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(STEP4_DIR.parent))   # pipeline/: build, library, retrieve
sys.path.insert(0, str(STEP4_DIR))          # step4-autoskill/: detector, escalate, ...
from build import RESULTS_DIR
from escalate import FRONTIER_MODEL
from retrieve import skills_prompt
from library import SKILLS_PATH, load_library
from detector import load_profiles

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

    # Slicey's events, on Slicer's main thread: Slicey's own panel handler first, then the watcher's part.
    # Turns the watcher runs itself (Opus redo, verification) aren't user requests
    def on_event(self, event, payload):
        if self.prev_handler:
            self.prev_handler(event, payload)
        if self.driving:
            return
        # an exception here would surface inside Slicey's own turn handling
        try:
            if event in ("turn_started", "turn_finished"):
                print(f"watcher: {event}")   # on_turn_started / on_turn_finished come next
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
        # part 2: stop the poll timer and remove the UI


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
