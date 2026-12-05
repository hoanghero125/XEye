"""Qwen3-VL on the RK3588 NPU: RKNN vision encoder + RKLLM 1.3.1 (ctypes) with streamed output.

RKLLM 1.3.1 is loaded from lib/ by path (the board's /usr/lib copy is 1.1.4). RKNNLite always
opens /usr/lib/librknnrt.so (hard-coded in its runtime), so setup.sh installs RKNN 2.3.2 there.
Struct layouts below are copied from lib/rkllm.h (rknn-llm tag release-v1.3.1); 1.2.x / 1.3.0
layouts differ, so do not mix bindings across versions.
"""
import codecs
import ctypes as C
import queue
import threading
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
LIB_DIR = ROOT / "lib"

# ── rkllm.h 1.3.1 ────────────────────────────────────────────────────────────
RKLLM_RUN_NORMAL, RKLLM_RUN_WAITING, RKLLM_RUN_FINISH, RKLLM_RUN_ERROR = 0, 1, 2, 3
RKLLM_INPUT_PROMPT, RKLLM_INPUT_MULTIMODAL = 0, 3
RKLLM_INFER_GENERATE = 0


class RKLLMExtendParam(C.Structure):
    _fields_ = [("base_domain_id", C.c_int32), ("embed_flash", C.c_int8),
                ("enabled_cpus_num", C.c_int8), ("enabled_cpus_mask", C.c_uint32),
                ("n_batch", C.c_uint8), ("use_cross_attn", C.c_int8),
                ("reserved", C.c_uint8 * 104)]


class RKLLMParam(C.Structure):
    _fields_ = [("model_path", C.c_char_p), ("max_context_len", C.c_int32),
                ("max_new_tokens", C.c_int32), ("top_k", C.c_int32), ("n_keep", C.c_int32),
                ("top_p", C.c_float), ("temperature", C.c_float), ("repeat_penalty", C.c_float),
                ("frequency_penalty", C.c_float), ("presence_penalty", C.c_float),
                ("mirostat", C.c_int32), ("mirostat_tau", C.c_float), ("mirostat_eta", C.c_float),
                ("skip_special_token", C.c_bool), ("ignore_eos_token", C.c_bool),
                ("is_async", C.c_bool), ("extend_param", RKLLMExtendParam)]


class RKLLMEmbedInput(C.Structure):
    _fields_ = [("embed", C.POINTER(C.c_float)), ("n_tokens", C.c_size_t)]


class RKLLMTokenInput(C.Structure):
    _fields_ = [("input_ids", C.POINTER(C.c_int32)), ("n_tokens", C.c_size_t)]


class RKLLMImageInput(C.Structure):
    _fields_ = [("image_embed", C.POINTER(C.c_float)), ("n_image_tokens", C.c_size_t),
                ("n_image", C.c_size_t), ("image_start", C.c_char_p), ("image_end", C.c_char_p),
                ("image_content", C.c_char_p), ("image_width", C.c_size_t),
                ("image_height", C.c_size_t)]


class RKLLMVideoInput(C.Structure):
    _fields_ = [("video_embed", C.POINTER(C.c_float)), ("n_frame_tokens", C.c_size_t),
                ("n_frame_per_video", C.c_size_t), ("n_video", C.c_size_t),
                ("video_start", C.c_char_p), ("video_end", C.c_char_p),
                ("video_content", C.c_char_p), ("frame_width", C.c_size_t),
                ("frame_height", C.c_size_t)]


class RKLLMAudioInput(C.Structure):
    _fields_ = [("audio_embed", C.POINTER(C.c_float)), ("n_audio_tokens", C.c_size_t),
                ("n_audio", C.c_size_t), ("audio_start", C.c_char_p), ("audio_end", C.c_char_p),
                ("audio_content", C.c_char_p)]


class RKLLMMultiModalInput(C.Structure):
    _fields_ = [("prompt", C.c_char_p), ("image", RKLLMImageInput), ("video", RKLLMVideoInput),
                ("audio", RKLLMAudioInput)]


class RKLLMInputUnion(C.Union):
    _fields_ = [("prompt_input", C.c_char_p), ("embed_input", RKLLMEmbedInput),
                ("token_input", RKLLMTokenInput), ("multimodal_input", RKLLMMultiModalInput)]


class RKLLMInput(C.Structure):
    _anonymous_ = ("input_data",)
    _fields_ = [("role", C.c_char_p), ("enable_thinking", C.c_bool), ("input_type", C.c_int),
                ("input_data", RKLLMInputUnion)]


class RKLLMInferParam(C.Structure):
    _fields_ = [("mode", C.c_int), ("lora_params", C.c_void_p),
                ("prompt_cache_params", C.c_void_p), ("sampling_params", C.c_void_p),
                ("keep_history", C.c_int), ("max_new_tokens", C.c_int32)]


class RKLLMResultLastHiddenLayer(C.Structure):
    _fields_ = [("hidden_states", C.POINTER(C.c_float)), ("embd_size", C.c_int),
                ("num_tokens", C.c_int)]


class RKLLMResultLogits(C.Structure):
    _fields_ = [("logits", C.POINTER(C.c_float)), ("vocab_size", C.c_int),
                ("num_tokens", C.c_int)]


class RKLLMPerfStat(C.Structure):
    _fields_ = [("prefill_time_ms", C.c_float), ("prefill_tokens", C.c_int),
                ("generate_time_ms", C.c_float), ("generate_tokens", C.c_int),
                ("memory_usage_mb", C.c_float)]


class RKLLMResult(C.Structure):
    _fields_ = [("text", C.c_char_p), ("token_id", C.c_int32),
                ("last_hidden_layer", RKLLMResultLastHiddenLayer),
                ("logits", RKLLMResultLogits), ("perf", RKLLMPerfStat)]


LLMResultCallback = C.CFUNCTYPE(C.c_int, C.POINTER(RKLLMResult), C.c_void_p, C.c_int)


class RKLLMCallback(C.Structure):
    _fields_ = [("result_callback", LLMResultCallback), ("result_userdata", C.c_void_p),
                ("tokenizer_callback", C.c_void_p), ("tokenizer_userdata", C.c_void_p),
                ("embed_callback", C.c_void_p), ("embed_userdata", C.c_void_p)]


# ── Vision encoder ───────────────────────────────────────────────────────────

class VisionEncoder:
    """VLM vision encoder (.rknn). Image → (n_tokens, n_outputs*dim) float32 embedding.

    `size` must match the encoder's fixed input (448 for every model here); RKNNLite rejects
    other sizes with RKNN_ERR_PARAM_INVALID.
    """
    SIZE = 448
    PAD = (127, 127, 127)

    def __init__(self, model_path: str, core_mask=None, size: int = SIZE):
        from rknnlite.api import RKNNLite
        self.size = size
        self.rknn = RKNNLite(verbose=False)
        if self.rknn.load_rknn(model_path) != 0:
            raise RuntimeError(f"load_rknn failed: {model_path}")
        mask = RKNNLite.NPU_CORE_0_1_2 if core_mask is None else core_mask
        if self.rknn.init_runtime(core_mask=mask) != 0:
            raise RuntimeError("RKNNLite init_runtime failed")
        self.n_tokens = 0
        self.raw_shapes: list[tuple] = []

    def preprocess(self, image: Image.Image) -> np.ndarray:
        """Pad to a centred square with grey, resize bilinear → uint8 NHWC [1,size,size,3].
        Mean/std normalisation is baked into the .rknn, so pixels stay 0-255."""
        img = image.convert("RGB")
        w, h = img.size
        side = max(w, h)
        canvas = Image.new("RGB", (side, side), self.PAD)
        canvas.paste(img, ((side - w) // 2, (side - h) // 2))
        canvas = canvas.resize((self.size, self.size), Image.BILINEAR)
        return np.asarray(canvas, dtype=np.uint8)[None]

    def encode(self, image: Image.Image) -> np.ndarray:
        outputs = self.rknn.inference(inputs=[self.preprocess(image)], data_format="nhwc")
        if not outputs:
            raise RuntimeError("vision encoder returned no outputs")
        self.raw_shapes = [tuple(o.shape) for o in outputs]
        mats = [np.asarray(o, dtype=np.float32).reshape(-1, o.shape[-1]) for o in outputs]
        if len({m.shape for m in mats}) != 1:
            raise RuntimeError(f"vision outputs disagree in shape: {self.raw_shapes}")
        # Interleave per token: token i = [out0[i], out1[i], ...] (pooler, then deepstack features).
        embed = np.ascontiguousarray(np.stack(mats, axis=1).reshape(mats[0].shape[0], -1))
        self.n_tokens = embed.shape[0]
        return embed

    def close(self):
        self.rknn.release()


# ── Models ───────────────────────────────────────────────────────────────────
# Both families use Qwen ChatML; they differ in the image marker tokens. The InternVL3.5 builds
# are Qengineering's (RKLLM 1.2.3 toolkit); their demo reuses the Qwen markers, while InternVL
# itself was trained with <img>…</img> around <IMG_CONTEXT> — "image_tags_alt" keeps the other set
# for comparison.
QWEN_TAGS = ("<|vision_start|>", "<|vision_end|>", "<|image_pad|>")
INTERNVL_TAGS = ("<img>", "</img>", "<IMG_CONTEXT>")
NO_THINK_POSTFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
MODELS_DIR = ROOT / "models"
MODELS = {
    "qwen3vl-4b": {"llm": "qwen3vl/v1.3.1/RK3588/Qwen3-VL-4B-Instruct_RK3588_w8a8.rkllm",
                   "vision": "qwen3vl/v1.3.1/RK3588/Qwen3-VL-4B-Instruct_vision_RK3588.rknn",
                   "image_tags": QWEN_TAGS},
    "qwen3vl-2b": {"llm": "qwen3vl2b/v1.3.1/RK3588/Qwen3-VL-2B-Instruct_RK3588_w8a8.rkllm",
                   "vision": "qwen3vl2b/v1.3.1/RK3588/Qwen3-VL-2B-Instruct_vision_RK3588.rknn",
                   "image_tags": QWEN_TAGS},
    "internvl35-2b": {"llm": "internvl35_2b/internvl3_5-2b-instruct_w8a8_rk3588.rkllm",
                      "vision": "internvl35_2b/internvl3_5-2b_vision_rk3588.rknn",
                      "image_tags": INTERNVL_TAGS, "image_tags_alt": QWEN_TAGS},
    "internvl35-4b": {"llm": "internvl35_4b/internvl3_5-4b-instruct_w8a8_rk3588.rkllm",
                      "vision": "internvl35_4b/internvl3_5-4b_vision_rk3588.rknn",
                      "image_tags": INTERNVL_TAGS, "image_tags_alt": QWEN_TAGS},
    # Qwen3.5 is natively multimodal (no separate "-VL" line). The prebuilt HanzoHuang 2B (toolkit
    # 1.3.0) ignored the image entirely (a meeting-room photo and a plain grey image both got "trees
    # and blue sky"), so the 2B is our own conversion with scripts/convert_qwen35.sh (rkllm-toolkit
    # 1.3.1, w8a8, the 20 bundled calibration samples): it describes the meeting room and says a grey
    # image has nothing to describe. ChatML with an empty <think> block keeps thinking off.
    "qwen35-2b": {"llm": "qwen35_2b_ours/Qwen3.5-2B_w8a8_rk3588.rkllm",
                  "vision": "qwen35_2b_ours/Qwen3.5-2B_vision_rk3588.rknn",
                  "image_tags": QWEN_TAGS, "postfix": NO_THINK_POSTFIX},
    # The prebuilt HanzoHuang 4B failed on the NPU ("matmul(w8a8) run failed", NPU soft resets);
    # this is our own conversion, same recipe as the 2B.
    "qwen35-4b": {"llm": "qwen35_4b_ours/Qwen3.5-4B_w8a8_rk3588.rkllm",
                  "vision": "qwen35_4b_ours/Qwen3.5-4B_vision_rk3588.rknn",
                  "image_tags": QWEN_TAGS, "postfix": NO_THINK_POSTFIX},
    # Vintern-3B-beta (5CD-AI): InternViT-300M + Qwen2.5-3B, tuned on Vietnamese; ChatML template.
    # Our conversion with scripts/convert_vintern.sh. Non-commercial license (Qwen Research).
    "vintern-3b": {"llm": "vintern3b/Vintern-3B-beta_w8a8_rk3588.rkllm",
                   "vision": "vintern3b/Vintern-3B-beta_vision_rk3588.rknn",
                   "image_tags": INTERNVL_TAGS},
}


def model_paths(name: str) -> tuple[str, str, tuple[str, str, str]]:
    m = MODELS[name]
    return str(MODELS_DIR / m["llm"]), str(MODELS_DIR / m["vision"]), m["image_tags"]


# ── RKLLM ────────────────────────────────────────────────────────────────────

QWEN_PREFIX = "<|im_start|>user\n"
QWEN_POSTFIX = "<|im_end|>\n<|im_start|>assistant\n"

_END = object()


class RKLLM:
    """VLM language model on the NPU (Qwen3-VL, InternVL3.5). `stream()` yields text pieces as
    they are decoded."""

    def __init__(self, model_path: str, system_prompt: str, lib_path: str = str(LIB_DIR / "librkllmrt.so"),
                 base_domain_id: int = 1, max_context_len: int = 2048, max_new_tokens: int = 128,
                 top_k: int = 1, repeat_penalty: float = 1.1,
                 cpus_mask: int = (1 << 5) | (1 << 6) | (1 << 7), prompt_postfix: str = QWEN_POSTFIX,
                 native_template: bool = False):
        # RKLLM requires enabled CPUs >= NPU cores in use (3): "The number of enabled CPUs must be
        # greater than or equal to the number of NPU cores". The spec's CPU6|CPU7 is rejected.
        self.lib = C.CDLL(lib_path)
        self.lib.rkllm_init.argtypes = [C.POINTER(C.c_void_p), C.POINTER(RKLLMParam),
                                        C.POINTER(RKLLMCallback)]
        self.lib.rkllm_init.restype = C.c_int
        self.lib.rkllm_run.argtypes = [C.c_void_p, C.POINTER(RKLLMInput),
                                       C.POINTER(RKLLMInferParam), C.c_void_p]
        self.lib.rkllm_run.restype = C.c_int
        self.lib.rkllm_set_chat_template.argtypes = [C.c_void_p, C.c_char_p, C.c_char_p, C.c_char_p]
        self.lib.rkllm_set_chat_template.restype = C.c_int
        for fn in ("rkllm_abort", "rkllm_destroy", "rkllm_is_running"):
            getattr(self.lib, fn).argtypes = [C.c_void_p]
            getattr(self.lib, fn).restype = C.c_int

        self._model_path = model_path.encode()        # referenced for the session's lifetime
        param = RKLLMParam()                           # zero-initialised
        param.model_path = self._model_path
        param.max_context_len = max_context_len
        param.max_new_tokens = max_new_tokens
        param.top_k = top_k
        param.n_keep = -1
        param.top_p = 0.95
        param.temperature = 0.8                        # irrelevant at top_k=1 (greedy)
        param.repeat_penalty = repeat_penalty
        param.skip_special_token = True
        param.is_async = False
        param.extend_param.base_domain_id = base_domain_id
        param.extend_param.embed_flash = 1
        param.extend_param.enabled_cpus_num = bin(cpus_mask).count("1")
        param.extend_param.enabled_cpus_mask = cpus_mask
        param.extend_param.n_batch = 1

        self._callback_fn = LLMResultCallback(self._on_result)   # keep alive: GC would crash the runtime
        self._callbacks = RKLLMCallback(result_callback=self._callback_fn)
        self.handle = C.c_void_p()
        ret = self.lib.rkllm_init(C.byref(self.handle), C.byref(param), C.byref(self._callbacks))
        if ret != 0:
            raise RuntimeError(f"rkllm_init failed ({ret})")

        self._inline_system = system_prompt if native_template else ""
        self._template = [s.encode() for s in
                          (f"<|im_start|>system\n{system_prompt}<|im_end|>\n", QWEN_PREFIX, prompt_postfix)]
        ret = 0 if native_template else self.lib.rkllm_set_chat_template(self.handle, *self._template)
        if ret != 0:
            raise RuntimeError(f"rkllm_set_chat_template failed ({ret})")

        self._q: queue.Queue = queue.Queue()
        self._decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self._error = False
        self.last_perf: dict = {}
        self.trace: list | None = None     # set to [] to record raw (state, bytes) callbacks

    def _on_result(self, result_p, userdata, state):
        r = result_p.contents
        if self.trace is not None:
            self.trace.append((state, r.text))
        if state in (RKLLM_RUN_NORMAL, RKLLM_RUN_WAITING):
            if r.text:
                piece = self._decoder.decode(r.text)
                if piece:
                    self._q.put(piece)
        elif state == RKLLM_RUN_FINISH:
            p = r.perf
            self.last_perf = {"prefill_ms": p.prefill_time_ms, "prefill_tokens": p.prefill_tokens,
                              "generate_ms": p.generate_time_ms, "generate_tokens": p.generate_tokens,
                              "memory_mb": p.memory_usage_mb}
            tail = self._decoder.decode(b"", final=True)
            if tail:
                self._q.put(tail)
        elif state == RKLLM_RUN_ERROR:
            self._error = True
        return 0

    def stream(self, question: str, image_embed: np.ndarray | None = None, n_tokens: int = 0,
               image_size: int = VisionEncoder.SIZE, image_tags: tuple[str, str, str] = QWEN_TAGS):
        """Yield decoded text pieces. With `image_embed`, the prompt is "<image>" + question."""
        inp = RKLLMInput()
        inp.role = b"user"
        inp.enable_thinking = False
        keep = []                                     # buffers that must outlive rkllm_run
        if image_embed is None:
            prompt = question.encode()
            keep.append(prompt)
            inp.input_type = RKLLM_INPUT_PROMPT
            inp.prompt_input = prompt
        else:
            embed = np.ascontiguousarray(image_embed, dtype=np.float32)
            text = f"{self._inline_system}\n{question}" if self._inline_system else question
            prompt = ("<image>" + text).encode()
            tags = tuple(t.encode() for t in image_tags)
            keep += [embed, prompt, *tags]
            inp.input_type = RKLLM_INPUT_MULTIMODAL
            mm = inp.multimodal_input
            mm.prompt = prompt
            mm.image.image_embed = embed.ctypes.data_as(C.POINTER(C.c_float))
            mm.image.n_image_tokens = n_tokens or embed.shape[0]
            mm.image.n_image = 1
            mm.image.image_start, mm.image.image_end, mm.image.image_content = tags
            mm.image.image_width = image_size
            mm.image.image_height = image_size

        infer = RKLLMInferParam()
        infer.mode = RKLLM_INFER_GENERATE
        infer.keep_history = 0

        self._q = queue.Queue()
        self._decoder.reset()
        self._error = False
        self.last_perf = {}
        status = {}

        def worker():
            try:
                status["ret"] = self.lib.rkllm_run(self.handle, C.byref(inp), C.byref(infer), None)
            finally:
                self._q.put(_END)

        thread = threading.Thread(target=worker, name="rkllm_run", daemon=True)
        thread.start()
        finished = False
        try:
            while True:
                item = self._q.get()
                if item is _END:
                    finished = True
                    break
                yield item
        finally:
            if not finished:                          # consumer stopped early: stop the NPU
                self.lib.rkllm_abort(self.handle)
            thread.join()
            del keep
        if status.get("ret", 0) != 0 or self._error:
            raise RuntimeError(f"rkllm_run failed (ret={status.get('ret')}, error={self._error})")

    def close(self):
        if self.handle:
            self.lib.rkllm_destroy(self.handle)
            self.handle = C.c_void_p()
