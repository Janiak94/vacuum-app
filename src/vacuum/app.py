from pathlib import Path
from typing import TYPE_CHECKING

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from vacuum.searcher import DirSearchAsync
from vacuum.widgets import DirTable

if TYPE_CHECKING:
    from vacuum.searcher import DirEntry


class VacuumApp(App):
    BINDINGS = [
        Binding("d", "delete_dir", "Delete selected directory"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, searcher: DirSearchAsync):
        super().__init__()
        self.searcher = searcher
        self.dirs: list[DirEntry] = []

    async def on_mount(self):
        self.data_table = self.query_one(DirTable)
        # self.searcher.start()
        # periodically refresh display
        self.set_interval(1, self.update_display)

        self.run_worker(self.find_dirs)

    async def find_dirs(self):
        async for entry in self.searcher:
            self.dirs.append(entry)
            self.data_table.add_entry(entry.path, entry.size, key=str(entry.path))
            self.update_display()

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield DirTable()
        yield Footer()

    def update_display(self):
        """Update the displayed data."""
        self.data_table.sort_rows()

    async def action_delete_dir(self):
        key, _ = self.data_table.coordinate_to_cell_key(
            self.data_table.cursor_coordinate
        )
        self.data_table.remove_row(key)
        self.notify(f"Deleted [b]{key.value}[/b]")


def main():
    searcher = DirSearchAsync(Path.home() / "git")
    app = VacuumApp(searcher)
    app.run()


if __name__ == "__main__":
    main()
