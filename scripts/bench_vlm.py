"""Benchmark Qwen3-VL (vision encoder + RKLLM) on the NPU with streamed output.

    python scripts/bench_vlm.py --text-only "Xin chào, bạn là ai?"
    python scripts/bench_vlm.py demo/images/IMG_6817.jpg --question "Mô tả khung cảnh trước mặt tôi"
    python scripts/bench_vlm.py demo/images/IMG_6817.jpg --question ""      # default prompt
    python scripts/bench_vlm.py demo/images/IMG_6817.jpg --trace            # dump raw callbacks
"""
import argparse
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from PIL import Image  # noqa: E402

from vlm_rk import RKLLM, VisionEncoder  # noqa: E402

MODEL_DIR = ROOT / "models/qwen3vl/v1.3.1/RK3588"
LLM_MODEL = MODEL_DIR / "Qwen3-VL-4B-Instruct_RK3588_w8a8.rkllm"
VISION_MODEL = MODEL_DIR / "Qwen3-VL-4B-Instruct_vision_RK3588.rknn"

SYSTEM_PROMPT = ("Trả lời bằng tiếng Việt. Câu đầu nói ngay ý chính, tối đa 12 từ. "
                 "Tổng cộng không quá 3 câu ngắn, không dùng ký hiệu.")
DEFAULT_QUESTION = "Mô tả những gì bạn thấy."
VI_CHARS = set("ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵ")


class MemPeak:
    """Peak of MemTotal - MemAvailable while running, sampled at 10 Hz."""

    def __init__(self):
        self.peak = 0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    @staticmethod
    def used() -> int:
        info = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, v = line.split(":")
            info[k] = int(v.split()[0]) * 1024
        return info["MemTotal"] - info["MemAvailable"]

    def _run(self):
        while not self._stop.is_set():
            self.peak = max(self.peak, self.used())
            time.sleep(0.1)

    def __enter__(self):
        self._t.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._t.join()


def variant(image: Image.Image, i: int) -> Image.Image:
    """A visibly different but same-scene image per run index."""
    w, h = image.size
    if i % 2:
        image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    k = 0.04 * (i // 2)                               # progressively tighter centre crops
    return image.crop((int(w * k), int(h * k), int(w * (1 - k)), int(h * (1 - k))))


def fmt_bytes(n: int) -> str:
    return f"{n/1e9:.2f} GB / {n/2**30:.2f} GiB"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", nargs="?")
    parser.add_argument("--question", default=DEFAULT_QUESTION)
    parser.add_argument("--text-only", metavar="PROMPT")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--base-domain-id", type=int, default=1)
    parser.add_argument("--cpus-mask", type=lambda s: int(s, 0), default=0xE0,
                        help="RKLLM CPU mask (default 0xE0 = CPU5-7; needs >= 3 CPUs)")
    parser.add_argument("--trace", action="store_true", help="print raw RKLLM callbacks")
    parser.add_argument("--vary", action="store_true",
                        help="use a different crop/mirror of the image each run, so no run can "
                             "reuse the previous run's cached prefill")
    args = parser.parse_args()
    if not args.text_only and not args.image:
        parser.error("give an image, or --text-only PROMPT")

    with MemPeak() as mem:
        t0 = time.time()
        llm = RKLLM(str(LLM_MODEL), SYSTEM_PROMPT, base_domain_id=args.base_domain_id,
                    cpus_mask=args.cpus_mask)
        print(f"[load] RKLLM {time.time()-t0:.2f}s")
        enc = None
        if not args.text_only:
            t0 = time.time()
            enc = VisionEncoder(str(VISION_MODEL))
            print(f"[load] vision {time.time()-t0:.2f}s")
        print(f"[mem] after load: {fmt_bytes(MemPeak.used())}")

        question = args.text_only or (args.question.strip() or DEFAULT_QUESTION)
        for run in range(args.runs):
            embed, t_enc = None, 0.0
            if enc:
                t0 = time.time()
                image = Image.open(args.image)
                if args.vary:
                    image = variant(image, run)
                embed = enc.encode(image)
                t_enc = time.time() - t0
            llm.trace = [] if args.trace else None
            pieces, t_first = [], None
            t0 = time.time()
            for piece in llm.stream(question, embed, enc.n_tokens if enc else 0):
                if t_first is None:
                    t_first = time.time() - t0
                pieces.append(piece)
            total = time.time() - t0
            text = "".join(pieces)

            p = llm.last_perf
            tok_s = p["generate_tokens"] / p["generate_ms"] * 1000 if p.get("generate_ms") else 0
            print(f"\n[run {run+1}] {text}")
            print(f"  vision encode {t_enc:.2f}s | first piece {t_first or 0:.2f}s | total {total:.2f}s")
            print(f"  prefill {p.get('prefill_ms', 0):.0f}ms / {p.get('prefill_tokens')} tok | "
                  f"decode {p.get('generate_tokens')} tok in {p.get('generate_ms', 0):.0f}ms "
                  f"= {tok_s:.2f} tok/s (target ≥ 6.0) | rkllm VmHWM {p.get('memory_mb', 0):.0f} MB")
            print(f"  pieces={len(pieces)}  U+FFFD={'YES' if chr(0xFFFD) in text else 'no'}  "
                  f"template-leak={'YES' if '<|im_' in text else 'no'}  "
                  f"vietnamese={'yes' if VI_CHARS & set(text.lower()) else 'NO'}")
            if llm.trace is not None:
                raw = b"".join(t for s, t in llm.trace if t and s in (0, 1))
                waiting = [(s, t) for s, t in llm.trace if s == 1]
                print(f"  trace: {len(llm.trace)} callbacks, {len(waiting)} WAITING, "
                      f"raw-bytes decode == streamed: {raw.decode('utf-8', 'replace') == text}")
                for s, t in llm.trace[:40]:
                    print(f"    state={s} text={t!r}")

        llm.close()
        if enc:
            enc.close()
    print(f"\n[mem] peak system used: {fmt_bytes(mem.peak)}  (target ≤ 7.2)")


if __name__ == "__main__":
    main()
