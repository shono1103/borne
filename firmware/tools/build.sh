#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cargo build --release --locked --bins
release_dir="$(cargo metadata --no-deps --format-version 1 | python3 -c 'import json, sys; print(json.load(sys.stdin)["target_directory"])')/thumbv7em-none-eabihf/release"
mkdir -p firmware
arm-none-eabi-objcopy -O ihex "$release_dir/central" firmware/left-central.hex
arm-none-eabi-objcopy -O ihex "$release_dir/peripheral" firmware/right-peripheral.hex
python3 tools/verify.py
(cd firmware && sha256sum left-central.hex right-peripheral.hex > SHA256SUMS)
