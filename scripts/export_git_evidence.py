"""Export Git contribution evidence for the teacher/GitHub requirement.

Writes docs/test-evidence/git_contribution_summary.txt with:
  - repository URL / branch / HEAD
  - commit count per author (git shortlog -sn)
  - tags and where they point
  - full commit list: hash | author <email> | date | subject

Usage:
    python scripts/export_git_evidence.py
"""
from datetime import datetime
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "test-evidence" / "git_contribution_summary.txt"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8", errors="replace").rstrip("\r\n")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    lines.append("StarClass — Git / GitHub Contribution Evidence")
    lines.append("=" * 72)
    lines.append(f"Generated (UTC): {datetime.utcnow().isoformat(timespec='seconds')}Z")
    lines.append("GitHub account : https://github.com/NaidKhan")
    lines.append("Repository     : https://github.com/NaidKhan/StarClass-Smart-Learning-Platform")
    lines.append("Local folder   : D:\\software project\\starclass")
    try:
        lines.append(f"Remote origin  : {git('remote', 'get-url', 'origin')}")
    except subprocess.CalledProcessError:
        lines.append("Remote origin  : (not configured)")
    lines.append(f"Branch / HEAD  : {git('branch', '--show-current')} @ {git('rev-parse', '--short', 'HEAD')} ({git('log', '-1', '--format=%s')})")
    lines.append(f"Total commits  : {git('rev-list', '--count', 'HEAD')}")
    lines.append("Note           : generated from the tagged v1.3-test release commit; this evidence file is committed immediately afterwards.")
    lines.append("")
    lines.append("Commits per author (git shortlog -sn)")
    lines.append("---------------------------------------")
    lines.append(git("shortlog", "-sn", "HEAD"))
    lines.append("")
    lines.append("Release tags")
    lines.append("------------")
    tags = git("show-ref", "--tags").splitlines()
    for row in tags:
        sha, ref = row.split()
        name = ref.split("/")[-1]
        info = git("log", "-1", "--format=%h | %an | %ad | %s", "--date=short", sha)
        lines.append(f"{name:12s} -> {info}")
    lines.append("")
    lines.append("Full commit history (oldest → newest)")
    lines.append("-------------------------------------")
    lines.append(git("log", "--reverse", "--format=%h | %an <%ae> | %ad | %s", "--date=short"))
    lines.append("")
    lines.append("Team identities expected in history")
    lines.append("-----------------------------------")
    lines.append("Team Leader : Khattak Naid Khan  | 202353080141 | naidcr76@gmail.com        | github.com/NaidKhan")
    lines.append("Team Member : Mubashir Ali       | 202353080133 | 202353080133@student.starclass.edu")
    lines.append("Team Member : Musab Khan         | 202353080123 | 202353080123@student.starclass.edu")
    lines.append("Team Member : Shah Daud          | 202353080169 | 202353080169@student.starclass.edu")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(lines)} lines)")


if __name__ == "__main__":
    main()
