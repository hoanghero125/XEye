#!/bin/bash
# Orange Pi 5 (RK3588) setup: conda env + Python deps + project-local NPU runtimes.
# The board ships older runtimes in /usr/lib (RKLLM 1.1.4, RKNN 2.3.0); the Qwen3-VL model needs
# RKLLM 1.3.1 and RKNN 2.3.2, so those go into lib/ and are loaded from there. /usr/lib is untouched.
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
CONDA="$HOME/miniconda3/bin/conda"
ENV="xeye"
PY="$HOME/miniconda3/envs/$ENV/bin/python"
LIB="$ROOT/lib"

RKLLM_RAW="https://raw.githubusercontent.com/airockchip/rknn-llm/release-v1.3.1"
RKNN_RAW="https://raw.githubusercontent.com/airockchip/rknn-toolkit2/v2.3.2"
LITE_WHL="rknn_toolkit_lite2-2.3.2-cp311-cp311-manylinux_2_17_aarch64.manylinux2014_aarch64.whl"

echo "==> [1/4] Conda environment: $ENV (Python 3.11)"
if "$CONDA" env list | grep -q "^$ENV "; then
    echo "    Already exists, skipping."
else
    "$CONDA" create -n "$ENV" -c conda-forge --override-channels python=3.11 -y
fi

echo "==> [2/4] Python dependencies"
"$PY" -m pip install --upgrade pip wheel setuptools
"$PY" -m pip install -r "$ROOT/requirements.txt"

echo "==> [3/4] NPU runtimes into lib/"
mkdir -p "$LIB"
fetch() {   # fetch URL DEST — skip if already present
    if [ -s "$2" ]; then echo "    [skip] $(basename "$2")"; else curl -fL --retry 3 -o "$2" "$1"; fi
}
fetch "$RKLLM_RAW/rkllm-runtime/Linux/librkllm_api/aarch64/librkllmrt.so" "$LIB/librkllmrt.so"
# Qwen3.5 builds were converted with toolkit 1.3.0 and need the matching runtime (see vlm_rk.MODELS)
fetch "https://raw.githubusercontent.com/airockchip/rknn-llm/release-v1.3.0/rkllm-runtime/Linux/librkllm_api/aarch64/librkllmrt.so" "$LIB/librkllmrt-1.3.0.so"
fetch "$RKLLM_RAW/rkllm-runtime/Linux/librkllm_api/include/rkllm.h"       "$LIB/rkllm.h"
fetch "$RKLLM_RAW/scripts/fix_freq_rk3588.sh"                              "$LIB/fix_freq_rk3588.sh"
fetch "$RKNN_RAW/rknpu2/runtime/Linux/librknn_api/aarch64/librknnrt.so"    "$LIB/librknnrt.so"
fetch "$RKNN_RAW/rknn-toolkit-lite2/packages/$LITE_WHL"                    "$LIB/$LITE_WHL"
chmod +x "$LIB/fix_freq_rk3588.sh"
"$PY" -m pip install "$LIB/$LITE_WHL"

# RKNNLite always opens /usr/lib/librknnrt.so (path is hard-coded in its runtime), so the 2.3.2
# runtime has to be installed there. The original is kept as librknnrt.so.<version>.bak.
if ! cmp -s "$LIB/librknnrt.so" /usr/lib/librknnrt.so; then
    old="$(strings /usr/lib/librknnrt.so 2>/dev/null | grep -m1 -o 'librknnrt version: [0-9.]*' | awk '{print $3}')"
    echo "    Installing RKNN 2.3.2 into /usr/lib (sudo; backup: librknnrt.so.${old:-old}.bak)"
    [ -e /usr/lib/librknnrt.so ] && sudo cp -n /usr/lib/librknnrt.so "/usr/lib/librknnrt.so.${old:-old}.bak"
    sudo cp "$LIB/librknnrt.so" /usr/lib/librknnrt.so
    sudo ldconfig
fi

echo "    $(strings "$LIB/librkllmrt.so" | grep -m1 'RKLLM SDK')"
echo "    $(strings "$LIB/librknnrt.so" | grep -m1 'librknnrt version')"

echo "==> [4/4] Directories"
mkdir -p "$ROOT/models" "$ROOT/data/audio"

echo ""
echo "Setup complete."
echo "Next: conda activate $ENV && python download_models.py"
echo "Before measuring: sudo $LIB/fix_freq_rk3588.sh   (locks NPU/CPU/DDR clocks at max)"
