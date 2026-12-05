# XEye — Luồng AI trên RK3588: model chốt và pipeline cải tiến

Phạm vi: từ lúc có đủ **câu hỏi (WAV) + ảnh** đến lúc **loa phát tiếng đầu tiên**. Bo test: Orange Pi 5 8GB (RK3588S). Không bàn VAD, camera, nút bấm.

## 1. Chốt

| Phần | Model | File dùng trên RK3588 | Runtime | Chạy trên |
|---|---|---|---|---|
| STT | **Zipformer-30M-RNNT-6000h** | `hynt/Zipformer-30M-RNNT-6000h`, bộ int8 (30 MB) đang dùng trong repo | sherpa-onnx | CPU |
| VLM | **Qwen3-VL-4B-Instruct** | `HanzoHuang/Qwen3-VL-4B-Instruct-RKLLM` → `v1.3.1/RK3588/Qwen3-VL-4B-Instruct_RK3588_w8a8.rkllm` + `Qwen3-VL-4B-Instruct_vision_RK3588.rknn` | RKLLM 1.3.1 + RKNN | NPU |
| TTS | **Piper CSA v3, giọng 0 – Ngọc Lan (nữ, miền Bắc)** | `CakeByVPBank/piper-v3-vietnamese-5speakers` → `vi_VN-csa-voice-piper-v3-medium.onnx` (77 MB) | piper-tts (onnxruntime) | CPU |

Kết quả: tiếng đầu tiên sau **≈ 6,5 s** (ước tính, nghiệm thu ở mục 6). Hệ thống hiện tại: ≈ 20 s.

## 2. Lý do

### STT — Zipformer-30M, chạy CPU

- Dẫn đầu 5/6 bộ test trong bảng so sánh của tác giả: WER 7,97% (VLSP2025 public), 10,40% (VLSP2023 public), 12,29% (VLSP2020-T1). PhoWhisper-Large, lớn gấp 50 lần, đạt 16,14% / 16,83% / 13,75% trên cùng các bộ đó.
- XEye đã đo: RTF 0,03–0,07; câu hỏi 1,8 s giải mã trong 0,05–0,11 s.
- Chạy CPU vì trong pipeline mới, STT chạy song song với vision encoder (≈ 2,1 s trên NPU) và luôn xong trước. STT đóng góp **0 s** vào độ trễ. Đưa STT lên NPU không giảm thêm được gì, lại phải xếp hàng NPU với vision encoder.
- Không đổi code, không đổi file.

### VLM — Qwen3-VL-4B

- Đọc chữ tốt hơn bản 2B rõ rệt: InfoVQA 80,3 so với 72,4; OCRBench 881 so với 858; phân tích tài liệu 46,06 so với 25,15. Người khiếm thị hành động theo đúng lời thiết bị nói, nên đọc sai nhãn thuốc hay mệnh giá tiền là lỗi nặng nhất của sản phẩm.
- Bản 2B chỉ nhanh hơn ≈ 2 s ở tiếng đầu tiên (≈ 4,4 s so với ≈ 6,5 s).
- Vừa bo 8 GB: 5,62 GB RAM (đo).
- Sinh 6,58 token/s (đo), nhanh hơn tốc độ loa đọc (≈ 5 token/s, ước tính). Khi đã bắt đầu phát thì không bị hụt chữ.

### TTS — Piper CSA v3, giọng Ngọc Lan

- Đủ nhanh để tổng hợp trong lúc VLM vẫn đang chạy: Piper medium đạt RTF 0,10–0,12 trên CPU RK3588 (đo với giọng en_US-amy-medium). VieNeu v3 Turbo ở RTF 0,80–0,97 ngay trên CPU mạnh hơn của QCS6490, nên bị loại.
- Rõ chữ: sai 1,98% âm tiết khi cho ASR nghe lại 1.137 câu kiểm thử, đo trên chính file ONNX phát hành. Huấn luyện trên 257 giờ, 260.189 câu.
- Giọng 0 (Ngọc Lan) là giọng mặc định, đa dụng, tốc độ chuẩn (`length_scale = 1.0`).
- Trọng số giấy phép MIT.

## 3. Pipeline cải tiến

**Hiện tại** (`pipeline.py` + `server.py`): `STT → VLM → TTS`, tuần tự. `/vlm` chỉ trả về khi đã sinh xong cả câu trả lời, và `INFERENCE_LOCK` chung khiến không model nào chạy cùng lúc với model khác.

**Cải tiến:**

```
WAV ─► [CPU] STT ─────────────────┐
                                  ├─► [NPU] prefill ─► decode ──► token … (sinh tiếp)
Ảnh ─► [NPU] vision encoder ──────┘                      │
                                                         ▼
                                    cắt cụm ─► chuẩn hóa ─► [CPU] Piper ─► loa
```

1. **Hai nhánh đầu vào chạy song song.** Vision encoder là một model RKNN riêng, chỉ cần ảnh, không cần câu hỏi. STT xong trong lúc vision encoder còn đang chạy.
2. **Gọi VLM khi cả hai xong:** `rkllm_run` với `RKLLM_INPUT_MULTIMODAL`, prompt = `<image>` + câu hỏi, kèm `image_embed` (196 token ảnh).
3. **Stream token.** Callback của RKLLM trả từng đoạn chữ (`RKLLM_RUN_NORMAL`), đưa thẳng vào bộ cắt cụm. Không chờ `RKLLM_RUN_FINISH`.
4. **Cắt cụm:**
   - Cụm 1: cắt ở dấu `. ! ? …` đầu tiên. Đã đủ 10 tiếng mà gặp `, ; :` thì cắt luôn. Quá 20 tiếng vẫn chưa có dấu thì cắt ở khoảng trắng.
   - Từ cụm 2: cắt theo câu, gộp câu dưới 40 ký tự vào câu trước (quy tắc `split_sentences` hiện có).
   - Chỉ cắt khi sau dấu câu là khoảng trắng, để không cắt nhầm `50.000` hay `37,5`.
5. **Đọc từng cụm:** `sea_g2p.Normalizer` → Piper → PCM → hàng đợi phát. TTS luôn tổng hợp trước loa một cụm (cơ chế sẵn có của `speak()`).
6. **VLM tiếp tục sinh** trên NPU trong lúc Piper (CPU) và loa đang chạy.

Ba luồng — VLM, TTS, loa — nối nhau bằng hai hàng đợi.

**System prompt** (đặt một lần bằng `rkllm_set_chat_template`):

```
Trả lời bằng tiếng Việt. Câu đầu nói ngay ý chính, tối đa 12 từ. Tổng cộng không quá 3 câu ngắn, không dùng ký hiệu.
```

Prompt ngắn có chủ đích: mỗi token prompt tốn ≈ 7 ms prefill (ước tính). Câu đầu tối đa 12 từ để cụm 1 ra sớm.

**Chuẩn hóa văn bản là bắt buộc.** Model Piper này được huấn luyện trên văn bản đã viết thành chữ; đưa số và ký hiệu thô vào thì đọc sai. Dùng `sea_g2p.Normalizer` (đã có trong `requirements.txt`). Đã chạy thử bản 0.11.0:

| Vào | Ra |
|---|---|
| `Đây là tờ 50.000đ.` | đây là tờ năm mươi nghìn đồng. |
| `Thuốc Paracetamol 500mg, uống 2 viên/ngày sau ăn.` | thuốc paracetamol năm trăm mi li gam, uống hai viên trên ngày sau ăn. |
| `Hạn sử dụng: 12/2027.` | hạn sử dụng, tháng mười hai năm hai nghìn không trăm hai mươi bảy. |
| `Biển báo tốc độ tối đa 60km/h, cách 200m.` | biển báo tốc độ tối đa sáu mươi ki lô mét trên giờ, cách hai trăm mét. |

## 4. Cấu hình và phân bổ tài nguyên

| Thành phần | Cấu hình |
|---|---|
| STT | sherpa-onnx, int8, `greedy_search`, 4 luồng trên CPU 4–7 (như hiện tại). Xong trước khi VLM bắt đầu. |
| Vision encoder | RKNN, 3 lõi NPU. Ảnh 1280×720 → đệm vuông → 448×448, đúng tiền xử lý của bản build. |
| VLM | RKLLM, 3 lõi NPU. `max_context_len=2048`, `max_new_tokens=128`, `top_k=1`, `repeat_penalty=1.1`, `embed_flash=1`, `keep_history=0`, `enabled_cpus_num=2`, `enabled_cpus_mask=CPU6\|CPU7`. |
| TTS | `speaker_id=0`, `length_scale=1.0`, `noise_scale=0.667`, `noise_w_scale=0.8`. Tự tạo `onnxruntime.InferenceSession` với `intra_op_num_threads=2`, ghim CPU 4–5, rồi truyền vào `PiperVoice(session=…, config=…)`; `PiperVoice.load()` không giới hạn số luồng. Đầu ra 22.050 Hz mono. |
| Điều phối, hàng đợi, loa | CPU 0–3 (A55). |
| Hệ thống | RKNPU driver ≥ v0.9.8, `librkllmrt` 1.3.1, chạy headless, khóa tần số tối đa bằng `scripts/fix_freq_rk3588.sh` của rknn-llm. Nạp sẵn cả 3 model và chạy mồi một lượt khi khởi động. |

VLM và TTS chạy đồng thời nên mỗi bên giữ lõi CPU riêng: RKLLM ở CPU 6–7, Piper ở CPU 4–5.

RAM: VLM 5,62 GB (đo) + STT, TTS, hệ điều hành ≈ 1 GB = **≈ 6,6 GB trên 8 GB**.

## 5. Độ trễ đến tiếng đầu tiên (RK3588, Qwen3-VL-4B)

| Bước | Tuần tự như code hiện tại | Pipeline cải tiến | Loại số liệu |
|---|---|---|---|
| STT | 0,1 s | 0 s (ẩn sau vision encoder) | đo trên QCS6490 |
| Vision encoder | 2,1 s | 2,1 s | đo trên bản 2B, cùng encoder (Rockchip: 2,08 s) |
| Prefill (≈ 260 token) | 1,8 s | 1,8 s | ước tính: số đo bản 2B (649 ms / 196 token) × 2,14 |
| Decode trước khi TTS bắt đầu | 9,1 s (cả 60 token) | 2,1 s (14 token của cụm 1) | 6,58 token/s, đo |
| TTS cụm đầu | 0,6 s | 0,5 s | ước tính, RTF ≈ 0,2 |
| **Tiếng đầu tiên** | **13,7 s** | **6,5 s** | |

Pipeline cải tiến cắt 7,2 s (−53%) trên cùng phần cứng, cùng model. So với hệ thống hiện tại (≈ 20 s): nhanh gấp 3, với model lớn gấp 4.

## 6. Nghiệm thu trên Orange Pi 5

Đo 50 lượt, lấy trung vị.

| Chỉ số | Đạt khi |
|---|---|
| Tiếng đầu tiên, tính từ lúc có WAV + ảnh | ≤ 7,0 s |
| Tốc độ decode khi Piper chạy song song | ≥ 6,0 token/s |
| RTF của Piper trong pipeline | ≤ 0,30 |
| Khoảng lặng giữa hai cụm khi đang đọc | ≤ 1,0 s |
| RAM đỉnh toàn hệ thống | ≤ 7,2 GB |
| Trả lời bằng tiếng Việt | 50/50 lượt |

## 7. Sửa trong repo

- `server.py` · `VLMPipeline`: thay llama-cpp bằng RKLLM (gọi `librkllmrt.so` qua ctypes) + RKNNLite cho vision encoder.
- `server.py` · `/vlm`: tách làm hai. `/vlm/encode` nhận ảnh và chạy vision encoder, gọi song song với `/stt`. `/vlm/answer` nhận câu hỏi và trả chữ theo stream.
- `server.py` · `INFERENCE_LOCK`: tách thành lock riêng cho từng model, để STT chạy cùng vision encoder và TTS chạy cùng VLM.
- `server.py` · `TTSPipeline`: thay VieNeu bằng Piper + `sea_g2p.Normalizer`; `TTS_SAMPLE_RATE = 22050`.
- `pipeline.py` · `speak()` và `split_sentences()`: nhận chữ theo stream, thêm quy tắc cụm 1; `TTS_RATE = 22050`.
- STT: giữ nguyên.

## 8. Giấy phép

| Phần | Giấy phép | Việc phải làm trước khi bán sản phẩm |
|---|---|---|
| STT | CC BY-NC-ND 4.0 (phi thương mại) | Xin phép tác giả (hynt). |
| VLM | Apache-2.0 | Không. |
| TTS | Trọng số MIT; gói `piper-tts` và bộ phát âm eSpeak-NG là GPL-3.0 | Tuân thủ GPL-3.0 cho phần TTS. |

## 9. Khi chuyển sang RK3576

Giữ nguyên 3 model và pipeline. Đổi file VLM sang `v1.3.1/RK3576/Qwen3-VL-4B-Instruct_RK3576_w4a16_g128.rkllm` + `Qwen3-VL-4B-Instruct_vision_RK3576.rknn` (đo: 5,51 token/s, 4,01 GB RAM). Vision encoder và RKLLM dùng 2 lõi NPU.

## Nguồn số liệu

- Qwen3-VL-4B trên RK3588/RK3576 (tốc độ, RAM, file): https://huggingface.co/HanzoHuang/Qwen3-VL-4B-Instruct-RKLLM
- Vision encoder, prefill, API và yêu cầu driver của RKLLM 1.3.1: https://github.com/airockchip/rknn-llm (`benchmark.md`, `rkllm.h`, `doc/Rockchip_RKLLM_SDK_EN_1.3.1.pdf`)
- So sánh 2B và 4B (InfoVQA, OCRBench): Qwen3-VL Technical Report, https://arxiv.org/pdf/2511.21631
- So sánh 2B và 4B (phân tích tài liệu): https://openaccess.thecvf.com/content/CVPR2026/supplemental/Zhong_Reading_or_Reasoning_CVPR_2026_supplemental.pdf
- Zipformer-30M (WER, giấy phép): https://huggingface.co/hynt/Zipformer-30M-RNNT-6000h
- Piper CSA v3 (giọng, SER, giấy phép): https://huggingface.co/CakeByVPBank/piper-v3-vietnamese-5speakers
- Piper trên CPU RK3588: https://turingpi.com/whisper-cpp-piper-tts-arm64-turing-pi-rk3588/
- Số đo hệ thống hiện tại: README của https://github.com/hoanghero125/xeye
