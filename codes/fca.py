"""Render concept lattices for the oxygen and phlogiston contexts."""

import argparse
import csv
from pathlib import Path

from concepts import Context


def load_context(path, prefix):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.reader(handle))
    if len(rows) != 8 or any(len(row) != 6 or set(row) - {"0", "1"} for row in rows):
        raise ValueError(f"{path} must contain an 8 by 6 binary incidence matrix")
    objects = [f"E{i}" for i in range(1, 9)]
    attributes = [f"{prefix}{i}" for i in range(1, 7)]
    return Context(objects, attributes, [[value == "1" for value in row] for row in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--view", action="store_true", help="open the rendered PDFs")
    args = parser.parse_args()

    root = next(
        (parent for parent in Path(__file__).resolve().parents if (parent / "reorganize.py").is_file()),
        None,
    )
    if root is None:
        raise FileNotFoundError("Could not locate the USRA repository")

    data_dir = root / "data" / "raw"
    output_dir = root / "results" / "figures" / "fca" / "generated"
    for prefix in ("OH", "PH"):
        context = load_context(data_dir / f"FCA_{prefix}.csv", prefix)
        graph = context.lattice.graphviz()
        graph.render(
            filename=f"{prefix}_Lattice.gv",
            directory=output_dir,
            format="pdf",
            view=args.view,
        )


if __name__ == "__main__":
    main()
