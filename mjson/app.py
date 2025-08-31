import argparse
import json
import sys
from pathlib import Path
from typing import Any

from textual.app import App, ComposeResult
from textual.widgets import Tree
from textual.widgets.tree import TreeNode


class TreeApp(App):
    def __init__(self, file_path: Path, collapse: bool = False, **kwargs):
        super().__init__(**kwargs)
        self._file_path = file_path
        self._collapse = collapse

    def on_mount(self):
        with open(self._file_path) as f:
            self._data = json.loads(f.read())
            self._populate(self._tree.root, self._data)

    def compose(self) -> ComposeResult:
        self._tree: Tree[str] = Tree("JSON")
        # root is alreays expanded
        self._tree.root.expand()

        yield self._tree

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
