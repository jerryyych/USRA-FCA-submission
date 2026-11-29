"""Execute the original notebook from a clean, already configured Jupyter kernel."""

import argparse
import base64
from pathlib import Path

import nbformat
from nbclient import NotebookClient

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--figures", type=Path)
args = parser.parse_args()
path = args.source.resolve()
notebook = nbformat.read(path, as_version=4)
sources = [c.source for c in notebook.cells]
for cell in notebook.cells:
    if cell.cell_type == "code":
        cell.execution_count = None
        cell.outputs = []
client = NotebookClient(notebook, timeout=120, resources={"metadata": {"path": str(path.parent)}})
client.execute()
assert sources == [c.source for c in notebook.cells]
nbformat.write(notebook, args.output)
print(f"Completed {path.name} with {sum(c.cell_type == 'code' for c in notebook.cells)} code cells.")
if args.figures:
    for cell_number, names in [(4, ["oxygen", "phlogiston"]), (15, ["peyer-guilt", "peyer-innocence"])]:
        plots = [
            out.data["image/png"] for out in notebook.cells[cell_number].outputs
            if "image/png" in out.get("data", {})
        ]
        assert len(plots) == len(names)
        for name, plot in zip(names, plots, strict=True):
            (args.figures / f"{name}.png").write_bytes(base64.b64decode(plot))

