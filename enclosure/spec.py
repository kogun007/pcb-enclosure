"""Enclosure specification: inputs, derived dimensions and validation.

Coordinate system used throughout the project:

* board centre at ``(0, 0)``
* ``z = 0`` is the *interior floor* (top face of the floor)
* the base runs from ``z = -floor`` to ``z = interior_height``
* the lid sits on the rim and runs to ``z = interior_height + lid_thickness``
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any

from .connectors import ConnectorType, get_connector

WALL_ALIASES = {
    "+x": "+X",
    "right": "+X",
    "east": "+X",
    "-x": "-X",
    "left": "-X",
    "west": "-X",
    "+y": "+Y",
    "top": "+Y",
    "back": "+Y",
    "north": "+Y",
    "-y": "-Y",
    "bottom": "-Y",
    "front": "-Y",
    "south": "-Y",
}


def _known_fields(cls: type, data: dict[str, Any], context: str) -> dict[str, Any]:
    allowed = {f.name for f in fields(cls)}
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(
            f"Unknown {context} key(s): {sorted(unknown)}. "
            f"Allowed: {sorted(allowed)}"
        )
    return {k: v for k, v in data.items() if k in allowed}


@dataclass
class Board:
    """The PCB that has to fit inside."""

    width: float  # X
    length: float  # Y
    thickness: float = 1.6
    component_height: float = 12.0  # tallest part above the PCB top face
    mounting_holes: list[tuple[float, float]] = field(default_factory=list)
    hole_diameter: float = 3.2

    def __post_init__(self) -> None:
        self.mounting_holes = [(float(x), float(y)) for x, y in self.mounting_holes]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Board":
        return cls(**_known_fields(cls, data, "board"))


@dataclass
class EnclosureParams:
    """Wall thicknesses, clearances and hardware callouts."""

    wall: float = 2.4
    floor: float = 2.0
    side_clearance: float = 2.0
    top_clearance: float = 1.5
    corner_radius: float = 5.0

    standoff_height: float = 5.0
    standoff_diameter: float = 6.0
    screw_pilot_diameter: float = 2.5  # M3 self-tapping
    pilot_depth: float = 6.0

    lid_thickness: float = 3.0
    lid_lip_height: float = 2.5
    lid_lip_thickness: float = 1.8
    lid_fit_clearance: float = 0.25
    lid_screw_diameter: float = 3.4  # M3 clearance
    lid_counterbore_diameter: float = 6.2
    lid_counterbore_depth: float = 1.8

    corner_bosses: bool = True
    corner_boss_diameter: float = 4.2
    cutout_clearance: float = 0.3  # radial, added to every cutout

    def __post_init__(self) -> None:
        for f in fields(self):
            v = getattr(self, f.name)
            if f.name == "corner_bosses":
                continue
            if not isinstance(v, (int, float)) or v < 0:
                raise ValueError(f"enclosure.{f.name} must be a non-negative number")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EnclosureParams":
        return cls(**_known_fields(cls, data, "enclosure"))


@dataclass
class Cutout:
    """One opening in one wall."""

    type: ConnectorType
    wall: str
    offset: float = 0.0
    z: float | None = None  # centre height; None -> derived from connector type

    @property
    def label(self) -> str:
        return self.type.label

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Cutout":
        data = dict(data)
        if "kind" not in data and "type" not in data:
            raise ValueError("cutout needs a 'kind' (connector key)")
        kind = data.pop("kind", None) or data.pop("type")
        if not isinstance(kind, str):
            kind = kind.key  # already a ConnectorType
        wall = str(data.pop("wall", "+X")).lower()
        if wall not in WALL_ALIASES:
            raise ValueError(
                f"cutout wall '{wall}' not understood. Use one of "
                f"{sorted(set(WALL_ALIASES.values()))}"
            )
        return cls(
            type=get_connector(kind),
            wall=WALL_ALIASES[wall],
            offset=float(data.pop("offset", 0.0)),
            z=None if data.get("z") is None else float(data.pop("z")),
        )


@dataclass
class Spec:
    name: str = "enclosure"
    title: str = "Parametric enclosure"
    revision: str = "A"
    client: str = ""
    author: str = ""
    notes: list[str] = field(default_factory=list)
    board: Board = field(default_factory=lambda: Board(width=80, length=50))
    enclosure: EnclosureParams = field(default_factory=EnclosureParams)
    cutouts: list[Cutout] = field(default_factory=list)

    # ------------------------------------------------------------------ load
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Spec":
        data = dict(data)
        board = Board.from_dict(data.pop("board", {}))
        enclosure = EnclosureParams.from_dict(data.pop("enclosure", {}))
        cutouts = [Cutout.from_dict(c) for c in data.pop("cutouts", [])]
        meta = _known_fields(cls, data, "spec")
        meta.pop("board", None)
        meta.pop("enclosure", None)
        meta.pop("cutouts", None)
        return cls(board=board, enclosure=enclosure, cutouts=cutouts, **meta)

    @classmethod
    def from_json(cls, path: str | Path) -> "Spec":
        with open(path, "r", encoding="utf-8") as fh:
            return cls.from_dict(json.load(fh))

    # -------------------------------------------------------------- derived
    @property
    def gap(self) -> float:
        """Board-to-wall gap. Grows if corner bosses need the room."""
        e = self.enclosure
        if e.corner_bosses:
            # Boss centre sits one radius (minus 0.3 mm of overlap) from each
            # wall; the board corner must stay outside the boss circle, so
            # gap >= r * (1 + 1/sqrt(2)) with a little margin.
            return max(e.side_clearance, 1.75 * self.boss_radius + 0.4)
        return e.side_clearance

    @property
    def interior_width(self) -> float:
        return self.board.width + 2 * self.gap

    @property
    def interior_length(self) -> float:
        return self.board.length + 2 * self.gap

    @property
    def outer_width(self) -> float:
        return self.interior_width + 2 * self.enclosure.wall

    @property
    def outer_length(self) -> float:
        return self.interior_length + 2 * self.enclosure.wall

    @property
    def interior_radius(self) -> float:
        return max(self.enclosure.corner_radius - self.enclosure.wall, 0.5)

    @property
    def lid_lip_outer_radius(self) -> float:
        return max(self.interior_radius - self.enclosure.lid_fit_clearance, 0.5)

    @property
    def interior_height(self) -> float:
        b, e = self.board, self.enclosure
        return (
            e.standoff_height
            + b.thickness
            + b.component_height
            + e.top_clearance
            + e.lid_lip_height
        )

    @property
    def base_height(self) -> float:
        return self.enclosure.floor + self.interior_height

    @property
    def total_height(self) -> float:
        return self.base_height + self.enclosure.lid_thickness

    @property
    def boss_radius(self) -> float:
        return self.enclosure.corner_boss_diameter / 2

    @property
    def boss_centers(self) -> list[tuple[float, float]]:
        if not self.enclosure.corner_bosses:
            return []
        br = self.boss_radius
        hx = self.interior_width / 2 - br
        hy = self.interior_length / 2 - br
        return [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]

    @property
    def pcb_pilot_depth(self) -> float:
        return min(self.enclosure.pilot_depth, self.enclosure.standoff_height - 0.8)

    def cutout_center_z(self, cut: Cutout) -> float:
        if cut.z is not None:
            return cut.z
        return (
            self.enclosure.standoff_height
            + self.board.thickness
            + cut.type.z_above_pcb
        )

    def cutout_size(self, cut: Cutout) -> tuple[float, float]:
        c = self.enclosure.cutout_clearance
        return cut.type.width + 2 * c, cut.type.height + 2 * c

    # ----------------------------------------------------------- validation
    def validate(self) -> list[str]:
        """Raise on errors, return a list of non-fatal warnings."""
        b, e = self.board, self.enclosure
        errors: list[str] = []
        warnings: list[str] = []

        if b.width <= 0 or b.length <= 0:
            errors.append("board width/length must be positive")
        if e.wall < 0.8:
            errors.append("wall < 0.8 mm is not printable / mouldable")
        if e.corner_radius > min(self.outer_width, self.outer_length) / 2 - 0.1:
            errors.append("corner_radius too large for the footprint")
        if self.interior_width <= 2 * e.wall or self.interior_length <= 2 * e.wall:
            errors.append("interior is too small for the wall thickness")

        if e.corner_bosses:
            if self.boss_radius * 2 >= min(self.interior_width, self.interior_length) / 2:
                errors.append("corner boss diameter too large for the interior")
            if e.corner_boss_diameter <= e.screw_pilot_diameter + 1.0:
                errors.append(
                    "corner boss must be at least 1 mm larger than the pilot diameter"
                )

        if e.standoff_diameter <= e.screw_pilot_diameter + 1.5:
            errors.append("standoff diameter too small for the screw pilot")
        if self.pcb_pilot_depth <= 0.5:
            errors.append("standoff_height is too low for a pilot hole")

        lip_w = self.interior_width - 2 * (e.lid_fit_clearance + e.lid_lip_thickness)
        lip_l = self.interior_length - 2 * (e.lid_fit_clearance + e.lid_lip_thickness)
        if lip_w < 2 or lip_l < 2:
            errors.append("lid lip thickness leaves no opening")

        # Mounting holes: inside the board and not on top of a boss
        half_w, half_l = b.width / 2, b.length / 2
        for i, (x, y) in enumerate(b.mounting_holes):
            if abs(x) > half_w or abs(y) > half_l:
                errors.append(f"mounting hole {i} at ({x}, {y}) is outside the board")
            for cx, cy in self.boss_centers:
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if d < self.boss_radius + e.standoff_diameter / 2:
                    errors.append(
                        f"mounting hole {i} at ({x}, {y}) collides with a corner boss"
                    )

        # Cutouts
        for cut in self.cutouts:
            w, h = self.cutout_size(cut)
            zc = self.cutout_center_z(cut)
            along = self.interior_width if cut.wall in ("+Y", "-Y") else self.interior_length
            if abs(cut.offset) + w / 2 > along / 2 - 1.0:
                errors.append(
                    f"cutout '{cut.type.key}' offset {cut.offset} does not fit on wall {cut.wall}"
                )
            if zc - h / 2 < 1.0:
                errors.append(f"cutout '{cut.type.key}' drops below the interior floor")
            if zc + h / 2 > self.interior_height - 1.0:
                errors.append(f"cutout '{cut.type.key}' rises above the cavity")
            if h > self.interior_height - 2:
                errors.append(f"cutout '{cut.type.key}' is taller than the cavity")
            # Clearance from PCB standoffs: the cutter reaches ~3.8 mm past the
            # interior wall face, so only holes that close can actually be hit.
            if zc - h / 2 < e.standoff_height:
                reach = 3.8
                half = (
                    self.interior_width / 2
                    if cut.wall in ("+X", "-X")
                    else self.interior_length / 2
                )
                sign = 1 if cut.wall in ("+X", "+Y") else -1
                near = []
                for x, y in b.mounting_holes:
                    coord = x if cut.wall in ("+X", "-X") else y
                    if half - sign * coord < e.standoff_diameter / 2 + reach:
                        near.append((x, y))
                for x, y in near:
                    along_pos = y if cut.wall in ("+X", "-X") else x
                    if abs(along_pos - cut.offset) < w / 2 + e.standoff_diameter / 2:
                        warnings.append(
                            f"cutout '{cut.type.key}' may clip the PCB standoff at ({x}, {y})"
                        )

        if not b.mounting_holes:
            warnings.append("board has no mounting holes - add standoffs manually")
        if b.component_height > 40:
            warnings.append("component_height > 40 mm - check lid lip and print height")

        if errors:
            raise ValueError("Spec is not buildable:\n  - " + "\n  - ".join(errors))
        return warnings
