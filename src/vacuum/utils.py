from pathlib import Path


def get_dir_size(dir: Path):
    items = dir.rglob("*")
    return sum(item.stat(follow_symlinks=False).st_size for item in items)
