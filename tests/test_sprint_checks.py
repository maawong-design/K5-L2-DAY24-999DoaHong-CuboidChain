"""Synthetic positives and controls for the Day 24 sprint rules."""

from pathlib import Path
import math
import unittest

import numpy as np

from scripts.script_eval import load_checks

CHECKS = load_checks(Path(__file__).resolve().parents[1] / "ket-qua" / "checks.py")


def car(**changes):
    return {"id": "1", "cls": "Car", "x": 0.0, "y": 0.0, "z": -0.95,
            "l": 4.4, "w": 1.8, "h": 1.5, "yaw": 0.0, "occluded": False} | changes


def point_cloud():
    x, y = np.meshgrid(np.linspace(-2.1, 2.1, 21), np.linspace(-0.82, 0.82, 11))
    xy = np.column_stack((x.ravel(), y.ravel()))
    body = np.column_stack((xy, np.full(len(xy), -0.5), np.zeros(len(xy))))
    ground = np.column_stack((xy, np.full(len(xy), -1.7), np.zeros(len(xy))))
    return np.vstack((body, ground))


class SprintRulesTest(unittest.TestCase):
    def test_duplicate(self):
        a, b = car(), car(id="2", x=0.1, yaw=math.pi)
        ctx = CHECKS.Context(point_cloud(), [a, b])
        self.assertEqual(CHECKS.rule_duplicate(a, ctx), ["E6"])
        self.assertEqual(CHECKS.rule_duplicate(b, ctx), ["E6"])

    def test_duplicate_controls(self):
        a = car()
        for b in (car(id="2", y=1.8), car(id="2", z=1.0), car(id="2", cls="Truck")):
            with self.subTest(other=b):
                ctx = CHECKS.Context(point_cloud(), [a, b])
                self.assertEqual(CHECKS.rule_duplicate(a, ctx), [])

    def test_heading(self):
        box = car(yaw=math.radians(50))
        self.assertEqual(CHECKS.rule_heading(box, CHECKS.Context(point_cloud(), [box])), ["E1"])

    def test_heading_controls(self):
        for angle in (0, 29, 180, 359):
            with self.subTest(angle=angle):
                box = car(yaw=math.radians(angle))
                self.assertEqual(CHECKS.rule_heading(box, CHECKS.Context(point_cloud(), [box])), [])

    def test_center(self):
        box = car(x=0.55)
        self.assertEqual(CHECKS.rule_center(box, CHECKS.Context(point_cloud(), [box])), ["E7"])

    def test_center_controls(self):
        for offset in (0.0, 0.29):
            with self.subTest(offset=offset):
                box = car(x=offset)
                self.assertEqual(CHECKS.rule_center(box, CHECKS.Context(point_cloud(), [box])), [])
        box = car(x=0.55)
        one_side = point_cloud()[point_cloud()[:, 1] > 0.25]
        self.assertEqual(CHECKS.rule_center(box, CHECKS.Context(one_side, [box])), [])

    def test_heading_and_center_require_enough_isolated_returns(self):
        box = car(x=0.55, yaw=math.radians(50))
        hidden = car(x=0.55, yaw=math.radians(50), occluded=True)
        neighbor = car(id="2", y=1.9)
        for candidate, ctx in (
            (box, CHECKS.Context(point_cloud()[:10], [box])),
            (box, CHECKS.Context(point_cloud(), [box, neighbor])),
            (hidden, CHECKS.Context(point_cloud(), [hidden])),
        ):
            with self.subTest(occluded=candidate["occluded"], boxes=len(ctx.boxes), points=len(ctx.points)):
                self.assertEqual(CHECKS.rule_heading(candidate, ctx), [])
                self.assertEqual(CHECKS.rule_center(candidate, ctx), [])
