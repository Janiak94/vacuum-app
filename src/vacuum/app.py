from pathlib import Path
from typing import TYPE_CHECKING

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from vacuum.searcher import DirSearch
from vacuum.widgets import DirTable

if TYPE_CHECKING:
    from textual.widgets.data_table import RowKey


class VacuumApp(App):
    """A Textual app to manage stopwatches."""

    # BINDINGS = [("d", "toggle_dark", "Toggle dark mode")]
    BINDINGS = [
        Binding("d", "delete_dir", "Delete selected directory"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, searcher: DirSearch):
        super().__init__()
        self.searcher = searcher
        self.deleted: set[RowKey] = set()

    async def on_mount(self):
        self.data_table = self.query_one(DirTable)
        self.searcher.start()
        # periodically refresh display
        self.set_interval(1, self.update_display)

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        yield DirTable()
        yield Footer()

    def action_toggle_dark(self) -> None:
        """An action to toggle dark mode."""
        self.theme = (
            "textual-dark" if self.theme == "textual-light" else "textual-light"
        )

    def update_display(self):
        """Update the displayed data."""
        self.data_table.rows
        for entry in self.searcher.dirs:
            key = str(entry.path)
            if key not in self.deleted and key not in self.data_table.rows:
                self.data_table.add_entry(entry.path, entry.size, key=key)
        self.data_table.sort_rows()

    async def action_delete_dir(self):
        key, _ = self.data_table.coordinate_to_cell_key(
            self.data_table.cursor_coordinate
        )
        self.data_table.remove_row(key)
        self.deleted.add(key)


def main():
    searcher = DirSearch(Path.home() / "git")
    with searcher:
        app = VacuumApp(searcher)
        app.run()


if __name__ == "__main__":
    main()
