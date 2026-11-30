"""Software-shaded preview renders (no GPU, no OpenGL).

Triangulates the B-rep, applies a simple two-light Lambert model and paints the
triangles back-to-front with matplotlib. Interior triangle edges are never
stroked (that made flat faces look faceted); definition comes from a 2 px
silhouette outline taken from the alpha mask instead.
"""

from __future__ import annotations

import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402
from build123d import Shape  # noqa: E402

BASE = (0.80, 0.83, 0.86)
LID = (0.64, 0.70, 0.77)


def _tessellate(shape: Shape, tolerance: float) -> tuple[np.ndarray, np.ndarray]:
    vertices, triangles = shape.tessellate(tolerance)
    pts = np.array([[v.X, v.Y, v.Z] for v in vertices], dtype=float)
    tris = np.asarray(triangles, dtype=np.int64)
    return pts, tris


def _basis(azim: float, elev: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, e = np.radians(azim), np.radians(elev)
    cam = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    right = np.array([-np.sin(a), np.cos(a), 0.0])
    up = np.cross(cam, right)
    return right / np.linalg.norm(right), up / np.linalg.norm(up), cam


def _outline(rgba: np.ndarray, width_px: int = 2, strength: float = 0.45) -> np.ndarray:
    """Darken the 1-2 px rim of the rendered silhouette."""
    mask = Image.fromarray((rgba[:, :, 3] > 96).astype(np.uint8) * 255, "L")
    eroded = mask.filter(ImageFilter.MinFilter(width_px * 2 + 1))
    rim = np.asarray(mask) > 128
    inner = np.asarray(eroded) > 128
    rim &= ~inner
    out = rgba[:, :, :3].astype(float)
    out[rim] *= 1.0 - strength
    rgba[:, :, :3] = np.clip(out, 0, 255).astype(np.uint8)
    return rgba


def render(
    parts: list[dict],
    size: tuple[int, int] = (1600, 1200),
    dpi: int = 200,
    azim: float = -45.0,
    elev: float = 30.0,
    tolerance: float = 0.08,
    explode: float = 0.0,
    background: bool = True,
) -> np.ndarray:
    """Render ``[{shape, color, dz?}, ...]`` and return an RGB(A) array.

    ``explode`` lifts every part after the first one by that many millimetres.
    """
    points: list[np.ndarray] = []
    tri_blocks: list[np.ndarray] = []
    color_blocks: list[np.ndarray] = []
    offset = 0

    for i, part in enumerate(parts):
        pts, tris = _tessellate(part["shape"], tolerance)
        dz = part.get("dz", 0.0) + (explode * i)
        pts = pts + np.array([0.0, 0.0, dz])
        points.append(pts)
        tri_blocks.append(tris + offset)
        color_blocks.append(np.tile(np.array(part.get("color", BASE), dtype=float), (len(pts), 1)))
        offset += len(pts)

    verts = np.vstack(points)
    tris = np.vstack(tri_blocks)
    vertex_colors = np.vstack(color_blocks)

    p0, p1, p2 = verts[tris[:, 0]], verts[tris[:, 1]], verts[tris[:, 2]]
    normals = np.cross(p1 - p0, p2 - p0)
    lengths = np.linalg.norm(normals, axis=1)
    lengths[lengths == 0] = 1.0
    normals /= lengths[:, None]

    key = np.array([0.30, -0.35, 0.89])
    key /= np.linalg.norm(key)
    fill = np.array([-0.60, 0.35, 0.40])
    fill /= np.linalg.norm(fill)

    lambert = 0.30 + 0.62 * np.abs(normals @ key) + 0.14 * np.abs(normals @ fill)
    face_colors = np.clip(vertex_colors[tris[:, 0]] * lambert[:, None], 0.0, 1.0)

    right, up, cam = _basis(azim, elev)
    x = verts @ right
    y = verts @ up
    depth = verts @ cam

    order = np.argsort(depth[tris].mean(axis=1))
    tris = tris[order]
    face_colors = face_colors[order]

    polys = np.stack([np.column_stack([x[t], y[t]]) for t in tris])

    fig = plt.figure(figsize=(size[0] / dpi, size[1] / dpi), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)

    ax.add_collection(
        PolyCollection(
            polys,
            facecolors=face_colors,
            edgecolors="none",
            antialiaseds=True,
        )
    )

    span_x = x.max() - x.min()
    span_y = y.max() - y.min()
    pad = 0.04 * max(span_x, span_y)
    ax.set_xlim(x.min() - pad, x.max() + pad)
    ax.set_ylim(y.min() - pad, y.max() + pad)
    ax.set_aspect("equal")

    fig.canvas.draw()
    image = np.array(fig.canvas.buffer_rgba())
    plt.close(fig)

    image = _outline(image)
    if background:
        alpha = image[:, :, 3:4].astype(float) / 255.0
        rgb = image[:, :, :3].astype(float) * alpha + 255.0 * (1.0 - alpha)
        return np.clip(rgb, 0, 255).astype(np.uint8)
    return image
