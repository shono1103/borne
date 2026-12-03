#!/usr/bin/env python3
"""Check both KiCad EV5 projects with KiCad 9.0.2 after refilling copper."""

import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import pcbnew

REPO = Path(__file__).resolve().parents[2]
VERSION = "9.0.2"

# Use the actual pad numbers and nets. Remove these allowances when #5 is fixed.
USB_PORTS = {
    "DM": ("A7", "B7", "2", "R5", "34"),
    "DP": ("A6", "B6", "1", "R6", "35"),
}


def expected_usb_gaps(side):
    gaps = set()
    for signal, (a, b, diode, resistor, module) in USB_PORTS.items():
        port = f"/Inner USB-C/PORT_{signal}"
        device = f"USB_{signal}"
        near = a if (side == "Left") == (signal == "DM") else b
        pairs = [
            (port, ("J2", a), ("J2", b)),
            (port, ("J2", near), ("D1", diode)),
            (port, ("D1", diode), (resistor, "1")),
            (device, (resistor, "2"), ("U1", module)),
        ]
        gaps.update(frozenset((f"Pad {p} [{net}] of {r} on B.Cu" for r, p in (first, second)))
                    for net, first, second in pairs)
    return gaps


def verify_netlist(path, side):
    circuit = ET.parse(path)
    nets = {
        net.attrib["name"]: {(p.attrib["ref"], p.attrib["pin"]): p.get("pinfunction")
                             for p in net.findall("node")}
        for net in circuit.findall("./nets/net")
    }
    with (REPO / "firmware/switch_map.csv").open() as stream:
        firmware = {r["switch"]: r["gpio"] for r in csv.DictReader(stream) if r["half"] == side}
    with (REPO / "kicad/Key_GPIO_Map.csv").open() as stream:
        pins = list(csv.DictReader(stream))
    if {p["Switch"]: p["nRF52840 GPIO"] for p in pins} != firmware or len(pins) != 21:
        raise ValueError(f"{side}: GPIO documentation differs from firmware")
    for pin in pins:
        key = pin["Switch"]
        module_pad = ("U1", pin["Raytac U1 pad"])
        signal = nets[pin["Signal net"]]
        if (signal.keys() != {(key, "1"), module_pad}
                or signal[module_pad] != firmware[key] or (key, "2") not in nets["GND"]):
            raise ValueError(f"{side}: {key} GPIO or GND differs from the firmware map")
    required = {
        "AA_RAW": {("BT1", "1"), ("U3", "6"), ("L1", "1"), ("SW23", "1"), ("C1", "1")},
        "BOOST_EN": {("SW23", "2"), ("U3", "3"), ("R9", "1")},
        "Net-(U3-SW)": {("U3", "1"), ("L1", "2")},
        "AA_3V3": {("U3", "5"), ("U2", "6"), ("C2", "1"), ("C7", "1")},
        "HOST_5V": {("J2", "A4"), ("J2", "A9"), ("J2", "B4"), ("J2", "B9"),
                    ("U2", "3"), ("U1", "32"), ("C5", "1"), ("C6", "1")},
        "SYS_VDDH": {("U2", "2"), ("U2", "7"), ("U1", "30"), ("C3", "1")},
        "GND": {("BT1", "2"), ("J3", "4"), ("U2", "1"), ("U3", "2"),
                ("D1", "3"), ("D1", "8"), *(("C" + str(i), "2") for i in range(1, 8))},
        "/Radio and debug/VREF": {("J3", "1"), ("U1", "28"), ("C4", "1")},
        "/Radio and debug/SWDIO": {("J3", "2"), ("U1", "51")},
        "/Radio and debug/SWDCLK": {("J3", "3"), ("U1", "53")},
    }
    for signal, (a, b, diode, resistor, module) in USB_PORTS.items():
        required[f"/Inner USB-C/PORT_{signal}"] = {("J2", a), ("J2", b), ("D1", diode), (resistor, "1")}
        required[f"USB_{signal}"] = {(resistor, "2"), ("U1", module)}
    for net, pads in required.items():
        if not pads <= nets[net].keys():
            raise ValueError(f"{side}: missing {sorted(pads - nets[net].keys())} on {net}")


def check_project(side, working, reports, env):
    project = working / side
    shutil.copytree(REPO / "kicad" / side, project, ignore=shutil.ignore_patterns("*.kicad_prl"))
    reports.mkdir(parents=True, exist_ok=True)
    pcb_path = project / "Keyboard.kicad_pcb"
    board = pcbnew.LoadBoard(str(pcb_path))
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(pcb_path), board)

    commands = [
        ("ERC", ["sch", "erc", "--severity-all", "--exit-code-violations",
                 "-o", str(reports / "ERC.txt"), "Keyboard.kicad_sch"]),
        ("DRC", ["pcb", "drc", "--all-track-errors", "--severity-all", "--schematic-parity",
                 "--format", "json", "-o", str(reports / "DRC.json"), "Keyboard.kicad_pcb"]),
        ("netlist", ["sch", "export", "netlist", "--format", "kicadxml",
                     "-o", str(reports / "netlist.xml"), "Keyboard.kicad_sch"]),
    ]
    for name, command in commands:
        result = subprocess.run(["kicad-cli", *command], cwd=project, env=env)
        if result.returncode:
            raise ValueError(f"{side}: {name} failed with exit code {result.returncode}")

    drc = json.loads((reports / "DRC.json").read_text())
    if drc["violations"] or drc["schematic_parity"]:
        raise ValueError(f"{side}: DRC or schematic parity violations in {reports / 'DRC.json'}")
    gaps = {frozenset(i["description"] for i in issue["items"])
            for issue in drc["unconnected_items"]}
    unexpected = gaps - expected_usb_gaps(side)
    if unexpected:
        raise ValueError(f"{side}: unexpected unconnected endpoints: {unexpected}")
    verify_netlist(reports / "netlist.xml", side)
    print(f"{side}: ERC and DRC passed, {len(gaps)} known USB gaps, key/power/SWD netlist verified")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--kicad-share", type=Path, default=Path("/usr/share/kicad"))
    args = parser.parse_args()
    cli_version = subprocess.check_output(["kicad-cli", "version"], text=True).strip()
    if cli_version != VERSION or pcbnew.Version() != VERSION:
        raise ValueError(f"Use KiCad {VERSION} for both CLI and pcbnew")

    failed = False
    with TemporaryDirectory(prefix="borne-kicad-") as folder:
        working = Path(folder)
        config = working / "config" / "9.0"
        config.mkdir(parents=True)
        for table in ("sym-lib-table", "fp-lib-table"):
            shutil.copy2(args.kicad_share / "template" / table, config)
        env = dict(os.environ, KICAD_CONFIG_HOME=str(config.parent),
                   KICAD9_SYMBOL_DIR=str(args.kicad_share.resolve() / "symbols"),
                   KICAD9_FOOTPRINT_DIR=str(args.kicad_share.resolve() / "footprints"))
        for side in ("Left", "Right"):
            try:
                check_project(side, working, args.output.resolve() / side, env)
            except ValueError as error:
                print(error, flush=True)
                failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
