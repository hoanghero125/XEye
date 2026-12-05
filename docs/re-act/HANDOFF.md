# `re-act` branch — design & handoff

**Status (2026-12-05): design only. No implementation has started. This design is awaiting the
owner's approval before any code is written.**

Read this file first, then [`XEYE_AI_PIPELINE.md`](XEYE_AI_PIPELINE.md) (the owner's spec, in
Vietnamese — it is the source of truth for model choice, targets and acceptance criteria).

Branches: `main` and `qvic` are the current, working QCS6490 / RUBIK Pi 3 system (`qvic` is a
local duplicate of `main` made before the overhaul). `re-act` is the overhaul for the RK3588.

---

## 1. Intent

Move XEye's AI path from the Qualcomm QCS6490 (RUBIK Pi 3) to the **Rockchip RK3588 (test
board: Orange Pi 5 8GB, RK3588S)** and restructure it so the answer starts playing much sooner.

- Today: STT → VLM → TTS strictly in sequence, ~20 s to first sound, Vintern-1B on CPU.
- Target: **≤ 7.0 s to first sound** (median of 50 runs, measured from "WAV + image available"),
  with a **4× larger VLM (Qwen3-VL-4B) on the NPU**, because reading labels / banknotes / medicine
  correctly is the product's most important job and the 4B reads text markedly better than the 2B.

"Big overhaul, only reuse what's possible" — the owner's words. Reuse the code that still fits,
replace the rest; don't preserve old structure for its own sake.

## 2. Scope — decided by the owner

| Decision | Detail |
|---|---|
| **AI path only** | From "a question WAV + an image exist" to "first sound out of the speaker". Inputs are **files** (WAV + image). |
| **Peripherals deferred** | No camera, no button, no VAD, no audio cues on this branch for now. They come back later, ported to the RK3588 board. The QCS6490 versions stay on `main`/`qvic` for reference. |
| **Architecture A: server + client** | `server.py` (FastAPI) keeps all models resident; `pipeline.py` is the client that orchestrates and plays audio. Chosen over a single-process design because the 5.6 GB VLM stays warm across test runs and this is the shape the device will keep. |
| **Models** | Fixed by the spec §1: Zipformer-30M STT (CPU), Qwen3-VL-4B w8a8 (NPU, RKLLM 1.3.1 + RKNN vision encoder), Piper CSA v3 speaker 0 "Ngọc Lan" (CPU). |

### Non-goals (this branch, for now)
- Porting camera / GPIO button / VAD / cues to the Orange Pi 5.
- RK3576 support (spec §9 — same code, different model files; keep paths configurable so it's cheap later).
- Voice cloning, multiple voices, multi-user serving.

### Anti-goals (would be a failure even if it "works")
- Answers that are not Vietnamese, or that misread numbers (prices, doses, dates). The text
  normalisation step exists precisely so "50.000đ" is spoken as "năm mươi nghìn đồng".
- Hiding latency by measuring from the wrong moment. First-sound is measured from the instant
  both WAV and image are available on the client.

## 3. Target architecture

```
client (pipeline.py)                                  server (server.py, models resident)
                                                       
WAV  ──POST /stt──────────────────────────────────►  [CPU 4-7] Zipformer (sherpa-onnx)   ┐ run in
image──POST /vlm/encode───────────────────────────►  [NPU x3]  vision encoder (RKNN)     ┘ parallel
        (both requests in flight at once)

question + image_id ──POST /vlm/answer────────────►  [NPU x3 + CPU 6-7] RKLLM prefill+decode
      ◄──── streamed text pieces (NDJSON) ──────────  (callback per token, not waiting for FINISH)
        │
   chunker thread  ── chunk queue ──►  TTS thread ──POST /tts──►  [CPU 4-5] sea_g2p → Piper
                                         │ ◄──────── WAV 22050 Hz ────────
                                      PCM queue ──►  player thread → aplay (stdin stream)
```

Three client threads (VLM stream reader + chunker, TTS caller, player) joined by two queues
(spec §3). TTS always works one chunk ahead of the speaker; the VLM keeps decoding on the NPU
while Piper (CPU) and the speaker run.

CPU allocation (spec §4): RKLLM on CPU 6–7, Piper on CPU 4–5, STT on CPU 4–7 (it finishes before
the VLM starts, so no overlap), orchestration / queues / aplay on CPU 0–3 (A55).
RK3588: cpu0–3 = A55, cpu4–7 = A76. *(Unverified on this board — confirm with `lscpu` /
`cat /sys/devices/system/cpu/cpu*/cpufreq/cpuinfo_max_freq`.)*

## 4. Server design (`server.py`)

### 4.1 Endpoints

| Endpoint | In | Out | Notes |
|---|---|---|---|
| `GET /health` | — | `{"status":"ok","models":[...]}` | unchanged |
| `POST /stt` | `audio`: WAV file (multipart) | `{"text": "..."}` | **unchanged** (code and model) |
| `POST /vlm/encode` | `image`: file | `{"image_id": "...", "elapsed_s": N}` | runs vision encoder, stores the embedding server-side |
| `POST /vlm/answer` | `question` (form, may be empty), `image_id` | NDJSON stream | see 4.3 |
| `POST /tts` | `text` (form) | WAV bytes, 22050 Hz mono int16 | normalises then synthesises; add timing headers (`X-Synth-Seconds`, `X-Audio-Seconds`) so the client can compute RTF |

*Proposal (not yet approved by owner):* the server keeps **only the most recent** image embedding
(single slot, keyed by a random `image_id`). `/vlm/answer` with an unknown/stale id → HTTP 409.
Single-user device, so one slot is enough and memory stays bounded (196 × 10240 float32 ≈ 8 MB).

Empty question → default prompt `"Mô tả những gì bạn thấy."` (kept from current code).

### 4.2 Locks
Replace the single `INFERENCE_LOCK` with one lock per model: `STT_LOCK`, `VISION_LOCK`,
`LLM_LOCK`, `TTS_LOCK` (spec §7). This lets STT run alongside the vision encoder and TTS alongside
the LLM. FastAPI sync endpoints already run in the threadpool, so `/health` stays responsive.

### 4.3 `/vlm/answer` streaming — *proposal (not yet approved by owner)*
`StreamingResponse`, media type `application/x-ndjson`, one JSON object per line:
```
{"t": "Đây là"}
{"t": " tờ"}
...
{"done": true, "perf": {"prefill_ms": ..., "prefill_tokens": ..., "generate_ms": ...,
                        "generate_tokens": ..., "memory_mb": ...}, "elapsed_s": ...}
```
or `{"error": "..."}` on `RKLLM_RUN_ERROR`. `perf` comes from `RKLLMResult.perf`, which is only
filled on the `RKLLM_RUN_FINISH` callback. Decode tok/s for acceptance =
`generate_tokens / generate_ms * 1000`.

Mechanics: `rkllm_run` is **synchronous and fires callbacks on the calling thread**. Run it in a
worker thread; the callback pushes text pieces into a `queue.Queue`; the endpoint's generator
yields from the queue. If the client disconnects mid-stream, call `rkllm_abort`.

### 4.4 VLM — Qwen3-VL-4B on RKLLM 1.3.1 + vision encoder on RKNN
Files (HF repo `HanzoHuang/Qwen3-VL-4B-Instruct-RKLLM`, folder `v1.3.1/RK3588/`):
- `Qwen3-VL-4B-Instruct_RK3588_w8a8.rkllm` (4.52 GiB)
- `Qwen3-VL-4B-Instruct_vision_RK3588.rknn` (0.81 GiB)

**RKLLM init params** (spec §4): `max_context_len=2048`, `max_new_tokens=128`, `top_k=1`,
`repeat_penalty=1.1`, `extend_param.embed_flash=1`, `extend_param.enabled_cpus_num=2`,
`extend_param.enabled_cpus_mask=(1<<6)|(1<<7)` (=0xC0), `is_async=False`, `skip_special_token=True`,
`n_keep=-1` (as the flask demo). Infer param: `mode=RKLLM_INFER_GENERATE`, `keep_history=0`.
`base_domain_id`: start with **1** — see §8, conflicting sources.

**System prompt** (spec §3), set once via `rkllm_set_chat_template`:
```
Trả lời bằng tiếng Việt. Câu đầu nói ngay ý chính, tối đa 12 từ. Tổng cộng không quá 3 câu ngắn, không dùng ký hiệu.
```
The current QCS6490 code appends `" Trả lời bằng tiếng Việt."` to every question because the 1B
model ignored system messages; the 4B may not need that. Measure (acceptance: 50/50 Vietnamese)
before adding it back.

**Multimodal run:** `input_type=RKLLM_INPUT_MULTIMODAL`, `role="user"`, `enable_thinking=False`,
`multimodal_input.prompt = "<image>" + question`, and in `multimodal_input.image`:
`image_embed=<float32 buffer>`, `n_image_tokens=196`, `n_image=1`,
`image_start="<|vision_start|>"`, `image_end="<|vision_end|>"`, `image_content="<|image_pad|>"`,
`image_width=448`, `image_height=448`. *(Sourced: multimodal demo `main.cpp` defaults and
rkllm-docker "qwen" profile.)*

**Vision encoder preprocessing** *(sourced: demo `main.cpp` / rkllm-docker; HF card)*:
1. Decode image → RGB uint8.
2. Pad to a centred square with grey (127,127,127) (demo uses 127.5; rkllm-docker and the card use 127).
3. Resize to 448×448, bilinear.
4. Feed **raw 0–255 uint8, NHWC `[1,448,448,3]`** — mean/std (0.5·255) normalisation is baked into
   the `.rknn` (sourced: `export_vision_rknn.py`).

The server no longer needs the old "thumbnail to 1280×720" step; pad+resize replaces it.

**Vision encoder output** *(sourced from HF card + Qwen3-VL-4B `config.json`; shapes unverified
on board)*: 4 outputs (pooler + 3 deepstack features), each 196 × 2560. They must be
**interleaved per token** (sourced: demo `image_enc.cc`):
```python
embed = np.stack(outputs, axis=1).reshape(196, 4 * 2560).astype(np.float32)  # C-contiguous
# n_image_tokens stays 196 — do NOT multiply by 4
```
The demo reads token count / embed size from the first dimension > 1 of output 0's shape — do the
same rather than hard-coding, and assert the 4 outputs agree.

NPU cores: 3 cores for both the vision encoder and RKLLM (they never run at the same time within
one request).

### 4.5 TTS — Piper + sea_g2p
Files (HF repo `CakeByVPBank/piper-v3-vietnamese-5speakers`):
`vi_VN-csa-voice-piper-v3-medium.onnx` (77,100,991 bytes) + `vi_VN-csa-voice-piper-v3-medium.onnx.json`.
Voice JSON (sourced): `audio.sample_rate=22050`, `phoneme_type="espeak"`, `espeak.voice="vi"`,
`num_speakers=5`, `inference={noise_scale:0.667, length_scale:1.0, noise_w:0.8}`. Speaker 0 =
Ngọc Lan (per README only — the JSON's `speaker_id_map` is numeric).

Settings (spec §4): `speaker_id=0`, `length_scale=1.0`, `noise_scale=0.667`, `noise_w_scale=0.8`.

**Construction** *(tested on Windows with the real model, piper-tts 1.9.0 — same Python code as ARM)*:
```python
import json, onnxruntime as ort
from piper_tts import PiperVoice, PiperConfig, SynthesisConfig   # module is piper_tts, NOT piper
so = ort.SessionOptions(); so.intra_op_num_threads = 2; so.inter_op_num_threads = 1
sess = ort.InferenceSession(onnx_path, sess_options=so, providers=["CPUExecutionProvider"])
cfg  = PiperConfig.from_dict(json.load(open(onnx_path + ".json", encoding="utf-8")))
voice = PiperVoice(session=sess, config=cfg)
syn  = SynthesisConfig(speaker_id=0, length_scale=1.0, noise_scale=0.667, noise_w_scale=0.8)
pcm  = b"".join(c.audio_int16_bytes for c in voice.synthesize(text, syn))
```
`PiperVoice.load()` has no thread option, which is why the session is built by hand.
`synthesize()` is a generator yielding one `AudioChunk` per sentence; `audio_int16_bytes` is a
property. espeak-ng is statically bundled in the wheel (aarch64 wheel published) — nothing to
install system-wide.

CPU pinning to 4–5: *unverified approach* — create the ORT session while the creating thread is
pinned to {4,5} (Linux threads inherit affinity at creation), and also pin the calling thread
during `synthesize()` (ORT uses the caller as an intra-op worker — same reasoning as the current
`perf_cores()`). Verify with `ps -L -o tid,psr,comm -p <server pid>` during synthesis.

**Normalisation pipeline (required — see §8 for why the spec's version is not enough):**
```
text ─► split into sentences (on . ! ? … followed by whitespace, BEFORE normalising)
     ─► sea_g2p.Normalizer(lang="vi").normalize(sentence)     per sentence
     ─► re.sub(r"</?en>", "", s)                               strip English-span tags
     ─► join sentences with "\n"                               newline forces espeak sentence break
     ─► Piper
```
Construct the `Normalizer` once at startup and call it once to warm it (first call 80–130 ms,
then 0–11 ms; it is thread-safe). Do not use `normalize_batch` (Rayon on all cores competes with
ORT/RKLLM).

`normalize_audio`: Piper's default (`True`) peak-normalises **each sentence** independently, so
loudness can jump between chunks. Start with the default; if jumps are audible, switch to
`normalize_audio=False` with a fixed `volume`. *(Builder's call after listening.)*

### 4.6 STT — unchanged
`STTPipeline` and `/stt` stay as they are (spec: "Không đổi code, không đổi file").

### 4.7 Startup
Load all three models at startup and run one warm-up pass (spec §4): a dummy image through the
vision encoder + a short multimodal answer, one short `/tts` synthesis, warm the normaliser.

## 5. Client design (`pipeline.py`)

**Usage:** `python pipeline.py <question.wav> --image <image>` (both required on this branch).
Keep `--no-play` and `--output` (save answer WAV); keep dev/prod (`XEYE_MODE`).
*Proposal:* `--runs N` repeats the whole query N times against the warm server and prints the
median of each acceptance metric with pass/fail against spec §6.

**Flow:**
1. `t_ready` = after both files are read into memory (this is the zero point for first-sound).
2. In parallel: `POST /stt` (WAV) and `POST /vlm/encode` (image).
3. `POST /vlm/answer` (question, image_id) with `stream=True`; iterate NDJSON lines.
4. Each text piece → **chunker** (below) → chunk queue.
5. TTS thread: chunk → `POST /tts` → PCM queue (stays one chunk ahead — existing `speak()` idea).
6. Player thread: one long-lived `aplay -q -f S16_LE -r 22050 -c 1 -` process; write PCM to stdin.
   First write = **first sound**.

Playback device: on this branch there is no ReSpeaker requirement. Keep `alsa_device()` (it falls
back to `"default"` when no ReSpeaker is found).

### 5.1 Chunker (spec §3 step 4) — pure function, unit-testable off-board
A Vietnamese "tiếng" = one whitespace-separated syllable.
- **Chunk 1:** cut at the first `. ! ? …`. If ≥ 10 syllables have accumulated and a `, ; :`
  arrives, cut there. If > 20 syllables and still no punctuation, cut at the last whitespace.
- **Chunk 2 onward:** cut at sentence ends; a sentence shorter than 40 characters is merged with
  the following one (this is what the existing `split_sentences()` code does — see §8 note).
- **Only cut when the punctuation is followed by whitespace** (so `50.000` and `37,5` are never
  split). In streaming this means waiting for the next piece before deciding; at end of stream,
  flush whatever is left.
- Drive it with a stream of arbitrary-sized text pieces (tokens), not whole sentences.

### 5.2 Metrics the client reports (spec §6)
| Metric | Target | How |
|---|---|---|
| First sound from WAV+image ready | ≤ 7.0 s | `t_first_write − t_ready` |
| Decode rate while Piper runs | ≥ 6.0 tok/s | from `perf` in the final NDJSON line |
| Piper RTF in pipeline | ≤ 0.30 | from `/tts` timing headers, per chunk |
| Silence between chunks while speaking | ≤ 1.0 s | player keeps `expected_end = first_write + Σ audio durations`; gap = `max(0, arrival_of_next_pcm − expected_end)` |
| Peak system RAM | ≤ 7.2 GB | sample `MemTotal − MemAvailable` from `/proc/meminfo` at ~10 Hz during the run |
| Vietnamese answer | 50/50 | heuristic: answer contains Vietnamese-specific letters/diacritics; print failures |

## 6. Reuse map

| File | Keep | Replace / remove |
|---|---|---|
| `server.py` | FastAPI app + lifespan pattern, `/health`, `STTPipeline`, `/stt`, `perf_cores()` idea (update core sets) | `InternVL2ChatHandler`, `VLMPipeline` (llama-cpp), `/vlm`, `TTSPipeline` (VieNeu), `INFERENCE_LOCK`, `TTS_SAMPLE_RATE=48000` → 22050 |
| `pipeline.py` | `split_sentences()` rule (adapted to streaming), `speak()` one-ahead pattern, `alsa_device()`, dev/prod mode, aplay-stdin streaming | camera (`RollingCamera`), button (`wait_for_button`, `serve`, GPIO), VAD (`record_question`, `efficiency_cores`), cues (`beep`, `CUES`) — *remove (my call, following the owner's "AI pipeline only, peripherals later"); they live on `main`/`qvic` and get ported from there* |
| `download_models.py` | `hf_cached()` helper, STT section | VLM section → HanzoHuang files; TTS section → Piper voice; VAD section → *proposal: remove for now* |
| `requirements.txt` | numpy, Pillow, requests, huggingface_hub, sherpa-onnx, fastapi, uvicorn, python-multipart, onnxruntime | remove llama-cpp-python, vieneu deps (perth, soxr, tokenizers, PyYAML…), gpiod; add `piper-tts==1.9.0`, pin `sea-g2p==0.11.0`, RKNN lite runtime (see §7) |
| `setup.sh` | structure | hard-coded `/home/ubuntu/miniconda3` paths and `vieneu` install; board-specific install of RKLLM/RKNN runtime libs |
| `scripts/` | `stt_infer.py` | `vlm_infer.py` → encode + streamed answer; `tts_infer.py` → drop `--voice`; `button_monitor.py`, `find_button_line.py`, `camera_preview.py` → *proposal: remove (QCS6490-specific)* |
| `README.md` | — | rewrite for RK3588 once things are measured |
| `docs/technical_report*.md`, `board_checklist.md` | keep as QCS6490 history | — |

## 7. Board bring-up (Orange Pi 5)

### 7.1 Board state surveyed 2026-12-05 (over SSH, host alias `orangepi`, user `orangepi`)
| Item | Found | Action |
|---|---|---|
| OS / kernel | Orange Pi 1.2.4 Jammy (Ubuntu 22.04), `6.1.99-rockchip-rk3588`, aarch64 | — |
| CPU | cpu0–3 Cortex-A55 (1.8 GHz), cpu4–7 Cortex-A76 (2.352 GHz) — confirms §3 core map | — |
| RAM / disk | 7.7 GiB (7.4 GiB available idle); 54 GB free on `/` (SD card `mmcblk1p1`) | — |
| RKNPU driver | **0.9.8** (`dmesg`: "Initialized rknpu 0.9.8 20240828") ✓ meets spec | — |
| `/usr/lib/librkllmrt.so` | **RKLLM SDK 1.1.4** (2024-12-11) ✗ | need **1.3.1** — struct layouts differ heavily |
| `/usr/lib/librknnrt.so` | **2.3.0** ✗ | need **2.3.2** (vision encoder built with Toolkit2 2.3.2) |
| Python | system 3.10.12; `~/miniconda3` with only `base` env | create a 3.11 env |
| Python pkgs | none of rknn / onnxruntime / piper / sea-g2p / sherpa installed | install |
| HF cache / models | none | download |
| Network | huggingface.co reachable | — |
| Audio out | no ReSpeaker; cards: 0 `rockchip-dp0`, 1 `rockchip-hdmi0`, 2 `rockchip-es8388` (3.5 mm jack) | test playback on ES8388 (`plughw:2,0` or by name `es8388`) |
| sudo | **requires a password** | see below |

**Avoiding sudo for the runtime libs:** do not overwrite `/usr/lib`. Put the 1.3.1
`librkllmrt.so` and 2.3.2 `librknnrt.so` in a project-local dir (e.g. `lib/`, gitignored) and
load them by absolute path with ctypes; for RKNNLite (which dlopens `librknnrt.so` by name), set
`LD_LIBRARY_PATH` to that dir — *unverified that RKNNLite honours it; check which copy is loaded
via `/proc/<pid>/maps`.* Log the loaded library versions at server start so a wrong copy is
obvious.

**Needs sudo (owner runs it, or grants it):** `fix_freq_rk3588.sh` (clock lock — required for
the acceptance numbers to be comparable with the published ones), and reading
`/sys/kernel/debug/rknpu/*` (NPU load/version; optional).

### 7.2 Requirements (*unverified unless marked*)
- **RKNPU driver ≥ 0.9.8** (spec §4) — ✓ verified above.
- **`librkllmrt.so` 1.3.1**: from `airockchip/rknn-llm` tag `release-v1.3.1`,
  `rkllm-runtime/Linux/librkllm_api/aarch64/librkllmrt.so`. Must be 1.3.1 to match the model
  (built with RKLLM Toolkit 1.3.1).
- **RKNN runtime for the vision encoder**: model built with RKNN Toolkit2 2.3.2 → use
  `librknnrt.so` 2.3.2 and, if going the RKNNLite route, the matching `rknn-toolkit-lite2` wheel
  (see §8 — RKNNLite vs ctypes).
- **Python ≥ 3.11** (onnxruntime aarch64 wheels are cp311+, glibc ≥ 2.28; sea-g2p needs ≥ 3.10).
- **Max clocks**: `scripts/fix_freq_rk3588.sh` from rknn-llm (sets NPU 1 GHz, big cores 2.352 GHz,
  DDR 2.112 GHz, disables cpuidle state1). Published benchmarks were taken with it.
- Headless; model download ≈ 5.4 GB VLM + 77 MB voice + STT.

## 8. Where the research contradicts or refines the spec

1. **RKNNLite vs ctypes for the vision encoder.** Spec §7 says RKNNLite. No rknn-llm 1.3.1 demo
   uses RKNNLite for the vision encoder (there is no Python multimodal demo at all — `infer.py`
   is a PC transformers script). The only Python reference (`rkllm-docker` `fastapi_server_vlm.py`)
   calls `librknnrt.so` via ctypes. RKNNLite should work (`RKNNLite().load_rknn()`,
   `init_runtime(core_mask=RKNNLite.NPU_CORE_0_1_2)`, `inference(inputs=[img[None]])`) but this is
   **unverified**: constant names, and whether it returns all 4 outputs in order. Try RKNNLite
   first (simpler); fall back to the rkllm-docker ctypes approach if it misbehaves.
2. **sea_g2p output cannot go straight to Piper** (both *tested*):
   - it emits `<en>…</en>` tags around English spans (`"Giá 100 USD"` → `"giá một trăm <en>u s d</en>"`), and Piper's espeak bridge reads them aloud as "en" → strip them;
   - it lowercases everything, and espeak only ends a sentence at `.` when an uppercase letter
     follows → multi-sentence text becomes one sentence with the pause dropped → split sentences
     before normalising and join with `\n` (§4.5).
3. **The voice's training normaliser is not sea_g2p, and its repo is gone** (card links
   `github.com/cake-digital-bank/csa-voice`, 404). Numbers and dates match the card's examples;
   acronyms / English words differ (card: `"OTP"→"ô tê pê"`, sea_g2p: `"otp"`). Accept for now;
   note in results.
4. **Piper API**: the module is `piper_tts` (`import piper` is a deprecated alias). The HF card's
   quick-start code (`voice.synthesize(text, wav, speaker_id=0, ..., noise_w=0.8)`) does **not**
   run on 1.9.0 — use `SynthesisConfig` as in §4.5.
5. **`base_domain_id`**: multimodal demo `main.cpp` and rkllm-docker use **1** for RK3588; the
   flask demo uses 0; the SDK PDF says default 0. Start with 1 (the multimodal path), make it
   configurable, try 0 if init/run fails.
6. **The 40-character merge rule.** Spec says "merge sentences under 40 chars into the previous
   one (the existing `split_sentences` rule)". The existing code actually merges the *next*
   sentence into the current chunk while the current chunk is under 40 chars. Follow the **code's**
   behaviour (it's what the spec points at), and mention it to the owner.
7. **Vision encoder time for the 4B is unpublished.** The spec's 2.1 s is the **2B** figure
   (Rockchip 2.08 s, same encoder architecture). The 4B prefill 1.8 s is an estimate (2B 649 ms /
   196 tokens × 2.14). Measure both.
8. **Chat template strings are not sourced.** The multimodal demo leaves `rkllm_set_chat_template`
   commented out (uses the model's built-in template). For the system prompt we need to call it;
   the Qwen ChatML strings below are the *expected* form, **unverified**:
   ```
   system_prompt  = "<|im_start|>system\n" + SYSTEM + "<|im_end|>\n"
   prompt_prefix  = "<|im_start|>user\n"
   prompt_postfix = "<|im_end|>\n<|im_start|>assistant\n"
   ```
   Verify by checking answers follow the system prompt (short, Vietnamese, first sentence ≤ 12
   words) and that no template tokens leak into the output.

## 9. RKLLM 1.3.1 API reference (for ctypes bindings)

Sources, pinned: `airockchip/rknn-llm` tag **`release-v1.3.1`** —
`rkllm-runtime/Linux/librkllm_api/include/rkllm.h` (**the authority — bind from it verbatim**),
`examples/multimodal_model_demo/deploy/src/main.cpp` and `image_enc.cc`,
`examples/multimodal_model_demo/export/export_vision_rknn.py`,
`examples/rkllm_server_demo/rkllm_server/flask_server.py` (ctypes example, text-only),
`benchmark.md`, `scripts/fix_freq_rk3588.sh`. Python multimodal reference:
`github.com/Hanzo-Huang/rkllm-docker` commit `76019bc`, `app/fastapi_server_vlm.py`.

Field order below is as read from the header (sourced). Where a type is not listed here (LoRA,
prompt-cache, hidden-layer, logits structs; tokenizer/embed callback types), copy it from the
header — **do not guess**, because `RKLLMResult` embeds some of them by value.

```c
typedef enum { RKLLM_RUN_NORMAL=0, RKLLM_RUN_WAITING=1, RKLLM_RUN_FINISH=2, RKLLM_RUN_ERROR=3 } LLMCallState;
typedef enum { RKLLM_INPUT_PROMPT=0, RKLLM_INPUT_TOKEN=1, RKLLM_INPUT_EMBED=2, RKLLM_INPUT_MULTIMODAL=3 } RKLLMInputType;
typedef enum { RKLLM_INFER_GENERATE=0, RKLLM_INFER_GET_LAST_HIDDEN_LAYER=1, RKLLM_INFER_GET_LOGITS=2 } RKLLMInferMode;

typedef struct {
    int32_t base_domain_id; int8_t embed_flash; int8_t enabled_cpus_num; uint32_t enabled_cpus_mask;
    uint8_t n_batch; int8_t use_cross_attn; uint8_t reserved[104];
} RKLLMExtendParam;

typedef struct {
    const char* model_path; int32_t max_context_len; int32_t max_new_tokens; int32_t top_k;
    int32_t n_keep; float top_p; float temperature; float repeat_penalty; float frequency_penalty;
    float presence_penalty; int32_t mirostat; float mirostat_tau; float mirostat_eta;
    bool skip_special_token; bool ignore_eos_token; bool is_async; RKLLMExtendParam extend_param;
} RKLLMParam;

typedef struct { float* embed; size_t n_tokens; } RKLLMEmbedInput;
typedef struct { int32_t* input_ids; size_t n_tokens; } RKLLMTokenInput;

typedef struct {
    char* prompt;
    struct { float* image_embed; size_t n_image_tokens; size_t n_image;
             const char* image_start; const char* image_end; const char* image_content;
             size_t image_width; size_t image_height; } image;
    struct { float* video_embed; size_t n_frame_tokens; size_t n_frame_per_video; size_t n_video;
             const char* video_start; const char* video_end; const char* video_content;
             size_t frame_width; size_t frame_height; } video;
    struct { float* audio_embed; size_t n_audio_tokens; size_t n_audio;
             const char* audio_start; const char* audio_end; const char* audio_content; } audio;   // new in 1.3.1
} RKLLMMultiModalInput;

typedef struct {
    const char* role; bool enable_thinking; RKLLMInputType input_type;
    union { const char* prompt_input; RKLLMEmbedInput embed_input; RKLLMTokenInput token_input;
            RKLLMMultiModalInput multimodal_input; };
} RKLLMInput;

typedef struct { int32_t top_k; float top_p; float temperature; float repeat_penalty;
                 float frequency_penalty; float presence_penalty; int32_t mirostat;
                 float mirostat_tau; float mirostat_eta; } RKLLMSamplingParam;

typedef struct { RKLLMInferMode mode; RKLLMLoraParam* lora_params;
                 RKLLMPromptCacheParam* prompt_cache_params; RKLLMSamplingParam* sampling_params;
                 int keep_history; int32_t max_new_tokens; } RKLLMInferParam;   // max_new_tokens<=0 → init value

typedef struct { float prefill_time_ms; int prefill_tokens; float generate_time_ms;
                 int generate_tokens; float memory_usage_mb; } RKLLMPerfStat;

typedef struct { const char* text; int32_t token_id; RKLLMResultLastHiddenLayer last_hidden_layer;
                 RKLLMResultLogits logits; RKLLMPerfStat perf; } RKLLMResult;   // perf by value; filled on FINISH

typedef int (*LLMResultCallback)(RKLLMResult* result, void* userdata, LLMCallState state);
// return 0 = continue, 1 = pause, 2 = release output buffer

typedef struct { LLMResultCallback result_callback; void* result_userdata;
                 LLMTokenizerCallback tokenizer_callback; void* tokenizer_userdata;
                 LLMGetEmbedCallback embed_callback; void* embed_userdata; } RKLLMCallback;   // new in 1.3.0

RKLLMParam rkllm_createDefaultParam();                         // returns struct BY VALUE
int rkllm_init(LLMHandle* handle, RKLLMParam* param, RKLLMCallback* callback);
int rkllm_run(LLMHandle, RKLLMInput*, RKLLMInferParam*, void* userdata);        // synchronous
int rkllm_run_async(LLMHandle, RKLLMInput*, RKLLMInferParam*, void* userdata);
int rkllm_abort(LLMHandle);
int rkllm_is_running(LLMHandle);
int rkllm_destroy(LLMHandle);
int rkllm_set_chat_template(LLMHandle, const char* system_prompt, const char* prompt_prefix, const char* prompt_postfix);
int rkllm_clear_kv_cache(LLMHandle, int keep_system_prompt, int* start_pos, int* end_pos);  // NULL,NULL = all
```

ctypes notes (sourced from flask demo / rkllm-docker unless marked):
- Callback type: `CFUNCTYPE(c_int, POINTER(RKLLMResult), c_void_p, c_int)`. **Keep the CFUNCTYPE
  object referenced for the whole session** or it is garbage-collected under the runtime.
- Bind the union inside `RKLLMInput` as a field (flask demo names it `input_data`) and list it in
  `_anonymous_`. Name the three anonymous multimodal sub-structs (flask demo: `RKLLMImageInput`,
  `RKLLMVideoInput`, `RKLLMAudioInput`).
- Unused tokenizer/embed callbacks: bind as `c_void_p` and leave NULL *(builder's call; matches the
  demos, which don't set them)*.
- **Zero-initialise every struct.** The 1.3.1 `audio` sub-struct grew `RKLLMMultiModalInput` and
  the union — 1.3.0 bindings are wrong for a 1.3.1 library.
- 1.2.x layouts are different (callback arg was a bare function pointer; `img_start/img_end/img_content`
  lived in `RKLLMParam`; `ignore_eos_token`, `sampling_params` and the trailing `max_new_tokens`
  were added). Ignore 1.2.x examples. The SDK PDF is stale in places (`LLM_RUN_*`, `img_*` fields)
  — the header wins.
- Neither Python demo calls `rkllm_createDefaultParam`; both fill a zeroed struct. If you call it,
  set `restype = RKLLMParam`.
- Keep the `image_embed` numpy array (contiguous float32) and the tag strings
  (`create_string_buffer`) referenced until `rkllm_run` returns.
- Streaming text: the callback delivers ~one token per call in `result.contents.text` with state
  `RKLLM_RUN_NORMAL`. `RKLLM_RUN_WAITING` = an incomplete UTF-8 character that the next callback
  completes. Vietnamese is full of multi-byte characters, so **decode with an incremental UTF-8
  decoder over the raw bytes** (`codecs.getincrementaldecoder("utf-8")()`), checking `text` for
  NULL — *exact WAITING-state semantics unverified; test with a Vietnamese answer and compare
  against the non-streamed full text.*
- `max_context_len` must exceed text tokens + 196 image tokens + `max_new_tokens` (2048 is ample).

Published numbers (sourced): Qwen3-VL-4B w8a8 RK3588 — 6.58 tok/s decode, 5.62 GB RAM stable
(context 2048, `embed_flash=1`, vision encoder loaded, max clocks). Qwen3-VL-2B RK3588 — vision
encoder 448×448 2.08 s, prefill 196 tokens 649 ms, decode 14.91 tok/s.

## 10. Suggested build order (each step verifiable on the board)

0. **Bring-up** (§7): driver version, runtime libs, Python env, freq script.
   ✓ `python -c "from rknnlite.api import RKNNLite"` (or `ctypes.CDLL("librknnrt.so")`) and
   `ctypes.CDLL("librkllmrt.so")` load.
1. **Models**: update `download_models.py`. ✓ files present with expected sizes.
2. **Chunker + text normalisation** as pure functions with pytest tests (runs anywhere, incl.
   Windows). ✓ cases: `50.000`, `37,5`, first-chunk 10/20-syllable rules, `<en>` stripping,
   multi-sentence lowercase text gets `\n` breaks, the spec §3 normaliser table.
3. **Vision encoder standalone** script on the demo image. ✓ 4 outputs × 196 × 2560 (or
   whatever the board reports — record it), encode time.
4. **RKLLM ctypes wrapper standalone**: text-only prompt first, then multimodal with the demo
   image. ✓ coherent Vietnamese description, streamed text == full text, tok/s ≈ 6.5, RAM.
5. **Piper standalone**. ✓ RTF on CPU 4–5, threads actually on 4–5, audio sounds right on the
   spec §3 table sentences.
6. **server.py endpoints**. ✓ curl each; `/health` responsive during `/vlm/answer`.
7. **pipeline.py streaming client**. ✓ first sound printed, audio plays without gaps.
8. **`--runs 50` acceptance** against spec §6. ✓ table of medians, pass/fail.
9. **README** rewrite for the RK3588 with measured numbers.

## 11. Licences (spec §8) — unchanged, noted for whoever ships
STT CC BY-NC-ND 4.0 (needs the author's permission before selling); VLM Apache-2.0; Piper voice
weights MIT, but the `piper-tts` package and espeak-ng are GPL-3.0 (this repo is Apache-2.0 —
GPL compliance for the TTS part must be handled before distribution).

## 12. Risks found in review — measure these early

An independent read of this doc (with the real Qwen3-VL-4B tokenizer on six hand-written
Vietnamese sentences — small sample) flagged:

1. **Chunk 1 is probably more than 14 tokens.** Measured 1.2–1.4 tokens per syllable for plain
   Vietnamese, 2.0 for a sentence with "Paracetamol 500mg". 12 syllables ≈ 15–18 tokens, plus one
   token of look-ahead for the whitespace after the full stop → ≈ 2.6–2.8 s decode instead of
   2.1 s. Expected first sound ≈ 7.0–7.2 s, i.e. at or just over the target. Also: the system
   prompt says "12 từ" (words) but the chunker counts syllables (tiếng).
2. **Decode vs speech rate is tight, not comfortable.** At 1.3–1.4 tokens/syllable and ~4.5–5
   syllables/s of speech (estimate — measure Piper's actual rate), playback consumes ≈ 6–7 tok/s,
   about the same as the 6.58 tok/s decode. Inter-chunk gaps (≤ 1.0 s target) are a real risk.
3. **Holding short sentences costs latency.** Following the code's merge rule (§8.6), a sentence
   under 40 chars is held until the next sentence arrives — in streaming that waits for a whole
   extra sentence. *Builder's call:* if the TTS/player would otherwise starve, flush the held
   sentence instead of waiting.
4. **6.58 tok/s was published with unknown CPU settings.** The demos use 4 big cores; the spec
   gives RKLLM only CPU 6–7 and runs Piper next to it (memory-bandwidth contention). Measure
   decode with and without Piper running in step 4/5 of §10, before building the rest. Note the
   `perf` decode rate covers the whole decode, not only the part overlapping Piper.
5. **"First write to aplay" is not quite "first sound".** ALSA start threshold / buffering adds an
   offset. Start `aplay` with a small buffer (e.g. `--buffer-time=50000`) and state the offset in
   results.
6. **`repeat_penalty=1.1` with greedy decoding may distort repeated digits** (`50.000`,
   `100.000`). Include such cases in the test set.
7. **448×448 limits small print.** A 1280×720 frame padded to square keeps ≈ 448×252 of real
   content. The 4B-vs-2B reading advantage was published at native resolution; it is unproven at
   196 image tokens with w8a8. See open question 2.

RAM is reported in both GB (10⁹) and GiB (2³⁰), peak including model loading and excluding it
*(my call — the spec's 7.2 "GB" is ambiguous and the difference is ~0.5 GB of margin)*.

## 13. Open questions for the owner (do not guess these)

1. **What do the 50 acceptance runs run on?** With `top_k=1`, 50 runs of the single demo
   WAV/image give the same answer 50 times — "50/50 Vietnamese" would test one answer. Who
   supplies a varied set (images + spoken questions), how many, which kinds (labels, banknotes,
   medicine, scenes, empty/garbled questions)?
2. **Is reading accuracy part of acceptance?** Spec §6 has no accuracy criterion, though
   misreading prices/doses/dates is the product's worst failure. If yes, a labelled set and an
   accuracy pass are needed, and a failure could force a different encoder resolution/tiling
   (which hurts latency).
3. **If the median first sound misses 7.0 s, what may change?** Relax the target, cut chunk 1
   earlier, shorten the system prompt, fall back to the 2B (~4.4 s), or accept. Not blocking —
   decide after the first measurements.
4. **Is the board actively cooled?** 50 back-to-back runs at locked max clocks will throttle
   without a heatsink/fan and fail the decode-rate metric for reasons unrelated to the code.
5. **sudo**: will the owner run `fix_freq_rk3588.sh` (and other root steps) by hand, or grant the
   session sudo?

## 14. Left to the builder
- Module/file layout inside `server.py` (single file vs a small package) — keep it simple.
- Exact chunker data structure; NDJSON field names beyond those above.
- `normalize_audio` choice (§4.5), after listening.
- RKNNLite vs ctypes for the vision encoder (§8.1), based on what works.
- How the warm-up dummy image is produced.
