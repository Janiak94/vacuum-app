from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from vacuum.utils import get_dir_size


@dataclass
class DirEntry:
    path: str
    size: int

    @classmethod
    def from_path(cls, path: Path):
        return cls(path=str(path), size=get_dir_size(path))


class DirSearch:
    def __init__(self, root: Path):
        self.root = root
        self.dirs: list[DirEntry] = []
        self.executor = ThreadPoolExecutor()

    def __enter__(self):
        return self

    def __exit__(self, *args, **kwargs):
        self.executor.shutdown()

    def start(self):
        self.executor.submit(self.task)

    def task(self):
        for root, dirs, _ in self.root.walk():
            if root in self.dirs:
                continue
            for dir in dirs:
                if dir in [".venv", "venv", "node_modules"]:
                    self.dirs.append(DirEntry.from_path(root / dir))
