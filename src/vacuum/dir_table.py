import textwrap

from textual.widgets import DataTable

from vacuum.searcher import DirEntry


def size_to_str(size: int):
    for suffix in ["B", "KB", "MB", "GB"]:
        if size < 1000:
            return f"{size} {suffix}"
        size = size >> 10
    raise ValueError("Could not infer size")


class DirTable(DataTable):
    def __init__(self):
        super().__init__(cursor_type="row", zebra_stripes=True)
        columns = (("Path", "path"), ("Size", "size"))
        self.add_columns(*columns)

    def add_entry(self, entry):
        (path, size), key = self.entry_to_row(entry)
        self.add_row(*(path, size), key=key)

    @staticmethod
    def entry_to_row(entry: DirEntry):
        key = entry.path
        path = textwrap.shorten(entry.path, 100, placeholder="...")
        size = size_to_str(entry.size)
        return (path, size), key
