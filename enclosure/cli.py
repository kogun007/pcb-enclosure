"""Command line entry point: ``python -m enclosure -c configs/foo.json``."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .connectors import CONNECTORS
from .export import export_all
from .model import build
from .spec import Spec


def _list_connectors() -> None:
    print(f"{'key':<20} {'opening (mm)':<15} {'z above PCB':>11}  shape  label")
    print("-" * 90)
    for key, c in sorted(CONNECTORS.items()):
        size = f"{c.width:.1f} x {c.height:.1f}"
        print(f"{key:<20} {size:<15} {c.z_above_pcb:>11.1f}  {c.shape:<6} {c.label}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="enclosure",
        description="Generate a parametric two-piece PCB enclosure package.",
    )
    parser.add_argument("-c", "--config", help="path to the JSON spec")
    parser.add_argument("-o", "--out", help="output directory (default: out/<name>)")
    parser.add_argument("--list-connectors", action="store_true", help="print the connector library")
    parser.add_argument("--check", action="store_true", help="validate only, build nothing")
    parser.add_argument("--no-preview", action="store_true", help="skip PNG renders")
    parser.add_argument("--no-drawing", action="store_true", help="skip the PDF drawing")
    parser.add_argument("--explode", type=float, default=14.0, help="exploded view gap in mm")
    parser.add_argument("-q", "--quiet", action="store_true")
    args = parser.parse_args(argv)

    if args.list_connectors:
        _list_connectors()
        return 0

    if not args.config:
        parser.error("--config is required (or use --list-connectors)")

    spec = Spec.from_json(args.config)
    warnings = spec.validate()
    if args.check:
        print(f"{spec.name}: OK")
        for w in warnings:
            print(f"  warning: {w}")
        return 0

    outdir = Path(args.out) if args.out else Path("out") / spec.name
    log = (lambda *a, **k: None) if args.quiet else print

    log(f"{spec.title}  |  {spec.outer_width:.1f} x {spec.outer_length:.1f} x "
        f"{spec.total_height:.1f} mm")
    for w in warnings:
        log(f"  warning: {w}")

    start = time.time()
    export_all(
        spec,
        outdir,
        preview=not args.no_preview,
        drawing=not args.no_drawing,
        explode=args.explode,
        log=log,
    )
    model = build(spec)
    log(f"done in {time.time() - start:.1f}s -> {outdir}  "
        f"({model.volume_cm3:.1f} cm3, {model.mass_g():.0f} g PETG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
