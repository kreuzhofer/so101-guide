"""Printable task kit for the SO-101 training chapters: four objects and two buckets.

Run from the repository root:

    uv run --with cadquery python hardware/task-kit/task_kit.py

It writes one STL and one STEP file per part into hardware/task-kit/stl/ and
hardware/task-kit/step/. All sizes are in millimetres and can be changed below.
"""

from pathlib import Path

import cadquery as cq

OUT = Path(__file__).resolve().parent

# --- Objects -----------------------------------------------------------------
# Every object is at most 40 mm wide and offers at least one pair of parallel
# faces 30 mm or less apart, so the stock SO-101 jaw can close on it.

CUBE = 30.0            # edge length
CUBE_CHAMFER = 1.5

CYL_D = 30.0           # diameter
CYL_H = 40.0           # height, stands upright
CYL_CHAMFER = 1.5

CROSS_SPAN = 40.0      # overall width of the plus sign
CROSS_ARM = 14.0       # width of each arm
CROSS_H = 25.0
CROSS_CHAMFER = 1.0

RING_OD = 40.0
RING_ID = 20.0
RING_H = 20.0
RING_CHAMFER = 1.0

# --- Buckets -----------------------------------------------------------------
BUCKET_W = 110.0       # outer width and depth of the bin
BUCKET_H = 50.0        # height of the bin above the flange
BUCKET_WALL = 2.4
BUCKET_FLOOR = 2.0
BUCKET_CORNER = 10.0   # outer corner radius
FLANGE = 12.0          # foot flange around the bin, for tape or screws
FLANGE_T = 3.0
FLANGE_HOLE = 4.5      # clearance hole for M4 or a wood screw


def cube() -> cq.Workplane:
    return cq.Workplane("XY").box(CUBE, CUBE, CUBE, centered=(True, True, False)).edges().chamfer(CUBE_CHAMFER)


def cylinder() -> cq.Workplane:
    return (
        cq.Workplane("XY")
        .circle(CYL_D / 2)
        .extrude(CYL_H)
        .faces(">Z or <Z")
        .edges()
        .chamfer(CYL_CHAMFER)
    )


def cross() -> cq.Workplane:
    bar_x = cq.Workplane("XY").box(CROSS_SPAN, CROSS_ARM, CROSS_H, centered=(True, True, False))
    bar_y = cq.Workplane("XY").box(CROSS_ARM, CROSS_SPAN, CROSS_H, centered=(True, True, False))
    return bar_x.union(bar_y).faces(">Z or <Z").edges().chamfer(CROSS_CHAMFER)


def ring() -> cq.Workplane:
    return (
        cq.Workplane("XY")
        .circle(RING_OD / 2)
        .circle(RING_ID / 2)
        .extrude(RING_H)
        .faces(">Z or <Z")
        .edges()
        .chamfer(RING_CHAMFER)
    )


def bucket() -> cq.Workplane:
    flange_w = BUCKET_W + 2 * FLANGE
    foot = (
        cq.Workplane("XY")
        .rect(flange_w, flange_w)
        .extrude(FLANGE_T)
        .edges("|Z")
        .fillet(BUCKET_CORNER + FLANGE / 2)
    )
    d = (BUCKET_W + FLANGE) / 2  # holes in the middle of each flange side
    holes = (
        cq.Workplane("XY")
        .pushPoints([(0, d), (0, -d), (d, 0), (-d, 0)])
        .circle(FLANGE_HOLE / 2)
        .extrude(FLANGE_T)
    )
    outer = (
        cq.Workplane("XY")
        .rect(BUCKET_W, BUCKET_W)
        .extrude(BUCKET_H)
        .edges("|Z")
        .fillet(BUCKET_CORNER)
    )
    inner_w = BUCKET_W - 2 * BUCKET_WALL
    inner = (
        cq.Workplane("XY")
        .workplane(offset=BUCKET_FLOOR)
        .rect(inner_w, inner_w)
        .extrude(BUCKET_H)
        .edges("|Z")
        .fillet(BUCKET_CORNER - BUCKET_WALL)
    )
    body = foot.union(outer).cut(inner).cut(holes)
    return body.faces(">Z").edges().fillet(0.8)


PARTS = {
    "object_cube": cube,
    "object_cylinder": cylinder,
    "object_cross": cross,
    "object_ring": ring,
    "bucket": bucket,
}


def main() -> None:
    (OUT / "stl").mkdir(exist_ok=True)
    (OUT / "step").mkdir(exist_ok=True)
    for name, build in PARTS.items():
        part = build()
        cq.exporters.export(part, str(OUT / "stl" / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
        cq.exporters.export(part, str(OUT / "step" / f"{name}.step"))
        bb = part.val().BoundingBox()
        print(f"{name:16s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm  volume {part.val().Volume() / 1000:6.1f} cm3")


if __name__ == "__main__":
    main()
