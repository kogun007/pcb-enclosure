"""Library of common board-mount and panel connector openings.

Dimensions are the *nominal cutout* an enclosure needs, in millimetres, before
the global `cutout_clearance` is added. They are typical values taken from
component datasheets / vendor drawings; always confirm against the real part
before cutting metal or moulding.

`z_above_pcb` is the height of the opening centre above the *top face* of the
PCB, for parts that are soldered to the board. Panel parts (buttons, glands,
bulkhead connectors) should set an explicit `z` in the config instead.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConnectorType:
    key: str
    label: str
    width: float
    height: float
    z_above_pcb: float = 0.0
    shape: str = "slot"  # "slot" | "round"
    note: str = ""

    @property
    def is_round(self) -> bool:
        return self.shape == "round"


_DEFS = [
    ConnectorType("usb_c", "USB-C receptacle", 9.0, 3.6, 1.6, "slot", "board mount, 16-pin"),
    ConnectorType("micro_usb", "Micro-USB receptacle", 8.0, 3.2, 1.4, "slot", "board mount"),
    ConnectorType("mini_usb", "Mini-USB receptacle", 8.5, 4.0, 1.6, "slot", "board mount"),
    ConnectorType("usb_a", "USB-A receptacle", 14.0, 6.5, 3.0, "slot", "board mount"),
    ConnectorType("usb_b", "USB-B receptacle", 13.0, 11.0, 5.0, "slot", "board mount"),
    ConnectorType("hdmi_micro", "Micro-HDMI", 7.0, 3.2, 1.6, "slot", "board mount"),
    ConnectorType("hdmi_std", "HDMI type A", 15.0, 6.5, 3.0, "slot", "board mount"),
    ConnectorType("rj45", "RJ45 jack", 16.0, 13.5, 6.0, "slot", "board / panel"),
    ConnectorType("db9", "DB9 (9-pin D-sub)", 16.5, 9.5, 5.0, "slot", "panel"),
    ConnectorType("jst_xh_2", "JST-XH 2-pin", 6.2, 4.5, 2.0, "slot", "board mount"),
    ConnectorType("jst_ph_2", "JST-PH 2-pin", 5.0, 3.5, 1.8, "slot", "board mount"),
    ConnectorType("screw_terminal_5", "Screw terminal, 5.08 mm pitch x2", 10.5, 8.0, 4.0, "slot", "board mount"),
    ConnectorType("barrel_5_5", "DC barrel jack 5.5 x 2.1", 9.5, 9.5, 3.0, "round", "board / panel"),
    ConnectorType("barrel_3_5", "DC barrel jack 3.5 x 1.35", 7.5, 7.5, 2.5, "round", "board mount"),
    ConnectorType("sma", "SMA bulkhead", 6.4, 6.4, 0.0, "round", "panel, 6.35 mm thread"),
    ConnectorType("n_type", "N-type bulkhead", 12.7, 12.7, 0.0, "round", "panel"),
    ConnectorType("m12", "M12 connector", 12.2, 12.2, 0.0, "round", "panel"),
    ConnectorType("pg7", "PG7 cable gland", 12.5, 12.5, 0.0, "round", "panel"),
    ConnectorType("pg9", "PG9 cable gland", 15.2, 15.2, 0.0, "round", "panel"),
    ConnectorType("push_button_12", "Push button, 12 mm", 12.2, 12.2, 0.0, "round", "panel"),
    ConnectorType("push_button_16", "Push button, 16 mm", 16.2, 16.2, 0.0, "round", "panel"),
    ConnectorType("rocker_19x13", "Rocker switch 19 x 13", 19.3, 13.3, 0.0, "slot", "panel"),
    ConnectorType("oled_27", "0.96in OLED window", 27.0, 27.0, 0.0, "slot", "window, add bezel"),
]

CONNECTORS: dict[str, ConnectorType] = {c.key: c for c in _DEFS}


def get_connector(key: str) -> ConnectorType:
    try:
        return CONNECTORS[key]
    except KeyError:
        raise KeyError(
            f"Unknown connector '{key}'. Known: {', '.join(sorted(CONNECTORS))}"
        ) from None
