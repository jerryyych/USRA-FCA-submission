import argparse
import csv
import io
import itertools
import math
import re
from pathlib import Path

import nbformat

parser = argparse.ArgumentParser(description="Verify the baseline against the original checkout.")
parser.add_argument("--write-comparison", action="store_true")
args = parser.parse_args()
baseline = Path("results_baseline")


def read(name):
    with (baseline / name).open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def key(row):
    return row["context"], row["scope"]


metrics = {key(row): row for row in read("metrics.csv")}
native = {key(row): row for row in read("r_metrics.csv")}
concepts = read("concepts.csv")
native_concepts = read("r_concepts.csv")
edges = read("cover_edges.csv")

for record in read("inputs.csv"):
    case = record["context"]
    path = baseline / "raw" / record["file"]
    assert path.read_bytes() == (Path("data/raw") / path.name).read_bytes()
    with path.open(encoding="utf-8-sig") as source:
        matrix = [[int(cell) for cell in row] for row in csv.reader(source)]
    for case_scope, row in metrics.items():
        if case_scope[0] != case:
            continue
        row_ids = record["row_ids"].split()[:int(row["rows"])]
        attrs = record["column_ids"].split()
        evidence = {
            row_id: {name for name, value in zip(attrs, incidences, strict=True) if value}
            for row_id, incidences in zip(row_ids, matrix[:len(row_ids)], strict=True)
        }
        expected = set()
        for n in range(len(attrs) + 1):
            for part in itertools.combinations(attrs, n):
                extent = frozenset(k for k, v in evidence.items() if set(part) <= v)
                intent = frozenset(set(attrs).intersection(*(evidence[k] for k in extent)))
                expected.add((extent, intent))
        listed = {
            c["concept"]: (frozenset(c["extent"].split()), frozenset(c["intent"].split()))
            for c in concepts if key(c) == case_scope
        }
        assert expected == set(listed.values())
        expected_edges = {
            (lo, hi) for lo, (a, _) in listed.items() for hi, (b, _) in listed.items()
            if a < b and not any(a < x < b for x, _ in listed.values())
        }
        listed_edges = {(e["lower"], e["upper"]) for e in edges if key(e) == case_scope}
        assert expected_edges == listed_edges
        assert len(listed) == int(row["concept_count"])
        assert len(listed_edges) == int(row["cover_edge_count"])
        assert 0 <= float(row["attribute_entropy_bits"]) <= len(attrs)
        r = native[case_scope]
        for field in ["rows", "attributes", "incidences", "density", "evidence_covered",
                      "evidence_rows", "all_rows_covered"]:
            assert math.isclose(float(row[field]), float(r[field]), rel_tol=0, abs_tol=1e-12)
        row_probabilities = [len(members) / len(attrs) for members in evidence.values()]
        row_entropy = -sum(q * math.log2(q) for p in row_probabilities for q in (p, 1 - p) if q)
        assert math.isclose(row_entropy, float(r["legacy_attribute_entropy_bits"]), rel_tol=0, abs_tol=1e-12)
        if case == "toy_good":
            assert r["fcaR_size"] == "10"
            assert int(row["concept_count"]) == 1
            assert math.isclose(float(r["legacy_extent_entropy_bits"]), math.log2(10))
            assert r["membership_arrays_aligned"] == "FALSE"
        else:
            direct = {(frozenset(c["extent"].split()), frozenset(c["intent"].split()))
                      for c in native_concepts if key(c) == case_scope}
            assert direct == expected
            assert r["membership_arrays_aligned"] == "TRUE"
            assert math.isclose(float(row["extent_entropy_bits"]),
                                float(r["legacy_extent_entropy_bits"]), rel_tol=0, abs_tol=1e-12)

source = (baseline / "writeup" / "FCA_paper.tex").read_text(encoding="utf-8")
for suffix, tag in (("OH", "O"), ("PH", "P")):
    match = re.search(r"I_" + tag + r" <- matrix\(c\((.*?)\), nrow=8", source, re.S)
    values = re.findall(r"\b[01]\b", re.sub(r"#.*", "", match[1]))
    with (baseline / "raw" / f"FCA_{suffix}.csv").open(encoding="utf-8-sig") as handle:
        assert values == list(itertools.chain.from_iterable(csv.reader(handle)))

field_names = {
    "Lattice size": ("concept_count", "fcaR_size"),
    "Context density": ("density", "density"),
    "Attribute Entropy": ("attribute_entropy_bits", "legacy_attribute_entropy_bits"),
    "Context Extent Entropy": ("extent_entropy_bits", "legacy_extent_entropy_bits"),
}
archives = baseline / "writeup"
path = archives / "active-as-saved.ipynb"
notebook = nbformat.read(path, as_version=4)

def notebook_values(book):
    values = {}
    for i, pair in [(11, ("oxygen", "phlogiston")), (15, ("peyer_guilt", "peyer_innocence"))]:
        observations = []
        for output in book.cells[i].outputs:
            text = output.get("data", {}).get("text/plain", "")
            m = re.search(r'"([^"]+): (\d+(?:\.\d+)?)"', text)
            if m:
                observations.append(m.groups())
        assert len(observations) == 8
        for case, chunk in zip(pair, (observations[:4], observations[4:]), strict=True):
            for name, value in chunk:
                values[case, name] = value
    return values

expected = notebook_values(notebook)
output_path = archives / "active-rerun.ipynb"
rerun = nbformat.read(output_path, as_version=4)
actual = notebook_values(rerun)
assert [c.source for c in notebook.cells] == [c.source for c in rerun.cells]
assert expected == actual

file = io.StringIO()
w = csv.writer(file, lineterminator="\n")
w.writerow(["context", "scope", "metric", "saved_notebook", "native_r", "rerun_notebook",
            "reference", "saved_agrees_with_reference_at_display_precision"])
for (case, name), saved in expected.items():
    field, rfield = field_names[name]
    case_scope = case, "full"
    r = native[case_scope][rfield]
    precision = len(saved.partition(".")[2])
    assert format(float(r), f".{precision}f") == saved
    ref = metrics[case_scope][field]
    w.writerow([case, "full", name, saved, r, actual.get((case, name), ""), ref,
                format(float(ref), f".{precision}f") == saved])
comparison = baseline / "writeup-comparison.csv"
if args.write_comparison:
    comparison.write_text(file.getvalue(), encoding="utf-8", newline="")
else:
    assert comparison.read_text(encoding="utf-8") == file.getvalue()

print("Six archived inputs match the repository bytes.")
print("All eight reference lattices and their cover edges match independent enumeration.")
print("R memberships and extent entropy agree for seven aligned cases.")
print("The toy-good R array mismatch and its reported size and extent entropy were reproduced.")
print("The sixteen saved notebook values agree with the unchanged R script at displayed precision.")
print("The manuscript matrices match the raw combustion CSVs.")
print("The clean notebook rerun preserved all cell sources and reproduced all sixteen saved values.")

