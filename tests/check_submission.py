"""Checks WHERE the files of a Pull Request are. It does not run any homework code.

    python tests/check_submission.py origin/main              check the whole Pull Request
    python tests/check_submission.py origin/main --find hw3   print the student code of a hw3 submission

How to fix each problem: docs/SUBMIT.md
"""
import re
import subprocess
import sys

IN_HOMEWORK = re.compile(r"students/(student\d{2})/(hw\d+|hanukkah)/.+")
JUNK = re.compile(r"(^|/)(\.?venv|env|\.idea|\.vscode|__pycache__|\.pytest_cache|\.ipynb_checkpoints|node_modules)/|\.pyc$|(^|/)\.DS_Store$")


def changed_files(base):
    # -z: file names come out exactly as they are, Hebrew names included
    out = subprocess.run(["git", "diff", "--name-only", "-z", f"{base}...HEAD"],
                         capture_output=True, check=True).stdout
    return [name for name in out.decode("utf-8", "replace").split("\0") if name]


def show(files, limit=10):
    lines = [f"    {name}" for name in files[:limit]]
    if len(files) > limit:
        lines.append(f"    ... and {len(files) - limit} more")
    return "\n".join(lines)


def find_problems(files):
    junk = [f for f in files if JUNK.search(f)]
    rest = [f for f in files if f not in set(junk)]
    outside = [f for f in rest if not f.startswith("students/")]
    loose = [f for f in rest if f.startswith("students/") and not IN_HOMEWORK.fullmatch(f)]
    students = sorted({m.group(1) for f in rest if (m := re.match(r"students/(student\d{2})/", f))})
    problems = []
    if not files:
        problems.append("This Pull Request has no changed files. Did you forget git add or git commit?")
    if outside:
        problems.append("These files are not in your folder. Move them to students/studentXX/hwN/:\n" + show(outside))
    if loose:
        problems.append("These files are not in a homework folder. Move them to hw3, hw4 and so on:\n" + show(loose))
    if len(students) > 1:
        problems.append("This Pull Request changes the folders of several students: " + ", ".join(students)
                        + ".\n    Start a new branch from main and copy only your own folder into it.")
    if junk:
        problems.append("These files belong to your computer, not to the homework. Remove them with git rm -r --cached:\n"
                        + show(junk))
    return problems


def main(args):
    base = args[0]
    files = changed_files(base)
    if "--find" in args:
        homework = args[args.index("--find") + 1]
        found = sorted({m.group(1) for f in files if (m := IN_HOMEWORK.fullmatch(f)) and m.group(2) == homework})
        if len(found) != 1:
            sys.exit(f"Expected {homework} files of one student, found: {', '.join(found) or 'none'}. See docs/SUBMIT.md")
        print(found[0])
        return
    problems = find_problems(files)
    if problems:
        print("The files are not in the right place. How to fix it: docs/SUBMIT.md\n")
        for number, text in enumerate(problems, 1):
            print(f"{number}. {text}\n")
        sys.exit(1)
    print(f"OK: {len(files)} files, all in the right place.")


if __name__ == "__main__":
    main(sys.argv[1:])
