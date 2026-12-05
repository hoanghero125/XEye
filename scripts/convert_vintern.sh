#!/bin/bash
# Convert 5CD-AI/Vintern-3B-beta (InternViT-300M + Qwen2.5-3B, Vietnamese-tuned InternVL) for the
# RK3588 NPU, on an x86_64 Linux host. Needs ~/rkconv from scripts/convert_qwen35.sh (rknn-llm
# example files, venv-llm, venv-rknn). Works in ~/rkconv/vintern so it never touches that run.
#   vision tower + projector -> ONNX -> RKNN 448x448 fp16   (one tile, 256 image tokens)
#   language model -> RKLLM w8a8 rk3588, calibrated on the 20 bundled image+text samples
# License: Qwen Research License + HANDS-VNOnDB terms -> non-commercial use only.
#
#   bash scripts/convert_vintern.sh      -> ~/rkconv/out/Vintern-3B-beta_*
set -e
MODEL_ID=5CD-AI/Vintern-3B-beta
NAME=Vintern-3B-beta
W=~/rkconv
V=$W/vintern
EX=$W/rknn-llm/examples/multimodal_model_demo
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$V/export" "$W/out"
log() { echo "[$(date +%H:%M:%S)] $*"; }

log "1/5 venv-vintern: transformers 4.x for the model's remote code"
if [ ! -x "$W/venv-vintern/bin/python" ]; then
  python3 -m venv "$W/venv-vintern"
  "$W/venv-vintern/bin/pip" install -q --upgrade pip wheel
  "$W/venv-vintern/bin/pip" install -q torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cpu
  "$W/venv-vintern/bin/pip" install -q transformers==4.46.3 timm einops sentencepiece accelerate onnx==1.17.0 pillow huggingface_hub
fi

log "2/5 download $MODEL_ID"
"$W/venv-vintern/bin/python" -c "from huggingface_hub import snapshot_download; snapshot_download('$MODEL_ID', local_dir='$W/$NAME')"

log "3/5 vision ONNX, calibration samples, language model alone"
"$W/venv-vintern/bin/python" "$HERE/vintern_prep.py" "$W/$NAME" "$EX/data/datasets" "$V"

cd "$V"
log "4/5 vision ONNX -> RKNN (448x448)"
"$W/venv-rknn/bin/python" "$EX/export/export_vision_rknn.py" --path ./onnx/internvl3_vintern_vision.onnx \
  --model_name internvl3-1b --height 448 --width 448 --target-platform rk3588
cp rknn/internvl3_vintern_vision_rk3588.rknn "$W/out/${NAME}_vision_rk3588.rknn"

log "5/5 language model -> RKLLM w8a8 rk3588"
cp "$EX/export/export_rkllm.py" export/      # reads ./data/inputs.json, writes ./rkllm/
"$W/venv-llm/bin/python" export/export_rkllm.py --path "$V/llm" --target-platform rk3588 --num_npu_core 3 \
  --quantized_dtype w8a8 --device cpu
cp rkllm/llm_w8a8_rk3588.rkllm "$W/out/${NAME}_w8a8_rk3588.rkllm"

ls -la "$W/out"
log "CONVERT_DONE"
