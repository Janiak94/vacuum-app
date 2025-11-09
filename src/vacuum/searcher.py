import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path


def is_target_dir(path: Path):
    return path.name in [".venv", "venv", "node_modules"]


def get_subdirs(path: Path):
    return [p for p in path.iterdir() if p.is_dir()]


def get_dir_size(dir: Path):
    items = dir.rglob("*")
    return sum(item.stat(follow_symlinks=False).st_size for item in items)


@dataclass
class DirEntry:
    path: Path
    size: int

    @classmethod
    def from_path(cls, path: Path):
        return cls(path=path, size=get_dir_size(path))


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


class DirSearchAsync:
    def __init__(self, root):
        self.root = Path(root)
        self.executor = ThreadPoolExecutor()

    async def __aiter__(self):
        loop = asyncio.get_running_loop()
        dirs_to_search = [self.root]

        while dirs_to_search:
            root = dirs_to_search.pop()

            if is_target_dir(root):
                size = await loop.run_in_executor(self.executor, get_dir_size, root)
                yield DirEntry(root, size)
            else:
                subdirs = await loop.run_in_executor(self.executor, get_subdirs, root)
                dirs_to_search.extend(subdirs)
        await self.close()

    async def close(self):
        self.executor.shutdown(wait=True)
