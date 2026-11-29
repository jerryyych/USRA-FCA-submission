"""Project Thagard's explain statements onto the stored FCA matrix layout."""

import argparse
import csv
import hashlib
import io
import re
from pathlib import Path


DIMENSIONS = {
    "FCA_OH.csv": (8, 6),
    "FCA_PH.csv": (8, 6),
    "FCA_guilty.csv": (25, 8),
    "FCA_innocent.csv": (26, 9),
    "FCA_toy_good.csv": (10, 1),
    "FCA_toy_bad.csv": (10, 10),
}

# Each line is (premise IDs) target ID in the source notation.
CONTEXTS = (
    ("oxygen", "FCA_OH.csv", "FCA_OH_table2.csv", """\
(OH1 OH2 OH3) E1
(OH1 OH3) E3
(OH1 OH3 OH4) E4
(OH1 OH5) E5
(OH1 OH4 OH5) E6
(OH1 OH5) E7
(OH1 OH6) E8"""),
    ("phlogiston", "FCA_PH.csv", "FCA_PH_table2.csv", """\
(PH1 PH2 PH3) E1
(PH1 PH3 PH4) E2
(PH5 PH6) E5"""),
    ("peyer_guilt", "FCA_guilty.csv", "FCA_guilty_table8.csv", """\
(G1) G2
(G1) G3
(G1) G7
(G1) E1
(G6) E2
(G4) E3
(G5) E4
(G3) E6
(G1) E7
(G2) E9
(G1) E10
(G7) E12
(G8) E13
(G1) E14"""),
    ("peyer_innocence", "FCA_innocent.csv", "FCA_innocent_table8.csv", """\
(I1) E1
(I2) E4
(I2) E5
(I3) E6
(I4) E7
(I4A) E8
(I4A) I4
(I5) E9
(I6) E10
(I6) E11
(I7) E12
(I7) E13
(I1 E15) E14
(I1) E16
(I8) E17"""),
)

ID_FIELDS = ["file", "axis", "position", "project_id", "source_id", "role"]
DIFF_FIELDS = (
    "context", "row_id", "column_id", "column_source_id", "stored",
    "source_derived", "note",
)
COUNT_FIELDS = (
    "context", "encoding", "file", "rows", "attributes", "incidences",
    "density", "evidence_rows", "evidence_covered", "concepts",
)


def read_matrix(path, rows, columns):
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            matrix = list(csv.reader(stream, strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise ValueError(f"{path}: {exc}") from exc
    if len(matrix) != rows:
        raise ValueError(f"{path}: expected {rows} rows, found {len(matrix)}")
    for position, row in enumerate(matrix, 1):
        if len(row) != columns:
            raise ValueError(
                f"{path}: row {position} has {len(row)} columns, expected {columns}"
            )
        for column, cell in enumerate(row, 1):
            if cell not in ("0", "1"):
                raise ValueError(
                    f"{path}: row {position}, column {column} is not binary: {cell!r}"
                )
    return [[int(cell) for cell in row] for row in matrix]


def read_id_map(path):
    axes = {(name, axis): {} for name in DIMENSIONS for axis in ("row", "column")}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ID_FIELDS:
            raise ValueError(f"{path}: expected header {','.join(ID_FIELDS)}")
        for entry in reader:
            key = entry["file"], entry["axis"]
            if key not in axes or None in entry or None in entry.values():
                raise ValueError(f"{path}: invalid mapping on line {reader.line_num}")
            try:
                position = int(entry["position"])
            except ValueError as exc:
                raise ValueError(f"{path}: invalid position on line {reader.line_num}") from exc
            if position in axes[key]:
                raise ValueError(f"{path}: duplicate position for {key}: {position}")
            axes[key][position] = entry

    ordered = {}
    for key, entries in axes.items():
        name, axis = key
        length = DIMENSIONS[name][0 if axis == "row" else 1]
        positions = range(1, length + 1)
        if set(entries) != set(positions):
            raise ValueError(f"{path}: expected {name} {axis} positions 1 through {length}")
        ordered[key] = [entries[position] for position in positions]
        fields = ["project_id"]
        if not name.startswith("FCA_toy_"):
            fields.append("source_id")
        for field in fields:
            ids = {entry[field] for entry in ordered[key]}
            if "" in ids or len(ids) != length:
                raise ValueError(f"{path}: missing or duplicate {name} {axis} {field}")
    return ordered


def verify_checksums(raw_dir):
    path = raw_dir / "SHA256SUMS"
    checksums = {}
    for line in path.read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9a-fA-F]{64})  ([^/\\]+)", line)
        if not match:
            raise ValueError(f"{path}: invalid checksum line: {line!r}")
        digest, name = match.groups()
        if name not in DIMENSIONS or name in checksums:
            raise ValueError(f"{path}: unexpected or duplicate filename: {name}")
        checksums[name] = digest.lower()
    if checksums.keys() != DIMENSIONS.keys():
        missing = ", ".join(sorted(DIMENSIONS.keys() - checksums.keys()))
        raise ValueError(f"{path}: missing checksums for {missing}")
    for name, expected in checksums.items():
        raw_file = raw_dir / name
        actual = hashlib.sha256(raw_file.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"{raw_file}: SHA-256 mismatch (expected {expected}, got {actual})")


def project(context, statements, rows, columns):
    row_indices = {entry["source_id"]: index for index, entry in enumerate(rows)}
    column_indices = {entry["source_id"]: index for index, entry in enumerate(columns)}
    matrix = [[0] * len(columns) for _ in rows]
    omitted = []
    for statement in statements.splitlines():
        premises, target = statement[1:].split(") ")
        if target not in row_indices:
            raise ValueError(f"id_map.csv: no {context} row for source target {target}")
        row = row_indices[target]
        for premise in premises.split():
            if premise in column_indices:
                matrix[row][column_indices[premise]] = 1
            else:
                omitted.append(
                    (context, rows[row]["project_id"], "", premise, "", "", "omitted premise")
                )
    return matrix, omitted


def count_concepts(matrix):
    attributes = len(matrix[0])
    if attributes > 16:
        raise ValueError(f"concept count requires at most 16 attributes, got {attributes}")
    row_masks = [sum(cell << index for index, cell in enumerate(row)) for row in matrix]
    full_mask = (1 << attributes) - 1
    concepts = 0
    for subset in range(full_mask + 1):
        closure = full_mask
        for row_mask in row_masks:
            if row_mask & subset == subset:
                closure &= row_mask
        # Closed attribute sets correspond one-to-one with formal concepts.
        if closure == subset:
            concepts += 1
    return concepts


def encoding_counts(context, encoding, name, matrix, rows):
    row_count, attributes = len(matrix), len(matrix[0])
    incidences = sum(map(sum, matrix))
    evidence = [row for entry, row in zip(rows, matrix) if entry["project_id"].startswith("E")]
    return (
        context, encoding, name, row_count, attributes, incidences,
        f"{incidences / (row_count * attributes):.6f}", len(evidence),
        sum(map(any, evidence)), count_concepts(matrix),
    )


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode("utf-8")


def generate(raw_dir):
    matrices = {
        name: read_matrix(raw_dir / name, *dimensions)
        for name, dimensions in DIMENSIONS.items()
    }
    ids = read_id_map(raw_dir / "id_map.csv")
    outputs = {}
    diffs = [DIFF_FIELDS]
    counts = [COUNT_FIELDS]

    for context, name, output, statements in CONTEXTS:
        stored = matrices[name]
        rows, columns = ids[name, "row"], ids[name, "column"]
        derived, omitted = project(context, statements, rows, columns)
        outputs[output] = csv_bytes(derived)
        for row_index, row in enumerate(rows):
            for column_index, column in enumerate(columns):
                before = stored[row_index][column_index]
                after = derived[row_index][column_index]
                if before != after:
                    diffs.append((
                        context, row["project_id"], column["project_id"],
                        column["source_id"], before, after, "",
                    ))
        diffs.extend(omitted)
        counts.append(encoding_counts(context, "stored", name, stored, rows))
        counts.append(encoding_counts(context, "source_derived", output, derived, rows))

    outputs["source_diffs.csv"] = csv_bytes(diffs)
    outputs["encoding_counts.csv"] = csv_bytes(counts)
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir", type=Path, default=Path(__file__).resolve().parents[1] / "data",
        help="directory containing raw/ and processed/ (default: repository data/)",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="verify raw checksums and compare generated CSVs without writing",
    )
    args = parser.parse_args()
    raw_dir = args.data_dir / "raw"
    processed_dir = args.data_dir / "processed"
    try:
        if args.check:
            verify_checksums(raw_dir)
        outputs = generate(raw_dir)
        if args.check:
            for name, expected in outputs.items():
                path = processed_dir / name
                if path.read_bytes() != expected:
                    raise ValueError(f"{path}: differs from regenerated output")
            print(f"Verified {len(DIMENSIONS)} raw checksums and {len(outputs)} generated CSVs.")
        else:
            processed_dir.mkdir(parents=True, exist_ok=True)
            for name, content in outputs.items():
                (processed_dir / name).write_bytes(content)
            print(f"Wrote {len(outputs)} CSVs to {processed_dir}.")
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    main()
