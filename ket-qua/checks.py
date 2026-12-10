"""Flag cuboids for review using a local VF point cloud and a snapshot CSV."""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.prelabel import bev_iou

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}


VEHICLE_CLASSES = {"Car", "Truck", "Bus"}


class Context:
    def __init__(self, points, boxes):
        self.points = points
        self.boxes = boxes
        self._vehicle_points = {}

    def footprint(self, box):
        dx = self.points[:, 0] - box["x"]
        dy = self.points[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in_box(self, box):
        u, v = self.footprint(box)
        z = self.points[:, 2]
        return self.points[(u <= box["l"] / 2) & (v <= box["w"] / 2)
                           & (abs(z - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = self.points[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def size_range(self, cls):
        return tuple((low * 0.85, high * 1.15) for low, high in SIZES[cls])

    def neighbors(self, box, radius):
        return [other for other in self.boxes if other["id"] != box["id"]
                and math.hypot(other["x"] - box["x"], other["y"] - box["y"]) <= radius]


    def isolated_vehicle_points(self, box):
        """Return XY returns above the bottom, avoiding footprints shared with neighbors."""
        if box["id"] in self._vehicle_points:
            return self._vehicle_points[box["id"]]

        points = np.empty((0, 2))
        if box["cls"] in VEHICLE_CLASSES and not box["occluded"]:
            radius = math.hypot(box["l"], box["w"]) / 2 + 0.5
            isolated = all(
                math.hypot(box["x"] - other["x"], box["y"] - other["y"])
                > radius + math.hypot(other["l"], other["w"]) / 2
                for other in self.boxes if other["id"] != box["id"]
            )
            if isolated:
                xy = self.points[:, :2] - (box["x"], box["y"])
                height = self.points[:, 2] - (box["z"] - box["h"] / 2)
                keep = ((np.einsum("ij,ij->i", xy, xy) <= radius ** 2)
                        & (height >= 0.25) & (height <= box["h"] + 0.10))
                points = xy[keep]

        self._vehicle_points[box["id"]] = points
        return points


def rule_day(box, ctx):
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    return ["E2"] if ground is not None and abs(bottom - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = ctx.size_range(box["cls"])
    return ["E3"] if any(not low <= box[axis] <= high
                          for axis, (low, high) in zip(("l", "w", "h"), bounds)) else []


def rule_pts(box, ctx):
    # Few points are a reason to inspect E6, including when a real object is occluded.
    return ["E6"] if len(ctx.points_in_box(box)) < 5 else []


def rule_duplicate(box, ctx):
    """Flag same-class pairs whose vertical extent and footprint nearly coincide."""
    bottom = box["z"] - box["h"] / 2
    top = box["z"] + box["h"] / 2
    for other in ctx.boxes:
        if other["id"] == box["id"] or other["cls"] != box["cls"]:
            continue
        other_bottom = other["z"] - other["h"] / 2
        other_top = other["z"] + other["h"] / 2
        overlap = min(top, other_top) - max(bottom, other_bottom)
        if overlap >= 0.70 * min(box["h"], other["h"]) and bev_iou(box, other) >= 0.65:
            return ["E6"]
    return []


def rule_heading(box, ctx):
    """Flag an acute axis disagreement. Point geometry cannot distinguish front from rear."""
    points = ctx.isolated_vehicle_points(box)
    if len(points) < 35 or box["l"] < 1.6 * box["w"]:
        return []

    eigenvalues, basis = np.linalg.eigh(np.cov(points, rowvar=False))
    if eigenvalues[0] <= 1e-6 or eigenvalues[1] < 4 * eigenvalues[0]:
        return []

    low, high = np.quantile(points @ basis, [0.05, 0.95], axis=0)
    across, along = high - low
    if not (0.65 * box["l"] <= along <= 1.15 * box["l"]
            and 0.30 * box["w"] <= across <= 1.15 * box["w"]):
        return []

    principal = basis[:, 1]
    heading = (math.cos(box["yaw"]), math.sin(box["yaw"]))
    return ["E1"] if abs(principal @ heading) < math.cos(math.radians(30)) - 1e-9 else []


def rule_center(box, ctx):
    """Flag an offset when robust point bounds span roughly the labelled dimensions."""
    points = ctx.isolated_vehicle_points(box)
    if len(points) < 50:
        return []

    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    local = points @ np.array([[c, -s], [s, c]])
    size = np.array([box["l"], box["w"]])
    low, high = np.quantile(local, [0.05, 0.95], axis=0)
    span = high - low
    if np.any(span < size * 0.75) or np.any(span > size * 1.15):
        return []

    center = (low + high) / 2
    beyond_face = np.maximum(high, -low) - size / 2
    return ["E7"] if np.any((abs(center) > 0.30) & (beyond_face > 0.15)) else []


def load_snapshot(path):
    boxes = {}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        for row in reader:
            f, ident = row["frame"], row["id"]
            key = f, ident
            box = {k: float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if (key in seen or not ident or row["class"] not in SIZES
                    or not all(map(math.isfinite, box.values()))
                    or min(box["l"], box["w"], box["h"]) <= 0
                    or row["occluded"] not in {"0", "1"}):
                raise ValueError(f"{path}:{reader.line_num}: hộp không hợp lệ hoặc trùng ID")
            seen.add(key)
            if math.hypot(box["x"], box["y"]) <= 50:
                boxes.setdefault(f, []).append(dict(box, frame=f, id=ident, cls=row["class"],
                                                    occluded=row["occluded"] == "1"))
    return boxes


def load_points(data_dir, frame):
    match = re.fullmatch(r"s(\d{2})f(\d{2})", frame)
    if match is None:
        raise ValueError(f"Frame không hợp lệ: {frame}")
    seq, idx = match.groups()
    files = sorted((data_dir / f"sequence_{seq}" / "lidar").glob("*.bin"))
    if int(idx) >= len(files):
        raise ValueError(f"Không tìm thấy BIN VF cho {frame}")
    path = files[int(idx)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError(f"{path}: kích thước BIN không hợp lệ")
    return np.fromfile(path, dtype="<f4").reshape(-1, 4)


def compare_flags(flags, boxes, audit):
    """Quick check on one snapshot. Only meaningful when the audit errors still exist in it;
    on a K2 snapshot they were already fixed, so recall would be near zero by construction."""
    comparable = {(box["frame"], box["id"]) for frame in boxes.values() for box in frame}
    with audit.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        if not {"frame", "box_id", "ma_loi"} <= set(rows.fieldnames or ()):
            raise ValueError("Nhật ký thiếu frame, box_id hoặc ma_loi")
        keys = {(r["frame"], r["box_id"], r["ma_loi"]) for r in rows if r["ma_loi"]}
    observed = {key for key in keys if key[:2] in comparable}
    raised = {(f, ident, code) for f, ident, code, _ in flags}
    hits = len(observed & raised)
    return {"khop": hits, "audit_so_duoc": len(observed), "audit_ngoai_mau": len(keys - observed),
            "co_duy_nhat": len(raised), "recall": hits / len(observed) if observed else None,
            "precision": hits / len(raised) if raised else None}


def write_flags(handle, flags):
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("frame", "box_id", "ma_loi", "luat"))
    writer.writerows(flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--audit", type=Path,
                        help="Chỉ để thử nhanh trên MỘT snapshot chưa sửa. Recall/precision cho báo cáo: "
                             "dùng scripts/script_eval.py (chạy trên snapshot T và K1, không phải K2)")
    parser.add_argument("--out", type=Path, help="Ghi cờ CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    rules = [(f"R_{name[5:].upper()}", rule) for name, rule in globals().items()
             if name.startswith("rule_") and callable(rule)]
    try:
        boxes = load_snapshot(args.snapshot)
        flags = []
        for frame, rows in boxes.items():
            ctx = Context(load_points(args.data_vf, frame), rows)
            for box in rows:
                for label, rule in rules:
                    flags.extend((frame, box["id"], code, label) for code in rule(box, ctx))
        summary = {"cuboid": sum(map(len, boxes.values())), "co": len(flags)}
        if args.audit:
            summary.update(compare_flags(flags, boxes, args.audit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as handle:
            write_flags(handle, flags)
    else:
        write_flags(sys.stdout, flags)
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
