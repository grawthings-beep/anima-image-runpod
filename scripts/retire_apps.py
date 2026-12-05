"""Remove known, unmodified NIKKE App releases from an existing workflow list."""

import argparse
import hashlib
import json
from pathlib import Path

from install_apps import migrate_user_data

HASHES = Path(__file__).resolve().parents[1] / "config/retired-workflow-hashes.json"


def retire(workflow_dir, hashes):
    folder = workflow_dir / "Anima Apps"
    if folder.is_symlink() or not folder.is_dir():
        return
    for name, known in hashes.items():
        path = folder / name
        if path.is_symlink() or not path.is_file():
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() in known:
            path.unlink()
            print(f"Removed unmodified retired App: {name}")
    receipt = folder / ".installed-apps.json"
    if set(folder.iterdir()) == {receipt} and receipt.is_file() and not receipt.is_symlink():
        try:
            state = json.loads(receipt.read_text(encoding="utf-8"))
        except (ValueError, UnicodeError):
            return
        if isinstance(state, dict) and all(v in hashes.get(k, ()) for k, v in state.items()):
            receipt.unlink()
    if not any(folder.iterdir()):
        folder.rmdir()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for arg in ("workflow-dir", "legacy-user-dir", "user-dir"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    migrate_user_data(args.legacy_user_dir, args.user_dir)
    retire(args.workflow_dir, json.loads(HASHES.read_text(encoding="utf-8")))
