"""PreToolUse on Bash and PowerShell: refuse a file of the repo edited or authored through the shell.

An edit made with Edit or Write shows as a change; one made through the shell does not. The files are
those of the main checkout and of every worktree, less what git ignores. `--selftest` judges
`SAMPLES`, and the gate's `instruction-files` check runs it.
"""

import json
import os
import re
import shlex
import sys
from itertools import pairwise, takewhile

READERS = {"cat", "head", "tail", "sed", "grep", "egrep", "fgrep", "rg"}
READERS |= {"get-content", "gc", "type", "select-string", "sls"}
EMITTERS = {"echo", "printf", "write-output", "write"}
MOVES = {"cd", "pushd", "popd", "chdir", "sl", "set-location", "push-location", "pop-location"}
CONTENT = {"set-content", "sc", "add-content", "ac"}
CMDLETS = CONTENT | {"out-file", "new-item", "ni"}

SEPARATORS = set(";&|()\n")
REDIRECTS = {">", ">>", ">|", "&>", "&>>"}
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([\w.-]+)\1")
SED_IN_PLACE = re.compile(r"-\w*i\w*(\..*)?|--in-place\S*")
SED_SCRIPT = re.compile(r"-\w*[ef]|--expression|--file")
PS_PARAM = re.compile(r"-([a-z]\w*)(?::(.*))?", re.DOTALL)
PS_SWITCH = re.compile(r"(no|fo|app|pass|asb|verb|what|conf|deb)\w*")
PS_TOKEN = re.compile(
    r"""<\#.*?\#> | \#[^\n]* | `\r?\n | [1-6*]?>&[12]
    | @(['"])\r?\n (?P<here>.*?) \n\1@ | '(?P<single>(?:[^']|'')*)' | "(?P<double>(?:[^"`]|`.|"")*)"
    | (?P<redirect>[1-6*]?>>?) | (?P<end>\|\||&&|[|;\n{}]) | (?P<group>[()]) | (?P<word>&|[^\s'"`;|&(){},<>]+)""",
    re.DOTALL | re.VERBOSE,
)


def resolve(word, cwd):
    """The path `word` names, or None where only the running shell knows it."""
    if not word or word.startswith("-") or "$" in word or "`" in word:
        return None
    word = os.path.expanduser(word)
    if os.name == "nt":
        word = re.sub(r"^/([a-zA-Z])(?=/|$)", r"\1:/", word)
    if cwd is None and not os.path.isabs(word):
        return None
    return os.path.normcase(os.path.normpath(os.path.join(cwd or "", word)))


def strip_heredocs(command):
    """Each heredoc's body goes, its `<<` stays: a body is data, never a command."""
    out, ends = [], []
    for line in command.split("\n"):
        if ends:
            if line.strip() == ends[0]:
                ends.pop(0)
            continue
        out.append(line)
        ends = [m.group(2) for m in HEREDOC.finditer(line)]
    return "\n".join(out)


def bash_stages(command):
    """Each stage's words, and whether a pipe feeds it."""
    lex = shlex.shlex(strip_heredocs(command), posix=True, punctuation_chars="();<>|&\n")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""
    words, piped = [], False
    for token in lex:
        if token and set(token) <= SEPARATORS:
            yield words, piped
            words, piped = [], token in ("|", "|&")
        else:
            words.append(token)
    yield words, piped


def powershell_stages(command):
    """The same, spelled as Bash would: a string that opens a stage is echoed, and a parenthesis is a `$`."""
    words, piped = [], False
    for token in PS_TOKEN.finditer(command):
        kind, text = token.lastgroup, token[token.lastgroup or 0]
        if kind == "end":
            yield words, piped
            words, piped = [], text in ("|", "{", "}")  # a block belongs to the pipeline around it
        elif kind in ("here", "single", "double"):
            words += ([] if words else ["echo"]) + ["text" if kind == "here" else text.replace("`", "")]
        elif kind:
            words.append({"group": "$", "redirect": ">"}.get(kind, text))
    yield words, piped


def cmdlet(name, args):
    """The file a PowerShell cmdlet writes, and whether its text stands in `args`."""
    named, loose, words = {}, [], iter(args)
    for word in words:
        if not (param := PS_PARAM.fullmatch(word.lower())):
            loose.append(word)
        elif not PS_SWITCH.fullmatch(param[1]):
            named[param[1]] = word[param.start(2) :] if param[2] else next(words, "")
    path = next((named[key] for key in ("path", "literalpath", "filepath") if key in named), None)
    if path is None:
        path = loose.pop(0) if loose else ""
    if name in ("new-item", "ni"):
        is_file = named.get("itemtype", named.get("type", "file")).lower() == "file"
        return os.path.join(path, named.get("name", "")) if is_file and "value" in named else "", True
    return path, name in CONTENT and ("value" in named or bool(loose))


def shell_writes(stages, cwd):
    """Each file a stage edits, or writes text typed on the line into: what it does, the word, the path."""
    literal, reads = False, set()
    for stage, piped in stages:
        if not piped:
            literal, reads = False, set()
        args, targets, words = [], [], iter(stage)
        for word in words:
            if word in REDIRECTS or word in ("<", ">&", "<<", "<<-", "<<<"):
                operand = next(words, "")
                if args and args[-1].isdigit():
                    args.pop()
                if word in REDIRECTS:
                    targets.append(operand)
                elif word != ">&":
                    literal = word != "<"
                    reads |= {resolve(operand, cwd)} if word == "<" else set()
            elif args or not re.fullmatch(r"\w+=.*", word, re.DOTALL):
                args.append(word)
        name = re.split(r"[\\/]", args[0])[-1].lower() if args else ""
        operands = [a for a in args[1:] if not a.startswith("-")]
        typed = not any("$" in a or "`" in a for a in args)
        for at, word in enumerate(args):
            if word.lower() in READERS:
                reads |= {resolve(a, cwd) for a in takewhile("$".__ne__, args[at + 1 :])}
        if name in MOVES:
            cwd = resolve(operands[-1], cwd) if operands else None
        elif name in EMITTERS:
            literal = typed
        elif name in ("tee", "tee-object"):
            targets += operands
        elif name in CMDLETS:
            path, given = cmdlet(name, args[1:])
            targets.append(path)
            literal = typed if given else literal
        else:
            literal = literal and name == "cat" and not operands
        if name == "sed" and any(SED_IN_PLACE.fullmatch(a) for a in args):
            files = [a for before, a in pairwise(args) if a in operands and not SED_SCRIPT.fullmatch(before)]
            targets += files if any(SED_SCRIPT.fullmatch(a) for a in args) else files[1:]
        for word in targets:
            path = resolve(word, cwd)
            if path and (path in reads or literal):
                yield "edits" if path in reads else "writes literal text into", word, path


def working_folders(here):
    """The main checkout and every worktree, from git's own files."""
    from glob import glob

    def named_in(*parts):
        with open(os.path.join(*parts), encoding="utf-8") as file:
            return os.path.join(*parts[:-1], file.read().strip().removeprefix("gitdir: "))

    git = os.path.join(here, ".git")
    if os.path.isfile(git):
        git = named_in(named_in(here, ".git"), "commondir")
    linked = [named_in(os.path.dirname(file), "gitdir") for file in glob(os.path.join(git, "worktrees", "*", "gitdir"))]
    return [os.path.dirname(resolve(path, here)) for path in (git, *linked)]


def guarded(path, here):
    """Whether `path` is a file of the repo; git is asked only about a command that is otherwise refused."""
    from subprocess import DEVNULL, run

    folder = max((f for f in working_folders(here) if path.startswith(f + os.sep)), key=len, default=None)
    if folder is None:
        return False
    ask = ["git", "-C", folder, "check-ignore", "-q", os.path.relpath(path, folder)]
    return run(ask, stdout=DEVNULL, stderr=DEVNULL, check=False).returncode != 0


def verdict(tool, command, cwd, here):
    stages = bash_stages if tool == "Bash" else powershell_stages
    writes = shell_writes(stages(command), cwd)
    return next((f"{does} {word}" for does, word, path in writes if guarded(path, here)), None)


# Each row: dialect, command, and how the refusal opens (None: allowed). Judged from a folder that
# holds `main`, a checkout, and `side`, its worktree.
SAMPLES = (
    ("Bash", "sed -i 's/a/b/' main/README.md", "edits"),
    ("Bash", "cd side && sed -i -e 's/a/b/' x.py 2>/dev/null", "edits"),
    ("Bash", "grep -v x main/a.md | tee main/a.md", "edits"),
    ("Bash", "cat <<'EOF' > side/new.py\ncat x\nEOF", "writes"),
    ("Bash", "echo '# t' | tee main/x.md", "writes"),
    ("Bash", "cat main/x.py; sed -n '1,9p' main/x.py | grep -n def", None),
    ("Bash", "python - <<'EOF'\nprint(1)\nEOF", None),
    ("Bash", "python main/x.py 2>&1 | tee main/run.txt", None),
    ("Bash", "sed -i 's/a/b/' notes.md; echo hi > notes.md", None),
    ("PowerShell", "(Get-Content main/a.md) -replace 'a','b' | Set-Content main/a.md", "edits"),
    ("PowerShell", "gc main/a.md | % { $_ -replace 'a','b' } | Out-File main/a.md", "edits"),
    ("PowerShell", "Set-Content -Path main/a.md -Value ((gc main/a.md) -replace 'a','b')", "edits"),
    ("PowerShell", "Add-Content side/a.md '- line'", "writes"),
    ("PowerShell", "@'\nx = 1\n'@ | Out-File main/new.py -Encoding utf8", "writes"),
    ("PowerShell", "'# t' | Tee-Object -FilePath main/x.md", "writes"),
    ("PowerShell", "ni -Path main -Name new.md -Value '# t'", "writes"),
    ("PowerShell", 'cd side; "text" >> x.md', "writes"),
    ("PowerShell", "Get-Content main/a.md | Select-String x", None),
    ("PowerShell", "& 'main/x.exe' -m pytest > main/run.txt", None),
    ("PowerShell", "Set-Content main/a.md $text; 'done' > $null", None),
    ("PowerShell", "'x' | Out-File notes.md -Encoding utf8", None),
)


def selftest():
    from tempfile import TemporaryDirectory

    misses = []
    with TemporaryDirectory() as folder:
        cwd = resolve(folder, None)
        main, side = os.path.join(cwd, "main"), os.path.join(cwd, "side")
        linked = os.path.join(main, ".git", "worktrees", "side")
        os.makedirs(linked)
        os.makedirs(side)
        for home, name, text in (
            (side, ".git", f"gitdir: {linked}"),
            (linked, "gitdir", os.path.join(side, ".git")),
            (linked, "commondir", "../.."),
        ):
            with open(os.path.join(home, name), "w", encoding="utf-8") as file:
                file.write(text + "\n")
        for here in (main, side):
            for tool, command, expected in SAMPLES:
                found = verdict(tool, command, cwd, here)
                if (found and found.split()[0]) != expected:
                    misses.append(f"MISS {tool} want {expected}: {command!r} -> {found}")
    print("\n".join(misses) or f"shell_file_io selftest: {len(SAMPLES)} samples hold")
    return 1 if misses else 0


def main():
    payload = json.load(sys.stdin)
    tool, command = payload["tool_name"], (payload.get("tool_input") or {}).get("command") or ""
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if found := verdict(tool, command, payload.get("cwd") or os.getcwd(), here):
        print(f"{tool} refused: this command {found} through the shell — use Edit or Write.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    main()
