#!/usr/bin/env python3
"""Download the component documents listed in assets/README.md."""

from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

DOCUMENTS = {
    "U1-raytac-mdbt50q-1mv2-rev-l.pdf": (
        "https://atta.szlcsc.com/upload/public/pdf/source/20230606/"
        "35774BD2C96BA53AFB7E2DA8EC789E8F.pdf"
    ),
    "U2-ti-tps2116.pdf": "https://www.ti.com/lit/ds/symlink/tps2116.pdf",
    "U3-microchip-mcp1640-ds20002234e.pdf": (
        "https://ww1.microchip.com/downloads/aemDocuments/documents/APID/"
        "ProductDocuments/DataSheets/MCP1640-Family-Data-Sheet-DS20002234E.pdf"
    ),
    "D1-ti-tpd4e05u06.pdf": "https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf",
    "J2-gct-usb4105.pdf": "https://gct.co/files/drawings/usb4105.pdf",
    "L1-coilcraft-xal40xx.pdf": (
        "https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf"
    ),
    "SW23-ck-pcm-series.pdf": (
        "https://www.littelfuse.com/assetdocs/littelfuse-ck-slide-pcm-series-datasheet"
        "?assetguid=d2f6a96c-7a9a-4c4e-a5aa-4fe3075dffe5"
    ),
    "BT1-takachi-sn3-1pc.pdf": (
        "https://www.takachi-enclosure.com/assets/attachments/images/SN3-1PC.pdf"
    ),
    "SW1-SW21-kailh-cpg151101s11-16-candidate.pdf": (
        "https://www.kailhswitch.com/Content/upload/pdf/202215927/CPG151101S11-16.pdf?rnd=109"
    ),
}


def download(url: str, destination: Path) -> None:
    with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
        temporary = Path(output.name)
    try:
        subprocess.run(
            ["curl", "--fail", "--silent", "--show-error", "--location",
             "--retry", "1", "--max-time", "60", "--output", str(temporary), url],
            check=True,
        )
        data = temporary.read_bytes()
        if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
            raise ValueError("response is not a complete PDF")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    folder = Path(__file__).resolve().parent / "datasheets"
    folder.mkdir(exist_ok=True)
    failed = False
    for name, url in DOCUMENTS.items():
        try:
            download(url, folder / name)
            print(f"Saved {name}")
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
