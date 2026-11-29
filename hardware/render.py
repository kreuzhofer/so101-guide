"""Render STL files to a shaded PNG for the guide.

Usage (from the repository root):

    uv run --with trimesh --with matplotlib python hardware/render.py OUT.png \
        PART.stl[:COLOR[:DX,DY,DZ[:RX,RY,RZ]]] [PART.stl...] [--view ELEV,AZIM] [--size W,H]

COLOR is a hex colour such as #c0392b. DX,DY,DZ moves the part in millimetres,
RX,RY,RZ rotates it in degrees about X, Y and Z (applied before the move).
Several parts are drawn into one scene. The camera is orthographic.
"""

import argparse
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

BACKGROUND = "#eef1f4"
DEFAULT_COLOR = "#9aa5b1"
LIGHT = np.array([0.35, -0.55, 0.75])


def parse_part(spec: str):
    # Windows drive letters contain a colon, so split from the right.
    path, color, move, rot = spec, DEFAULT_COLOR, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    fields = spec.split(":")
    extras = []
    while len(fields) > 1 and (fields[-1].startswith("#") or "," in fields[-1]):
        extras.insert(0, fields.pop())
    path = ":".join(fields)
    vectors = []
    for item in extras:
        if item.startswith("#"):
            color = item
        else:
            vectors.append(tuple(float(v) for v in item.split(",")))
    if vectors:
        move = vectors[0]
    if len(vectors) > 1:
        rot = vectors[1]
    return path, color, move, rot


def shade(color: str, normals: np.ndarray) -> np.ndarray:
    base = np.array(matplotlib.colors.to_rgb(color))
    light = LIGHT / np.linalg.norm(LIGHT)
    lambert = np.clip(normals @ light, 0.0, 1.0)
    intensity = 0.45 + 0.55 * lambert
    rgb = np.clip(base[None, :] * intensity[:, None] + 0.06 * lambert[:, None] ** 8, 0, 1)
    return np.concatenate([rgb, np.ones((len(rgb), 1))], axis=1)


def crop_to_content(path: str, width: int, height: int) -> None:
    """Crop the empty background, keep the requested aspect ratio, and scale back to the requested size."""
    from PIL import Image, ImageChops

    img = Image.open(path).convert("RGB")
    bg = Image.new("RGB", img.size, BACKGROUND)
    box = ImageChops.difference(img, bg).point(lambda v: 255 if v > 6 else 0).getbbox()
    if not box:
        return
    left, top, right, bottom = box
    cw, ch = right - left, bottom - top
    margin = 0.08
    cw, ch = cw * (1 + 2 * margin), ch * (1 + 2 * margin)
    aspect = width / height
    if cw / ch < aspect:
        cw = ch * aspect
    else:
        ch = cw / aspect
    cx, cy = (left + right) / 2, (top + bottom) / 2
    canvas = Image.new("RGB", (round(cw), round(ch)), BACKGROUND)
    canvas.paste(img.crop(box), (round(cw / 2 - (cx - left)), round(ch / 2 - (cy - top))))
    canvas.resize((width, height), Image.LANCZOS).save(path, optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("parts", nargs="+")
    ap.add_argument("--view", default="28,-58")
    ap.add_argument("--size", default="1200,900")
    args = ap.parse_args()

    elev, azim = (float(v) for v in args.view.split(","))
    width, height = (int(v) for v in args.size.split(","))

    # Render larger than needed; crop_to_content() trims the margin and scales down.
    fig = plt.figure(figsize=(width * 2.5 / 200, height * 2.5 / 200), dpi=200)
    fig.patch.set_facecolor(BACKGROUND)
    ax = fig.add_axes([0, 0, 1, 1], projection="3d")
    ax.set_facecolor(BACKGROUND)
    ax.set_proj_type("ortho")

    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    all_tris, all_colors = [], []
    for spec in args.parts:
        path, color, move, rot = parse_part(spec)
        mesh = trimesh.load_mesh(path)
        for axis, angle in zip(np.eye(3), rot):
            if angle:
                mesh.apply_transform(trimesh.transformations.rotation_matrix(math.radians(angle), axis))
        mesh.apply_translation(move)
        # Long thin triangles break matplotlib's per-face depth sort; split them.
        max_edge = max(mesh.extents.max() / 25, 1.0)
        v, f = trimesh.remesh.subdivide_to_size(mesh.vertices, mesh.faces, max_edge=max_edge, max_iter=12)
        mesh = trimesh.Trimesh(v, f, process=False)
        tris = mesh.vertices[mesh.faces]
        all_tris.append(tris)
        all_colors.append(shade(color, mesh.face_normals))
        lo = np.minimum(lo, mesh.bounds[0])
        hi = np.maximum(hi, mesh.bounds[1])

    # One collection for all parts, so faces of different parts are depth-sorted together.
    coll = Poly3DCollection(
        np.concatenate(all_tris), facecolors=np.concatenate(all_colors), edgecolors=np.concatenate(all_colors), linewidths=0.25
    )
    ax.add_collection3d(coll)

    centre = (lo + hi) / 2
    span = (hi - lo).max() / 2 * 1.08
    ax.set_xlim(centre[0] - span, centre[0] + span)
    ax.set_ylim(centre[1] - span, centre[1] + span)
    ax.set_zlim(centre[2] - span, centre[2] + span)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.savefig(args.out, facecolor=BACKGROUND)
    plt.close(fig)
    crop_to_content(args.out, width, height)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
