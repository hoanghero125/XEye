"""Benchmark the Qwen3-VL vision encoder on the NPU.

    python scripts/bench_vision.py demo/images/IMG_6817.jpg [--runs 5]
"""
import argparse
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from PIL import Image  # noqa: E402

from vlm_rk import VisionEncoder  # noqa: E402

MODEL = ROOT / "models/qwen3vl/v1.3.1/RK3588/Qwen3-VL-4B-Instruct_vision_RK3588.rknn"


def loaded_libs() -> list[str]:
    return sorted({line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines()
                   if "librknnrt" in line or "librkllmrt" in line})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image")
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()

    t0 = time.time()
    enc = VisionEncoder(str(MODEL))
    print(f"[load] {time.time()-t0:.2f}s  libs: {loaded_libs()}")

    image = Image.open(args.image)
    times = []
    for _ in range(args.runs + 1):                    # first run is warm-up, not counted
        t0 = time.time()
        embed = enc.encode(image)
        times.append(time.time() - t0)
    print(f"[vision] raw output shapes: {enc.raw_shapes}")
    print(f"[vision] embedding {embed.shape} {embed.dtype} C-contig={embed.flags['C_CONTIGUOUS']} "
          f"mean={embed.mean():.4f} std={embed.std():.4f} finite={bool(abs(embed).max() < 1e30)}")
    print(f"[vision] encode median {statistics.median(times[1:]):.3f}s over {args.runs} runs "
          f"(first {times[0]:.3f}s)")
    enc.close()


if __name__ == "__main__":
    main()
