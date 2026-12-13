"""Small counterexamples and checks against the reported totals."""

import csv
import json
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree

from reproduce import compare, outputs, partition, read_counts, utilisation


class DistributionTests(unittest.TestCase):
    def test_same_proportions_different_counts(self):
        changes, distance = compare({"a": (1, 2), "b": (2, 4)}, (3, 6))
        self.assertEqual(distance, 0)
        self.assertTrue(all(x == 0 for x in changes.values()))

    def test_disjoint_categories(self):
        _, distance = compare({"a": (0, 4), "b": (1, 0)}, (1, 4))
        self.assertEqual(distance, 1)

    def test_symmetry_and_sign(self):
        left, right = {"a": (2, 5), "b": (1, 1)}, {"a": (5, 2), "b": (1, 1)}
        changes, tv = compare(left, (3, 6))
        reverse, tv_reverse = compare(right, (6, 3))
        self.assertEqual(tv, Fraction(1, 6))
        self.assertEqual(tv_reverse, tv)
        self.assertEqual(changes["a"], -reverse["a"])
        self.assertEqual(sum(changes.values()), 0)

    def test_wrong_denominator(self):
        with self.assertRaisesRegex(ValueError, "counted"):
            compare({"a": (20, 20)}, (21, 20))

    def test_invalid_counts(self):
        for a in (-1, 0.5, True):
            with self.subTest(a=a), self.assertRaises(ValueError):
                compare({"a": (a, 1)}, (1, 1))
        with self.assertRaises(ValueError):
            compare({"a": (0, 1)}, (0, 1))

    def test_duplicate_label(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([
                    ["dimension", "category", "earlier", "current"],
                    ["host", "Example", 1, 3], ["host", "Example", 2, 4]
                ])
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                read_counts(path)


class ReportTests(unittest.TestCase):
    def test_incompatible_overlap(self):
        for values in ((15, 20, 19), (70, 60, 5)):
            with self.assertRaises(ValueError):
                partition(*values)

    def test_cpu_time_is_not_elapsed_time(self):
        self.assertEqual(utilisation(180, 60, 4)["utilisation_pct"], 75)
        with self.assertRaises(ValueError):
            utilisation(20, 0, 2)

    def test_report_values(self):
        report = json.loads(outputs()["summary.json"])
        for key, expected in [("region", 0.73), ("host", 2.76)]:
            self.assertEqual(round(report["composition"][key]["tv_pct"], 2), expected)
        self.assertEqual(report["inference_difference"]["published"]["records"], 101)
        self.assertEqual(report["inference_difference"]["earlier"]["records"], -3)
        self.assertEqual(report["support_partition_pct"], {
            "sh_alrt_only": 16.5, "ufboot_only": 5.4, "both": 31.2, "neither": 46.9
        })
        self.assertEqual(round(report["timing"]["mean_cpus"], 2), 3.70)

    def test_figure_is_valid_svg(self):
        svg = ElementTree.fromstring(outputs()["shifts.svg"])
        self.assertEqual(svg.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(len(svg.findall(".//{*}rect")), 12)


if __name__ == "__main__":
    unittest.main()
