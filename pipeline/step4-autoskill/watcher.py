# Step 4, live mode: watches a user's requests in Slicey inside a running Slicer and runs the same
# loop as benchmark mode (detector, ledger, Opus redo, skill writing, verification) around them.
# The Opus redo runs here; the skill writing and verification run in a job process (live_worker.py) with a
# hidden background Slicer, so this Slicer stays free.
# Started and stopped by hand from Slicer's Python console (import watcher; watcher.start() / watcher.stop()),
# never at Slicer startup, so it doesn't react to benchmark runs.
import slicer
import qt
import json
import os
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
from retrieve import skills_prompt, select_skills, bm25_scores, default_names, HYBRID_INDEX_SIZE
from library import SKILLS_PATH, load_library, render
from detector import load_profiles, should_escalate
from signals import chat_signals
from ledger import load_ledger, append, update
from scene_text import scene_text
from llm import find_claude

LIVE_DIR = RESULTS_DIR / "part4" / "live"
# the user's own custom instructions while the watcher runs, so a Slicer crash can't lose them.
# shortcut: one watcher at a time; a second one (another Slicer) would take this file for a crash
# leftover and delete it when it stops. Upgrade: store the owner's process id and refuse a second start
OWN_TEXT_FILE = LIVE_DIR / "own_instructions.txt"
# run folders with the library, for each model's pass rate (run_tasks.py's default)
PROFILE_FOLDERS = [RESULTS_DIR / "part3" / "final_skills" / "test_runs"]
# the frontier model redoes the request in the same chat, so it sees the wrong attempt; it has to be
# told the scene went back, or it may count on nodes from that attempt
REDO_PREFIX = ("The previous answer was wrong. The scene has been restored to how it was before this "
               "request. Do it again: ")
LIVE_WORKER = STEP4_DIR / "live_worker.py"
# the background runs start only after the user has been idle this long, so they rarely share LM Studio
IDLE_S = 120
# how much of the earlier chat the background runs get (about 2,300 tokens); Slicey's own cap (200k) is far
# over the local models' 32k context
EARLIER_CHAT_CHARS = 8000
# what each escalation outcome means, in the status line
OUTCOME_TEXT = {
    "accepted": "new skill {skill} added to the library",
    "not_needed": "no skill needed: the local model managed it on its own",
    "not_verified": "the new skill didn't help the local model enough, so it wasn't added",
    "frontier_failed": "no skill written: the frontier model's result didn't pass the check",
    "skill_rejected": "no usable skill could be written",
    "no_chat": "no skill written: a chat log was missing",
    "infra": "stopped by a technical problem, see live_worker.log",
    "error": "stopped by an error, see live_worker.log",
}

# how the skills reach the model (see retrieve.skills_prompt); "off" gives none. Chosen in the panel and
# remembered in Slicer's settings under these keys
SKILLS_MODES = ["off", "full", "index", "hybrid", "bm25"]
# shown when the cursor is over a mode; "matched" skills are picked by word matching (BM25) with the message
MODE_HELP = {
    "off": "Off: no skills, only your own instructions.",
    "full": "Full: every skill in the prompt, the default skills first. Simplest, but the longest prompt.",
    "index": "Index: the default skills + a list of all other skills; the model opens the ones it needs.",
    "hybrid": "Hybrid: the default skills + the skills that best match your message (up to the budget) + a short "
              "list of the next best ones the model can open. Later messages add new matches.",
    "bm25": "BM25: the default skills + the skills that best match your message, up to the budget. "
            "Later messages add new matches.",
}
# the panel takes the budget in tokens (a new key, so an older characters value isn't read as tokens);
# retrieve, the ledger and the background runs keep working in characters (tokens x CHARS_PER_TOKEN)
MODE_KEY, BUDGET_KEY = "SliceyLocalLLM/skillsMode", "SliceyLocalLLM/skillsBudgetTokens"
DEFAULT_BUDGET_TOKENS = 3500   # about 12,000 characters, for bm25 and hybrid
# bm25/hybrid in an open chat: a later message adds skills the chat doesn't have yet, if they score at least
# this share of the message's best match (weak matches would add noise at every message)
ADD_MIN_SHARE = 0.5
# the model's context in tokens, for the warning when the skills take much of it.
# shortcut: LM Studio's default for the local models here; read it from the server if users differ
CONTEXT_TOKENS = 32768
CHARS_PER_TOKEN = 3.5   # rough, for English text with code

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
        self.skills_text = None   # the user's instructions + the skills, what a new chat should start with
        self.skills_given = []    # the skills in skills_text
        self.applied_text = None  # the instructions Slicey has now; differs from skills_text until it's safe to set
        self.chat_skills = []     # the skills the current chat has had: the start ones plus later additions
        self.picked_chat = None   # log path of the chat whose chat_skills bm25 or hybrid picked
        self.chat_chars = 0       # characters of skills text the current chat has had, for the context warning
        settings = slicer.app.userSettings()
        self.mode = settings.value(MODE_KEY, "full")
        if self.mode not in SKILLS_MODES:
            self.mode = "full"
        self.budget_tokens = int(settings.value(BUDGET_KEY, DEFAULT_BUDGET_TOKENS))
        self.budget = round(self.budget_tokens * CHARS_PER_TOKEN)   # characters, what retrieve uses
        self.skills_chars = 0     # characters of the skills part of skills_text
        self.library_size = 0     # skills in the library when it was last read, for the skills line
        self.default_skills = []  # the library's default skills, also from when it was last read
        self.redoing = None       # the request the frontier model is redoing, see redo()
        self.user_model = None    # (backend, model id) to switch back to after a redo
        self.worker = None        # the job process (QProcess), started with the first job
        self.idle_timer = None    # opens the job process's gate once the user has been idle IDLE_S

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
        self.applied_text = self.own_text
        LIVE_DIR.mkdir(parents=True, exist_ok=True)
        OWN_TEXT_FILE.write_text(self.own_text, encoding="utf-8")

        self.skills_text, self.skills_given, self.skills_chars = self.library_text()
        self.profiles = load_profiles(PROFILE_FOLDERS)

        self.prev_handler = self.logic.onEvent
        self.logic.onEvent = self.on_event
        self.add_ui()
        if not self.apply_instructions():
            self.skills_label.text = f"Skills ({self.mode}): loads at your next new chat. {MODE_HELP[self.mode]}"

        self.idle_timer = qt.QTimer()
        self.idle_timer.setSingleShot(True)
        self.idle_timer.setInterval(IDLE_S * 1000)
        self.idle_timer.timeout.connect(lambda: self.send_worker({"cmd": "go"}))
        self.resume_jobs()

    # the user's own instructions with the skills for the current mode after them; bm25 and hybrid pick by
    # the request, and without one (at start, after a mode change) only the default skills go in. With keep
    # (names of skills) they put in exactly those and the defaults.
    # Returns (text, names of the skills put in whole, characters of the skills part)
    def library_text(self, request="", keep=()):
        skills, given = "", []
        if self.mode != "off":
            budget = None
            if self.mode in ("bm25", "hybrid"):
                budget = self.budget if request and not keep else 0
            library = load_library(SKILLS_PATH)
            self.library_size = len(library)
            self.default_skills = default_names(library)
            skills, given = skills_prompt(library, self.mode, request, budget, str(SKILLS_PATH), keep)
        text = "\n\n".join(part for part in (self.own_text, skills) if part)
        return text, given, len(skills)

    # gives Slicey skills_text when that is safe, True if it's in place. In an open chat, Slicey pastes the
    # whole changed context (the library, ~50k characters) in front of the next message; without an agent
    # session (a new chat, or the claude-api backend, which rebuilds its prompt every turn) it reads it
    # into the system prompt instead. Called again at every request, so it lands at the next new chat;
    # the chat then starts over with skills_given. new_session: this message starts a new session even if
    # one is still open (see starts_new_session)
    def apply_instructions(self, new_session=False):
        from SliceyLib import Settings
        if self.logic._agentSession is not None and not new_session:
            return self.applied_text == self.skills_text
        if self.applied_text != self.skills_text:
            Settings.setCustomSystemPromptText(self.skills_text)
            self.applied_text = self.skills_text
        self.share_skills_folder(self.mode in ("index", "hybrid"))
        self.chat_skills, self.chat_chars = list(self.skills_given), self.skills_chars
        self.show_skills()
        return True

    # true if Slicey starts a new agent session for the message being sent: none is open, or a setting changed
    # since the open one started. After a redo that one is still the frontier model's.
    # shortcut: compares only the settings both Slicey versions have; the newer one also starts a session
    # when its own skills (Settings, Skills) change, add that if those are used next to the watcher
    def starts_new_session(self):
        from SliceyLib import Settings
        if self.logic._agentSession is None:
            return True
        backend = Settings.getBackend()
        now = (backend, Settings.getBackendModel(backend), Settings.getEffort(), Settings.getPastChatsAccess())
        return tuple(self.logic._agentConfig[:4]) != now

    # index and hybrid let the model open skill files, so the skills folder is in Slicey's shared folders,
    # read-only; other modes take it out. Only called without an open chat: a changed folder list in an
    # open chat would also make Slicey paste the whole context into the next message
    def share_skills_folder(self, share):
        from SliceyLib import Settings
        folders = [f for f in Settings.getSharedFolders() if f.get("path") != str(SKILLS_PATH)]
        if share:
            folders.append({"path": str(SKILLS_PATH), "writable": False})
        if folders != Settings.getSharedFolders():
            Settings.setSharedFolders(folders)

    # bm25/hybrid in the middle of a chat: the skills this message matches that the chat doesn't have yet
    def new_matches(self, request):
        skills = load_library(SKILLS_PATH)
        self.library_size = len(skills)
        self.default_skills = default_names(skills)
        scores = bm25_scores(skills, request)
        best = max(scores.values(), default=0)
        if best <= 0:
            return {}
        # this message's own picks without the defaults (the chat has them), so the budget is for matching skills
        # only and the same message always gives the same picks; the chat's earlier skills are left out after
        pool = {name: s for name, s in skills.items() if name not in self.default_skills}
        return {name: skills[name] for name in select_skills(pool, request, self.budget)
                if name not in self.chat_skills and scores.get(name, 0) >= ADD_MIN_SHARE * best}

    # bm25/hybrid in an open session: new matches go into the instructions alone, so Slicey pastes only them in
    # front of the message (the earlier skills stay in the chat). Nothing new, nothing changes and nothing is pasted
    def add_skills(self, request):
        from SliceyLib import Settings
        new = self.new_matches(request)
        if not new:
            return
        added = render(new)
        text = "\n\n".join(part for part in (self.own_text, added) if part)
        Settings.setCustomSystemPromptText(text)
        self.applied_text = text
        self.chat_skills += list(new)
        self.chat_chars += len(added)
        self.show_skills(f"Added for this message: {', '.join(new)}")

    # the skills lines: what the chat has (default skills, matched skills, the list to open), the matched
    # names, an optional note, and a warning when the skills take much of the context
    def show_skills(self, note=None):
        if self.mode == "off":
            self.skills_label.text = "Skills (off): none, only your own instructions."
            return
        matched = [name for name in self.chat_skills if name not in self.default_skills]
        n_default = len(self.chat_skills) - len(matched)
        if self.mode == "full":
            what = f"all {len(self.chat_skills)} skills, the {n_default} default skills first"
        else:
            parts = [f"{n_default} default skills"]
            if self.mode in ("bm25", "hybrid"):
                parts.append(f"{len(matched)} matched skills")
            if self.mode in ("index", "hybrid"):
                # the list is made with the chat's first message; skills added later don't change it
                listed = self.library_size - len(self.skills_given)
                if self.mode == "hybrid":
                    listed = min(listed, HYBRID_INDEX_SIZE)
                parts.append(f"a list of {listed} others to open")
            what = " + ".join(parts)
        tokens = self.chat_chars / CHARS_PER_TOKEN
        lines = [f"Skills ({self.mode}): {what} (~{tokens / 1000:.1f}k tokens)"]
        if matched and self.mode != "full":
            lines.append("Matched: " + ", ".join(matched))
        if note:
            lines.append(note)
        share = tokens / CONTEXT_TOKENS
        context = f"{CONTEXT_TOKENS // 1024}k"
        if share >= 1:
            lines.append(f"Warning: the skills alone are larger than the model's {context} context.")
        elif share >= 0.5:
            lines.append(f"Warning: the skills take ~{share:.0%} of the model's {context} context, "
                         "so a long chat may overflow it.")
        self.skills_label.text = "\n".join(lines)

    # a new mode or budget from the panel: remembered, and used from the next new chat (now if none is open)
    def on_skills_setting(self, mode=None, budget=None):
        settings = slicer.app.userSettings()
        if mode is not None:
            self.mode = mode
            settings.setValue(MODE_KEY, mode)
            self.mode_combo.toolTip = MODE_HELP[mode]
        if budget is not None:   # tokens from the panel
            self.budget_tokens = budget
            self.budget = round(budget * CHARS_PER_TOKEN)
            settings.setValue(BUDGET_KEY, budget)
        self.budget_spin.enabled = self.mode in ("bm25", "hybrid")
        self.skills_text, self.skills_given, self.skills_chars = self.library_text()
        if not self.apply_instructions():
            self.skills_label.text = f"Skills ({self.mode}): loads at your next new chat. {MODE_HELP[self.mode]}"

    # Slicey's events, on Slicer's main thread: Slicey's own panel handler first, then the watcher's part.
    # Turns the watcher runs itself (Opus redo, verification) aren't user requests
    def on_event(self, event, payload):
        if self.prev_handler:
            self.prev_handler(event, payload)
        # an exception here would surface inside Slicey's own turn handling
        try:
            if self.driving:
                if self.redoing is not None:
                    if event == "turn_finished":
                        self.on_redo_finished()
                    elif event == "error":
                        self.redoing["errors"].append(str(payload))
            elif event == "turn_started":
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
        if self.idle_timer is not None:
            self.idle_timer.stop()
        self.stop_worker()
        if self.driving and self.logic._busy:
            self.logic.cancel()
        # stopped during a redo (or cancel() didn't finish the turn yet): back to the user's model and library
        if self.redoing is not None:
            update(self.redoing["entry_id"], {"outcome": "cancelled"})
            self.set_model(*self.user_model, self.skills_text, self.mode in ("index", "hybrid"))
            self.redoing = None
            self.driving = False

        if self.logic is not None:
            if self.logic.onEvent == self.on_event:
                self.logic.onEvent = self.prev_handler
            else:
                print("watcher: Slicey's event handler was replaced since start(), left as it is")

        # restore first: if it fails, the file still holds the user's text for the next start()
        if self.own_text is not None:
            Settings.setCustomSystemPromptText(self.own_text)
            self.share_skills_folder(False)
            OWN_TEXT_FILE.unlink(missing_ok=True)

        if self.frame is not None:
            self.remove_ui()

    # a new request from the user: runs inside sendUserMessage, after the message is in the chat and
    # before any tool runs, so the snapshot is the scene before the request
    def on_turn_started(self):
        # the user is busy: background runs wait (one already started finishes first)
        self.idle_timer.stop()
        self.send_worker({"cmd": "pause"})
        request = self.logic.messages[-1]["content"]
        # runs before Slicey opens the agent session, so a new chat gets the skills for its first message. A new
        # session in the middle of a chat (after a redo or a model change) knows none of the chat's skills, so it
        # gets them again with this message's new ones. In an open session, bm25/hybrid may add skills
        picks = self.mode in ("bm25", "hybrid")
        if self.starts_new_session():
            chat = self.logic.chatLogPath
            keep = [*self.chat_skills, *self.new_matches(request)] if picks and chat and chat == self.picked_chat else []
            self.skills_text, self.skills_given, self.skills_chars = self.library_text(request, keep)
            self.apply_instructions(new_session=True)
            self.picked_chat = chat if picks else None
        elif picks:
            self.add_skills(request)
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
        earlier = earlier_chat(self.logic)
        if earlier:
            (folder / "earlier_chat.md").write_text(earlier, encoding="utf-8")
        chat_path = self.logic.chatLogPath
        self.current = {
            "request": request,
            "earlier_chat": folder / "earlier_chat.md" if earlier else None,
            "model": self.widget.ui.modelComboBox.currentText,
            "skills_mode": self.mode,
            "skills_budget": self.budget if self.mode in ("bm25", "hybrid") else None,
            "skills_given": list(self.chat_skills),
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
            current["wall_s"] = record["wall_s"]   # sets the background runs' time limit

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
                            "skills_mode": current["skills_mode"],
                            "skills_budget": current["skills_budget"],
                            "skills_given": current["skills_given"],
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
            self.idle_timer.start()

    # builds one frame holding the wrong result(from model) button,
    # the ask row(bar at the bottom asking whether to retry request with Opus, only seen if detector thinks there is an issue)
    # status line
    def add_ui(self):
        self.frame = qt.QFrame()
        layout = qt.QVBoxLayout(self.frame)

        # skills mode and budget; signals are connected after the values are set, so setting them isn't a change
        skills_row = qt.QWidget()
        row = qt.QHBoxLayout(skills_row)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(qt.QLabel("Skills:"))
        self.mode_combo = qt.QComboBox()
        self.mode_combo.addItems(SKILLS_MODES)
        for i, mode in enumerate(SKILLS_MODES):   # the open list: each mode explains itself
            self.mode_combo.setItemData(i, MODE_HELP[mode], qt.Qt.ToolTipRole)
        self.mode_combo.setCurrentIndex(SKILLS_MODES.index(self.mode))
        self.mode_combo.toolTip = MODE_HELP[self.mode]
        self.mode_combo.currentTextChanged.connect(lambda mode: self.on_skills_setting(mode=mode))
        row.addWidget(self.mode_combo)
        row.addWidget(qt.QLabel("Budget:"))
        self.budget_spin = qt.QSpinBox()
        self.budget_spin.setRange(300, 60000)
        self.budget_spin.setSingleStep(250)
        self.budget_spin.setSuffix(" tokens")
        self.budget_spin.value = self.budget_tokens
        self.budget_spin.enabled = self.mode in ("bm25", "hybrid")
        self.budget_spin.toolTip = (f"Tokens of skills bm25 and hybrid may put in, the default skills (about 1,100 "
                                    f"tokens) included. An estimate: characters / {CHARS_PER_TOKEN}")
        self.budget_spin.valueChanged.connect(lambda value: self.on_skills_setting(budget=value))
        row.addWidget(self.budget_spin, 1)
        layout.addWidget(skills_row)

        self.skills_label = qt.QLabel()
        self.skills_label.wordWrap = True
        self.skills_label.setSizePolicy(qt.QSizePolicy.Ignored, qt.QSizePolicy.Preferred)
        layout.addWidget(self.skills_label)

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
        self.status_label.wordWrap = True
        # a long status (a path without spaces) would otherwise widen the whole Slicey panel over the views
        self.status_label.setSizePolicy(qt.QSizePolicy.Ignored, qt.QSizePolicy.Preferred)
        layout.addWidget(self.status_label)
        self.widget.layout.addWidget(self.frame)

    # takes the frame off Slicey's panel; Qt deletes the buttons with it
    def remove_ui(self):
        try:
            self.widget.layout.removeWidget(self.frame)
            self.frame.deleteLater()
        except ValueError:
            pass   # Slicer is quitting: Qt already deleted the panel, and the frame with it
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
        self.redo(request)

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

    # switches Slicey's model without the backend dropdown, whose handler would start a new chat.
    # Instructions and backend change together: Slicey then starts a new agent session with the new
    # system prompt and passes it the earlier chat. Changing only the instructions would paste the
    # whole context (the library) into the next message instead. share_skills: the skills folder for index/hybrid
    def set_model(self, backend, model_id, instructions, share_skills):
        from SliceyLib import Settings
        Settings.setCustomSystemPromptText(instructions)
        self.applied_text = instructions
        self.share_skills_folder(share_skills)
        Settings.setBackend(backend)
        Settings.setBackendModel(backend, model_id)

        combo = self.widget.ui.backendComboBox
        was_blocked = combo.blockSignals(True)
        combo.currentIndex = combo.findData(backend)
        combo.blockSignals(was_blocked)
        self.widget._populateModels()   # refills the model list, its signals blocked

    # loads the .mrb into an empty scene without moving the user's scene to it (see save_snapshot);
    # raises if loading fails, with the scene already cleared
    def restore_scene(self, path):
        scene = slicer.mrmlScene
        url, root = scene.GetURL(), scene.GetRootDirectory()
        try:
            scene.Clear(0)
            slicer.util.loadScene(str(path))
        finally:
            scene.SetURL(url)
            scene.SetRootDirectory(root)

    # the frontier model redoes an escalated request in the user's Slicer and chat: the scene goes back
    # to the snapshot, Slicey switches to the frontier model with only the user's own instructions (no
    # library, as in benchmark mode, so the skill is written from a clean solution) and the request is
    # sent again with REDO_PREFIX. on_redo_finished takes over when its turn ends
    def redo(self, request):
        from SliceyLib import Settings
        entry_id = request["entry_id"]
        frontier = frontier_model()
        if frontier is None:
            update(entry_id, {"outcome": "infra", "error": f"{FRONTIER_MODEL} isn't listed by any backend"})
            self.status_label.text = f"{entry_id}: {FRONTIER_MODEL} isn't in Slicey's model lists, can't retry"
            return

        esc_dir = LIVE_DIR / entry_id
        esc_dir.mkdir(parents=True, exist_ok=True)
        # Clear() comes next, so the scene as it is now (the wrong result plus anything done since) is kept first
        local_result = self.save_snapshot(esc_dir / "local_result.mrb")
        if local_result is None:
            update(entry_id, {"outcome": "infra", "error": "couldn't save the scene before the redo"})
            self.status_label.text = f"{entry_id}: couldn't save your scene first, so it wasn't touched"
            return

        backend = Settings.getBackend()
        self.user_model = (backend, Settings.getBackendModel(backend))
        try:
            self.restore_scene(request["snapshot"])
            # a claude-api turn doesn't use the agent session, so without this the local model's old
            # session would come back afterwards without the frontier model's turn in it
            self.logic.closeAgentSession()
            self.set_model(*frontier, self.own_text, False)
            if not self.widget._isConnected():
                raise RuntimeError(f"{FRONTIER_MODEL}'s backend isn't connected: connect it once in the Slicey panel")

            chat_path = self.logic.chatLogPath
            self.redoing = {**request, "dir": esc_dir, "errors": [],
                            "chat_offset": len(Path(chat_path).read_text(encoding="utf-8")) if chat_path else 0}
            self.driving = True
            # marked before the call, as in benchmark mode: a redo that crashes still counts against the budget
            update(entry_id, {"frontier_called": True})
            # through the panel's Send, so the message shows in the chat like the user's own
            self.widget.ui.inputEdit.plainText = REDO_PREFIX + request["request"]
            self.widget.onSendClicked()
            if not self.logic.isBusy():
                raise RuntimeError("Slicey didn't start the frontier model's turn")
            self.status_label.text = f"{entry_id}: {FRONTIER_MODEL} is redoing the request..."
        except Exception as e:
            traceback.print_exc()
            self.redoing = None
            self.driving = False
            self.set_model(*self.user_model, self.skills_text, self.mode in ("index", "hybrid"))
            update(entry_id, {"outcome": "frontier_error", "error": str(e)})
            self.status_label.text = (f"{entry_id}: the retry failed ({e}); your scene from before the retry "
                                      f"is in {local_result}")

    # the frontier model's turn ended: saves its chat and, if it finished, its scene text and a job for
    # the background worker (judge, skill, verification); then back to the user's model and library.
    # A stopped or failed redo gets no job: the frontier model wasn't shown to be wrong
    def on_redo_finished(self):
        redo, self.redoing = self.redoing, None
        entry_id = redo["entry_id"]
        try:
            frontier_dir = redo["dir"] / "frontier"
            frontier_dir.mkdir(exist_ok=True)
            chat_path = self.logic.chatLogPath
            chat = Path(chat_path).read_text(encoding="utf-8")[redo["chat_offset"]:] if chat_path else ""
            (frontier_dir / "chat.md").write_text(chat, encoding="utf-8")

            if self.logic._cancelRequested or redo["errors"]:
                outcome = "cancelled" if self.logic._cancelRequested else "frontier_error"
                update(entry_id, {"outcome": outcome, "frontier_errors": redo["errors"]})
                self.status_label.text = f"{entry_id}: the retry was {'stopped' if outcome == 'cancelled' else 'cut short by an error'}"
                return

            # the judge sees the files in Slicey's first writable shared folder (the bench's outputs/ here).
            # shortcut: files saved anywhere else aren't listed; pass the folders the request names if users do that
            from SliceyLib import Settings
            outputs = next((f["path"] for f in Settings.getSharedFolders() if f.get("writable")), None)
            (frontier_dir / "scene.txt").write_text(scene_text(outputs, redo["request"]), encoding="utf-8")
            job = {"id": entry_id,
                   "model": redo["model"],
                   "request": redo["request"],
                   "earlier_chat": str(redo["earlier_chat"].relative_to(ROOT)) if redo.get("earlier_chat") else None,
                   "local_wall_s": redo.get("wall_s"),
                   "snapshot": str(Path(redo["snapshot"]).relative_to(ROOT)),
                   "local_chat": str((redo["folder"] / "chat.md").relative_to(ROOT)),
                   "frontier_chat": str((frontier_dir / "chat.md").relative_to(ROOT)),
                   "frontier_scene": str((frontier_dir / "scene.txt").relative_to(ROOT)),
                   "skills_mode": redo["skills_mode"],
                   "skills_budget": redo["skills_budget"]}
            (redo["dir"] / "job.json").write_text(json.dumps(job, indent=2, ensure_ascii=False), encoding="utf-8")
            update(entry_id, {"frontier_run": str(frontier_dir.relative_to(ROOT))})
            self.status_label.text = (f"{entry_id}: {FRONTIER_MODEL} is done. The skill check starts once you "
                                      f"haven't sent a Slicey prompt for {IDLE_S // 60} minutes")
            self.queue_job(redo["dir"] / "job.json")
        finally:
            self.set_model(*self.user_model, self.skills_text, self.mode in ("index", "hybrid"))
            self.driving = False
            self.idle_timer.start()
        print(f"watcher: {self.status_label.text}")

    # queues the jobs the job process didn't finish (no outcome in the ledger yet): interrupted by closing
    # Slicer or stopping the watcher, or waiting since then. They start over; the frontier model isn't called again
    def resume_jobs(self):
        entries = {entry.get("id"): entry for entry in load_ledger()}
        for job_file in sorted(LIVE_DIR.glob("esc-*/job.json")):
            entry = entries.get(job_file.parent.name)
            if entry is not None and "outcome" not in entry:
                self.queue_job(job_file)

    # hands one job to the job process, starting it first if needed
    def queue_job(self, job_file):
        if self.worker is None and not self.start_worker():
            return
        self.send_worker({"cmd": "job", "path": str(job_file)})

    # starts the job process with Slicer's own Python (it has requests and the Claude Agent SDK) and the
    # values it needs from this Slicer. False if it can't: the job then stays queued until the next start()
    def start_worker(self):
        from SliceyLib import Settings
        if find_claude() is None:
            self.status_label.text = "Claude Code wasn't found, so skills can't be written; install it and restart the watcher"
            return False
        # the launcher starts the background Slicer; Slicer's own answer is empty in some builds (5.13 on macOS),
        # so it's derived from Slicer's folder then: Contents/MacOS/Slicer on macOS, next to it elsewhere
        launcher = slicer.app.launcherExecutableFilePath
        if not launcher:
            home = Path(slicer.app.slicerHome)
            launcher = str(home / "MacOS" / "Slicer" if sys.platform == "darwin"
                           else home / ("Slicer.exe" if os.name == "nt" else "Slicer"))
        if not Path(launcher).is_file():
            self.status_label.text = f"the Slicer launcher wasn't found ({launcher}), so the background runs can't start"
            return False
        config = {"launcher": launcher,
                  "slicey_dir": os.path.dirname(slicer.modules.slicey.path),
                  "server_url": Settings.getLlmServerUrl(),
                  "models": Settings.getBackendModels("server"),
                  "effort": Settings.getEffort()}
        env = qt.QProcessEnvironment.systemEnvironment()
        env.insert("LIVE_CONFIG", json.dumps(config))
        worker = qt.QProcess()
        worker.setProcessEnvironment(env)
        worker.setWorkingDirectory(str(ROOT))
        worker.setStandardErrorFile(str(LIVE_DIR / "live_worker.log"), qt.QIODevice.Append)   # its log
        worker.readyReadStandardOutput.connect(self.on_worker_output)
        worker.finished.connect(lambda *args: self.on_worker_finished(worker))
        python = Path(slicer.app.slicerHome) / "bin" / ("PythonSlicer.exe" if os.name == "nt" else "PythonSlicer")
        worker.start(str(python), [str(LIVE_WORKER)])
        if not worker.waitForStarted(10000):
            self.status_label.text = f"the job process didn't start ({worker.errorString()})"
            return False
        self.worker = worker
        if self.current is None and not self.driving:   # nobody is in a turn: count the idle time from now
            self.idle_timer.start()
        return True

    # one command to the job process as a JSON line; nothing if it isn't running
    def send_worker(self, command):
        if self.worker is not None:
            self.worker.write(qt.QByteArray((json.dumps(command) + "\n").encode("utf-8")))

    # the job process's messages: progress and results go to the status line; an accepted skill changes
    # the library, which reaches Slicey at the user's next new chat (see apply_instructions)
    def on_worker_output(self):
        while self.worker is not None and self.worker.canReadLine():
            line = self.worker.readLine().data().decode("utf-8").strip()
            try:
                message = json.loads(line)
            except ValueError:
                continue   # its stdout only carries JSON; anything else isn't a message
            if "progress" in message:
                self.status_label.text = message["progress"]
            elif "done" in message:
                text = OUTCOME_TEXT.get(message["outcome"], message["outcome"]).format(skill=message.get("skill"))
                self.status_label.text = f"{message['done']}: {text}"
                if message["outcome"] == "accepted":
                    self.skills_text, self.skills_given, self.skills_chars = self.library_text()
                    if not self.apply_instructions():
                        self.status_label.text += "; the new skill is used from your next new chat"
            elif "error" in message:
                self.status_label.text = f"error: {message['error']}"
            print(f"watcher: {self.status_label.text}")

    # the job process ended without stop(): its jobs keep no outcome, so they're queued again with the next
    # job or the next start()
    def on_worker_finished(self, worker):
        if worker is self.worker:
            self.worker = None
            self.status_label.text = f"the job process stopped; its log is {LIVE_DIR / 'live_worker.log'}"

    # asks the job process to stop: it quits at once, and the background Slicer follows within 2 s
    def stop_worker(self):
        worker, self.worker = self.worker, None
        if worker is None:
            return
        worker.write(qt.QByteArray(b'{"cmd": "stop"}\n'))
        worker.closeWriteChannel()
        worker.waitForFinished(3000)


# starts the watcher once; a second call while it runs only says so
def start():
    global WATCHER
    if WATCHER is not None:
        print("watcher already running")
        return
    watcher = Watcher()
    watcher.start()
    WATCHER = watcher
    slicer.app.aboutToQuit.connect(stop)   # closing Slicer cleans up like live.py stop
    print("watcher started")


# stops the running watcher and puts Slicey back as it was
def stop():
    global WATCHER
    if WATCHER is None:
        print("watcher not running")
        return
    WATCHER.stop()
    WATCHER = None
    try:
        slicer.app.aboutToQuit.disconnect(stop)
    except Exception:
        pass  # wasn't connected
    print("watcher stopped")


# finds the frontier model's backend and model id by its label, the same way the benchmark worker
# matches the dropdown text; None if no backend lists it
def frontier_model():
    from SliceyLib import Settings
    for backend, _ in Settings.BACKENDS:
        for m in Settings.getBackendModels(backend):
            if m["label"] == FRONTIER_MODEL:
                return backend, m["id"]
    return None


# the chat before the latest message as Slicey renders it for a new session, without tool results
# (scene dumps, long outputs) and only its last EARLIER_CHAT_CHARS, so it fits a small model's context
# next to the skills; "" for a chat's first message
def earlier_chat(logic):
    from Slicey import _renderMarkdownTranscript
    # a user message with list content holds only tool results
    messages = [m for m in logic.messages[:-1] if not (m["role"] == "user" and isinstance(m["content"], list))]
    text = (logic.preamble + _renderMarkdownTranscript(messages)).strip()
    if len(text) > EARLIER_CHAT_CHARS:
        text = "[... the start of the conversation is left out ...]\n" + text[-EARLIER_CHAT_CHARS:]
    return text
