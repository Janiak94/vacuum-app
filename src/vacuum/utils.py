from pathlib import Path


def get_dir_size(dir: Path):
    items = dir.rglob("*")
    return sum(item.stat().st_size for item in items)
