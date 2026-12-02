"""Read validated JSON and replace the saved file only after a complete write."""
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from tasks import validate


def load(path):
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    if not isinstance(rows, list):
        raise ValueError("The task file must contain a list.")
    ids = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each task must be an object.")
        validate(row)
        if row["id"] in ids:
            raise ValueError("Duplicate task ID.")
        ids.add(row["id"])
    return rows


def save(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                delete=False) as stream:
            temp = Path(stream.name)
            json.dump(rows, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        temp.replace(path)
    finally:
        if temp:
            temp.unlink(missing_ok=True)
