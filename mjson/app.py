import argparse
import json
import sys
from pathlib import Path
from typing import Any

from rich.syntax import Syntax
from textual.app import App, ComposeResult
from textual.widgets import Static, TabbedContent, TabPane, Tree
from textual.widgets.tree import TreeNode


class TreeApp(App):
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("h", "cursor_left", "Left"),
        ("j", "cursor_down", "Down"),
        ("k", "cursor_up", "Up"),
        ("l", "cursor_right", "Right"),
    ]

    def __init__(self, file_path: Path, collapse: bool = False, **kwargs):
        super().__init__(**kwargs)
        self._file_path = file_path
        self._collapse = collapse

    def on_mount(self):
        with open(self._file_path) as f:
            self._data = json.loads(f.read())
            self._populate(self._tree.root, self._data)
            pretty_json = json.dumps(self._data, indent=2)
            syntax = Syntax(
                pretty_json,
                "json",
                theme="github-dark",
                line_numbers=True,
                word_wrap=True,
            )
            self._json.update(syntax)
        self.set_focus(self._tree)

    def compose(self) -> ComposeResult:
        with TabbedContent("Viewer", "Text"):
            with TabPane("Viewer", id="view_tab"):
                self._tree: Tree[str] = Tree("JSON")
                self._tree.root.expand()
                yield self._tree

            with TabPane("Text", id="text_tab"):
                self._json = Static()
                yield self._json

    def _populate(self, parent: TreeNode, data: Any):
        if isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, (dict, list)):
                    node = parent.add(self._highlight_key(k))
                    if not self._collapse:
                        node.expand()
                    self._populate(node, v)
                else:
                    parent.add_leaf(f"{self._highlight_key(k)}: {self._format_val(v)}")
        elif isinstance(data, list):
            for i, e in enumerate(data):
                if isinstance(e, (dict, list)):
                    node = parent.add(self._highlight_idx(i))
                    if not self._collapse:
                        node.expand()
                    self._populate(node, e)
                else:
                    parent.add_leaf(f"{self._highlight_idx(i)}: {self._format_val(e)}")
        else:
            parent.add_leaf(self._format_val(data))

    def _highlight_key(self, k: str, color: str = "dim") -> str:
        return f"[{color}]{k}[/{color}]"

    def _highlight_idx(self, i: int, color: str = "dim") -> str:
        return f"[{color}]\\[{i}][/{color}]"

    def _format_val(self, v: Any) -> str:
        if v is None:
            return "null"
        elif isinstance(v, bool):
            return str(v).lower()
        elif isinstance(v, str):
            return f'"{v}"'
        else:
            return str(v)

    def action_cursor_up(self):
        self._tree.action_cursor_up()

    def action_cursor_down(self):
        self._tree.action_cursor_down()

    def action_cursor_left(self):
        if self._tree.cursor_node and self._tree.cursor_node.is_expanded:
            self._tree.cursor_node.collapse()

    def action_cursor_right(self):
        if self._tree.cursor_node and not self._tree.cursor_node.is_expanded:
            self._tree.cursor_node.expand()


def parse_args():
    parser = argparse.ArgumentParser(
        description="JSON Tree Viewer - Interactive JSON file explorer",
    )
    parser.add_argument("-f", "--file", required=True, help="JSON file to visualize")
    parser.add_argument(
        "--collapse",
        action="store_true",
        default=False,
        help="Start with all nodes collapsed",
    )

    return parser.parse_args()


def main():
    args = parse_args()
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File '{args.file}' not found.")
        sys.exit(1)
    try:
        app = TreeApp(file_path=file_path, collapse=args.collapse)
        app.run()
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in file '{sys.argv[1]}': {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
