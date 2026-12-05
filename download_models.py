"""Download all models. Run once — after this, the server works fully offline."""
import os

from huggingface_hub import hf_hub_download

ROOT = os.path.dirname(os.path.abspath(__file__))


def have(directory: str, files: list[str]) -> bool:
    return all(os.path.isfile(os.path.join(directory, f)) for f in files)


# VLM — Qwen3-VL-4B-Instruct for RK3588: w8a8 LLM (RKLLM 1.3.1) + vision encoder (RKNN 2.3.2).
# hf_hub_download keeps the repo's subfolder, so files land in models/qwen3vl/v1.3.1/RK3588/.
VLM_REPO  = "HanzoHuang/Qwen3-VL-4B-Instruct-RKLLM"
VLM_SUB   = "v1.3.1/RK3588"
vlm_dir   = os.path.join(ROOT, "models", "qwen3vl")
vlm_files = [
    "Qwen3-VL-4B-Instruct_RK3588_w8a8.rkllm",
    "Qwen3-VL-4B-Instruct_vision_RK3588.rknn",
]
if have(os.path.join(vlm_dir, VLM_SUB), vlm_files):
    print("\n[skip] VLM — already downloaded.")
else:
    print("\n==> Downloading VLM (Qwen3-VL-4B w8a8 + vision encoder, ~5.3 GiB) ...")
    for filename in vlm_files:
        hf_hub_download(repo_id=VLM_REPO, filename=f"{VLM_SUB}/{filename}", local_dir=vlm_dir)

# STT — ZipFormer-150M CR-CTC-RNNT int8 (replaced the 30M: 3.3% vs 4.3% WER on the 100 recorded
# eval questions, fixing meaning-changing errors; +150 MB RAM, decode ~0.1 s, hidden behind the
# vision encoder). Only the int8 ONNX files — the repo also holds a 2.4 GB PyTorch checkpoint.
STT_REPO  = "hynt/ZipFormer-150M-CR-CTC-RNNT-6000h"
stt_dir   = os.path.join(ROOT, "models", "stt")
stt_files = [
    "encoder-epoch-11-avg-2.int8.onnx",
    "decoder-epoch-11-avg-2.int8.onnx",
    "joiner-epoch-11-avg-2.int8.onnx",
    "config.json",
    "bpe.model",
]
if have(stt_dir, stt_files):
    print("\n[skip] STT — already downloaded.")
else:
    print("\n==> Downloading STT (ZipFormer-150M CR-CTC-RNNT int8, ~150 MB) ...")
    for filename in stt_files:
        hf_hub_download(repo_id=STT_REPO, filename=filename, local_dir=stt_dir)

# TTS — Piper CSA v3 Vietnamese (5 speakers; speaker 0 = Ngọc Lan)
TTS_REPO  = "CakeByVPBank/piper-v3-vietnamese-5speakers"
tts_dir   = os.path.join(ROOT, "models", "piper")
tts_files = [
    "vi_VN-csa-voice-piper-v3-medium.onnx",
    "vi_VN-csa-voice-piper-v3-medium.onnx.json",
]
if have(tts_dir, tts_files):
    print("\n[skip] TTS — already downloaded.")
else:
    print("\n==> Downloading TTS (Piper CSA v3 medium) ...")
    for filename in tts_files:
        hf_hub_download(repo_id=TTS_REPO, filename=filename, local_dir=tts_dir)

print("\nDone. Server runs fully offline from here.")
