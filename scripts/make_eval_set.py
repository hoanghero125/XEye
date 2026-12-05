"""Build the 100-image evaluation set in data/eval/ (not tracked in git).

    python scripts/make_eval_set.py --src ~/datasets

Sources (downloaded separately, see docs/re-act/HANDOFF.md):
  - VizWiz-Caps val shard 0 (lmms-lab/VizWiz-Caps, CC BY 4.0): photos taken by blind users,
    one English caption each. 50 images, half with detected text.
  - OpenViVQA dev (uitnlp/OpenViVQA-dataset, MIT): Vietnamese scene-text photos with Vietnamese
    question/answer pairs. 50 images.

Writes data/eval/images/<source>_<id>.jpg and data/eval/manifest.jsonl, one line per image:
  {"file": ..., "source": "vizwiz"|"openvivqa", "caption": ..., "text_detected": ...,
   "qa": [{"question": ..., "answer": ...}, ...]}
Selection is deterministic (seeded), so re-running gives the same set.
"""
import argparse
import io
import json
import random
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PER_SOURCE = 50
SEED = 2026


def vizwiz(src: Path, out: Path, rng: random.Random) -> list[dict]:
    import pyarrow.parquet as pq
    from PIL import Image
    shard = next((src / "vizwiz" / "data").glob("val-*.parquet"))
    meta = pq.read_table(shard, columns=["image_id", "caption", "text_detected"]).to_pylist()
    with_text = [i for i, r in enumerate(meta) if r["text_detected"]]
    without = [i for i, r in enumerate(meta) if not r["text_detected"]]
    picked = sorted(rng.sample(with_text, PER_SOURCE // 2) + rng.sample(without, PER_SOURCE // 2))
    images = pq.read_table(shard, columns=["image"]).column("image")
    rows = []
    for i in picked:
        r = meta[i]
        name = f"vizwiz_{r['image_id']}.jpg"
        Image.open(io.BytesIO(images[i].as_py()["bytes"])).convert("RGB").save(out / name, quality=95)
        rows.append({"file": name, "source": "vizwiz", "caption": r["caption"],
                     "text_detected": r["text_detected"], "qa": []})
    return rows


def openvivqa(src: Path, out: Path, rng: random.Random) -> list[dict]:
    data = json.loads((src / "openvivqa" / "vlsp2023_dev_data.json").read_text(encoding="utf-8"))
    qa: dict[str, list] = {}
    for a in data["annotations"].values():
        qa.setdefault(str(a["image_id"]), []).append({"question": a["question"], "answer": a["answer"]})
    ids = sorted(i for i in data["images"] if i in qa)
    rows = []
    with zipfile.ZipFile(src / "openvivqa" / "dev-images.zip") as z:
        members = {Path(n).name: n for n in z.namelist() if n.lower().endswith(".jpg")}
        for img_id in sorted(rng.sample(ids, PER_SOURCE), key=int):
            fname = data["images"][img_id]
            name = f"openvivqa_{img_id}.jpg"
            (out / name).write_bytes(z.read(members[fname]))
            rows.append({"file": name, "source": "openvivqa", "caption": None,
                         "text_detected": True, "qa": qa[img_id]})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=Path.home() / "datasets")
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "eval")
    args = parser.parse_args()
    images = args.out / "images"
    images.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    rows = vizwiz(args.src, images, rng) + openvivqa(args.src, images, rng)
    with open(args.out / "manifest.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} images → {images}  (manifest: {args.out / 'manifest.jsonl'})")


if __name__ == "__main__":
    main()
