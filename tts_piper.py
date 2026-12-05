"""Piper TTS (CSA v3 Vietnamese) on pinned CPU cores.

Voice chosen by the owner by ear (2026-12-05): speaker 1 "Minh Anh", length_scale 1.2 (the model
card's value for this speaker), 0.5 s between sentences. Raising length_scale further stretched
every syllable and sounded unnatural; the rushed feel came from sentences running together.
"""
import json
import os
from contextlib import contextmanager

import onnxruntime as ort
from piper_tts import PiperConfig, PiperVoice, SynthesisConfig

from textproc import normalize_for_tts

SAMPLE_RATE = 22050


@contextmanager
def pinned(cores: set[int]):
    """Pin the calling thread to `cores` for the duration of the block.

    Threads inherit affinity when created, so ORT's intra-op pool is pinned by building the
    session inside this block; the caller is pinned again during synthesis because ORT uses
    the calling thread as one of its workers.
    """
    prev = os.sched_getaffinity(0)
    os.sched_setaffinity(0, cores)
    try:
        yield
    finally:
        os.sched_setaffinity(0, prev)


class PiperTTS:
    sample_rate = SAMPLE_RATE

    def __init__(self, model_path: str, cores: set[int] = frozenset({4, 5}), threads: int = 2,
                 speaker_id: int = 1, length_scale: float = 1.2, noise_scale: float = 0.667,
                 noise_w_scale: float = 0.8, sentence_silence: float = 0.5):
        self.cores = set(cores)
        self.sentence_silence = sentence_silence
        # Piper's synthesize() puts no pause between sentences, so they run together and the
        # speech sounds rushed; raising length_scale instead stretches every syllable.
        self._gap = b"\x00\x00" * int(SAMPLE_RATE * sentence_silence)
        # PiperVoice.load() has no thread option, so the session is built by hand.
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads
        so.inter_op_num_threads = 1
        with pinned(self.cores):
            session = ort.InferenceSession(model_path, sess_options=so,
                                           providers=["CPUExecutionProvider"])
        with open(model_path + ".json", encoding="utf-8") as f:
            config = PiperConfig.from_dict(json.load(f))
        self.voice = PiperVoice(session=session, config=config)
        self.syn = SynthesisConfig(speaker_id=speaker_id, length_scale=length_scale,
                                   noise_scale=noise_scale, noise_w_scale=noise_w_scale)

    def synthesize(self, text: str) -> bytes:
        """Vietnamese text → int16 mono PCM at 22050 Hz. Numbers/symbols are spelled out first."""
        norm = normalize_for_tts(text)
        if not norm:
            return b""
        with pinned(self.cores):
            chunks = list(self.voice.synthesize(norm, self.syn))
        if chunks and chunks[0].sample_rate != SAMPLE_RATE:
            raise RuntimeError(f"voice is {chunks[0].sample_rate} Hz, expected {SAMPLE_RATE}")
        return self._gap.join(c.audio_int16_bytes for c in chunks)
