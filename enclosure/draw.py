"""Dimensioned A3 drawing sheet (PDF + PNG) built with matplotlib.

The views are derived from the same :class:`~enclosure.spec.Spec` numbers the
B-rep is built from, so the drawing and the STEP file can never drift apart.
"""

from __future__ import annotations

import datetime as _dt

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

from .spec import Spec  # noqa: E402

MM = 1.0 / 25.4
INK = "#161616"
SOFT = "#5a5a5a"
ACCENT = "#1f4e79"
FS = 6.0


def _new_sheet() -> plt.Figure:
    fig = plt.figure(figsize=(420 * MM, 297 * MM))
    fig.patch.set_facecolor("white")
    fig.add_artist(
        Rectangle(
            (8 / 420, 8 / 297),
            404 / 420,
            281 / 297,
            transform=fig.transFigure,
            fill=False,
            lw=1.1,
            ec=INK,
        )
    )
    return fig


def _axes_mm(fig: plt.Figure, x: float, y: float, w: float, h: float):
    ax = fig.add_axes([x / 420, y / 297, w / 420, h / 297])
    ax.set_axis_off()
    return ax


def _rounded(width: float, length: float, radius: float, **kw):
    if radius <= 0.05:
        return Rectangle((-width / 2, -length / 2), width, length, **kw)
    return FancyBboxPatch(
        (-width / 2, -length / 2),
        width,
        length,
        boxstyle=f"round,pad=0,rounding_size={radius:.3f}",
        mutation_scale=1.0,
        **kw,
    )


def _dim_h(ax, x1, x2, y, label, ext_from=None, fs=FS):
    ax.annotate(
        "",
        xy=(x1, y),
        xytext=(x2, y),
        arrowprops=dict(
            arrowstyle="<|-|>", lw=0.45, color=INK, shrinkA=0, shrinkB=0, mutation_scale=4.5
        ),
    )
    if ext_from is not None:
        for x in (x1, x2):
            ax.plot([x, x], [ext_from, y], lw=0.28, color=SOFT, solid_capstyle="butt")
    ax.text((x1 + x2) / 2, y + 1.0, label, ha="center", va="bottom", fontsize=fs, color=INK)


def _dim_v(ax, y1, y2, x, label, ext_from=None, fs=FS):
    ax.annotate(
        "",
        xy=(x, y1),
        xytext=(x, y2),
        arrowprops=dict(
            arrowstyle="<|-|>", lw=0.45, color=INK, shrinkA=0, shrinkB=0, mutation_scale=4.5
        ),
    )
    if ext_from is not None:
        for y in (y1, y2):
            ax.plot([ext_from, x], [y, y], lw=0.28, color=SOFT, solid_capstyle="butt")
    ax.text(x - 1.2, (y1 + y2) / 2, label, ha="center", va="center", rotation=90,
            fontsize=fs, color=INK)


def _leader(ax, xy, xytext, text, fs=FS, ha="left"):
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        fontsize=fs,
        color=INK,
        ha=ha,
        va="center",
        arrowprops=dict(arrowstyle="-", lw=0.4, color=INK, shrinkA=2, shrinkB=2,
                        connectionstyle="arc3,rad=0"),
    )


def _top_view(ax, spec: Spec) -> None:
    e = spec.enclosure
    ow, ol = spec.outer_width, spec.outer_length
    iw, il = spec.interior_width, spec.interior_length
    pad = 24
    ax.set_xlim(-ow / 2 - pad, ow / 2 + pad)
    ax.set_ylim(-ol / 2 - pad, ol / 2 + pad)
    ax.set_aspect("equal")
    ax.set_axis_off()

    # centre lines
    ax.plot([-ow / 2 - 7, ow / 2 + 7], [0, 0], lw=0.35, color=SOFT, ls=(0, (10, 3, 2, 3)))
    ax.plot([0, 0], [-ol / 2 - 7, ol / 2 + 7], lw=0.35, color=SOFT, ls=(0, (10, 3, 2, 3)))

    ax.add_patch(_rounded(iw, il, spec.interior_radius, fill=False, ec=SOFT, lw=0.5,
                          ls=(0, (5, 2.5))))
    ax.add_patch(_rounded(ow, ol, e.corner_radius, fill=False, ec=INK, lw=1.5))

    for cx, cy in spec.boss_centers:
        ax.add_patch(Circle((cx, cy), spec.boss_radius, fill=False, ec=INK, lw=0.7))
        ax.add_patch(Circle((cx, cy), e.screw_pilot_diameter / 2, fill=False, ec=SOFT,
                            lw=0.4, ls=(0, (2, 1.5))))

    for x, y in spec.board.mounting_holes:
        ax.add_patch(Circle((x, y), e.standoff_diameter / 2, fill=False, ec=INK, lw=0.7))
        ax.add_patch(Circle((x, y), e.screw_pilot_diameter / 2, fill=False, ec=SOFT,
                            lw=0.4, ls=(0, (2, 1.5))))

    # cut openings: erase the wall band, then outline the opening
    markers: dict[str, list[list[float]]] = {}
    for idx, cut in enumerate(spec.cutouts):
        w, _h = spec.cutout_size(cut)
        if cut.wall in ("+X", "-X"):
            x0 = iw / 2 if cut.wall == "+X" else -ow / 2
            ax.add_patch(Rectangle((x0, cut.offset - w / 2), e.wall, w, facecolor="white",
                                   edgecolor=INK, lw=0.9, zorder=4))
        else:
            y0 = il / 2 if cut.wall == "+Y" else -ol / 2
            ax.add_patch(Rectangle((cut.offset - w / 2, y0), w, e.wall, facecolor="white",
                                   edgecolor=INK, lw=0.9, zorder=4))
        markers.setdefault(cut.wall, []).append([idx, cut.offset, cut.offset])

    # push overlapping markers apart so stacked connectors stay readable
    for wall, items in markers.items():
        items.sort(key=lambda t: t[1])
        for i in range(1, len(items)):
            if items[i][2] - items[i - 1][2] < 6.0:
                items[i][2] = items[i - 1][2] + 6.0
        for idx, anchor, m in items:
            if wall == "+X":
                lx, ly = ow / 2 + 6, m
                ax.plot([ow / 2, lx - 2.6], [anchor, ly], lw=0.3, color=SOFT, zorder=3)
            elif wall == "-X":
                lx, ly = -ow / 2 - 6, m
                ax.plot([-ow / 2, lx + 2.6], [anchor, ly], lw=0.3, color=SOFT, zorder=3)
            elif wall == "+Y":
                lx, ly = m, ol / 2 + 6
                ax.plot([anchor, lx], [ol / 2, ly - 2.6], lw=0.3, color=SOFT, zorder=3)
            else:
                lx, ly = m, -ol / 2 - 6
                ax.plot([anchor, lx], [-ol / 2, ly + 2.6], lw=0.3, color=SOFT, zorder=3)
            ax.add_patch(Circle((lx, ly), 2.6, facecolor="white", edgecolor=INK, lw=0.6,
                                zorder=5))
            ax.text(lx, ly, "ABCDEFGH"[int(idx) % 8], ha="center", va="center", fontsize=5.2,
                    color=INK, zorder=6)

    # dimensions
    _dim_h(ax, -ow / 2, ow / 2, -ol / 2 - 13, f"{ow:.1f}", ext_from=-ol / 2)
    _dim_v(ax, -ol / 2, ol / 2, -ow / 2 - 13, f"{ol:.1f}", ext_from=-ow / 2)

    holes = spec.board.mounting_holes
    if len(holes) >= 2:
        xs = [h[0] for h in holes]
        ys = [h[1] for h in holes]
        _dim_h(ax, min(xs), max(xs), ol / 2 + 13, f"{max(xs) - min(xs):.1f}", ext_from=ol / 2)
        _dim_v(ax, min(ys), max(ys), ow / 2 + 13, f"{max(ys) - min(ys):.1f}", ext_from=ow / 2)
        i = holes[0]
        _leader(
            ax,
            (i[0] + e.standoff_diameter / 2 * 0.7, i[1] + e.standoff_diameter / 2 * 0.7),
            (i[0] + 22, i[1] + 16),
            f"{len(holes)}x \u00d8{spec.enclosure.screw_pilot_diameter:.1f} "
            f"DP{spec.pcb_pilot_depth:.1f}\nM3 self-tap",
        )

    ax.text(0, -ol / 2 - 21, "TOP VIEW", ha="center", va="top", fontsize=6.5,
            color=ACCENT, fontweight="bold")


def _front_view(ax, spec: Spec) -> None:
    e = spec.enclosure
    ow = spec.outer_width
    iw = spec.interior_width
    z0 = spec.interior_height
    top = z0 + e.lid_thickness
    zl = z0 - e.lid_lip_height

    ax.set_xlim(-ow / 2 - 24, ow / 2 + 24)
    ax.set_ylim(-e.floor - 10, top + 12)
    ax.set_aspect("equal")
    ax.set_axis_off()

    # base
    ax.add_patch(Rectangle((-ow / 2, -e.floor), ow, z0 + e.floor, fill=False, ec=INK, lw=1.3))
    ax.plot([-iw / 2, -iw / 2], [0, z0], color=INK, lw=0.7)
    ax.plot([iw / 2, iw / 2], [0, z0], color=INK, lw=0.7)
    ax.plot([-iw / 2, iw / 2], [0, 0], color=INK, lw=0.7)

    # lid + lip
    ax.add_patch(Rectangle((-ow / 2, z0), ow, e.lid_thickness, facecolor="white", ec=INK, lw=1.3))
    lip_w = iw - 2 * e.lid_fit_clearance
    ax.add_patch(Rectangle((-lip_w / 2, zl), e.lid_lip_thickness, e.lid_lip_height,
                           facecolor="white", ec=INK, lw=0.8))
    ax.add_patch(Rectangle((lip_w / 2 - e.lid_lip_thickness, zl), e.lid_lip_thickness,
                           e.lid_lip_height, facecolor="white", ec=INK, lw=0.8))

    # PCB reference
    b = spec.board
    ax.add_patch(Rectangle((-b.width / 2, e.standoff_height), b.width, b.thickness,
                           fill=False, ec=SOFT, lw=0.6, ls=(0, (4, 2))))
    ax.add_patch(Rectangle((-b.width / 2, e.standoff_height + b.thickness), b.width,
                           b.component_height, fill=False, ec=SOFT, lw=0.4,
                           ls=(0, (1, 2.5))))

    ax.text(-b.width / 2 - 3, e.standoff_height + b.thickness / 2, "PCB", ha="right",
            va="center", fontsize=5.2, color=SOFT)
    ax.text(-ow / 2 + 4, z0 - 3, "BASE", ha="left", va="top", fontsize=5.2, color=SOFT)
    ax.text(-ow / 2 + 4, top - 2.4, "LID", ha="left", va="top", fontsize=5.2, color=SOFT)

    _dim_v(ax, top, 0, -ow / 2 - 17, f"{top:.1f}", ext_from=-ow / 2)
    _dim_v(ax, z0, -e.floor, -ow / 2 - 9, f"{z0 + e.floor:.1f}", ext_from=-ow / 2)
    _dim_v(ax, z0 + e.lid_thickness, z0, ow / 2 + 8, f"{e.lid_thickness:.1f}", ext_from=ow / 2)
    _dim_v(ax, z0, e.standoff_height, ow / 2 + 17, f"{z0 - e.standoff_height:.1f}",
           ext_from=ow / 2)

    ax.text(0, -e.floor - 8, "FRONT VIEW", ha="center", va="top", fontsize=6.5,
            color=ACCENT, fontweight="bold")


def _cutout_table(ax, spec: Spec) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_axis_off()
    ax.text(0, 1.0, "CUTOUT SCHEDULE", fontsize=6.4, fontweight="bold", color=ACCENT,
            va="top")
    ax.text(0, 0.935, "Z = centreline height above interior floor", fontsize=5.0,
            color=SOFT, va="top")

    header = "ID  TYPE              WALL  SIZE (mm)     Z"
    rows = [header]
    if spec.cutouts:
        for idx, cut in enumerate(spec.cutouts):
            w, h = spec.cutout_size(cut)
            rows.append(
                f"{'ABCDEFGH'[idx % 8]}   {cut.type.key:<16s}  {cut.wall:<3s}  "
                f"{w:>5.1f} x {h:<4.1f} {spec.cutout_center_z(cut):>6.1f}"
            )
    else:
        rows.append("--  no cutouts")
    ax.text(0, 0.86, "\n".join(rows), fontsize=5.3, family="DejaVu Sans Mono",
            va="top", color=INK, linespacing=1.6)


def _notes(ax, spec: Spec, warnings: list[str]) -> None:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_axis_off()

    e = spec.enclosure
    lines = [
        ("DESIGN INTENT", True),
        (f"FDM / MJF, 0.4 mm nozzle, 0.2 mm layers", False),
        (f"Base prints open-side up - no supports", False),
        (f"Lid prints lip-up - no supports", False),
        (f"Wall {e.wall:.1f} / floor {e.floor:.1f} / lid {e.lid_thickness:.1f} mm", False),
        (f"Printed tolerance +/-0.25 mm, mating clearance {e.lid_fit_clearance:.2f} mm", False),
        ("", False),
        ("HARDWARE", True),
        (f"{len(spec.board.mounting_holes)}x M3x8 self-tapping -> PCB standoffs", False),
        (f"{len(spec.boss_centers)}x M3x10 SHCS -> lid corner bosses", False),
        ("", False),
        ("STATUS", True),
        ("FOR REVIEW ONLY. Confirm every interface against", False),
        ("the physical board before committing to production.", False),
    ]
    if warnings:
        lines.append(("", False))
        lines.append(("CHECKS", True))
        for wmsg in warnings[:4]:
            lines.append((f"- {wmsg}", False))

    text = "\n".join(t for t, _ in lines)
    ax.text(0, 1.0, text, fontsize=5.4, va="top", color=INK, linespacing=1.55)


def _title_block(fig: plt.Figure, spec: Spec) -> None:
    ax = _axes_mm(fig, 296, 12, 112, 46)
    ax.set_xlim(0, 112)
    ax.set_ylim(0, 46)
    ax.set_axis_off()

    ax.add_patch(Rectangle((0, 0), 112, 46, fill=False, ec=INK, lw=0.9))
    ax.plot([0, 112], [30, 30], color=INK, lw=0.6)
    ax.plot([0, 112], [12, 12], color=INK, lw=0.6)
    ax.plot([70, 70], [12, 30], color=INK, lw=0.6)

    ax.text(3, 39, spec.title, fontsize=8.2, fontweight="bold", va="center", color=INK)
    ax.text(3, 33.5, f"PROJECT: {spec.name}", fontsize=5.4, va="center", color=SOFT)

    ax.text(3, 24, "PART", fontsize=4.6, color=SOFT, va="center")
    ax.text(3, 19.5, "Enclosure, 2-piece", fontsize=6.0, color=INK, va="center")
    ax.text(73, 24, "REV", fontsize=4.6, color=SOFT, va="center")
    ax.text(73, 19.5, spec.revision, fontsize=6.0, color=INK, va="center")

    ax.text(3, 16, "UNITS", fontsize=4.6, color=SOFT, va="center")
    ax.text(3, 8.5, "mm", fontsize=6.0, color=INK, va="center")
    ax.text(20, 16, "SCALE", fontsize=4.6, color=SOFT, va="center")
    ax.text(20, 8.5, "NTS", fontsize=6.0, color=INK, va="center")
    ax.text(40, 16, "DRAWN", fontsize=4.6, color=SOFT, va="center")
    ax.text(40, 8.5, spec.author or "-", fontsize=6.0, color=INK, va="center")
    ax.text(73, 16, "DATE", fontsize=4.6, color=SOFT, va="center")
    ax.text(73, 8.5, _dt.date.today().isoformat(), fontsize=6.0, color=INK, va="center")

    ax.text(111, 44.5, "FOR REVIEW", fontsize=6.4, ha="right", va="top",
            color="#b00020", fontweight="bold")


def make_drawing(
    spec: Spec,
    pdf_path: str,
    png_path: str | None = None,
    iso_image: np.ndarray | None = None,
    warnings: list[str] | None = None,
) -> None:
    warnings = warnings or []
    fig = _new_sheet()

    top = _axes_mm(fig, 18, 118, 175, 162)
    _top_view(top, spec)

    front = _axes_mm(fig, 18, 30, 175, 80)
    _front_view(front, spec)

    if iso_image is not None:
        iso = _axes_mm(fig, 202, 150, 200, 128)
        iso.imshow(iso_image)
        iso.set_axis_off()
        iso.text(0.5, 0.0, "ISOMETRIC", transform=iso.transAxes, ha="center", va="bottom",
                 fontsize=6.5, color=ACCENT, fontweight="bold")

    table = _axes_mm(fig, 205, 108, 190, 36)
    _cutout_table(table, spec)

    notes = _axes_mm(fig, 205, 62, 88, 42)
    _notes(notes, spec, warnings)

    _title_block(fig, spec)

    fig.savefig(pdf_path, format="pdf")
    if png_path:
        fig.savefig(png_path, dpi=200, facecolor="white")
    plt.close(fig)
