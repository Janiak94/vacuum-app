from pathlib import Path


def parse_size(size_str: str) -> int:
    units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}
    value, unit = size_str.split()
    return int(float(value) * units[unit.upper()])


def get_dir_size(dir: Path):
    items = dir.rglob("*")
    return sum(item.stat().st_size for item in items)
