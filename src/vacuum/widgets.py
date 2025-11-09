import textwrap
from pathlib import Path

from rich.text import Text
from textual.binding import Binding
from textual.widgets import DataTable


def size_to_str(size: int):
    for suffix in ["B", "KB", "MB", "GB"]:
        if size < 1000:
            return f"{size} {suffix}"
        size = size >> 10
    raise ValueError("Could not infer size")


class SizeCell(Text):
    def __init__(self, size: int):
        super().__init__(size_to_str(size))
        self._size = size

    @property
    def size(self):
        return self._size


class PathCell(Text):
    def __init__(self, path: Path):
        super().__init__(self.shorten(path))
        self._path = path

    @staticmethod
    def shorten(path: Path):
        return textwrap.shorten(str(path), 100, placeholder="...")

    @property
    def path(self):
        return self._path


class DirTable(DataTable):
    BINDINGS = [
        Binding("j", "cursor_down", show=False),
        Binding("k", "cursor_up", show=False),
    ]

    def __init__(self):
        super().__init__(cursor_type="row", zebra_stripes=True)
        columns = (("Path", "path"), ("Size", "size"))
        self.add_columns(*columns)

    def add_entry(self, path: Path, size: int, key: str):
        self.add_row(*(PathCell(path), SizeCell(size)), key=key)

    def sort_rows(self):
        # Get row key before sort.
        key, _ = self.coordinate_to_cell_key(self.cursor_coordinate)

        def _sort(row):
            return row[1].size

        self.sort(key=_sort, reverse=True)

        row = self.get_row_index(key)
        self.move_cursor(row=row, animate=True)
