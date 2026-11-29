import subprocess
import tempfile
import os

def ask(prompt, model="opus", timeout=600):
    env = {k: v for k, v in os.environ.items()
        if k != "ANTHROPIC_API_KEY"}
    with tempfile.TemporaryDirectory() as tmp:
        try:
            result = subprocess.run(
                ["claude", "-p", "--model", model, "--output-format", "text",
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
