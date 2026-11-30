"""Writes the deliverable package: STEP, STL, DXF, PDF/PNG drawing, previews,
and a spec sheet, all into one output folder."""

from __future__ import annotations

import datetime as _dt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from build123d import (  # noqa: E402
    Circle,
    Pos,
    RectangleRounded,
    Unit,
    export_step,
    export_stl,
    exporters,
)

from .draw import make_drawing
from .model import Model, build
from .render import BASE, LID, render
from .spec import Spec


def _export_outline_dxf(spec: Spec, path: Path) -> None:
    """Top-view wireframe DXF: outer profile, cavity, standoffs, bosses."""
    dxf = exporters.ExportDXF(unit=Unit.MM)
    e = spec.enclosure
    dxf.add_shape(RectangleRounded(spec.outer_width, spec.outer_length, e.corner_radius))
    dxf.add_shape(
        RectangleRounded(spec.interior_width, spec.interior_length, spec.interior_radius)
    )
    for x, y in spec.board.mounting_holes:
        dxf.add_shape(Pos(x, y) * Circle(e.standoff_diameter / 2))
        dxf.add_shape(Pos(x, y) * Circle(e.screw_pilot_diameter / 2))
    for cx, cy in spec.boss_centers:
        dxf.add_shape(Pos(cx, cy) * Circle(spec.boss_radius))
        dxf.add_shape(Pos(cx, cy) * Circle(e.screw_pilot_diameter / 2))
    dxf.write(str(path))


def _spec_sheet(spec: Spec, model: Model, warnings: list[str]) -> str:
    e = spec.enclosure
    b = spec.board
    rows = []
    for idx, cut in enumerate(spec.cutouts):
        w, h = spec.cutout_size(cut)
        rows.append(
            f"| {'ABCDEFGH'[idx % 8]} | {cut.type.label} | {cut.wall} | "
            f"{w:.1f} x {h:.1f} | {spec.cutout_center_z(cut):.1f} |"
        )
    cutouts = "\n".join(rows) if rows else "| - | none | - | - | - |"

    checks = "\n".join(f"- {w}" for w in warnings) if warnings else "- none"

    return f"""# {spec.title}

**Project:** {spec.name}  |  **Revision:** {spec.revision}  |  **Client:** {spec.client or "-"}
**Date:** {_dt.date.today().isoformat()}  |  **Units:** mm  |  **Status:** for review, not for production

## Board

- {b.width:.1f} x {b.length:.1f} mm, {b.thickness:.1f} mm thick
- Tallest component above PCB: {b.component_height:.1f} mm
- {len(b.mounting_holes)} mounting holes, {b.hole_diameter:.1f} mm nominal

## Enclosure (external)

| Dimension | Value |
|---|---|
| Width x length x height | {spec.outer_width:.1f} x {spec.outer_length:.1f} x {spec.total_height:.1f} mm |
| Wall / floor / lid | {e.wall:.1f} / {e.floor:.1f} / {e.lid_thickness:.1f} mm |
| Interior height | {spec.interior_height:.1f} mm |
| PCB standoff height | {e.standoff_height:.1f} mm |
| Corner radius | {e.corner_radius:.1f} mm |
| Material volume | {model.volume_cm3:.1f} cm3 |
| Estimated mass (PETG 1.27 g/cm3) | {model.mass_g():.0f} g |

## Cutouts

| ID | Connector | Wall | Opening (mm) | Z centre (mm) |
|---|---|---|---|---|
{cutouts}

## Hardware

- {len(b.mounting_holes)}x M3 x 8 self-tapping screw, PCB to standoffs ({spec.pcb_pilot_depth:.1f} mm pilot)
- {len(spec.boss_centers)}x M3 x 10 socket head cap screw, lid to corner bosses
- {e.lid_counterbore_diameter:.1f} mm counterbore x {e.lid_counterbore_depth:.1f} mm deep

## Print / process notes

- FDM, 0.4 mm nozzle, 0.2 mm layers, 3 perimeters, 4 top/bottom layers
- Base: print open side up, no supports
- Lid: print flat, lip up, no supports
- As-printed tolerance about +/-0.25 mm; {e.lid_fit_clearance:.2f} mm mating clearance on the lip
- For injection moulding add 1-2 deg draft and re-check wall thickness

## Files

- `assembly.step`, `base.step`, `lid.step` - solid models
- `base.stl`, `lid.stl` - print files
- `base_outline.dxf` - 2D outline, standoffs and holes
- `drawing.pdf`, `drawing.png` - dimensioned A3 sheet
- `preview.png`, `exploded.png` - render previews
- `spec_sheet.md` - this document

## Checks

{checks}
"""


def export_all(
    spec: Spec,
    outdir: str | Path,
    preview: bool = True,
    drawing: bool = True,
    explode: float = 14.0,
    log=print,
) -> dict[str, Path]:
    warnings = spec.validate()
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)

    model = build(spec)
    written: dict[str, Path] = {}

    for name, shape in (
        ("base", model.base),
        ("lid", model.lid),
    ):
        step_path = out / f"{name}.step"
        export_step(shape, step_path)
        written[f"{name}_step"] = step_path

        stl_path = out / f"{name}.stl"
        export_stl(shape, stl_path, tolerance=0.05, angular_tolerance=0.2)
        written[f"{name}_stl"] = stl_path
        log(f"  wrote {stl_path.name}")

    assembly_path = out / "assembly.step"
    export_step(model.assembly, assembly_path)
    written["assembly_step"] = assembly_path
    log(f"  wrote {assembly_path.name}")

    dxf_path = out / "base_outline.dxf"
    _export_outline_dxf(spec, dxf_path)
    written["dxf"] = dxf_path
    log(f"  wrote {dxf_path.name}")

    if preview:
        image = render(
            [{"shape": model.base, "color": BASE}, {"shape": model.lid, "color": LID}],
            azim=-45,
            elev=30,
        )
        preview_path = out / "preview.png"
        plt.imsave(preview_path, image)
        written["preview"] = preview_path

        exploded = render(
            [{"shape": model.base, "color": BASE}, {"shape": model.lid, "color": LID}],
            azim=-45,
            elev=30,
            explode=explode,
        )
        exploded_path = out / "exploded.png"
        plt.imsave(exploded_path, exploded)
        written["exploded"] = exploded_path
        log("  wrote preview.png, exploded.png")
    else:
        image = None

    if drawing:
        pdf_path = out / "drawing.pdf"
        png_path = out / "drawing.png"
        make_drawing(spec, str(pdf_path), str(png_path), iso_image=image, warnings=warnings)
        written["drawing_pdf"] = pdf_path
        written["drawing_png"] = png_path
        log("  wrote drawing.pdf, drawing.png")

    sheet_path = out / "spec_sheet.md"
    sheet_path.write_text(_spec_sheet(spec, model, warnings), encoding="utf-8")
    written["spec_sheet"] = sheet_path
    log("  wrote spec_sheet.md")

    return written
