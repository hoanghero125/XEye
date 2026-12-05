"""Text handling between the VLM and the TTS: streaming phrase chunker + TTS normalisation.

Pure Python apart from sea-g2p; no model or board dependency, so it is tested anywhere.
"""
import re

# A cut is only allowed when the punctuation is followed by whitespace, so "50.000" and "37,5"
# are never split. In a stream that means waiting for the next piece before deciding.
_WORD          = re.compile(r"\S+(?=\s)")              # a complete word: whitespace has arrived
_SENTENCE_END  = re.compile(r"[.!?…]+(?=\s)")
_SENTENCE_CHAR = ".!?…"
_CLAUSE_CHAR   = ",;:"

FIRST_CLAUSE_MIN = 10   # chunk 1 may cut at , ; : once this many syllables have accumulated
FIRST_HARD_MAX   = 20   # chunk 1 is cut at whitespace at this many syllables, punctuation or not
MERGE_UNDER      = 40   # later chunks shorter than this absorb the next sentence (split_sentences rule)


class Chunker:
    """Turns a stream of text pieces (tokens) into speakable chunks.

    Chunk 1 is cut early so speech can start while the VLM is still decoding: at the first
    sentence end, at a clause mark once 10 syllables (Vietnamese "tiếng") have accumulated, or at
    whitespace at 20. Later chunks are whole sentences, with a sentence
    shorter than 40 characters merged with the one after it so playback is not choppy.
    """

    def __init__(self, merge_under: int = MERGE_UNDER):
        self.merge_under = merge_under
        self._buf = ""
        self._pending = ""      # a short later sentence waiting for the next one
        self._first = True

    def feed(self, piece: str) -> list[str]:
        self._buf += piece
        out = []
        while True:
            chunk = self._cut_first() if self._first else self._cut_sentence()
            if chunk is None:
                return out
            if chunk:
                out.append(chunk)

    def flush(self) -> list[str]:
        rest = " ".join(s for s in (self._pending, self._buf.strip()) if s)
        self._buf, self._pending = "", ""
        return [rest] if rest else []

    def _take(self, end: int) -> str:
        chunk, self._buf = self._buf[:end].strip(), self._buf[end:].lstrip()
        return chunk

    def _cut_first(self):
        for count, m in enumerate(_WORD.finditer(self._buf), start=1):
            word = m.group()
            if (word[-1] in _SENTENCE_CHAR
                    or (word[-1] in _CLAUSE_CHAR and count >= FIRST_CLAUSE_MIN)
                    or count >= FIRST_HARD_MAX):
                self._first = False
                return self._take(m.end())
        return None

    def _cut_sentence(self):
        m = _SENTENCE_END.search(self._buf)
        if m is None:
            return None
        sentence = self._take(m.end())
        self._pending = f"{self._pending} {sentence}".strip()
        if len(self._pending) < self.merge_under:
            return ""               # keep accumulating; loop again for the next sentence
        chunk, self._pending = self._pending, ""
        return chunk


# ── TTS normalisation ────────────────────────────────────────────────────────
# The Piper voice was trained on text with numbers and symbols written out as words. sea-g2p
# does that, with two side effects that must be undone before Piper (see docs/re-act/HANDOFF.md
# §8.2): it wraps English spans in <en>…</en>, which espeak reads aloud, and it lowercases
# everything, which stops espeak ending a sentence at "." — so sentences are split first and
# re-joined with newlines, which espeak always treats as a break.
_SPLIT  = re.compile(r"(?<=[.!?…])\s+")
_EN_TAG = re.compile(r"</?en>")
_normalizer = None


def _get_normalizer():
    global _normalizer
    if _normalizer is None:
        from sea_g2p import Normalizer
        _normalizer = Normalizer(lang="vi")
    return _normalizer


def normalize_for_tts(text: str) -> str:
    sentences = [s for s in _SPLIT.split(text.strip()) if s]
    if not sentences:
        return ""
    norm = _get_normalizer()
    out = []
    for s in sentences:
        s = _EN_TAG.sub("", norm.normalize(s))
        s = " ".join(s.split())
        if s:
            out.append(s)
    return "\n".join(out)
