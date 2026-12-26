#!/usr/bin/env bash
# Builds build/sigil.wasm: the spell's core as a zero-import wasm
# module for the SanguineOS desktop. The spell itself is unchanged.
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_CC="${BLOOD_CC:-$(command -v clang || command -v clang-23)}"
export BLOOD_WASM_LD="${BLOOD_WASM_LD:-$(command -v wasm-ld || command -v wasm-ld-23)}"
mkdir -p build
blood build web --emit cdylib --target wasm32-unknown-unknown -o build/sigil.wasm
