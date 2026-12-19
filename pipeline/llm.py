# Calls Claude through the Claude Code CLI (`claude -p`): skill writing, refinement and the Step 4 judge.
# find_claude() locates the CLI the same way for benchmark runs from a terminal and for live mode, whose
# job process is started by Slicer and may not get the shell's PATH.
import subprocess
import tempfile
import os
import shutil
from pathlib import Path

# where the Claude Code installers put the CLI (native installer on all systems, Homebrew, npm on Windows)
USUAL_FOLDERS = ["~/.local/bin", "/opt/homebrew/bin", "/usr/local/bin", "~/AppData/Roaming/npm"]


# the Claude Code CLI: the one on PATH (what a terminal finds), else one in the usual install folders (an app
# started from the Dock or Finder doesn't get the shell's PATH), else the copy bundled with the Claude Agent
# SDK when running on Slicer's Python (the one Slicey uses); None if there's none
def find_claude():
    search = os.pathsep.join([os.environ.get("PATH", "")] + [str(Path(f).expanduser()) for f in USUAL_FOLDERS])
    found = shutil.which("claude", path=search)
    if found:
        return found
    try:
        import claude_agent_sdk
    except ImportError:
        return None
    bundled = Path(claude_agent_sdk.__file__).parent / "_bundled" / ("claude.exe" if os.name == "nt" else "claude")
    return str(bundled) if bundled.is_file() else None


# model is a full id, not the "opus" alias, so results don't change when Claude Code moves the alias
def ask(prompt, model="claude-opus-5-5", timeout=600):
    claude = find_claude()
    if claude is None:
        raise RuntimeError("Claude Code (claude) wasn't found: install it, or put it on PATH")
    env = {k: v for k, v in os.environ.items()
        if k != "ANTHROPIC_API_KEY"}
    with tempfile.TemporaryDirectory() as tmp:
        try:
            result = subprocess.run(
                [claude, "-p", "--model", model, "--output-format", "text",
                 "--tools", "", "--strict-mcp-config", "--setting-sources", ""],
                input=prompt,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmp,
                env=env,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"Claude -p took longer than {timeout} s")
    if result.returncode != 0:
        raise RuntimeError(f"Claude -p failed ({result.returncode}): {result.stderr.strip()}")

    return result.stdout.strip()

if __name__ == "__main__":
    print(ask("Reply with exactly: ok"))
