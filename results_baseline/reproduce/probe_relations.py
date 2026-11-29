"""Record the existing relation utility's behavior on representative inputs."""

import ast
import contextlib
import csv
import importlib
import io
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "codes"))
relations = importlib.import_module("relations")
signed = importlib.import_module("updated_relations")


def observe(function, *args, **kwargs):
    capture = io.StringIO()
    try:
        with contextlib.redirect_stdout(capture):
            function(*args, **kwargs)
    except (IndexError, ValueError) as error:
        return capture.getvalue(), f"{type(error).__name__}: {error}"
    return capture.getvalue(), None


hypotheses = relations.Proposition("H", ["first", "second"])
evidence = relations.Proposition("E", ["target", "final"])


def tiny(premises, target):
    return relations.Relation("Explanation", hypotheses, evidence, [(premises, target)])


results = {}
examples = {}
for key, relation in (
    ("explanation", relations.explanation_relation),
    ("contradiction", relations.contradiction_relation),
    ("empty", relations.Relation("Empty", hypotheses, evidence, [])),
):
    matrix = relation.relation_matrix()
    case = {
        "matrix_rows": len(matrix), "matrix_columns": len(matrix[0]),
        "matrix_ones": sum(map(sum, matrix)), "score": float(relations.getScore(relation)),
        "nonzero_columns_as_stored_one_based": sorted(relation.non_zero_cols),
    }
    for nonzero in (False, True):
        mode = "nonzero" if nonzero else "full"
        output, error = observe(relations.printRelationMatrix, relation, non_zero=nonzero)
        lines = output.splitlines()
        marked = sum(sum(x == "1" for x in line.split()) for line in lines[1:])
        case[mode] = {
            "heading_tokens": lines[0].split() if lines else None,
            "printed_rows": max(0, len(lines) - 1),
            "printed_ones": marked,
            "error": error,
        }
        examples[f"{key}_{mode}"] = "\n".join(lines[:6])
    results[key] = case

results["score_probes"] = {
    "singleton_H1_to_E1": float(relations.getScore(tiny("H1", "E1"))),
    "joint_H1_H2_to_E1": float(relations.getScore(tiny("H1,H2", "E1"))),
}
results["target_probes"] = {"empty_target_matrix_row": tiny("H1", "()").relation_matrix()[1]}
try:
    multiple = tiny("H1", "E1,E2")
    results["target_probes"]["multiple_target_constructed"] = True
    multiple.relation_matrix()
except (IndexError, ValueError) as error:
    results["target_probes"]["multiple_target_error"] = f"{type(error).__name__}: {error}"

pair = [({"H1", "H2"}, "E1")]
for nonzero in (False, True):
    mode = "nonzero" if nonzero else "full"
    output, error = observe(signed.print_power_set_relations, ["H1", "H2", "E1"], pair, pair, skip_zeros=nonzero)
    examples["signed_conflict_" + mode] = output.rstrip()
    results["signed_conflict_" + mode] = {
        "printed_lines": len(output.splitlines()),
        "overlapping_pair_output": next(line for line in output.splitlines() if line.endswith(", 1)")),
        "error": error,
    }

# Load the three literal inputs from the shipped example without its dense print call.
tree = ast.parse(Path(signed.__file__).read_text())
example = next(node for node in tree.body if isinstance(node, ast.If))
items, positive, negative = [ast.literal_eval(node.value) for node in example.body[:3]]
print("Running the unchanged signed function on all 20 built-in labels", flush=True)
output, error = observe(signed.print_power_set_relations, items, positive, negative, skip_zeros=True)
examples["signed_builtin_nonzero"] = output.rstrip()
results["signed_builtin_nonzero"] = {
    "labels": len(items), "candidate_pairs": len(items) * 2 ** len(items),
    "printed_lines": len(output.splitlines()), "error": error,
}

# Compare stored combustion entries with the current positive relation list.
differences = []
for context in ("OH", "PH"):
    with (root / "data" / "raw" / f"FCA_{context}.csv").open(encoding="utf-8-sig") as handle:
        for number, row in enumerate(csv.reader(handle), 1):
            evidence_id = f"E{number}"
            current = {f"{context}{i}" for i, x in enumerate(row, 1) if x == "1"}
            projected = {
                item for subset, target in positive if target == evidence_id
                for item in subset if item.startswith(context)
            }
            if current != projected:
                differences.append({
                    "context": context, "row": evidence_id,
                    "stored_only": " ".join(sorted(current - projected)),
                    "relation_list_only": " ".join(sorted(projected - current)),
                })
results["stored_vs_relation_list_combustion"] = differences

(out / "relation_observations.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
(out / "relation_output_examples.txt").write_text(
    "\n\n".join(f"[{key}]\n{value}" for key, value in examples.items()) + "\n",
    encoding="utf-8",
)

