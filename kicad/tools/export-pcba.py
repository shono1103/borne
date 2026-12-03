#!/usr/bin/env python3
"""Export separate full and assembly-only BOMs and a bottom-side CPL."""

import argparse
import csv
from math import cos, radians, sin
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

PROJECT = Path(__file__).resolve().parents[1]
HAND_INSTALLED = "BT1"
BOARD_LANDS = "J3"
EXCLUDE_FROM_ASSEMBLY = {HAND_INSTALLED, BOARD_LANDS}
SOCKET_FOOTPRINT = "kbd:keyswitch_cherrymx_hotswap_1u"
SOCKET_MPN = "CPG151101S11-16"
# KiCad's bottom-side position CSV uses Y up. At 0° the center of the
# two switch-pin reliefs is (+0.635, -3.810) from the switch stem.
SOCKET_CENTER = (0.635, -3.810)


def read_rows(path: Path, reference: str) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    by_ref = {row[reference]: row for row in rows}
    if len(by_ref) != len(rows):
        raise ValueError(f"Duplicate references in {path.name}")
    return by_ref


def write_rows(path: Path, header: tuple[str, ...], rows) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def ordering(ref: str) -> tuple[str, int]:
    prefix, number = re.fullmatch(r"(\D+)(\d+)", ref).groups()
    return prefix, int(number)


def assembly_rows(board: Path, temporary: Path):
    bom, cpl = temporary / "bom.csv", temporary / "cpl.csv"
    subprocess.run(
        ["kicad-cli", "sch", "export", "bom",
         "--fields", "Reference,Value,Footprint,MPN,LCSC Part #",
         "--labels", "Designator,Comment,Footprint,MPN,LCSC Part #",
         "-o", str(bom), "Keyboard.kicad_sch"],
        cwd=board, check=True,
    )
    subprocess.run(
        ["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm",
         "--exclude-dnp", "-o", str(cpl), "Keyboard.kicad_pcb"],
        cwd=board, check=True,
    )
    full = read_rows(bom, "Designator")
    positions = read_rows(cpl, "Ref")
    if not EXCLUDE_FROM_ASSEMBLY <= full.keys():
        raise ValueError(f"{board.name}: manual assembly references changed")
    components = full.keys() - EXCLUDE_FROM_ASSEMBLY
    placed = positions.keys() - EXCLUDE_FROM_ASSEMBLY
    if components != placed:
        raise ValueError(f"{board.name}: BOM-only {components - placed}, CPL-only {placed - components}")
    if any(positions[ref]["Side"] != "bottom" for ref in components):
        raise ValueError(f"{board.name}: SMT assembly must be bottom-only")
    missing_parts = sorted(ref for ref in components if not full[ref]["MPN"])
    if missing_parts:
        raise ValueError(f"{board.name}: manufacturer numbers missing for {missing_parts}")
    return full, positions, sorted(components, key=ordering)


def placement(ref: str, bom: dict[str, str], position: dict[str, str]):
    x, y = position["PosX"], position["PosY"]
    rotation = position["Rot"]
    if bom["Footprint"] == SOCKET_FOOTPRINT:
        if bom["MPN"] != SOCKET_MPN:
            raise ValueError(f"{ref}: confirm the placement origin for {bom['MPN']}")
        angle = radians(float(rotation))
        dx, dy = SOCKET_CENTER
        x = f"{float(x) + dx * cos(angle) - dy * sin(angle):.6f}"
        y = f"{float(y) + dx * sin(angle) + dy * cos(angle):.6f}"
    return ref, x, y, "Bottom", rotation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        temporary = Path(folder)
        results = {side: assembly_rows(PROJECT / side, temporary) for side in ("Left", "Right")}
    for side, (full, positions, components) in results.items():
        output = args.output / side
        output.mkdir(parents=True, exist_ok=True)
        part_fields = ("Comment", "Footprint", "MPN", "LCSC Part #")
        write_rows(
            output / "Full-BOM.csv", ("Designator", *part_fields, "Assembly"),
            ((ref, *(full[ref][field] for field in part_fields),
              "Hand-installed" if ref == HAND_INSTALLED else "PCB lands" if ref == BOARD_LANDS else "PCBA")
             for ref in sorted(full, key=ordering)),
        )
        write_rows(
            output / "JLCPCB-BOM.csv", ("Designator", *part_fields),
            ((ref, *(full[ref][field] for field in part_fields)) for ref in components),
        )
        write_rows(
            output / "JLCPCB-CPL.csv", ("Designator", "Mid X", "Mid Y", "Layer", "Rotation"),
            (placement(ref, full[ref], positions[ref]) for ref in components),
        )
        print(f"{side}: {len(full)} references, {len(components)} placements")


if __name__ == "__main__":
    main()
