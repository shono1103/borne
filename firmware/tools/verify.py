"""Check the EV5 pin map, Vial layout and the two SWD images. Python 3.11+."""
import csv
import json
import lzma
import re
import struct
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_matrix(config, vial):
    with (ROOT / "switch_map.csv").open() as source:
        switches = list(csv.DictReader(source))
    halves = config["split"]
    boards = {"Left": halves["central"], "Right": halves["peripheral"][0]}
    expected = {}
    for hand, board in boards.items():
        matrix = board["matrix"]
        require(matrix["matrix_type"] == "direct_pin" and matrix["direct_pin_low_active"], hand)
        rows = [s for s in switches if s["half"] == hand]
        require(len(rows) == len({s["gpio"] for s in rows}) == 21, f"{hand} GPIO count")
        require({s["switch"] for s in rows} == {f"SW{i}" for i in range(1, 22)}, hand)
        assigned = {(r + board["row_offset"], c + board["col_offset"]): pin
                    for r, pins in enumerate(matrix["direct_pins"]) for c, pin in enumerate(pins)
                    if pin != "_"}
        reference = {(int(s["row"]), int(s["column"])): s["gpio"].replace(".", "_") for s in rows}
        require(assigned == reference, f"{hand} GPIO assignment differs from EV5")
        require(expected.keys().isdisjoint(assigned), "overlapping halves")
        expected.update(reference)
    layout = config["layout"]
    order = [tuple(map(int, p)) for p in re.findall(r"\((\d+),(\d+)\)", layout["map"])]
    labels = [tuple(map(int, key.split(","))) for line in vial["layouts"]["keymap"]
              for key in line if isinstance(key, str)]
    require(len(expected) == len(order) == len(labels) == 42, "physical key count")
    require(set(expected) == set(order) == set(labels), "Vial or firmware layout mismatch")
    require(all(len(layer["keys"].split()) == 42 for layer in config["keymap"]["layer"]), "layer size")
    require(all(tuple(key) in expected for key in config["host"]["unlock_keys"]), "unlock keys")
    require(vial["matrix"] == {"rows": layout["rows"], "cols": layout["cols"]}, "dimensions")
    for v, k in [("vendorId", "vendor_id"), ("productId", "product_id")]:
        require(int(vial[v], 16) == config["keyboard"][k], v)


def read_image(path, limit):
    image = bytearray(b"\xff") * limit
    used = bytearray(limit)
    base, eof = 0, False
    for line in path.read_text().splitlines():
        require(line.startswith(":") and not eof, f"{path.name}: misplaced record")
        record = bytes.fromhex(line[1:])
        size, offset, kind = struct.unpack(">BHB", record[:4])
        data = record[4:-1]
        require(len(data) == size and sum(record) % 256 == 0, f"{path.name}: checksum")
        if kind == 0:
            start = base + offset
            end = start + size
            require(end <= limit and not any(used[start:end]), f"{path.name}: flash range")
            image[start:end] = data
            used[start:end] = bytes([1]) * size
        elif kind in (2, 4):
            require(size == 2 and offset == 0, "extended address")
            base = int.from_bytes(data, "big") << (4 if kind == 2 else 16)
        elif kind == 1:
            require(size == offset == 0, "invalid EOF")
            eof = True
        else:
            require(kind in (3, 5) and size == 4 and offset == 0, "invalid start record")
    require(eof and all(used[:8]), f"{path.name}: incomplete image")
    sp, reset = struct.unpack_from("<II", image)
    require(0x20000000 < sp <= 0x20040000 and sp % 8 == 0, f"{path.name}: stack")
    require(reset & 1 and reset - 1 < limit and used[reset - 1], f"{path.name}: reset vector")
    return image


def main():
    config = tomllib.loads((ROOT / "keyboard.toml").read_text())
    vial = json.loads((ROOT / "vial.json").read_text())
    verify_matrix(config, vial)
    limit = config["storage"]["start_addr"]
    require(limit + 4096 * config["storage"]["num_sectors"] == 0x100000, "storage partition")
    central = read_image(ROOT / "firmware/left-central.hex", limit)
    peripheral = read_image(ROOT / "firmware/right-peripheral.hex", limit)
    require(central != peripheral, "identical firmware for both halves")
    offset = central.index(b"\xfd7zXZ\0")
    encoded = lzma.LZMADecompressor().decompress(central[offset:])
    require(json.loads(encoded) == vial, "Vial definition in central firmware")
    print("OK: 42 switches, all layers, Vial definition and both SWD images")


if __name__ == "__main__":
    main()
