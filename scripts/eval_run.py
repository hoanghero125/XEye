"""Run the full AI chain over the eval set with one VLM and record everything.

    python scripts/eval_run.py --model qwen3vl-4b
    python scripts/eval_run.py --model internvl35-2b --limit 3        # smoke test

Per image, exactly what the device will do: the recorded question WAV goes to STT (CPU) while the
image goes through the vision encoder (NPU); the STT transcript is the VLM's question; the
answer streams through the chunker into Piper. Writes data/eval/runs/<model>/:
  results.jsonl   per image: STT text, answer, chunks, timings, decode rate, temperature
  answers/<id>.wav the spoken answer as the user would hear it (planned pauses included)
  summary.json    medians / p90 against the spec §6 targets
"""
import argparse
import json
import queue
import statistics
import sys
import threading
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from PIL import Image  # noqa: E402

from bench_vlm import SYSTEM_PROMPT, MemPeak, fmt_bytes  # noqa: E402
from stt_zipformer import ZipformerSTT  # noqa: E402
from textproc import Chunker  # noqa: E402
from tts_piper import SAMPLE_RATE, PiperTTS  # noqa: E402
from vlm_rk import LIB_DIR, MODELS, QWEN_POSTFIX, RKLLM, VisionEncoder, model_paths  # noqa: E402

PIPER_MODEL = ROOT / "models/piper/vi_VN-csa-voice-piper-v3-medium.onnx"
DEFAULT_QUESTION = "Mô tả những gì bạn thấy."
SENTENCE_END = ".!?…"


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path)) as w:
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return pcm, sr


def temp_c() -> float:
    return max(int(t.read_text()) for t in Path("/sys/class/thermal").glob("thermal_zone*/temp")) / 1000


def one(stt, enc, llm, tts, image_tags, pcm, sr, image, overlap=False):
    with ThreadPoolExecutor(max_workers=2) as pool:      # STT on CPU || vision encoder on NPU
        if overlap:   # the photo is taken at the button press: encode it while the question is spoken
            t_press = time.time()
            f_vis = pool.submit(lambda: (enc.encode(image), time.time()))
            time.sleep(max(0.0, t_press + len(pcm) / sr - time.time()))
        t_ready = time.time()                            # end of the spoken question: timing starts here
        f_stt = pool.submit(lambda: (stt.transcribe(pcm, sr), time.time() - t_ready))
        if not overlap:
            f_vis = pool.submit(lambda: (enc.encode(image), time.time()))
        (question, t_stt), (embed, t_vis_done) = f_stt.result(), f_vis.result()
        t_vision = t_vis_done - t_ready                  # negative: finished before the user stopped talking
    question = question or DEFAULT_QUESTION

    chunks: queue.Queue = queue.Queue()
    synth = []                                           # (chunk, done_rel, audio_s, synth_s, pcm)

    def tts_worker():
        while (chunk := chunks.get()) is not None:
            t0 = time.time()
            audio = tts.synthesize(chunk)
            synth.append((chunk, time.time() - t_ready, len(audio) / 2 / SAMPLE_RATE,
                          time.time() - t0, audio))

    worker = threading.Thread(target=tts_worker)
    worker.start()
    chunker, text, t_first_piece, t_first_chunk = Chunker(merge_under=0), [], None, None
    try:
        for piece in llm.stream(question, embed, enc.n_tokens, image_size=enc.size, image_tags=image_tags):
            t_first_piece = t_first_piece or time.time() - t_ready
            text.append(piece)
            for c in chunker.feed(piece):
                t_first_chunk = t_first_chunk or time.time() - t_ready
                chunks.put(c)
        for c in chunker.flush():
            t_first_chunk = t_first_chunk or time.time() - t_ready
            chunks.put(c)
    finally:
        chunks.put(None)
        worker.join()

    # Playback timeline: a chunk starts when synthesised and the previous one (plus its planned
    # sentence pause) has finished; a gap is silence beyond the planned pause.
    def pause(chunk):
        return tts.sentence_silence if chunk.rstrip()[-1:] in SENTENCE_END else 0.0

    spoken, gaps = [], []
    first_sound = synth[0][1] if synth else None
    end = first_sound or 0.0
    for i, (chunk, done, audio_s, _, audio) in enumerate(synth):
        if i:
            gaps.append(max(0.0, done - end))
            end = max(end, done)
        end += audio_s + pause(chunk)
        spoken.append(audio + b"\x00\x00" * int(SAMPLE_RATE * pause(chunk)))
    p = llm.last_perf
    return {
        "stt": question, "answer": "".join(text).strip(), "chunks": [s[0] for s in synth],
        "t_stt": round(t_stt, 3), "t_vision": round(t_vision, 3),
        "first_piece": t_first_piece and round(t_first_piece, 3),
        "first_chunk": t_first_chunk and round(t_first_chunk, 3),
        "first_sound": first_sound and round(first_sound, 3),
        "max_gap": round(max(gaps, default=0.0), 3),
        "prefill_ms": round(p.get("prefill_ms", 0)), "prefill_tokens": p.get("prefill_tokens"),
        "gen_tokens": p.get("generate_tokens"),
        "tok_s": round(p["generate_tokens"] / p["generate_ms"] * 1000, 2) if p.get("generate_ms") else None,
        "rtf": round(statistics.median(s[3] / s[2] for s in synth if s[2] > 0), 3) if synth else None,
        "audio_s": round(end - (first_sound or 0.0), 2),
        "temp_c": temp_c(),
    }, b"".join(spoken)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=sorted(MODELS), required=True)
    parser.add_argument("--qa", type=Path, default=ROOT / "eval" / "qa.jsonl")
    parser.add_argument("--images", type=Path, default=ROOT / "data" / "eval" / "images")
    parser.add_argument("--audio", type=Path, default=ROOT / "data" / "eval" / "audio")
    parser.add_argument("--out", type=Path, help="default data/eval/runs/<model>[-<tag>]")
    parser.add_argument("--tag", default="", help="suffix for the run folder")
    parser.add_argument("--limit", type=int, default=0, help="only the first N items")
    parser.add_argument("--alt-tags", action="store_true", help="use the model's alternative image tags")
    parser.add_argument("--llm-mask", type=lambda s: int(s, 0), default=0xE0)
    parser.add_argument("--piper-cores", default="4,5")
    parser.add_argument("--piper-threads", type=int, default=2)
    parser.add_argument("--ctx", type=int, default=1024)
    parser.add_argument("--base-domain-id", type=int, default=1)
    parser.add_argument("--overlap", action="store_true",
                        help="run the vision encoder while the question is being spoken (from the button press)")
    args = parser.parse_args()

    llm_path, vision_path, tags = model_paths(args.model)
    if args.alt_tags:
        tags = MODELS[args.model]["image_tags_alt"]
    out = args.out or ROOT / "data" / "eval" / "runs" / (args.model + (f"-{args.tag}" if args.tag else ""))
    (out / "answers").mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in args.qa.read_text(encoding="utf-8").splitlines() if l.strip()]
    if args.limit:
        rows = rows[:args.limit]

    with MemPeak() as mem:
        t0 = time.time()
        stt = ZipformerSTT()
        enc = VisionEncoder(vision_path, size=MODELS[args.model].get("image_size", VisionEncoder.SIZE))
        llm = RKLLM(llm_path, SYSTEM_PROMPT, cpus_mask=args.llm_mask, max_context_len=args.ctx,
                    lib_path=str(LIB_DIR / MODELS[args.model].get("runtime", "librkllmrt.so")),
                    base_domain_id=args.base_domain_id,
                    prompt_postfix=MODELS[args.model].get("postfix", QWEN_POSTFIX),
                    native_template=MODELS[args.model].get("native_template", False))
        tts = PiperTTS(str(PIPER_MODEL), cores={int(c) for c in args.piper_cores.split(",")},
                       threads=args.piper_threads)
        print(f"[load] {args.model} in {time.time()-t0:.1f}s, {fmt_bytes(MemPeak.used())} used, "
              f"image tags {tags}", flush=True)

        warm_pcm, warm_sr = read_wav(args.audio / (Path(rows[-1]["file"]).stem + ".wav"))
        one(stt, enc, llm, tts, tags, warm_pcm, warm_sr, Image.open(args.images / rows[-1]["file"]), args.overlap)

        results = []
        with open(out / "results.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                pcm, sr = read_wav(args.audio / (Path(r["file"]).stem + ".wav"))
                res, spoken = one(stt, enc, llm, tts, tags, pcm, sr, Image.open(args.images / r["file"]), args.overlap)
                res = {"id": r["id"], "file": r["file"], "model": args.model, **res}
                results.append(res)
                f.write(json.dumps(res, ensure_ascii=False) + "\n")
                f.flush()
                with wave.open(str(out / "answers" / f"{r['id']:03d}.wav"), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(SAMPLE_RATE)
                    w.writeframes(spoken)
                print(f"[{r['id']:3d}] {res['first_sound'] or 0:5.2f}s  {res['tok_s'] or 0:4.1f} tok/s  "
                      f"{res['temp_c']:.0f}°C  Q: {res['stt']}\n      A: {res['answer']}", flush=True)
        llm.close()
        enc.close()

    def med(k):
        v = [r[k] for r in results if r[k] is not None]
        return statistics.median(v) if v else None

    def p90(k):
        v = sorted(r[k] for r in results if r[k] is not None)
        return v[int(0.9 * (len(v) - 1))] if v else None

    summary = {
        "model": args.model, "n": len(results), "image_tags": tags, "overlap": args.overlap,
        "llm_mask": hex(args.llm_mask), "piper_cores": args.piper_cores,
        "first_sound_median": med("first_sound"), "first_sound_p90": p90("first_sound"),
        "tok_s_median": med("tok_s"), "rtf_median": med("rtf"),
        "max_gap_median": med("max_gap"), "max_gap_p90": p90("max_gap"),
        "t_stt_median": med("t_stt"), "t_vision_median": med("t_vision"),
        "prefill_ms_median": med("prefill_ms"), "gen_tokens_median": med("gen_tokens"),
        "peak_mem_gb": round(mem.peak / 1e9, 2), "peak_mem_gib": round(mem.peak / 2**30, 2),
        "max_temp_c": max(r["temp_c"] for r in results),
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
