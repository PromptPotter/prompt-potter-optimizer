# Generic exact-replace editor: python edit.py <spec.py>; spec defines EDITS = [(path, old, new), ...]
import pathlib
import runpy
import sys

for path, a, b in runpy.run_path(sys.argv[1])["EDITS"]:
    p = pathlib.Path(path)
    s = p.read_text(encoding="utf-8")
    assert s.count(a) == 1, (path, s.count(a), a[:120])
    p.write_text(s.replace(a, b), encoding="utf-8")
    print("edited", path)
