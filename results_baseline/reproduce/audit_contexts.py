"""Calculate comparable metrics and canonical concept/cover lists for the archived CSVs."""

import argparse
import csv
import hashlib
import math
from itertools import combinations
from pathlib import Path

from concepts import Context


def labels(prefix, count):
    return tuple(f"{prefix}{i}" for i in range(1, count + 1))


CASES = (
    ("oxygen", "OH", labels("E", 8), labels("OH", 6), 8),
    ("phlogiston", "PH", labels("E", 8), labels("PH", 6), 8),
    ("peyer_guilt", "guilty", labels("E", 17) + labels("G", 8), labels("G", 8), 17),
    ("peyer_innocence", "innocent", labels("E", 17) + labels("I", 9), labels("I", 9), 17),
    ("toy_good", "toy_good", labels("E", 10), ("G1",), 10),
    ("toy_bad", "toy_bad", labels("E", 10), labels("B", 10), 10),
)


def write_rows(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields.split())
        writer.writerows(rows)


def entropy(probabilities):
    return -sum(p * math.log2(p) for p in probabilities if p) or 0.0


def summarize(key, rows, columns, matrix, evidence_count):
    # Object and attribute labels may coincide in the full Peyer contexts.
    object_labels = tuple("object:" + row for row in rows)
    lattice = Context(object_labels, columns, matrix).lattice
    position = {row: i for i, row in enumerate(object_labels)}
    concepts = sorted(
        lattice, key=lambda c: (len(c.extent), tuple(position[row] for row in c.extent))
    )
    number = {concept: i for i, concept in enumerate(concepts, 1)}
    extent_sets = {concept: frozenset(concept.extent) for concept in concepts}
    pairs = [(*key, number[c], " ".join(rows[position[row]] for row in c.extent), " ".join(c.intent)) for c in concepts]
    covers = sorted(
        (*key, number[c], number[upper]) for c in concepts for upper in c.upper_neighbors
    )
    chain_nodes = {}
    for concept in concepts:
        chain_nodes[concept] = 1 + max(
            (chain_nodes[lower] for lower in concept.lower_neighbors), default=0
        )
    height = max(chain_nodes.values())
    width = next(
        size for size in range(len(concepts), 0, -1)
        if any(
            all(not (extent_sets[a] <= extent_sets[b] or extent_sets[b] <= extent_sets[a])
                for a, b in combinations(group, 2))
            for group in combinations(concepts, size)
        )
    )
    memberships = sum(len(c.extent) for c in concepts)
    col_proportions = [sum(column) / len(rows) for column in zip(*matrix)]
    attr_entropy = sum(entropy((p, 1 - p)) for p in col_proportions)
    extent_entropy = entropy(len(c.extent) / memberships for c in concepts)
    incidence_count = sum(map(sum, matrix))
    metrics = (
        *key, len(rows), len(columns), incidence_count, incidence_count / (len(rows) * len(columns)),
        sum(map(any, matrix[:evidence_count])), evidence_count, sum(map(any, matrix)),
        len(concepts), height, height - 1, width, len(covers), attr_entropy, extent_entropy,
    )
    return metrics, pairs, covers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    metrics, concepts, edges, inputs = [], [], [], []

    for context, suffix, rows, columns, evidence_count in CASES:
        path = args.raw / f"FCA_{suffix}.csv"
        with path.open(newline="", encoding="utf-8-sig") as handle:
            values = list(csv.reader(handle))
        if len(values) != len(rows) or any(
            len(row) != len(columns) or set(row) - {"0", "1"} for row in values
        ):
            raise ValueError(f"Wrong shape or nonbinary incidence in {path}")
        matrix = [[value == "1" for value in row] for row in values]
        data = path.read_bytes()
        inputs.append((
            context, path.name, len(data), hashlib.sha256(data).hexdigest(), len(rows), len(columns),
            " ".join(rows), " ".join(columns),
            "Toy example" if context.startswith("toy") else "Thagard (1989), stored project encoding",
        ))
        subsets = [("full", rows, matrix)]
        if evidence_count < len(rows):
            subsets.append(("shared_evidence", rows[:evidence_count], matrix[:evidence_count]))
        for scope, selected_rows, selected_matrix in subsets:
            result, pairs, covers = summarize(
                (context, scope), selected_rows, columns, selected_matrix, evidence_count
            )
            metrics.append(result)
            concepts.extend(pairs)
            edges.extend(covers)

    write_rows(args.output / "metrics.csv",
               "context scope rows attributes incidences density evidence_covered evidence_rows "
               "all_rows_covered concept_count height_nodes height_edges width cover_edge_count "
               "attribute_entropy_bits extent_entropy_bits", metrics)
    write_rows(args.output / "concepts.csv", "context scope concept extent intent", concepts)
    write_rows(args.output / "cover_edges.csv", "context scope lower upper", edges)
    write_rows(args.output / "inputs.csv",
               "context file bytes sha256 rows attributes row_ids column_ids case_source", inputs)


if __name__ == "__main__":
    main()
