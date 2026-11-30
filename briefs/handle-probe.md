# Windows held-handle probe (desk, Windows 11, Python 3.13.5; the script is `handle_probe.py` beside it)

| a read handle held open on `cycle/ledger.jsonl` | default `open(rb)` | `_winapi.CreateFile` with read, write and delete share |
|---|---|---|
| another handle appends | ok | ok |
| the held handle reads the append | ok | ok |
| `os.replace` onto the ledger | refused (`PermissionError` 5) | refused (`PermissionError` 5) |
| `shutil.move` of its directory | refused (`PermissionError` 32) | ok |
| delete | ok | ok |

What this means: the store may hold its ledger handles for appends and reads only if it opens them with
`FILE_SHARE_DELETE`, so that `move_tree` still works. Every door that replaces a ledger must close the held handle
first.
