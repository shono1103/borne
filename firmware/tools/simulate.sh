#!/usr/bin/env bash
set -euo pipefail
project="$(cd "$(dirname "$0")/.." && pwd)"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT
# The simulator is part of RMK's own test suite in the 0.9.0 release.
git clone --quiet --depth 1 --branch rmk-v0.9.0 "${RMK_SOURCE:-https://github.com/rmk-rs/rmk.git}" "$scratch/sdk"
test "$(git -C "$scratch/sdk" rev-parse HEAD)" = 986017d901c7609a9a79167686524f014effa68a
cd "$scratch/sdk/rmk"
mkdir -p tests/ev5/boards
cp "$project/keyboard.toml" tests/ev5/boards/ev5.toml
cp "$project/tests/ev5.toml" tests/ev5/ev5.toml
sed -i 's|run_tests!("tests/scenarios")|run_tests!("tests/ev5")|' tests/integration/main.rs
cp "$project/tests/simulator.lock" Cargo.lock
cargo +1.100.1 nextest run --locked --no-default-features --features vial,host_lock --test integration -E 'test(/^ev5::/)'
