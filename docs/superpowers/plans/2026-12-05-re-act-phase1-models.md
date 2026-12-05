# re-act Phase 1 — board bring-up and standalone models — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Get every new model running on its own on the Orange Pi 5 with real measurements, so the
server/client rewrite (Phase 2, separate plan) starts from verified APIs and numbers.

**Architecture:** Three small, server-independent modules next to `server.py` — `textproc.py`
(pure: phrase chunker + TTS text normalisation), `vlm_rk.py` (RKNN vision encoder + RKLLM ctypes
wrapper), `tts_piper.py` (Piper with a hand-built ORT session). Each has a `scripts/bench_*.py`
that runs it on the demo inputs and prints timings. Phase 2 imports these from `server.py`.

**Tech Stack:** Python 3.11 (conda env `xeye`), RKLLM runtime 1.3.1 (`librkllmrt.so`, ctypes),
RKNN runtime 2.3.2 (`librknnrt.so`, RKNNLite or ctypes), piper-tts 1.9.0, sea-g2p 0.11.0,
onnxruntime, sherpa-onnx 1.13.2, pytest.

**Spec:** `docs/re-act/HANDOFF.md` (design) and `docs/re-act/XEYE_AI_PIPELINE.md` (owner's spec).

**Where work happens:** the board's clone `orangepi:~/xeye` is the source of truth — files are
copied there (scp), run there, and **committed and pushed from the board** (git identity
`hoanghero125`) once a task's checks pass; review `git diff --staged` before every commit. The
Windows copy only mirrors it (`git fetch && git reset origin/re-act`, non-destructive). No commit
trailers / AI attribution (owner's rule). Never write the sudo password into any file.

## Global Constraints

- Board: Orange Pi 5, RK3588S, cpu0–3 A55, cpu4–7 A76; host alias `orangepi`, repo at `~/xeye`.
- Do not overwrite `/usr/lib/librkllmrt.so` (1.1.4) or `/usr/lib/librknnrt.so` (2.3.0); use project-local `lib/` (gitignored).
- `librkllmrt.so` must be **1.3.1**; `librknnrt.so` must be **2.3.2**; model files from HF `HanzoHuang/Qwen3-VL-4B-Instruct-RKLLM` `v1.3.1/RK3588/`.
- RKLLM: `max_context_len=2048`, `max_new_tokens=128`, `top_k=1`, `repeat_penalty=1.1`, `embed_flash=1`, `enabled_cpus_num=2`, `enabled_cpus_mask=0xC0`, `keep_history=0`, `base_domain_id=1` (configurable).
- System prompt verbatim: `Trả lời bằng tiếng Việt. Câu đầu nói ngay ý chính, tối đa 12 từ. Tổng cộng không quá 3 câu ngắn, không dùng ký hiệu.`
- Vision input: pad to centred square with (127,127,127), resize 448×448 bilinear, uint8 NHWC; output interleaved per token → `(196, 4*2560)` float32.
- Piper: `vi_VN-csa-voice-piper-v3-medium.onnx`, `speaker_id=0`, `length_scale=1.0`, `noise_scale=0.667`, `noise_w_scale=0.8`, ORT `intra_op_num_threads=2`, pinned CPU 4–5, output 22050 Hz mono int16.
- Clocks locked with rknn-llm `scripts/fix_freq_rk3588.sh` before any timing is recorded.

## Review Focus

1. **Multi-byte Vietnamese split across tokens** — streamed text must equal the full text, never contain U+FFFD. Pinned in Task 4 (`bench_vlm.py` asserts `"�" not in text` and streamed == joined).
2. **Numbers with `.`/`,` inside** (`50.000`, `37,5`, `12/2027`) — never split by the chunker, spoken as words by TTS. Pinned in Task 2 tests.
3. **Answer with no punctuation at all** — chunker must still emit (20-syllable rule) and flush at end. Pinned in Task 2 tests.
4. **English/acronyms in the answer** (`USD`, `OTP`) — no `<en>` tags reach Piper. Pinned in Task 2 tests.
5. **Empty question** — falls back to `Mô tả những gì bạn thấy.`; still answers in Vietnamese. Pinned in Task 4 (`bench_vlm.py --question ""`).

---

### Task 1: Board environment and runtimes

**Files:**
- Modify: `requirements.txt`, `setup.sh`, `.gitignore` (add `lib/`)

- [ ] **Step 1:** `requirements.txt` — remove `llama-cpp-python`, `perth`, `soxr`, `tokenizers`, `PyYAML`, `gpiod`; add `piper-tts==1.9.0`, pin `sea-g2p==0.11.0`, add `pytest`. Keep the rest.
- [ ] **Step 2:** `setup.sh` — conda env `xeye` (py3.11) under `$HOME/miniconda3` (no hard-coded `/home/ubuntu`); `pip install -r requirements.txt`; fetch `librkllmrt.so` from rknn-llm tag `release-v1.3.1` (`rkllm-runtime/Linux/librkllm_api/aarch64/`) and `librknnrt.so` 2.3.2 + matching `rknn_toolkit_lite2` cp311 aarch64 wheel from airockchip/rknn-toolkit2 `v2.3.2` into `lib/`; fetch `fix_freq_rk3588.sh` into `lib/`. Drop the `vieneu` install and VAD dirs.
- [ ] **Step 3:** Run `bash setup.sh` on the board.
- [ ] **Step 4: Verify.** Expected:
  - `strings lib/librkllmrt.so | grep "RKLLM SDK"` → `version: 1.3.1`
  - `strings lib/librknnrt.so | grep "librknnrt version"` → `2.3.2`
  - `python -c "import ctypes; ctypes.CDLL('lib/librkllmrt.so'); import piper_tts, sea_g2p, sherpa_onnx, onnxruntime; from rknnlite.api import RKNNLite"` → no error
- [ ] **Step 5:** Commit `requirements.txt setup.sh .gitignore`.

### Task 2: `textproc.py` — chunker + TTS normalisation (pure, TDD; runs on Windows too)

**Files:**
- Create: `textproc.py`, `tests/test_textproc.py`

**Interfaces — Produces:**
- `normalize_for_tts(text: str) -> str` — split into sentences on `. ! ? …` followed by whitespace, `sea_g2p.Normalizer(lang="vi")` per sentence (module-level singleton), strip `</?en>`, join with `"\n"`.
- `class Chunker:` `feed(piece: str) -> list[str]` (chunks completed by this piece), `flush() -> list[str]` (remainder at end of stream). Rules per HANDOFF §5.1: chunk 1 cuts at first sentence end; or at `, ; :` once ≥ 10 syllables; or at last whitespace once > 20 syllables; later chunks cut per sentence and a chunk under 40 chars absorbs the next sentence; a cut needs whitespace after the punctuation.

- [ ] **Step 1: Write failing tests** (feed text in random-sized pieces, e.g. 1–4 chars, to every Chunker test):
  - `test_first_chunk_cuts_at_sentence_end`: `"Đây là tờ năm mươi nghìn. Nó còn mới."` → first chunk `"Đây là tờ năm mươi nghìn."`
  - `test_first_chunk_comma_after_10_syllables`: 11 syllables then `", "` → cut at the comma; with 5 syllables before the comma → no cut there.
  - `test_first_chunk_hard_cut_over_20_syllables`: 25 syllables, no punctuation → first chunk has 20 or 21 syllables, rest emitted at `flush()`.
  - `test_no_split_inside_numbers`: `"Giá 50.000 đồng, nặng 37,5 kg. Hết."` → no chunk ends in `"50."` or `"37,"`.
  - `test_later_short_sentence_merged`: after chunk 1, `"Ngắn. Câu thứ hai dài hơn một chút để vượt bốn mươi ký tự."` → one chunk containing both.
  - `test_flush_returns_remainder` and `test_flush_on_empty_returns_empty`.
  - `test_normalize_spec_table`: the four rows of spec §3 table (input → expected output, compared after replacing `"\n"` with `" "`).
  - `test_normalize_strips_en_tags`: `"Giá 100 USD."` → no `<en>`/`</en>` in output.
  - `test_normalize_keeps_sentence_breaks`: `"Xin chào. Hôm nay đẹp."` → output contains `"\n"`.
- [ ] **Step 2:** `pytest tests/test_textproc.py -v` → FAIL (module missing).
- [ ] **Step 3:** Implement `textproc.py`.
- [ ] **Step 4:** `pytest tests/test_textproc.py -v` → all PASS (locally and on the board).
- [ ] **Step 5:** Commit.

### Task 3: Model downloads

**Files:**
- Modify: `download_models.py`

- [ ] **Step 1:** Keep `hf_cached()` and the STT section. Replace VLM section: download `v1.3.1/RK3588/Qwen3-VL-4B-Instruct_RK3588_w8a8.rkllm` and `v1.3.1/RK3588/Qwen3-VL-4B-Instruct_vision_RK3588.rknn` from `HanzoHuang/Qwen3-VL-4B-Instruct-RKLLM` into `models/qwen3vl/`. Replace TTS section: `vi_VN-csa-voice-piper-v3-medium.onnx` + `.onnx.json` from `CakeByVPBank/piper-v3-vietnamese-5speakers` into `models/piper/`. Remove Vintern, VAD and VieNeu sections.
- [ ] **Step 2:** Run on the board. Expected: `.rkllm` ≈ 4.52 GiB, `.rknn` ≈ 0.81 GiB, `.onnx` = 77,100,991 bytes; second run prints only `[skip]` lines.
- [ ] **Step 3:** Commit.

### Task 4: `vlm_rk.py` — vision encoder + RKLLM wrapper

**Files:**
- Create: `vlm_rk.py`, `scripts/bench_vision.py`, `scripts/bench_vlm.py`

**Interfaces — Produces:**
- `class VisionEncoder:` `__init__(model_path: str, core_mask=<0_1_2>)`; `encode(image: PIL.Image.Image) -> np.ndarray` — C-contiguous float32 `(n_tokens, n_out*dim)`; attribute `n_tokens: int`.
- `class RKLLM:` `__init__(model_path: str, lib_path: str, system_prompt: str, base_domain_id: int = 1)`; `stream(question: str, image_embed: np.ndarray, n_tokens: int) -> Iterator[str]` (yields decoded text pieces as they arrive; runs `rkllm_run` in a worker thread); attribute `last_perf: dict` (`prefill_ms, prefill_tokens, generate_ms, generate_tokens, memory_mb`) set at FINISH; `abort()`; `close()`.
- ctypes structs bound verbatim from `rkllm.h` at tag `release-v1.3.1` (fetch the header; HANDOFF §9 lists field order and pitfalls).

- [ ] **Step 1:** Lock clocks (`sudo lib/fix_freq_rk3588.sh`), record `cat /sys/class/thermal/thermal_zone*/temp`.
- [ ] **Step 2:** `VisionEncoder` + `bench_vision.py demo/images/IMG_6817.jpg`. Expected: prints output count and shapes (expect 4 × 196 × 2560), final `(196, 10240)`, median encode time over 5 runs, loaded `librknnrt` version. If RKNNLite returns ≠ 4 outputs or wrong order, switch to ctypes on `lib/librknnrt.so` (HANDOFF §8.1).
- [ ] **Step 3:** `RKLLM` text path first: `bench_vlm.py --text-only "Xin chào"` → coherent Vietnamese, no template tokens (`<|im_` ) in output.
- [ ] **Step 4:** Multimodal: `bench_vlm.py demo/images/IMG_6817.jpg --question "Mô tả khung cảnh trước mặt tôi"` and `--question ""`. Expected and asserted: `"�" not in text`, streamed pieces joined == final text, Vietnamese; printed: time to first piece, prefill ms/tokens, decode tok/s, peak RSS / MemTotal−MemAvailable (GB and GiB).
- [ ] **Step 5:** Commit.

### Task 5: `tts_piper.py` — Piper TTS + concurrency check

**Files:**
- Create: `tts_piper.py`, `scripts/bench_tts.py`

**Interfaces:**
- Consumes: `textproc.normalize_for_tts`.
- Produces: `class PiperTTS:` `__init__(model_path: str, cores={4,5}, threads=2)`; `synthesize(text: str) -> bytes` (int16 PCM, 22050 Hz mono, text normalised inside); attribute `sample_rate = 22050`.

- [ ] **Step 1:** Implement; session built while the thread is pinned to `cores`; `synthesize` pins the calling thread too.
- [ ] **Step 2:** `bench_tts.py` on the spec §3 table sentences + an 80-char answer. Expected printed: RTF per sentence (target ≤ 0.30), `ps -L -o tid,psr` shows ORT threads on 4–5; writes WAVs to `data/audio/` and plays one on the ES8388 jack.
- [ ] **Step 3:** Concurrency: `bench_tts.py --with-vlm` runs a `bench_vlm` multimodal answer while synthesising in a loop. Expected printed: decode tok/s with Piper running vs alone (target ≥ 6.0), Piper RTF under contention.
- [ ] **Step 4:** Commit.

### Task 6: Report and stop

- [ ] **Step 1:** Append measured numbers and resolved unknowns (base_domain_id, output shapes, WAITING semantics, chat template, affinity, normalize_audio) to `docs/re-act/HANDOFF.md`, update its status line; commit, push.
- [ ] **Step 2:** Report to the owner: projected first-sound (vision + prefill + chunk-1 decode + first TTS) vs 7.0 s target; decide Phase 2 plan with them.
