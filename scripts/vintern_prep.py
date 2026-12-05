"""Prepare Vintern-3B-beta (InternVL-style: InternViT-300M + MLP + Qwen2.5-3B) for RK3588 conversion.

Run with an older transformers (the model's remote code predates transformers 5). Writes into OUT:
  onnx/internvl3_vintern_vision.onnx   vision tower + projector, 1x3x448x448 -> 1x256x2048
                                       ("internvl3" in the name makes export_vision_rknn.py bake in
                                       the ImageNet mean/std, as InternVL expects)
  llm/                                 the Qwen2 language model alone, as a plain HF checkpoint
  data/llm_inputs/sample_N, data/inputs.json
                                       RKLLM calibration samples in the format of rknn-llm's
                                       make_input_embeds_for_quantize.py: the language model's
                                       forward kwargs, with the image tokens' embeddings replaced
                                       by the vision features (one 448 tile, as on the board)

  python vintern_prep.py MODEL_DIR DATASETS_DIR OUT
"""
import json
import pickle
import sys
from pathlib import Path

import torch
import torchvision.transforms as T
from PIL import Image
from transformers import AutoModel, AutoTokenizer, dynamic_module_utils

model_dir, datasets_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
(out / "onnx").mkdir(parents=True, exist_ok=True)
(out / "data" / "llm_inputs").mkdir(parents=True, exist_ok=True)

# The remote code imports flash_attn inside try/except, but transformers' import check still demands
# it; without the package the model falls back to eager attention, so drop it from the check.
def _imports_without_flash_attn(filename):
    return [i for i in dynamic_module_utils._get_imports(filename) if i != "flash_attn"]
dynamic_module_utils._get_imports = dynamic_module_utils.get_imports
dynamic_module_utils.get_imports = _imports_without_flash_attn

model = AutoModel.from_pretrained(model_dir, torch_dtype=torch.float32, low_cpu_mem_usage=True,
                                  trust_remote_code=True).eval()   # no flash_attn installed -> eager attention
tok = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True, use_fast=False)
img_ctx = tok.convert_tokens_to_ids("<IMG_CONTEXT>")
n_img = model.num_image_token                                  # 256 for one 448 tile


class Vision(torch.nn.Module):
    def __init__(self, m):
        super().__init__()
        self.m = m

    def forward(self, pixel):
        return self.m.extract_feature(pixel)


print("1/3 vision -> ONNX", flush=True)
with torch.no_grad():
    torch.onnx.export(Vision(model), torch.randn(1, 3, 448, 448),
                      str(out / "onnx" / "internvl3_vintern_vision.onnx"),
                      input_names=["pixel"], opset_version=17)

print("2/3 calibration samples", flush=True)
prep = T.Compose([T.Resize((448, 448), interpolation=T.InterpolationMode.BICUBIC), T.ToTensor(),
                  T.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))])
embed = model.language_model.get_input_embeddings()
info = []
for i, item in enumerate(json.load(open(datasets_dir.parent / "datasets.json"))):
    image = Image.open(datasets_dir / item["image"]).convert("RGB")
    text = ("<|im_start|>user\n<img>" + "<IMG_CONTEXT>" * n_img + "</img>\n" + item["input"]
            + "<|im_end|>\n<|im_start|>assistant\n")
    ids = tok(text, return_tensors="pt").input_ids
    with torch.no_grad():
        feats = model.extract_feature(prep(image).unsqueeze(0))[0]          # (256, 2048)
        emb = embed(ids)[0].clone()
        pos = (ids[0] == img_ctx).nonzero().flatten()
        assert len(pos) == n_img, (len(pos), n_img)
        emb[pos] = feats
    sample = {"input_ids": None, "position_ids": torch.arange(ids.shape[1]).unsqueeze(0),
              "attention_mask": torch.ones_like(ids), "past_key_values": None,
              "inputs_embeds": emb.unsqueeze(0).to(torch.bfloat16)}
    with open(out / "data" / "llm_inputs" / f"sample_{i}", "wb") as f:
        pickle.dump(sample, f)
    info.append({"sample": f"llm_inputs/sample_{i}", "token_nums": int(ids.shape[1])})
json.dump(info, open(out / "data" / "inputs.json", "w"), indent=2)

print("3/3 language model alone", flush=True)
model.language_model.to(torch.bfloat16).save_pretrained(out / "llm", safe_serialization=True)
tok.save_pretrained(out / "llm")
print("PREP_DONE", flush=True)
