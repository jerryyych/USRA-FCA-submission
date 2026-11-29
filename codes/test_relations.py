import io
from pathlib import Path
import runpy
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from relations import (Proposition, Relation, contradiction_relation,
                       explanation_relation, getScore, printRelationMatrix)
from updated_relations import print_power_set_relations


def printed_lines(function, *args, **kwargs):
    output = io.StringIO()
    with redirect_stdout(output):
        function(*args, **kwargs)
    return output.getvalue().splitlines()


class RelationTests(unittest.TestCase):
    def setUp(self):
        self.hypotheses = Proposition("H", ["a", "b"])
        self.evidence = Proposition("E", ["x", "y"])

    def test_empty_target(self):
        for target in ("()", ""):
            with self.subTest(target=target):
                with self.assertRaisesRegex(ValueError, "exactly one codomain element"):
                    Relation("test", self.hypotheses, self.evidence, [("H1", target)])

    def test_multiple_targets(self):
        with self.assertRaisesRegex(ValueError, "exactly one codomain element"):
            Relation("test", self.hypotheses, self.evidence, [("H1", "E1, E2")])

    def test_unknown_target(self):
        with self.assertRaisesRegex(ValueError, "Unknown codomain element.*E3"):
            Relation("test", self.hypotheses, self.evidence, [("H1", "E3")])

    def test_target_columns(self):
        relation = Relation("test", self.hypotheses, self.evidence,
                            [("H1", "E1"), ("H2", "E2")])
        self.assertEqual(relation.target_columns, [0, 1])
        self.assertEqual(relation.non_zero_cols, {0, 1})
        self.assertEqual(relation.relation_matrix(), [[0, 0], [1, 0], [0, 1], [0, 0]])

    def check_matrix(self, relation, non_zero, headers, row_count, expected_rows):
        header, *lines = printed_lines(printRelationMatrix, relation, non_zero)
        self.assertEqual(header.split(), headers)
        self.assertEqual(len(lines), row_count)
        rows = {}
        for line in lines:
            label, *values = line.rsplit(None, len(headers))
            rows[label] = [int(value) for value in values]
        for label, values in expected_rows.items():
            self.assertEqual(rows[label], values, label)
        return list(rows)

    def test_explanation_matrix(self):
        headers = [f"E{i}" for i in range(1, 9)]
        expected_rows = {
            "H1, H2, H3": [1, 0, 0, 0, 0, 0, 0, 0],
            "H1, H5": [0, 0, 0, 0, 1, 0, 1, 0],
            "H7, H9, H10": [0, 1, 0, 0, 0, 0, 0, 0],
        }
        self.check_matrix(explanation_relation, False, headers, 4096,
                          {**expected_rows, "[]": [0] * 8, "H1": [0] * 8})
        labels = self.check_matrix(explanation_relation, True, headers, 9, expected_rows)
        self.assertEqual(labels[0], "H1, H3")
        self.assertEqual(labels[-1], "H7, H9, H10")

    def test_contradiction_matrix(self):
        headers = [f"H{i}" for i in range(1, 13)]
        self.check_matrix(contradiction_relation, False, headers, 4096, {
            "[]": [0] * 12,
            "H3": [0] * 8 + [1] + [0] * 3,
            "H5": [0] * 11 + [1],
        })
        labels = self.check_matrix(contradiction_relation, True, ["H9", "H12"], 2,
                                   {"H3": [1, 0], "H5": [0, 1]})
        self.assertEqual(labels, ["H3", "H5"])

    def test_empty_relation(self):
        relation = Relation("test", self.hypotheses, self.evidence, [])
        self.check_matrix(relation, False, ["E1", "E2"], 4,
                          {label: [0, 0] for label in ("[]", "H1", "H2", "H1, H2")})
        self.assertEqual(printed_lines(printRelationMatrix, relation, True),
                         ["(empty relation)"])

    def test_joint_and_singleton_scores(self):
        singleton = Relation("test", self.hypotheses, self.evidence, [("H1", "E1")])
        joint = Relation("test", self.hypotheses, self.evidence, [("H1, H2", "E1")])
        self.assertEqual(getScore(singleton), 0.25)
        self.assertEqual(getScore(joint), getScore(singleton))


class SignedRelationTests(unittest.TestCase):
    def test_pair_in_both_lists(self):
        for skip_zeros in (False, True):
            with self.subTest(skip_zeros=skip_zeros):
                with self.assertRaisesRegex(ValueError, r"Pair .*'H1'.*'H2'.*'E1'.*both"):
                    print_power_set_relations(["H1", "H2", "E1"],
                                              [({"H1", "H2"}, "E1")],
                                              [(["H2", "H1"], "E1")], skip_zeros)

    def test_sorted_sparse_output_without_power_set(self):
        with patch("updated_relations.PowerSet", side_effect=AssertionError):
            lines = printed_lines(print_power_set_relations, ["H2", "H1", "E2", "E1"],
                                  [(["H2", "H1"], "E2"), ({"H2"}, "E1")],
                                  [({"H1", "H2"}, "E1")], skip_zeros=True)
        self.assertEqual(lines, [
            "(({'H1', 'H2'}, 'E1'), -1)",
            "(({'H1', 'H2'}, 'E2'), 1)",
            "(({'H2'}, 'E1'), 1)",
        ])

    def test_sorted_full_output(self):
        lines = printed_lines(print_power_set_relations, ["H2", "H1"], [], [])
        self.assertEqual(len(lines), 8)
        self.assertEqual(lines[0], "((set(), 'H2'), 0)")
        self.assertEqual(lines[-1], "(({'H1', 'H2'}, 'H1'), 0)")

    def test_unknown_subset_member(self):
        with self.assertRaisesRegex(ValueError, "Unknown subset members.*H3"):
            print_power_set_relations(["H1", "E1"], [({"H3"}, "E1")], [], skip_zeros=True)

    def test_builtin_example(self):
        script = Path(__file__).with_name("updated_relations.py")
        lines = printed_lines(runpy.run_path, str(script), run_name="__main__")
        self.assertEqual(len(lines), 12)
        self.assertEqual(sum(line.endswith(", 1)") for line in lines), 10)
        self.assertEqual(sum(line.endswith(", -1)") for line in lines), 2)


if __name__ == "__main__":
    unittest.main()
