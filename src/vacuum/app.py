from pathlib import Path

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header

from vacuum.dir_table import DirTable
from vacuum.searcher import DirSearch
from vacuum.utils import parse_size


class StopwatchApp(App):
    """A Textual app to manage stopwatches."""

    # BINDINGS = [("d", "toggle_dark", "Toggle dark mode")]
    BINDINGS = [("d", "delete_dir", "Delete selected directory")]

    def __init__(self, searcher: DirSearch):
        super().__init__()
        self.searcher = searcher

    async def on_mount(self):
        self.data_table = self.query_one(DirTable)
        # self.data_table.add_columns(
        #     *(
        #         ("Path", "path"),
        #         ("Size", "size"),
        #     )
        # )
        self.searcher.start()
        # periodically refresh display
        self.set_interval(1, self.update_display)

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        # yield DataTable(cursor_type="row", zebra_stripes=True)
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
            if entry.path not in self.data_table.rows:
                # self.data_table.add_row(*self.entry_to_row(entry), key=entry.path)
                self.data_table.add_entry(entry)
        self.data_table.sort(key=lambda row: parse_size(row[1]), reverse=True)

    async def action_delete_dir(self):
        row_idx = self.data_table.cursor_row
        row = self.data_table.get_row_at(row_idx)
        path = row[0]
        self.data_table.remove_row(path)


def main():
    searcher = DirSearch(Path.home() / "git")
    with searcher:
        app = StopwatchApp(searcher)
        app.run()


if __name__ == "__main__":
    main()
