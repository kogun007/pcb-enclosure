"""Builds the two-piece enclosure from a :class:`~enclosure.spec.Spec`."""

from __future__ import annotations

from dataclasses import dataclass

from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Cylinder,
    Part,
    Plane,
    Pos,
    RectangleRounded,
    Rot,
    extrude,
    fillet,
)

from .spec import Cutout, Spec

C = Align.CENTER


def _rounded_box(width: float, length: float, height: float, radius: float, z0: float) -> Part:
    part = Box(width, length, height, align=(C, C, Align.MIN))
    if radius > 0.05:
        r = min(radius, min(width, length) / 2 - 0.01)
        part = fillet(part.edges().filter_by(Axis.Z), r)
    return Pos(0, 0, z0) * part


def _cutout_solid(spec: Spec, cut: Cutout) -> Part:
    """A cutter that spans the wall and pokes into the cavity."""
    width, height = spec.cutout_size(cut)
    depth = spec.enclosure.wall + 10.0

    if cut.type.is_round:
        solid = Cylinder(width / 2, depth, rotation=(0, 90, 0))
    else:
        radius = max(min(width, height) / 2 - 0.2, 0.4)
        radius = min(radius, min(width, height) / 2 - 0.01)
        sketch = Plane.YZ * RectangleRounded(width, height, radius)
        solid = extrude(sketch, amount=depth / 2, both=True)

    if cut.wall in ("+Y", "-Y"):
        solid = Rot(0, 0, 90) * solid

    zc = spec.cutout_center_z(cut)
    if cut.wall == "+X":
        pos = (spec.outer_width / 2, cut.offset, zc)
    elif cut.wall == "-X":
        pos = (-spec.outer_width / 2, cut.offset, zc)
    elif cut.wall == "+Y":
        pos = (cut.offset, spec.outer_length / 2, zc)
    else:
        pos = (cut.offset, -spec.outer_length / 2, zc)
    return Pos(*pos) * solid


def build_base(spec: Spec) -> Part:
    e = spec.enclosure

    base = _rounded_box(
        spec.outer_width, spec.outer_length, spec.base_height, e.corner_radius, -e.floor
    )
    cavity = _rounded_box(
        spec.interior_width,
        spec.interior_length,
        spec.interior_height + 1.0,
        spec.interior_radius,
        0.0,
    )
    base -= cavity

    # Corner bosses for the lid screws. Pushed 0.3 mm into the walls so the
    # union is a real overlap instead of a tangent-surface merge.
    br = spec.boss_radius
    for cx, cy in spec.boss_centers:
        base += Pos(cx, cy, 0) * Cylinder(
            br, spec.interior_height, align=(C, C, Align.MIN)
        )

    # PCB standoffs
    for x, y in spec.board.mounting_holes:
        base += Pos(x, y, 0) * Cylinder(
            e.standoff_diameter / 2, e.standoff_height, align=(C, C, Align.MIN)
        )

    # Screw pilots: blind holes opening upward
    pilot_d = e.screw_pilot_diameter
    pcb_depth = spec.pcb_pilot_depth
    for x, y in spec.board.mounting_holes:
        base -= Pos(x, y, e.standoff_height - pcb_depth) * Cylinder(
            pilot_d / 2, pcb_depth + 0.5, align=(C, C, Align.MIN)
        )

    boss_depth = min(e.pilot_depth, spec.interior_height - 1.0)
    for cx, cy in spec.boss_centers:
        base -= Pos(cx, cy, spec.interior_height - boss_depth) * Cylinder(
            pilot_d / 2, boss_depth + 0.5, align=(C, C, Align.MIN)
        )

    for cut in spec.cutouts:
        base -= _cutout_solid(spec, cut)

    return base


def build_lid(spec: Spec) -> Part:
    e = spec.enclosure
    z0 = spec.interior_height

    lid = _rounded_box(
        spec.outer_width, spec.outer_length, e.lid_thickness, e.corner_radius, z0
    )

    fit = e.lid_fit_clearance
    lip_w = spec.interior_width - 2 * fit
    lip_l = spec.interior_length - 2 * fit
    lip_inner_w = lip_w - 2 * e.lid_lip_thickness
    lip_inner_l = lip_l - 2 * e.lid_lip_thickness
    r_out = spec.lid_lip_outer_radius
    r_in = max(r_out - e.lid_lip_thickness, 0.5)

    z_lip = z0 - e.lid_lip_height
    lip = extrude(Pos(0, 0, z_lip) * RectangleRounded(lip_w, lip_l, r_out), e.lid_lip_height)
    lip -= extrude(
        Pos(0, 0, z_lip - 1.0) * RectangleRounded(lip_inner_w, lip_inner_l, r_in),
        e.lid_lip_height + 2.0,
    )
    lid += lip

    # Notch the lip where it would collide with the corner bosses.
    for cx, cy in spec.boss_centers:
        lid -= Pos(cx, cy, z_lip - 1.0) * Cylinder(
            spec.boss_radius + 0.3, e.lid_lip_height + 1.0, align=(C, C, Align.MIN)
        )

    top = z0 + e.lid_thickness
    for cx, cy in spec.boss_centers:
        lid -= Pos(cx, cy, z0 - 1.0) * Cylinder(
            e.lid_screw_diameter / 2, e.lid_thickness + 2.0, align=(C, C, Align.MIN)
        )
        lid -= Pos(cx, cy, top - e.lid_counterbore_depth) * Cylinder(
            e.lid_counterbore_diameter / 2,
            e.lid_counterbore_depth + 1.0,
            align=(C, C, Align.MIN),
        )

    return lid


@dataclass
class Model:
    spec: Spec
    base: Part
    lid: Part

    @property
    def assembly(self) -> Compound:
        return Compound(children=[self.base, self.lid], label=self.spec.name)

    @property
    def volume_cm3(self) -> float:
        return (self.base.volume + self.lid.volume) / 1000.0

    def mass_g(self, density: float = 1.27) -> float:  # PETG
        return self.volume_cm3 * density


def build(spec: Spec) -> Model:
    spec.validate()
    return Model(spec=spec, base=build_base(spec), lid=build_lid(spec))
