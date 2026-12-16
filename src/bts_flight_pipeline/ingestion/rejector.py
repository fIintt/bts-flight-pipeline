import shutil
from pathlib import Path


def reject_file(path: Path, rejected_dir: Path, message: str) -> Path:
    rejected_dir.mkdir(parents=True, exist_ok=True)

    dest_dir = rejected_dir / path.stem
    dest_dir.mkdir(exist_ok=True)

    dest = dest_dir / path.name

    shutil.move(path, dest)

    (dest_dir / "reason.txt").write_text(
        message + "\n",
        encoding="utf-8",
    )

    return dest
