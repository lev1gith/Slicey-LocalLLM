# Step 4: Unknown tasks

When a local model fails at something no skill covers, the frontier model (Opus) solves it once and writes a new skill. **The skill is only kept if the local model then passes with it.**

It works in two modes: **benchmark mode** runs new tasks from `tasks/`, and **live mode** watches your own requests in Slicey. Neither needs a hand-written check, because a second Claude call, the judge, grades the results.

## Files

| File | Used in | What it does |
|---|---|---|
| `run_tasks.py` | benchmark mode | Runs new tasks and starts an escalation when one fails |
| `live.py` | live mode | Starts and stops live mode from the terminal |
| `watcher.py` | live mode | Runs in your Slicer: skills, snapshots, buttons, the Opus redo |
| `live_worker.py` | live mode | The job process: tests and writes skills in the background |
| `background_slicer.py` | live mode | Startup script of the hidden second Slicer for those tests |
| `slicey_user.py` | live mode | Lets the `slicer-researcher` agent use Slicey like a person |
| `signals.py` | both | Turns a chat log into numbers: tool calls, errors, timeout |
| `detector.py` | both | Decides whether an attempt failed and whether to escalate it |
| `ledger.py` | both | Records every decision and its outcome |
| `escalate.py` | both | The escalation: Opus's solution, new skill, tests with the local model |
| `scene_text.py` | both | Describes the open scene as text for the judge |
| `judge.py` | both | Asks Claude whether the scene fulfils the request |
| `calibrate.py` | tuning | Compares the signals of passed and failed attempts |
| `tune_judge.py` | tuning | Compares the judge with the checks on saved scenes |

More on the complicated ones under [File details](#file-details).

## How it works

An **escalation** is everything that happens after a failure is judged worth a frontier call. This is the order in benchmark mode:

```mermaid
flowchart TD
    R["Request: the local model tries it<br/>with the skills library"] --> D{"Detector:<br/>did it fail?"}
    D -->|"no"| OK["ok"]
    D -->|"yes"| W{"Worth<br/>escalating?"}
    W -->|"no"| SK["skip"]
    W -->|"yes"| B["3 before runs<br/>with the library"]
    B -->|"2 or more pass"| NN["not_needed"]
    B -->|"fewer pass"| O["Opus solves it<br/>without skills"]
    O -->|"judge: fail"| FF["frontier_failed"]
    O -->|"judge: pass"| S["Write one skill:<br/>draft, rewrite, lint"]
    S -->|"no usable skill"| SR["skill_rejected"]
    S -->|"passes lint"| A["3 after runs<br/>with the new skill"]
    A -->|"2 or more pass"| AC["accepted:<br/>saved in skills/library"]
    A -->|"1st try failed:<br/>revise once"| S
    A -->|"2nd try failed"| NV["not_verified"]
```

1. **Detect.** The detector only reads numbers from the chat log and calls no model. An attempt failed if it timed out, its last Python call failed, it had 3 or more errors, or it never ran Python in Slicer.
2. **Worth escalating?** A failure is skipped if:
   - the model is too weak: below a 20% pass rate with the library in its benchmark runs, a skill can't help it. A model without such runs counts as strong enough;
   - a similar request was escalated before (60% of their words are the same);
   - the model's last 3 tested escalations all ended as `not_verified`;
   - the day's 50 frontier calls are used up. This isn't the *skills budget*, which limits how much skill text goes into the prompt.
3. **Before runs.** They show whether the failure was just chance.
4. **Opus** works without the library, so the skill is written from a clean solution.
5. **Write a skill.** Claude gets the request, a failed local chat, Opus's chat and the library, and adds or updates exactly one skill. Of a long library it sees only the best matches in whole (up to 60,000 characters) and the names and descriptions of the rest, which it can't update. It goes through the generalization rewrite and the lint of [Step 1](../README.md#step-1-initial-library-build). A draft that fails lint is rewritten once.
6. **After runs.** Opus passing isn't enough: a small model has to be able to use the skill. They use a copy of the library, so `skills/library/` only changes when the skill is accepted. If they fail, Claude revises the skill once, with the judge's reasons and a failed chat.

**The judge** grades Opus's run and every before and after run. It's a separate Claude call (Sonnet, no tools) that gets the request and a text description of the final scene. It never sees the chat of the attempt, so it judges what the model did, not what it said.

Technical problems get their own outcomes: `infra` (too many attempts without a verdict to decide, e.g. a crash or a judge that can't tell), `error` (the benchmark run failed) and `no_chat` (a chat log is missing).

**Known gaps**
- **Quick wrong answers** without errors or a timeout look fine to the detector. This happened on tasks 53, 59 and 64 and in live use, where the "Wrong results from model" button catches it.
- **A question that needs no Python** ("what is a labelmap?") looks like a failure in live mode. Press "Dismiss".
- **One escalation blocks similar requests**, even if it ended as `dismissed`, `cancelled` or `error`; only `infra` doesn't. The button can't override this.
- **The regression check is manual.** The plan is to validate the library after every few accepted skills, with the [Step 2](../README.md#step-2-refinement) gate. No script does this yet.

The cost metric is **frontier calls per request**: as the library grows, it should fall toward zero. How the judge and detector were tested, and the first results, are in [`docs/history.md`](../../docs/history.md#step-4).

## Live mode

The same loop around a real user. Because you're waiting, **Opus comes first** and the tests run later in the background:

```mermaid
sequenceDiagram
    participant U as User
    participant W as Watcher in your Slicer
    participant L as Local model
    participant O as Opus
    participant J as Job process
    participant H as Hidden Slicer
    participant S as Library
    U->>W: Send a request in Slicey
    W->>W: Save the scene as a snapshot
    W->>L: Request with skills
    L-->>U: Answer
    U->>W: Wrong results, or Retry with Opus
    W->>W: Keep this scene, restore the snapshot
    W->>O: Same request, same chat, no skills
    O-->>U: New answer
    W->>J: Job with both chats and the snapshot
    J->>J: Judge Opus's result
    W->>J: Go, after 2 minutes without a prompt
    J->>H: 3 before runs from the snapshot
    H-->>J: Scenes as text, for the judge
    J->>J: Write a skill, lint
    J->>H: 3 after runs with the skill
    H-->>J: Scenes as text, for the judge
    J->>S: Save the accepted skill
    J-->>W: Outcome for the status line
    S-->>W: Skill used from the next new chat
```

What differs from benchmark mode:
- **The decision is yours.** When the detector sees a failure, the panel asks "Retry with a Frontier Model?" with the buttons **Retry with Opus** and **Dismiss**. Sending another message counts as Dismiss. **Wrong results from model** skips the "did it fail?" question and the asking, but the other checks still apply; if one says no, the status line gives the reason.
- **Opus is always called**, even if the before runs then show that no skill was needed.
- **Your model and the chat's skills come back** with your next message after the redo. Your scene from before it is kept as `local_result.mrb`.
- **Waiting.** Each batch of local runs waits until Slicey has been idle for 2 minutes, so it rarely shares LM Studio with you. A batch that has started finishes first. The Claude steps don't wait.
- **Time limit.** A background run gets twice the time your own request took, between 150 and 600 seconds.
- **Requests in the middle of a chat** ("now the left one") get the earlier chat in front for the background runs, the judge and the skill writer: Slicey's own format, without tool results, last 8,000 characters. Skills are still picked by the request alone.
- **Extra outcomes:** `dismissed`, `cancelled` (the redo was stopped) and `frontier_error` (the redo failed).

### How skills reach the model

The watcher puts the skills after your own custom instructions in Slicey, and `stop` puts your instructions back. You choose the mode and the budget in the Slicey panel; both are remembered in Slicer's settings. The modes are explained under [Skills modes](../README.md#skills-modes); live mode adds `off` (no skills). The panel starts with `full`, so **choose `hybrid` the first time**.

- **When:** at the first message of a chat. `bm25` and `hybrid` can also add skills at later messages.
- **Default skills:** general skills that every task needs but word matching almost never picks, marked with `always: true` in their header. In the current library that's `core_rules`. They come first in every mode except `off`.
- **Budget:** 3,500 tokens to start with, for `bm25` and `hybrid` only. At the first message it includes the default skills (`core_rules`: about 1,800 tokens). Tokens are estimated as characters / 3.5.
- **Later messages:** a skill is added mid-chat if the chat doesn't have it yet and it scores at least half as high as the message's best match (`ADD_MIN_SHARE`). Each message can add up to a full budget.
- **Changing the mode or budget** reloads the skills at your **next new chat**, or at once if none is open. In an open chat, Slicey would paste the whole changed text into the next message. Only the mid-chat matching follows the new setting right away.
- **The checks use your mode and budget**; with `off` they use `hybrid` with 12,000 characters, because a check without skills can't show whether a skill helps.

### Limits

- **Don't keep files in `checks/test_files/outputs`.** The background runs use the same folder as your own work and empty it before every run.
- **The judge only sees files in that folder** (for Opus's redo: in Slicey's first writable shared folder). A request that saves elsewhere can't be judged well.
- **The context is small: 32,768 tokens** with the recommended LM Studio setting. **Don't use `full` with the current library:** at about 105,000 tokens it doesn't fit. In the other modes a long chat can still fill the context. The panel warns from 50%, but counts only the skills, not the chat. Your custom instructions come on top, and are sent again each time skills are added mid-chat. **Start a new chat per topic and keep your custom instructions short.**
- **One watcher at a time.** A second one, in another Slicer, would mistake the first one's backup of your instructions (`own_instructions.txt`) for a crash leftover.

## Running it

**Never start step 3 or 4 while a benchmark runs:** they share Slicer, LM Studio and `outputs/`, and an escalation changes `skills/library/`.

**1. Check the detector on finished runs** (reads files only). It prints how many failures it catches (recall) and how many of its alarms are real (precision):

```bash
uv run python pipeline/step4-autoskill/detector.py results/part2
uv run python pipeline/step4-autoskill/calibrate.py --runs results/part2 --uncovered 16,26,35 --out results/part4/calibration
```

On all Step 2 runs (1,603 attempts) it catches 90% of failures with 98% precision. `calibrate.py` prints the signals' medians for passed attempts, failures on tasks no skill covers (`--uncovered`) and other failures; the thresholds were chosen from these. To tune the detector, change the constants at the top of `detector.py` and run both again.

**2. Check the judge on saved scenes.** Each set makes 40 Claude calls, about 5 minutes. The first run of a set also rebuilds its scene texts in a separate headless Slicer, whose path is the `SLICER` constant in the script:

```bash
uv run python pipeline/step4-autoskill/tune_judge.py tune    # odd task ids: rerun after each edit of judge.md
uv run python pipeline/step4-autoskill/tune_judge.py final   # even task ids: run once, at the end
```

It prints every disagreement with the judge's reason, then the counts. False passes matter most.

**3. Benchmark mode.** The tasks only need a prompt in `tasks/task_prompts.md`. Slicer and LM Studio must be ready as for a [benchmark](../../README.MD#setup), and Claude Code logged in:

```bash
uv run python pipeline/step4-autoskill/run_tasks.py --model qwen3-5-4b --tasks 51 52 53
```

- An escalation takes about 10–30 minutes. The last line sums up, e.g. `3 tasks: 1 ok, 0 skip, 2 escalated (frontier calls 2, accepted 1), 0 skipped as infra`.
- The local model gets the skills in `hybrid` mode with a budget of 12,000 characters; `--skills_mode` and `--skills_budget` change that.
- `--profiles` sets the runs the models' pass rates come from (default `results/part3/final_skills/test_runs`), and `--ledger` another ledger file, e.g. for a trial.
- An accepted skill is already in `skills/library/`. Review it, then commit and tag the batch (`skills-s4-01`, `skills-s4-02`, …).

**4. Live mode.** Needs the same, with the Web Server running in the Slicer you work in. **Stop it before a benchmark**, or it treats the benchmark's tasks as your requests. Start it once per Slicer session:

```bash
uv run python pipeline/step4-autoskill/live.py start
uv run python pipeline/step4-autoskill/live.py stop
```

- **Start a new chat** after `start`; the skills go in at its first message.
- When an answer is wrong, press **Wrong results from model**, or **Retry with Opus** when the panel asks. The redo takes about 1–3 minutes.
- The skill check takes about 10–20 minutes once Slicey is idle, and shows its steps in the status line. Other work in Slicer is fine meanwhile.
- Problems are logged in `results/part4/live/live_worker.log`.
- Closing Slicer also stops the watcher. An unfinished check starts over at the next `start`, without calling Opus again.

## Simulated user

The `slicer-researcher` agent ([definition](../../.claude/agents/slicer-researcher.md)) plays a person who works with Slicey in live mode. It's for **finding problems and producing new live cases, not for scores**.

**Nobody writes its tasks in advance.** It makes up each request as it goes, from:
- **A persona and a goal**, from your prompt or one of four built in: neuroscience PhD student, radiologist, surgical planner, lab technician.
- **The data:** the files in `checks/test_files` and Slicer's sample data.
- **The session so far:** after each message it gets Slicey's reply and a summary of the scene (nodes, colors, what the views show, saved files). The next request builds on them: "now the same for the left side", "remove the last point".

It writes like a busy user who doesn't know Slicer's internals: plain language, mostly one or two things per message, sometimes a change of mind, and a new chat for each new sub-goal.

After each reply it compares the scene with what it asked for:
- **It worked:** it goes on.
- **Wrong or missing:** it says so in the chat, and first presses the "wrong" button if the reply claimed success.
- **The watcher asks about a retry:** Retry with Opus if the request mattered and the answer was wrong, otherwise Dismiss.
- **Stuck or failing again and again:** it rephrases once, then gives up on that step.

Every few messages it pauses for 150–300 seconds, so the background tests get their 2 idle minutes. A session is 20–40 messages unless you say otherwise.

**To start it:** start the watcher, open an empty scene, set Slicey's approval to "Accept all actions" (the agent can't approve anything), then ask Claude Code, e.g.:

> Use the slicer-researcher agent for about 5 messages. Persona: radiologist reading a CT.

- **It works in your open Slicer**, so leave that Slicer and LM Studio alone meanwhile.
- **It's real live mode:** retries call Opus, and a verified skill is added to the library. For a chat-only test, add "don't press wrong or retry".
- Background tests can empty `outputs/` during the session, so a file that disappears isn't always Slicey's mistake.
- To stop, tell Claude to stop the agent, then press Stop in Slicey if a reply is still running.

**What you get:** a log of every step in `results/part4/live/user_sessions/<date>.jsonl`, normal live entries in the ledger (not marked as simulated), and a short report: how far it got, each message with its result, what would frustrate a real user, and possible bugs.

**Compared with benchmark tasks:** there are no automatic checks (the agent itself judges the scene, and the judge only grades escalations), and the requests differ in every session, so two sessions can't be compared.

## Output folders

```
results/judge_tuning/
└── tune/ final/        # picked.jsonl, scenes/NNN.txt, one judged_<time>.jsonl per judge round

results/part4/
├── escalations.jsonl   # the ledger: one line per decision, with its reason and outcome
├── requests/           # run_tasks.py's first attempts, one run per task
├── esc-0002/           # one folder per benchmark escalation, named after its ledger id
│   ├── before/         #   3 local runs with the library (each run folder has judge.jsonl: the verdicts)
│   ├── frontier/       #   Opus's run without the library
│   ├── esc-0002_t1_r1_* #  skill and rewrite prompts and replies (t = try, r = lint round)
│   ├── library1/ library2/ # the library copy with each try's skill
│   ├── after1/ after2/ #   3 local runs per try (the second try is the revision)
│   └── skill.json      #   the accepted skill
├── check_s4/           # runs of the library with Step 4's skills on validation and test tasks
└── live/
    ├── requests/<time>/ #  one per user request: chat.md, earlier_chat.md, snapshot.mrb
    ├── esc-0018/       #   like esc-0002, plus job.json, task.json and local_result.mrb;
    │                   #   frontier/ holds Opus's chat and scene text
    ├── background_chats/ # the hidden Slicer's chats
    ├── user_sessions/  #   the simulated user's logs
    └── live_worker.log, background_slicer.log
```

- Every decision gets a ledger id, so only some ids have a folder.
- A request's `snapshot.mrb` is deleted at the next request, unless Opus redid the request.
- In benchmark mode the ledger also has the check's result (`passed`), if the task has one. The decision doesn't use it, so it shows how good the detector was.

## File details

### `watcher.py`

- It listens to Slicey's events and adds its own row to the panel; Slicey itself isn't changed.
- Your custom instructions are also saved in `own_instructions.txt`, so a Slicer crash can't lose them.
- For the redo it changes the model and the instructions together. Slicey then starts a new agent session and passes it the earlier chat, instead of pasting the whole library into the next message.

### `live_worker.py`

Runs with Slicer's own Python and handles one job at a time. It talks to the watcher over stdin and stdout, one JSON object per line:
- **In:** `job`, `pause` (sent at each of your requests), `go` (after 2 idle minutes) and `stop`.
- **Out:** progress, outcomes and errors, shown in the status line.

If the watcher goes away, it quits at once, even in the middle of a job. The job then has no outcome in the ledger, which is how the next `start` knows to repeat it.

### `background_slicer.py`

The hidden Slicer is isolated from yours, **except for `checks/test_files/outputs`**:
- temporary settings, so yours are never touched; Slicey's server, models and effort are copied in;
- its own chat folder, so its chats don't show up among your past chats;
- a Web Server on a free port that only this machine can reach.

It's hidden rather than headless because without a main window Slicer has no slice views, and requests about views couldn't be tested. It quits within about 2 seconds when the job process is gone.

### `escalate.py`

- Benchmark mode (`escalate`) and live mode (`escalate_live`) share the skill writing and the after runs (`skill_loop`).
- An attempt that didn't finish (timeout, Slicey error) fails without a judge call.
- A missing verdict only ends the escalation as `infra` if it could change the result: with 2 passes, or with 2 clear fails, the third doesn't matter.
- Lint blocks a new skill with an existing name. Overlap under another name is only avoided by the prompt, which shows Claude every skill's name and description and tells it to update instead.

### `ledger.py`

Every decision gets an id (`esc-0001`, …) and is updated in place. In live mode two processes write the ledger, so each access takes a lock (macOS, Linux and Windows). The lock is a separate file, `escalations.lock`, because an update replaces the ledger file itself: it writes a temporary file and swaps it in, so a crash can't leave half a ledger.

### `scene_text.py`

Runs inside Slicer. It returns the scene's XML, plus what the XML lacks and the judge needs:
- **Data:** sizes and value ranges of volumes, voxels, volume and centre of segments, point positions (RAS), measurements, table rows.
- **Segment details:** the sizes of a segment's connected parts, which show whether small islands were removed, and which representations exist, e.g. a closed surface.
- **Output files:** names and sizes, the first 2,000 characters of text files, and whether an image is blank.
- **Input files:** the same facts for each file the request names, read from disk into a separate scene. This is the state *before* the request, without which the judge can't tell what an edit changed.

### `judge.py`

Fills in `skills/prompts/judge.md` and returns `{passed, reason}`. When the judge can't tell, its reply isn't valid JSON or the call fails, `passed` is `None` with an `error`, which never counts as a pass. It also supports checkpoints for multi-step tasks, where one failed checkpoint fails the task; nothing uses them yet.
