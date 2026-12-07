"""Run the three manual checks and write results to run_all_checks_output.txt."""
import subprocess
import sys
from pathlib import Path

out = Path("run_all_checks_output.txt")
python = sys.executable

commands = [
    ("tools_check E017", [python, "tools_check.py", "--as", "E017"]),
    ("tools_check E012", [python, "tools_check.py", "--as", "E012"]),
    ("check.py",         [python, "check.py"]),
]

lines = []
for label, cmd in commands:
    lines.append(f"=== {label} ===")
    result = subprocess.run(cmd, capture_output=True, text=True)
    lines.append(result.stdout)
    if result.stderr:
        lines.append("[stderr]")
        lines.append(result.stderr)
    lines.append(f"[exit code: {result.returncode}]")
    lines.append("")

out.write_text("\n".join(lines), encoding="utf-8")
print("done")
