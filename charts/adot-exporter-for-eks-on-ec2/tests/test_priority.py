"""Render checks for collector scheduling; requires Helm and PyYAML."""

import pathlib
import subprocess
import unittest

import yaml


CHART = pathlib.Path(__file__).resolve().parents[1]


def render(*args):
    output = subprocess.check_output(
        ["helm", "template", "collector", str(CHART), *args], text=True
    )
    return next(
        document
        for document in yaml.safe_load_all(output)
        if document and document.get("kind") == "DaemonSet"
    )


class CollectorPriorityTests(unittest.TestCase):
    def test_default_preserves_unspecified_priority(self):
        self.assertNotIn("priorityClassName", render()["spec"]["template"]["spec"])

    def test_priority_changes_only_pod_priority(self):
        baseline = render()
        configured = render(
            "--set-string", "adotCollector.daemonSet.priorityClassName=medium"
        )
        spec = configured["spec"]["template"]["spec"]
        self.assertEqual(spec.pop("priorityClassName", None), "medium")
        self.assertEqual(configured, baseline)


if __name__ == "__main__":
    unittest.main()
