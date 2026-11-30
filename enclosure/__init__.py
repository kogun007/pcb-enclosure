"""Two-piece parametric electronics enclosure generator.

    from enclosure import Spec, build
    spec = Spec.from_json("configs/esp32_80x50.json")
    model = build(spec)
"""

from .model import Model, build, build_base, build_lid
from .spec import Board, Cutout, EnclosureParams, Spec

__all__ = [
    "Board",
    "Cutout",
    "EnclosureParams",
    "Model",
    "Spec",
    "build",
    "build_base",
    "build_lid",
]

__version__ = "0.1.0"
