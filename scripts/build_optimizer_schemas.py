import json

from processes import REPO, replace_changed

from promptpotter.application.bench.task_context import CheckinOutput
from promptpotter.application.optimizer_manifest import reply_schema
from promptpotter.config.paths import checkin_assets_root


def main() -> int:
    # An optimizer's reply schemas are its members' (`optimizer_manifest.py::reply_schema`); the check-in's is filed.
    out_path = checkin_assets_root() / "resolved_schemas.json"
    # `ensure_ascii=False`: escaped prose cannot reproduce the committed output byte for byte.
    content = json.dumps({"checkin/1": reply_schema("checkin", CheckinOutput)}, indent=2, ensure_ascii=False) + "\n"
    # One line for the file, `wrote` where the content moved: the gate's probe reads it.
    verb = "wrote" if replace_changed(out_path, content) else "unchanged"
    print(f"{verb} {out_path.resolve().relative_to(REPO).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
