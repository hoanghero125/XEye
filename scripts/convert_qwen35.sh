#!/bin/bash
# Convert Qwen3.5 (2B by default) for the RK3588 NPU ourselves — on an x86_64 Linux host (WSL2 is
# fine), following rknn-llm release-v1.3.1 examples/multimodal_model_demo:
#   vision tower -> ONNX (export_vision.py) -> RKNN 448x448 fp16 (export_vision_rknn.py)
#   calibration inputs from the 20 bundled image+text samples (make_input_embeds_for_quantize.py)
#   language model -> RKLLM w8a8 rk3588 (export_rkllm.py)
# The prebuilt HanzoHuang files ignored the image on the board; this rebuilds both halves from the
# official Qwen weights so they are guaranteed to belong together.
#
#   bash scripts/convert_qwen35.sh [Qwen/Qwen3.5-2B]      -> ~/rkconv/out/*.rknn, *.rkllm
set -e
MODEL_ID="${1:-Qwen/Qwen3.5-2B}"
NAME="$(basename "$MODEL_ID")"
W=~/rkconv
mkdir -p "$W/out" && cd "$W"
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "1/7 rknn-llm release-v1.3.1 (examples + toolkit wheel)"
# Only the files this needs, fetched one by one over HTTP/1.1 with retries: git clone of the repo
# (sparse or not) kept dying mid-transfer from WSL ("HTTP/2 stream was not closed cleanly").
RAW=https://raw.githubusercontent.com/airockchip/rknn-llm/release-v1.3.1
get() { mkdir -p "$(dirname "rknn-llm/$1")"; [ -s "rknn-llm/$1" ] || curl -fL --http1.1 --retry 8 --retry-all-errors -C - -o "rknn-llm/$1" "$RAW/$1"; }
D=examples/multimodal_model_demo
for f in rkllm-toolkit/packages/requirements.txt rkllm-toolkit/packages/rkllm_toolkit-1.3.1-cp312-cp312-linux_x86_64.whl \
         $D/export/export_vision.py $D/export/export_vision_rknn.py $D/export/export_rkllm.py \
         $D/data/make_input_embeds_for_quantize.py $D/data/datasets.json; do get "$f"; done
python3 - <<'PY' > /tmp/rk_images.txt
import json
for item in json.load(open("rknn-llm/examples/multimodal_model_demo/data/datasets.json")):
    print(item["image_path"].rstrip("/") + "/" + item["image"])      # e.g. data/datasets/1.jpg
PY
while read -r img; do get "$D/$img"; done < /tmp/rk_images.txt
ls rknn-llm/$D/data/datasets | wc -l

log "2/7 venv-llm: rkllm-toolkit 1.3.1 + CPU torch"
if [ ! -x venv-llm/bin/python ]; then
  python3 -m venv venv-llm
  venv-llm/bin/pip install -q --upgrade pip wheel
  venv-llm/bin/pip install -q torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cpu
  # auto_gptq is listed but only needed for GPTQ-quantised inputs; it does not build on py3.12.
  grep -v auto_gptq rknn-llm/rkllm-toolkit/packages/requirements.txt > req-llm.txt
  venv-llm/bin/pip install -q -r req-llm.txt
  venv-llm/bin/pip install -q --no-deps rknn-llm/rkllm-toolkit/packages/rkllm_toolkit-1.3.1-cp312-cp312-linux_x86_64.whl
  venv-llm/bin/pip install -q onnx onnxscript
fi

log "3/7 venv-rknn: rknn-toolkit2 2.3.2"
if [ ! -x venv-rknn/bin/python ]; then
  python3 -m venv venv-rknn
  venv-rknn/bin/pip install -q --upgrade pip wheel
  venv-rknn/bin/pip install -q rknn-toolkit2==2.3.2
fi
# rknn-toolkit2 2.3.2 imports pkg_resources (removed in setuptools 81) and uses onnx.mapping
# (removed after onnx 1.16)
venv-rknn/bin/python -c "import pkg_resources" 2>/dev/null || venv-rknn/bin/pip install -q "setuptools<81"
venv-rknn/bin/python -c "import onnx; onnx.mapping" 2>/dev/null || venv-rknn/bin/pip install -q "onnx==1.16.2"

log "4/7 download $MODEL_ID"
venv-llm/bin/python -c "from huggingface_hub import snapshot_download; snapshot_download('$MODEL_ID', local_dir='$NAME')"

D=rknn-llm/examples/multimodal_model_demo
cd "$D"
log "5/7 vision -> ONNX -> RKNN (448x448)"
# export_vision.py always writes onnx/qwen3.5_vision.onnx; reuse it only if it is this model's
if [ ! -s onnx/qwen3.5_vision.onnx ] || [ "$(cat onnx/.model 2>/dev/null)" != "$MODEL_ID" ]; then
  ../../../venv-llm/bin/python export/export_vision.py --path "$W/$NAME" --model_name qwen3.5 --height 448 --width 448
  echo "$MODEL_ID" > onnx/.model
fi
../../../venv-rknn/bin/python export/export_vision_rknn.py --path ./onnx/qwen3.5_vision.onnx --model_name qwen3.5 --height 448 --width 448 --target-platform rk3588
cp rknn/qwen3.5_vision_rk3588.rknn "$W/out/${NAME}_vision_rk3588.rknn"

log "6/7 calibration inputs (20 bundled image+text samples)"
../../../venv-llm/bin/python data/make_input_embeds_for_quantize.py --path "$W/$NAME" --model_type qwen3.5
# make_input_embeds writes data/llm_inputs.json; export_rkllm.py reads data/inputs.json
cp data/llm_inputs.json data/inputs.json

log "7/7 language model -> RKLLM w8a8 rk3588"
../../../venv-llm/bin/python export/export_rkllm.py --path "$W/$NAME" --target-platform rk3588 --num_npu_core 3 --quantized_dtype w8a8 --device cpu
cp rkllm/*"$(echo "$NAME" | tr '[:upper:]' '[:lower:]')"*_w8a8_rk3588.rkllm "$W/out/${NAME}_w8a8_rk3588.rkllm"

ls -la "$W/out"
log "CONVERT_DONE"
