"""In-process prototype of the streamed chain: vision → RKLLM stream → chunker → Piper, with Piper
synthesising chunk N while RKLLM is still decoding. Measures what the server/client will see.

    python scripts/bench_chain.py demo/images/IMG_6817.jpg --runs 5
    python scripts/bench_chain.py demo/images/IMG_6817.jpg --llm-mask 0xF0 --piper-cores 0,1,2,3

STT is not run: it executes on the CPU while the vision encoder runs on the NPU and finishes
well before it (0.05-0.11 s on 1.8 s of audio), so it adds nothing to first sound.
"""
import argparse
import json
import queue
import statistics
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from PIL import Image  # noqa: E402

from bench_vlm import (LLM_MODEL, SYSTEM_PROMPT, VISION_MODEL, MemPeak, fmt_bytes,  # noqa: E402
                       variant)
from textproc import Chunker  # noqa: E402
from tts_piper import SAMPLE_RATE, PiperTTS  # noqa: E402
from vlm_rk import RKLLM, VisionEncoder  # noqa: E402

PIPER_MODEL = ROOT / "models/piper/vi_VN-csa-voice-piper-v3-medium.onnx"


def one_query(enc, llm, tts, image, question, merge_under=40):
    t_ready = time.time()
    embed = enc.encode(image)
    t_vision = time.time() - t_ready

    chunks: queue.Queue = queue.Queue()
    synth = []                                  # (chunk, t_done_rel, audio_s, synth_s)

    def tts_worker():
        while (chunk := chunks.get()) is not None:
            t0 = time.time()
            pcm = tts.synthesize(chunk)
            synth.append((chunk, time.time() - t_ready, len(pcm) / 2 / SAMPLE_RATE, time.time() - t0))

    worker = threading.Thread(target=tts_worker)
    worker.start()
    chunker, t_first_piece, t_first_chunk, text = Chunker(merge_under), None, None, []
    for piece in llm.stream(question, embed, enc.n_tokens):
        t_first_piece = t_first_piece or time.time() - t_ready
        text.append(piece)
        for c in chunker.feed(piece):
            t_first_chunk = t_first_chunk or time.time() - t_ready
            chunks.put(c)
    for c in chunker.flush():
        t_first_chunk = t_first_chunk or time.time() - t_ready
        chunks.put(c)
    chunks.put(None)
    worker.join()

    # Playback simulation: chunk i can start when it is synthesised and chunk i-1 has finished,
    # plus the planned pause after a sentence (the player inserts it between chunks). A gap is
    # only the silence beyond that planned pause.
    def play_s(chunk, audio_s):
        return audio_s + (tts.sentence_silence if chunk.rstrip()[-1:] in ".!?…" else 0.0)

    first_sound = synth[0][1]
    end, gaps = first_sound + play_s(synth[0][0], synth[0][2]), []
    for chunk, done, audio_s, _ in synth[1:]:
        gaps.append(max(0.0, done - end))
        end = max(end, done) + play_s(chunk, audio_s)
    p = llm.last_perf
    return {
        "text": "".join(text), "chunks": [s[0] for s in synth],
        "vision": t_vision, "first_piece": t_first_piece, "first_chunk": t_first_chunk,
        "first_sound": first_sound, "max_gap": max(gaps, default=0.0),
        "prefill_ms": p["prefill_ms"], "prefill_tokens": p["prefill_tokens"],
        "tok_s": p["generate_tokens"] / p["generate_ms"] * 1000,
        "rtf": statistics.median(s[3] / s[2] for s in synth if s[2] > 0),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", nargs="?", help="single image (with --runs crop/mirror variants)")
    parser.add_argument("--eval", type=Path, metavar="MANIFEST",
                        help="run once per image in data/eval/manifest.jsonl instead")
    parser.add_argument("--out", type=Path, help="write per-image results as JSONL")
    parser.add_argument("--question", default="Mô tả khung cảnh trước mặt tôi.")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--llm-mask", type=lambda s: int(s, 0), default=0xE0)
    parser.add_argument("--piper-cores", default="4,5")
    parser.add_argument("--piper-threads", type=int, default=2)
    parser.add_argument("--merge-under", type=int, default=40, help="0 disables merging")
    parser.add_argument("--ctx", type=int, default=2048, help="RKLLM max_context_len")
    args = parser.parse_args()
    piper_cores = {int(c) for c in args.piper_cores.split(",")}
    if bool(args.image) == bool(args.eval):
        parser.error("give either an image or --eval MANIFEST")
    if args.eval:
        entries = [json.loads(line) for line in args.eval.read_text(encoding="utf-8").splitlines()]
        jobs = [(e, Image.open(args.eval.parent / "images" / e["file"])) for e in entries]
    out = open(args.out, "w", encoding="utf-8") if args.out else None

    with MemPeak() as mem:
        llm = RKLLM(str(LLM_MODEL), SYSTEM_PROMPT, cpus_mask=args.llm_mask, max_context_len=args.ctx)
        enc = VisionEncoder(str(VISION_MODEL))
        tts = PiperTTS(str(PIPER_MODEL), cores=piper_cores, threads=args.piper_threads)
        print(f"[load] all models, {fmt_bytes(MemPeak.used())} used; "
              f"llm mask {args.llm_mask:#x}, piper cores {sorted(piper_cores)} x{args.piper_threads}, "
              f"merge_under {args.merge_under}, ctx {args.ctx}")
        if args.eval:
            one_query(enc, llm, tts, jobs[-1][1], args.question)        # warm-up, not counted
        else:
            base = Image.open(args.image)
            jobs = [({"file": f"variant_{i}"}, variant(base, i)) for i in range(args.runs)]
            one_query(enc, llm, tts, variant(base, 11), args.question)  # warm-up (unused crop)

        results = []
        for run, (entry, image) in enumerate(jobs):
            r = one_query(enc, llm, tts, image, args.question, args.merge_under)
            r["temp_c"] = max(int(t.read_text()) for t in
                              Path("/sys/class/thermal").glob("thermal_zone*/temp")) / 1000
            results.append(r)
            if out:
                out.write(json.dumps({**entry, **r}, ensure_ascii=False) + "\n")
                out.flush()
            print(f"\n[run {run+1}] {entry['file']}  {r['temp_c']:.0f}°C\n  {r['text']}")
            print(f"  chunks: {r['chunks']}")
            print(f"  vision {r['vision']:.2f}s | first piece {r['first_piece']:.2f}s | "
                  f"first chunk {r['first_chunk']:.2f}s | FIRST SOUND {r['first_sound']:.2f}s | "
                  f"max gap {r['max_gap']:.2f}s")
            print(f"  prefill {r['prefill_ms']:.0f}ms/{r['prefill_tokens']} tok | "
                  f"decode {r['tok_s']:.2f} tok/s with Piper running | Piper RTF {r['rtf']:.2f}")

        med = lambda k: statistics.median(r[k] for r in results)  # noqa: E731
        p90 = lambda k: sorted(r[k] for r in results)[int(0.9 * (len(results) - 1))]  # noqa: E731
        print("\n[p90] first sound {:.2f}s | max gap {:.2f}s | max temp {:.0f}°C".format(
            p90("first_sound"), p90("max_gap"), max(r["temp_c"] for r in results)))
        print("\n[median] first sound {:.2f}s (≤ 7.0) | decode {:.2f} tok/s (≥ 6.0) | "
              "Piper RTF {:.2f} (≤ 0.30) | max gap {:.2f}s (≤ 1.0)".format(
                  med("first_sound"), med("tok_s"), med("rtf"), med("max_gap")))
    print(f"[mem] peak system used: {fmt_bytes(mem.peak)}  (≤ 7.2)")


if __name__ == "__main__":
    main()
