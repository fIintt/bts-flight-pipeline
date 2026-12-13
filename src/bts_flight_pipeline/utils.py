import hashlib
from pathlib import Path


def hash_file(path: Path, chunk_size: int = 1 << 20) -> str:
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(chunk_size), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def find_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]

    return sorted(path.glob("*.csv"))
