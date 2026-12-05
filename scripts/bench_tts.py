"""Benchmark Piper TTS on the board: RTF per sentence, which CPUs ORT runs on, sample WAVs.

    python scripts/bench_tts.py                 # synthesize the test sentences
    python scripts/bench_tts.py --play          # also play one on the 3.5mm jack (ES8388)
"""
import argparse
import os
import statistics
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tts_piper import SAMPLE_RATE, PiperTTS  # noqa: E402

MODEL = ROOT / "models" / "piper" / "vi_VN-csa-voice-piper-v3-medium.onnx"

SENTENCES = [  # spec §3 normaliser table + a typical ~80-char answer
    "Đây là tờ 50.000đ.",
    "Thuốc Paracetamol 500mg, uống 2 viên/ngày sau ăn.",
    "Hạn sử dụng: 12/2027.",
    "Biển báo tốc độ tối đa 60km/h, cách 200m.",
    "Đây là một phòng họp với một người đàn ông đang ngồi trước màn hình máy tính.",
]


class CpuSampler:
    """Records which CPU each busy thread of this process last ran on, while running."""

    def __init__(self):
        self.cpus: dict[int, set[int]] = {}
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        me = threading.get_native_id()
        last: dict[int, int] = {}
        while not self._stop.is_set():
            for task in Path("/proc/self/task").iterdir():
                tid = int(task.name)
                if tid == me:
                    continue
                try:
                    fields = (task / "stat").read_text().rsplit(")", 1)[1].split()
                except OSError:
                    continue
                utime, cpu = int(fields[11]), int(fields[36])
                if utime > last.get(tid, utime):          # did work since the last sample
                    self.cpus.setdefault(tid, set()).add(cpu)
                last[tid] = utime
            time.sleep(0.01)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        self._thread.join()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--play", action="store_true", help="play the last sentence via aplay")
    parser.add_argument("--device", default="plughw:CARD=rockchipes8388,DEV=0")
    args = parser.parse_args()

    t0 = time.time()
    tts = PiperTTS(str(MODEL))
    print(f"[load] {time.time()-t0:.2f}s")
    tts.synthesize("Khởi động.")              # warm-up: first call pays normaliser + ORT init

    out_dir = ROOT / "data" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    rtfs = []
    with CpuSampler() as sampler:
        for i, text in enumerate(SENTENCES):
            t0 = time.time()
            pcm = tts.synthesize(text)
            elapsed = time.time() - t0
            audio_s = len(pcm) / 2 / SAMPLE_RATE
            rtfs.append(elapsed / audio_s)
            path = out_dir / f"tts_{i}.wav"
            with wave.open(str(path), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes(pcm)
            print(f"[tts] {len(text):3d} chars → {audio_s:5.2f}s audio in {elapsed:5.2f}s "
                  f"(RTF {elapsed/audio_s:.2f})  {path.name}")

    print(f"[tts] RTF median {statistics.median(rtfs):.2f}  (target ≤ 0.30)")
    busy = sorted(set().union(*sampler.cpus.values())) if sampler.cpus else []
    print(f"[cpu] busy threads: {len(sampler.cpus)}, ran on CPUs {busy}  (expected ⊆ [4, 5])")

    if args.play:
        subprocess.run(["aplay", "-q", "-D", args.device, str(out_dir / f"tts_{len(SENTENCES)-1}.wav")],
                       check=False)


if __name__ == "__main__":
    main()
