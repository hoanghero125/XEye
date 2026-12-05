"""Vietnamese STT: ZipFormer-150M CR-CTC-RNNT (int8, sherpa-onnx) on the performance cores."""
import os
from pathlib import Path

import numpy as np
import sherpa_onnx

ROOT = Path(__file__).resolve().parent
STT_DIR = ROOT / "models" / "stt"
STT_TAG = "epoch-11-avg-2"
SAMPLE_RATE = 16000


class ZipformerSTT:
    def __init__(self, model_dir: Path = STT_DIR, tag: str = STT_TAG, threads: int = 4,
                 cores: set[int] = frozenset({4, 5, 6, 7})):
        self.cores = set(cores)
        self.recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=str(model_dir / f"encoder-{tag}.int8.onnx"),
            decoder=str(model_dir / f"decoder-{tag}.int8.onnx"),
            joiner=str(model_dir / f"joiner-{tag}.int8.onnx"),
            tokens=str(model_dir / "config.json"),
            num_threads=threads, sample_rate=SAMPLE_RATE, decoding_method="greedy_search")

    def transcribe(self, pcm: np.ndarray, sample_rate: int = SAMPLE_RATE) -> str:
        """float32 mono PCM in [-1, 1] → lowercase Vietnamese text."""
        prev = os.sched_getaffinity(0)
        os.sched_setaffinity(0, self.cores)     # sherpa-onnx uses the caller as a worker thread
        try:
            stream = self.recognizer.create_stream()
            stream.accept_waveform(sample_rate, np.asarray(pcm, dtype=np.float32))
            self.recognizer.decode_stream(stream)
            return stream.result.text.strip().lower()
        finally:
            os.sched_setaffinity(0, prev)
