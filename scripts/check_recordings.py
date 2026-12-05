"""Transcribe every recorded eval question with the STT model and compare it with the question text.

    python scripts/check_recordings.py --qa eval/qa.jsonl --audio data/eval/audio

Catches empty, clipped or misread recordings before they are used, and measures STT word error
rate on real speech. Writes data/eval/stt_check.json (per-question transcript + WER).
"""
import argparse
import json
import os
import re
import statistics
import time
import unicodedata
import wave
from pathlib import Path

import numpy as np
import sherpa_onnx

ROOT = Path(__file__).resolve().parent.parent
STT_DIR = ROOT / "models" / "stt"


def words(s: str) -> list[str]:
    s = unicodedata.normalize("NFC", s.lower())
    return re.sub(r"[^\w\s]", " ", s).split()


def word_errors(ref: str, hyp: str) -> tuple[int, int]:
    """(edit distance in words, reference length)."""
    r, h = words(ref), words(hyp)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
    return d[len(h)], len(r)


def peak_rss_mb() -> float:
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024
    except OSError:
        pass
    return 0.0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "eval" / "stt_check.json")
    parser.add_argument("--show", type=int, default=15, help="print the N worst transcripts")
    parser.add_argument("--model-dir", type=Path, default=STT_DIR)
    parser.add_argument("--tag", default="epoch-11-avg-2", help="ONNX file tag (30M model: epoch-20-avg-10)")
    args = parser.parse_args()

    try:
        os.sched_setaffinity(0, {4, 5, 6, 7})
    except (AttributeError, OSError):
        pass
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=str(args.model_dir / f"encoder-{args.tag}.int8.onnx"),
        decoder=str(args.model_dir / f"decoder-{args.tag}.int8.onnx"),
        joiner=str(args.model_dir / f"joiner-{args.tag}.int8.onnx"),
        tokens=str(args.model_dir / "config.json"),
        num_threads=4, sample_rate=16000, decoding_method="greedy_search")

    rows = [json.loads(line) for line in args.qa.read_text(encoding="utf-8").splitlines() if line.strip()]
    out, total_err, total_ref, times = [], 0, 0, []
    for r in rows:
        path = args.audio / (Path(r["file"]).stem + ".wav")
        if not path.is_file():
            print(f"[skip] no recording for #{r.get('id')} {r['file']}")
            continue
        with wave.open(str(path)) as w:
            sr = w.getframerate()
            pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        t0 = time.time()
        stream = rec.create_stream()
        stream.accept_waveform(sr, pcm)
        rec.decode_stream(stream)
        times.append(time.time() - t0)
        hyp = stream.result.text.strip().lower()
        err, n = word_errors(r["question"], hyp)
        total_err += err
        total_ref += n
        out.append({"id": r.get("id"), "file": r["file"], "question": r["question"], "stt": hyp,
                    "wer": round(err / max(1, n), 3), "seconds": round(len(pcm) / sr, 2)})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    exact = sum(o["wer"] == 0 for o in out)
    print(f"{len(out)} recordings | corpus WER {total_err / total_ref:.3f} | exact {exact}/{len(out)} | "
          f"decode median {statistics.median(times) * 1000:.0f} ms, max {max(times) * 1000:.0f} ms | "
          f"peak RSS {peak_rss_mb():.0f} MB")
    for o in sorted(out, key=lambda o: -o["wer"])[:args.show]:
        print(f"#{o['id']:>3} WER {o['wer']:.2f} ({o['seconds']}s)\n     Q:   {o['question']}\n     STT: {o['stt']}")


if __name__ == "__main__":
    main()
